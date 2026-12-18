#!/usr/bin/env python3
"""Localiza no lote o item citado por uma referência, como "Z0252 / 2".

Uso:
    python3 -I motor/localizar.py <zip-ou-pasta> "Z0252 / 2" [--inventario <inventario.json>] [--xml]

Z0252 é a posição 252 no diretório do ZIP, contada a partir de 1 e incluindo
pastas e arquivos auxiliares; o segundo número é o nItem. Em pasta, a
referência é o caminho relativo: "sub/arquivo.xml / 2".

Com --inventario, confere se a entrada ainda é a mesma da extração (nome,
tamanho e sha256) e devolve o item como está em itens.jsonl, com grupo,
sentido e percurso. Sem ele, devolve só o que está no XML.
Com --xml, imprime o trecho <det> em vez do JSON.

Códigos de saída: 0 achou; 1 não achou; 2 uso incorreto; 3 inventário não
corresponde ao lote (o ZIP pode ter sido recompactado).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from xml.etree import ElementTree as ET

# Com "python3 -I" a pasta do script não entra em sys.path.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import extrair  # noqa: E402


class NaoAchou(Exception):
    pass


class InventarioDiferente(Exception):
    pass


def separar_referencia(texto: str) -> tuple[str, str | None]:
    """Devolve (referência do arquivo, nItem ou None)."""
    texto = texto.strip()
    z = re.fullmatch(r"[Zz]0*(\d+)\s*(?:/\s*0*(\d+))?", texto)
    if z:
        return f"Z{int(z.group(1)):04d}", z.group(2)
    caminho = re.fullmatch(r"(.+?)\s+/\s+0*(\d+)", texto)
    if caminho:
        return caminho.group(1), caminho.group(2)
    return texto, None


def _conferir_inventario(inventario: dict, ent, dados: bytes | None) -> dict:
    reg = next((r for r in inventario.get("entradas", []) if r.get("ref") == ent.ref), None)
    if reg is None:
        raise InventarioDiferente(f"{ent.ref} não está no inventário")
    if reg.get("nome") != ent.nome or reg.get("tamanho") != ent.tamanho:
        raise InventarioDiferente(f"{ent.ref} tem outro nome ou tamanho no inventário")
    if dados is not None and "sha256" in reg \
            and reg["sha256"] != hashlib.sha256(dados).hexdigest():
        raise InventarioDiferente(f"{ent.ref} tem outro conteúdo (sha256) no inventário")
    return reg


def localizar(origem: str, referencia: str, inventario: dict | None = None,
              como_xml: bool = False):
    """Devolve o achado (dict) ou, com como_xml, o texto do trecho <det>."""
    ref_arquivo, n_item = separar_referencia(referencia)
    with extrair.abrir_lote(origem) as (_, entradas):
        ent = next((e for e in entradas if e.ref == ref_arquivo), None)
        if ent is None:
            raise NaoAchou(f"{ref_arquivo} não existe no lote")
        legivel = not ent.pasta and ent.tamanho > 0 and ent.nome.lower().endswith(".xml")
        dados = ent.ler() if legivel else None
    achado = {"ref": ref_arquivo, "posicao": ent.posicao, "arquivo": ent.nome,
              "tamanho": ent.tamanho}
    cnpj_filial = None
    if inventario is not None:
        reg = _conferir_inventario(inventario, ent, dados)
        achado["inventario"] = {k: reg[k] for k in
                                ("tratamento", "motivo", "alertas", "primeira_ocorrencia")
                                if k in reg}
        cnpj_filial = inventario.get("cnpj_filial")
    if dados is None:
        raise NaoAchou(f"{ref_arquivo} não é um XML com conteúdo ({ent.nome})")
    try:
        raiz, ns = extrair.analisar_xml(dados)
    except ValueError as erro:
        raise NaoAchou(f"{ref_arquivo}: {erro}") from None

    if ns == extrair.NS_CTE:
        cte = extrair.ler_cte(raiz, cnpj_filial or "")
        if cte is None or n_item is not None:
            raise NaoAchou(f"{ref_arquivo} é CT-e: não tem item")
        if not cnpj_filial:
            cte.pop("tomador_e_filial", None)
        achado["cte"] = cte
        return achado
    inf = raiz.find("NFe/infNFe") if ns == extrair.NS_NFE else None
    if inf is None:
        raise NaoAchou(f"{ref_arquivo} não é NF-e nem NFC-e ({raiz.tag})")

    doc = extrair.ler_nfe(raiz)
    visao = extrair.classificar(doc, cnpj_filial) if cnpj_filial else {}
    linhas = extrair.linhas_itens(doc, visao, ref_arquivo, ent.nome)
    if n_item is None:
        achado["documento"] = {k: v for k, v in doc.items()
                               if k != "itens" and not k.startswith("_")}
        achado["documento"].update(visao)
        achado["itens"] = len(linhas)
        return achado
    for det, linha in zip(inf.findall("det"), linhas):
        if (linha.get("nItem") or "").lstrip("0") == n_item:
            if como_xml:
                det.tail = None
                return ET.tostring(det, encoding="unicode")
            achado["ref"] = linha["ref"]
            achado["item"] = linha
            return achado
    raise NaoAchou(f"{ref_arquivo} não tem o item {n_item} (itens: {len(linhas)})")


def main(argv: list[str] | None = None) -> int:
    analisador = argparse.ArgumentParser(
        description="Localiza no lote o item citado por uma referência.")
    analisador.add_argument("origem", help="ZIP ou pasta com os XMLs")
    analisador.add_argument("referencia", help='por exemplo "Z0252 / 2"')
    analisador.add_argument("--inventario", help="inventario.json gerado por extrair.py")
    analisador.add_argument("--xml", action="store_true", help="imprime o trecho <det>")
    args = analisador.parse_args(argv)
    try:
        inventario = None
        if args.inventario:
            with open(args.inventario, encoding="utf-8") as f:
                inventario = json.load(f)
        achado = localizar(args.origem, args.referencia, inventario, args.xml)
    except InventarioDiferente as erro:
        print(f"inventário não corresponde ao lote: {erro}", file=sys.stderr)
        return 3
    except (NaoAchou, extrair.ErroLote, OSError, json.JSONDecodeError) as erro:
        print(f"não localizado: {erro}", file=sys.stderr)
        return 1
    if isinstance(achado, str):
        print(achado)
    else:
        print(json.dumps(achado, ensure_ascii=False, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

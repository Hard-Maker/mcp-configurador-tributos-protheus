#!/usr/bin/env python3
"""Separa do lote os documentos da filial: as notas em que o CNPJ é emitente ou destinatário.

Uso:
    python3 -I motor/filtrar.py <zip-ou-pasta> <cnpj-filial> <pasta-saida>

Grava na pasta de saída:
    lote-filtrado.zip       só os XMLs da filial, com o mesmo nome e conteúdo que tinham no lote;
    filtro.json             as contagens e os emitentes dos documentos que ficaram de fora;
    filtro-entradas.jsonl   a decisão de cada entrada do lote, uma por linha.

Fica no lote filtrado:
    - NF-e e NFC-e (nfeProc ou NFe) em que a filial é emitente ou destinatária;
    - CT-e em que a filial é qualquer parte (emitente, remetente, expedidor,
      recebedor, destinatário ou tomador): o frete da venda é tomado pela filial
      como remetente, e não como destinatária;
    - eventos de NF-e (cancelamento, carta de correção...) de uma nota que ficou,
      ou registrados pela própria filial.
Fica de fora o resto: notas de outro CNPJ, eventos de notas que saíram, pastas,
arquivos que não são XML, vazios, malformados e de raiz que o motor não lê (NFS-e).

O filtro olha só o CNPJ. Autorização, cancelamento e chave repetida continuam
com o extrair.py, que roda depois sobre o lote filtrado.

Códigos de saída: 0 lote filtrado gravado; 1 lote ou CNPJ inválido; 2 uso
incorreto ou saída já existente; 3 nenhum documento da filial no lote (grava só
o filtro.json e o filtro-entradas.jsonl, com os emitentes encontrados).
"""

from __future__ import annotations

import json
import os
import sys
import zipfile

# Com "python3 -I" a pasta do script não entra em sys.path.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import extrair  # noqa: E402

ZIP_FILTRADO = "lote-filtrado.zip"
FILTRO = "filtro.json"
ENTRADAS = "filtro-entradas.jsonl"

MANTIDO = "MANTIDO"
OUTRO_CNPJ = "OUTRO_CNPJ"
EVENTO_SEM_NOTA = "EVENTO_SEM_NOTA"
NAO_LIDO = "NAO_LIDO"

PARTES_CTE = ("emit", "rem", "exped", "receb", "dest")
NOMES_PAPEIS = {"emit": "emitente", "dest": "destinatario", "rem": "remetente",
                "exped": "expedidor", "receb": "recebedor", "toma": "tomador"}

# Data fixa nas entradas do ZIP gravado: mesma entrada, mesmos bytes.
DATA_FIXA = (1980, 1, 1, 0, 0, 0)


class SaidaExistente(Exception):
    pass


def _id(elem) -> str | None:
    if elem is None:
        return None
    for tag in ("CNPJ", "CPF", "idEstrangeiro"):
        texto = elem.findtext(tag)
        if texto:
            return texto.strip()
    return None


def avaliar_nfe(raiz, cnpj: str) -> dict:
    inf = next(raiz.iter("infNFe"), None)
    if inf is None:
        return {"decisao": NAO_LIDO, "motivo": f"NF-e sem infNFe ({raiz.tag})"}
    emit, dest = _id(inf.find("emit")), _id(inf.find("dest"))
    papeis = [nome for nome, ident in (("emit", emit), ("dest", dest)) if ident == cnpj]
    registro = {"chave": extrair.chave_nfe(inf)} if extrair.chave_nfe(inf) else {}
    if papeis:
        registro.update(decisao=MANTIDO, motivo="NF-e da filial",
                        papel=[NOMES_PAPEIS[p] for p in papeis])
    else:
        registro.update(decisao=OUTRO_CNPJ, motivo="filial não é emitente nem destinatária")
        if emit:
            registro["emitente"] = emit
        if dest:
            registro["destinatario"] = dest
    return registro


def avaliar_cte(raiz, cnpj: str) -> dict:
    inf = next(raiz.iter("infCte"), None)
    if inf is None:
        return {"decisao": NAO_LIDO, "motivo": f"CT-e sem infCte ({raiz.tag})"}
    papeis = [p for p in PARTES_CTE if _id(inf.find(p)) == cnpj]
    ide = inf.find("ide")
    toma = None if ide is None else ide.find("toma4")
    toma = inf.find("toma") if toma is None else toma
    if _id(toma) == cnpj:
        papeis.append("toma")
    if papeis:
        return {"decisao": MANTIDO, "motivo": "CT-e com a filial",
                "papel": [NOMES_PAPEIS[p] for p in papeis]}
    registro = {"decisao": OUTRO_CNPJ, "motivo": "filial não é parte do CT-e"}
    emit = _id(inf.find("emit"))
    if emit:
        registro["emitente"] = emit
    return registro


def ler_evento(raiz) -> tuple[list[str], list[str]]:
    """(chaves das notas, CNPJs de quem registrou) citados nos infEvento do arquivo."""
    infos = list(raiz.iter("infEvento"))
    chaves = sorted({i.findtext("chNFe").strip() for i in infos if i.findtext("chNFe")})
    autores = sorted({i.findtext("CNPJ").strip() for i in infos if i.findtext("CNPJ")})
    return chaves, autores


def avaliar_entrada(ent, cnpj: str) -> dict:
    """Primeira passada: decide tudo, menos os eventos, que dependem das notas mantidas."""
    if ent.pasta:
        return {"decisao": NAO_LIDO, "motivo": "pasta"}
    if not ent.nome.lower().endswith(".xml"):
        return {"decisao": NAO_LIDO, "motivo": "arquivo sem extensão .xml"}
    if ent.tamanho == 0:
        return {"decisao": NAO_LIDO, "motivo": "arquivo com zero bytes"}
    try:
        raiz, ns = extrair.analisar_xml(ent.ler())
    except ValueError as erro:
        return {"decisao": NAO_LIDO, "motivo": str(erro)}
    if ns == extrair.NS_CTE:
        return avaliar_cte(raiz, cnpj)
    if ns != extrair.NS_NFE:
        return {"decisao": NAO_LIDO, "motivo": f"raiz não reconhecida ({raiz.tag})"}
    if raiz.tag in extrair.RAIZES_EVENTO:
        chaves, autores = ler_evento(raiz)
        return {"evento": True, "chaves_evento": chaves, "autores_evento": autores}
    if raiz.tag in ("nfeProc", "NFe"):
        return avaliar_nfe(raiz, cnpj)
    return {"decisao": NAO_LIDO, "motivo": f"raiz não reconhecida ({raiz.tag})"}


def decidir_evento(registro: dict, chaves_mantidas: set, cnpj: str) -> None:
    chaves = registro.pop("chaves_evento")
    autores = registro.pop("autores_evento")
    registro.pop("evento")
    if any(chave in chaves_mantidas for chave in chaves):
        registro.update(decisao=MANTIDO, motivo="evento de nota mantida")
    elif cnpj in autores:
        registro.update(decisao=MANTIDO, motivo="evento registrado pela filial")
    else:
        registro.update(decisao=EVENTO_SEM_NOTA, motivo="evento de nota que não está no lote filtrado")
    if chaves:
        registro["chaves"] = chaves


def contar(registros, campo) -> dict:
    saida = {}
    for reg in registros:
        valor = reg.get(campo)
        valores = valor if isinstance(valor, list) else [valor]
        for v in valores:
            if v is not None:
                saida[v] = saida.get(v, 0) + 1
    return dict(sorted(saida.items()))


def resumir(tipo: str, origem: str, cnpj: str, registros: list) -> dict:
    mantidos = [r for r in registros if r["decisao"] == MANTIDO]
    fora = [r for r in registros if r["decisao"] == OUTRO_CNPJ]
    cnpjs = {}
    for reg in fora:
        if reg.get("emitente"):
            cnpjs[reg["emitente"]] = cnpjs.get(reg["emitente"], 0) + 1
    return {
        "origem": {"tipo": tipo, "nome": os.path.basename(os.path.normpath(origem)),
                   "entradas": len(registros)},
        "cnpj_filial": cnpj,
        "lote_filtrado": ZIP_FILTRADO if mantidos else None,
        "arquivos": {
            "entradas": len(registros),
            "mantidos": len(mantidos),
            "por_decisao": contar(registros, "decisao"),
            "por_motivo": contar(registros, "motivo"),
            "mantidos_por_papel": contar(mantidos, "papel"),
        },
        # Emitentes dos documentos que ficaram de fora: outra filial no lote, ou CNPJ digitado errado.
        "cnpjs_fora": [{"cnpj": c, "documentos": n}
                       for c, n in sorted(cnpjs.items(), key=lambda par: (-par[1], par[0]))],
    }


def _gravar_json(caminho: str, dado) -> None:
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(dado, ensure_ascii=False, sort_keys=True, indent=2) + "\n")


def gravar_zip(origem: str, mantidos: dict, destino: str) -> None:
    """Copia as entradas mantidas (por posição) para um ZIP novo, gravado por inteiro antes de aparecer."""
    temporario = destino + ".parcial"
    try:
        with extrair.abrir_lote(origem) as (_tipo, entradas), \
                zipfile.ZipFile(temporario, "w", zipfile.ZIP_DEFLATED) as z:
            for ent in entradas:
                if ent.posicao in mantidos:
                    info = zipfile.ZipInfo(ent.nome, date_time=DATA_FIXA)
                    info.compress_type = zipfile.ZIP_DEFLATED
                    info.external_attr = 0o644 << 16
                    z.writestr(info, ent.ler())
        os.replace(temporario, destino)
    finally:
        if os.path.exists(temporario):
            os.remove(temporario)


def filtrar(origem: str, cnpj: str, pasta_saida: str) -> dict:
    """Decide cada entrada, grava filtro.json e filtro-entradas.jsonl e, se algo ficou, lote-filtrado.zip."""
    cnpj = extrair.normalizar_cnpj(cnpj)
    destino_zip = os.path.join(pasta_saida, ZIP_FILTRADO)
    destino_filtro = os.path.join(pasta_saida, FILTRO)
    destino_entradas = os.path.join(pasta_saida, ENTRADAS)
    for caminho in (destino_zip, destino_filtro, destino_entradas):
        if os.path.exists(caminho):
            raise SaidaExistente(f"já existe: {caminho}. Use uma pasta de execução nova.")

    registros = []
    with extrair.abrir_lote(origem) as (tipo, entradas):
        for ent in entradas:
            reg = {"posicao": ent.posicao, "ref": ent.ref, "nome": ent.nome}
            reg.update(avaliar_entrada(ent, cnpj))
            registros.append(reg)

    chaves_mantidas = {r["chave"] for r in registros if r.get("decisao") == MANTIDO and r.get("chave")}
    for reg in registros:
        if reg.get("evento"):
            decidir_evento(reg, chaves_mantidas, cnpj)

    # Posição de cada entrada mantida no lote filtrado, que só tem arquivos: Z0001, Z0002...
    mantidos = {}
    for reg in registros:
        if reg["decisao"] == MANTIDO:
            mantidos[reg["posicao"]] = len(mantidos) + 1
            reg["ref_filtrado"] = f"Z{mantidos[reg['posicao']]:04d}"

    resumo = resumir(tipo, origem, cnpj, registros)
    os.makedirs(pasta_saida, exist_ok=True)
    if mantidos:
        gravar_zip(origem, mantidos, destino_zip)
    _gravar_json(destino_filtro, resumo)
    with open(destino_entradas, "w", encoding="utf-8", newline="\n") as f:
        for reg in registros:
            f.write(json.dumps(reg, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")
    return resumo


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        resumo = filtrar(*argv)
    except extrair.ErroLote as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 1
    except SaidaExistente as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 2
    arquivos = resumo["arquivos"]
    print(f"entradas: {arquivos['entradas']}  mantidas: {arquivos['mantidos']}")
    for decisao, n in arquivos["por_decisao"].items():
        print(f"  {decisao}: {n}")
    for papel, n in arquivos["mantidos_por_papel"].items():
        print(f"filial como {papel}: {n}")
    for item in resumo["cnpjs_fora"][:5]:
        print(f"fora do filtro, emitente {item['cnpj']}: {item['documentos']} documentos")
    if not arquivos["mantidos"]:
        print(f"erro: nenhum documento com o CNPJ {resumo['cnpj_filial']} como emitente ou "
              "destinatário; lote filtrado não gravado", file=sys.stderr)
        return 3
    print(f"lote filtrado: {os.path.join(argv[2], ZIP_FILTRADO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

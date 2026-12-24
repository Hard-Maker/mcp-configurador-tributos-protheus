#!/usr/bin/env python3
"""Extrai itens e tributos de um lote de XMLs fiscais (NF-e, NFC-e e CT-e).

Uso:
    python3 -I motor/extrair.py <zip-ou-pasta> <cnpj-filial> <pasta-saida>

Grava na pasta de saída inventario.json, itens.jsonl, resumo.json e cte.jsonl.
Os arquivos e campos estão descritos em motor/ESQUEMA.md.

Usa só a biblioteca padrão. Não consulta a internet, não confere assinatura
nem esquema: a situação considerada é a que está registrada nos arquivos.
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import re
import sys
import zipfile
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Callable, Iterator
from xml.etree import ElementTree as ET

NS_NFE = "http://www.portalfiscal.inf.br/nfe"
NS_CTE = "http://www.portalfiscal.inf.br/cte"

MODELOS = ("55", "65")
CSTAT_AUTORIZADO = ("100", "150")
CSTAT_CANCELADO = ("101", "151", "155")
EVENTOS_CANCELAMENTO = ("110111", "110112")
CSTAT_EVENTO_REGISTRADO = ("135", "136", "155")
RAIZES_EVENTO = ("procEventoNFe", "evento", "envEvento", "retEvento", "retEnvEvento")

CAMPOS_IDE = ("mod", "serie", "nNF", "dhEmi", "tpNF", "finNFe", "natOp",
              "idDest", "indFinal", "indPres")
CAMPOS_PROD = ("cProd", "xProd", "NCM", "CEST", "EXTIPI", "CFOP", "cBenef",
               "uCom", "qCom", "vUnCom", "uTrib", "qTrib", "vUnTrib", "vProd",
               "vFrete", "vSeg", "vDesc", "vOutro", "indTot")

# Tributos lidos de det/imposto. O valor diz qual subgrupo dá nome ao grupo e
# tem as tags trazidas para o primeiro nível: "*" é o primeiro filho que tem
# filhos; uma tupla limita aos nomes listados; None é grupo sem subgrupo.
TRIBUTOS = {
    "ICMS": "*",
    "ICMSUFDest": None,
    "IPI": "*",
    "II": None,
    "PIS": "*",
    "PISST": None,
    "COFINS": "*",
    "COFINSST": None,
    "ISSQN": None,
    "IBSCBS": ("gIBSCBS", "gIBSCBSMono", "gTransfCred", "gAjusteCompet"),
    "IS": None,
}
# Tags de classificação contadas no resumo, quando o tributo as traz.
CODIGOS = ("CST", "CSOSN", "cClassTrib", "CSTIS", "cClassTribIS")

PAPEIS_TOMADOR = {"0": "rem", "1": "exped", "2": "receb", "3": "dest"}


class ErroLote(Exception):
    """Entrada que impede a execução (origem inexistente, CNPJ inválido etc.)."""


# --------------------------------------------------------------------------
# Leitura do lote (ZIP ou pasta)
# --------------------------------------------------------------------------

@dataclass
class Entrada:
    posicao: int            # ordem no diretório do ZIP (ou na pasta), a partir de 1
    ref: str                # "Z0252" no ZIP; caminho relativo na pasta
    nome: str
    tamanho: int
    pasta: bool
    ler: Callable[[], bytes]


def _entradas_zip(z: zipfile.ZipFile) -> Iterator[Entrada]:
    for posicao, info in enumerate(z.infolist(), 1):
        yield Entrada(posicao, f"Z{posicao:04d}", info.filename, info.file_size,
                      info.is_dir(), lambda info=info: z.read(info))


def _entradas_pasta(raiz: str) -> Iterator[Entrada]:
    relativos = []
    for pasta, _, arquivos in os.walk(raiz):
        for nome in arquivos:
            caminho = os.path.join(pasta, nome)
            relativos.append(os.path.relpath(caminho, raiz).replace(os.sep, "/"))
    for posicao, rel in enumerate(sorted(relativos), 1):
        caminho = os.path.join(raiz, *rel.split("/"))

        def ler(caminho=caminho) -> bytes:
            with open(caminho, "rb") as f:
                return f.read()

        yield Entrada(posicao, rel, rel, os.path.getsize(caminho), False, ler)


@contextlib.contextmanager
def abrir_lote(origem: str):
    """Entrega (tipo, entradas). O ZIP é lido sem descompactar em disco."""
    if os.path.isdir(origem):
        yield "pasta", _entradas_pasta(origem)
    elif os.path.isfile(origem) and zipfile.is_zipfile(origem):
        with zipfile.ZipFile(origem) as z:
            yield "zip", _entradas_zip(z)
    else:
        raise ErroLote(f"origem não é ZIP nem pasta: {origem}")


_MARCAS_DTD = tuple("<!DOCTYPE".encode(c) for c in ("ascii", "utf-16-le", "utf-16-be"))


def analisar_xml(dados: bytes):
    """Devolve (raiz, namespace) com as tags já sem namespace.

    Levanta ValueError com o motivo quando o conteúdo não pode ser lido.
    """
    # Documento fiscal não traz DTD; recusar evita expansão de entidades.
    if any(marca in dados for marca in _MARCAS_DTD):
        raise ValueError("XML com DTD")
    try:
        raiz = ET.fromstring(dados)
    except ET.ParseError as erro:
        raise ValueError(f"XML malformado ({erro})") from None
    ns = raiz.tag[1:].split("}")[0] if raiz.tag.startswith("{") else ""
    for elem in raiz.iter():
        if isinstance(elem.tag, str) and elem.tag.startswith("{"):
            elem.tag = elem.tag.split("}", 1)[1]
    return raiz, ns


# --------------------------------------------------------------------------
# Leitura de tags
# --------------------------------------------------------------------------

def _por(destino: dict, chave: str, valor) -> None:
    """Grava sem sobrescrever: a tag repetida recebe sufixo #2, #3..."""
    final, n = chave, 1
    while final in destino:
        n += 1
        final = f"{chave}#{n}"
    destino[final] = valor


def copiar(elem, tags) -> dict:
    """Copia o texto das tags presentes. Tag ausente não vira chave."""
    saida = {}
    if elem is not None:
        for tag in tags:
            filho = elem.find(tag)
            if filho is not None:
                saida[tag] = filho.text or ""
    return saida


def achatar(elem, destino: dict | None = None, prefixo: str = "") -> dict:
    """Achata o grupo em {caminho: texto}; subgrupos viram "gIBSUF.pIBSUF"."""
    destino = {} if destino is None else destino
    for filho in elem:
        if len(filho):
            achatar(filho, destino, f"{prefixo}{filho.tag}.")
        else:
            _por(destino, prefixo + filho.tag, filho.text or "")
    return destino


def ler_tributo(elem, subgrupo="*") -> dict:
    """Todas as tags do tributo como vieram, mais "grupo" (ICMS00, IPITrib...)."""
    escolhido = None
    if subgrupo:
        for filho in elem:
            if len(filho) and (subgrupo == "*" or filho.tag in subgrupo):
                escolhido = filho
                break
    tributo = {"grupo": elem.tag if escolhido is None else escolhido.tag}
    for filho in elem:
        if filho is escolhido:
            achatar(filho, tributo)
        elif len(filho):
            achatar(filho, tributo, filho.tag + ".")
        else:
            _por(tributo, filho.tag, filho.text or "")
    return tributo


def ler_parte(elem, endereco: str, tags) -> dict | None:
    """Identificação, UF do endereço e demais tags pedidas de uma parte."""
    if elem is None:
        return None
    parte = copiar(elem, ("CNPJ", "CPF", "idEstrangeiro") + tuple(tags))
    uf = elem.find(f"{endereco}/UF")
    if uf is not None:
        parte["UF"] = uf.text or ""
    return parte


def identificacao(parte: dict | None) -> str | None:
    if not parte:
        return None
    return parte.get("CNPJ") or parte.get("CPF") or parte.get("idEstrangeiro")


def _data(ide) -> str | None:
    texto = (ide.findtext("dhEmi") or ide.findtext("dEmi") or "")[:10]
    return texto if re.fullmatch(r"\d{4}-\d{2}-\d{2}", texto) else None


# --------------------------------------------------------------------------
# NF-e e NFC-e
# --------------------------------------------------------------------------

def chave_nfe(inf) -> str:
    ident = inf.get("Id") or ""
    return ident[3:] if ident.startswith("NFe") else ident


def avaliar_nfe(raiz):
    """Devolve None se o nfeProc é aceito; senão (tratamento, motivo)."""
    inf = raiz.find("NFe/infNFe")
    prot = raiz.find("protNFe/infProt")
    if inf is None:
        return "REJEITADO", "nfeProc sem infNFe"
    if prot is None:
        return "REJEITADO", "nfeProc sem protocolo de autorização"
    if not chave_nfe(inf):
        return "REJEITADO", "infNFe sem Id"
    mod = inf.findtext("ide/mod")
    if mod not in MODELOS:
        return "REJEITADO", f"modelo {mod} fora do escopo (55 e 65)"
    if inf.findtext("ide/tpAmb") != "1" or prot.findtext("tpAmb") != "1":
        return "REJEITADO", "tpAmb diferente de 1 (produção) no documento ou no protocolo"
    cstat = prot.findtext("cStat")
    if cstat in CSTAT_CANCELADO:
        return "CANCELADO", f"protocolo com cStat {cstat}"
    if cstat not in CSTAT_AUTORIZADO:
        return "REJEITADO", f"protocolo com cStat {cstat}"
    if prot.findtext("chNFe") != chave_nfe(inf):
        return "REJEITADO", "chave do protocolo diferente da chave do infNFe"
    return None


def eventos_cancelamento(raiz) -> list[tuple[str, bool]]:
    """[(chave, registrado)] dos eventos de cancelamento contidos no arquivo."""
    achados = []
    blocos = list(raiz.iter("procEventoNFe")) or [raiz]
    for bloco in blocos:
        infos = list(bloco.iter("infEvento"))
        registrado = any(i.findtext("cStat") in CSTAT_EVENTO_REGISTRADO for i in infos)
        chaves = sorted({i.findtext("chNFe") for i in infos
                         if i.findtext("tpEvento") in EVENTOS_CANCELAMENTO
                         and i.findtext("chNFe")})
        achados.extend((chave, registrado) for chave in chaves)
    return achados


def ler_item(det) -> dict:
    """Produto e tributos de um det, com os valores como texto."""
    item = {}
    if det.get("nItem") is not None:
        item["nItem"] = det.get("nItem")
    item.update(copiar(det.find("prod"), CAMPOS_PROD))
    item.update(copiar(det, ("vItem",)))
    imposto = det.find("imposto")
    for filho in imposto if imposto is not None else ():
        if filho.tag in TRIBUTOS:
            _por(item, filho.tag, ler_tributo(filho, TRIBUTOS[filho.tag]))
        elif len(filho):
            _por(item.setdefault("outros_tributos", {}), filho.tag, ler_tributo(filho, None))
        else:
            _por(item, filho.tag, filho.text or "")      # vTotTrib
    devol = det.find("impostoDevol")
    if devol is not None:
        item["impostoDevol"] = achatar(devol)
    return item


# "Suspensão" e "ICMS" na mesma frase: a suspensão do IPI, a mais comum, não conta.
SUSPENSAO_DO_ICMS = re.compile(r"SUSPENS[^.;]{0,80}\bICMS|\bICMS\b[^.;]{0,80}SUSPENS", re.I)


def ler_nfe(raiz) -> dict:
    """Cabeçalho e itens do documento, ainda sem a visão da filial."""
    inf = raiz.find("NFe/infNFe")
    ide = inf.find("ide")
    doc = {"chave": chave_nfe(inf)}
    doc.update(copiar(ide, CAMPOS_IDE))
    data = _data(ide) if ide is not None else None
    if data:
        doc["data"] = data
    emit = ler_parte(inf.find("emit"), "enderEmit", ("IE", "CRT"))
    dest = ler_parte(inf.find("dest"), "enderDest", ("indIEDest", "IE"))
    if emit is not None:
        doc["emit"] = emit
    if dest is not None:
        doc["dest"] = dest
    for campo, caminho in (("uf_entrega", "entrega/UF"), ("uf_retirada", "retirada/UF")):
        uf = inf.find(caminho)
        if uf is not None:
            doc[campo] = uf.text or ""
    # Dados de cobrança e pagamento do documento, repetidos em cada item.
    doc["nDup"] = len(inf.findall("cobr/dup"))
    doc["tPag"] = sorted({tpag.text or "" for tpag in inf.findall("pag/detPag/tPag")})
    # Só a marca: o texto das informações complementares pode ter dado pessoal e não sai daqui.
    if any(SUSPENSAO_DO_ICMS.search(n.text or "") for n in inf.findall("infAdic/infCpl") + inf.findall("infAdic/infAdFisco")):
        doc["cita_suspensao_icms"] = True
    doc["itens"] = [ler_item(det) for det in inf.findall("det")]
    # O conteúdo comparado entre chaves iguais é o infNFe, sem o protocolo.
    inf.tail = None
    doc["_sha_infnfe"] = hashlib.sha256(ET.tostring(inf, encoding="utf-8")).hexdigest()
    return doc


def classificar(doc: dict, cnpj_filial: str) -> dict:
    """Grupo, sentido e percurso do documento pela visão da filial."""
    emit, dest = doc.get("emit") or {}, doc.get("dest") or {}
    propria = identificacao(emit) == cnpj_filial
    destinada = identificacao(dest) == cnpj_filial
    tpnf = doc.get("tpNF")
    visao = {}
    if propria:
        # Vale também quando a filial está nos dois polos.
        sentido = {"0": "ENTRADA", "1": "SAIDA"}.get(tpnf, "REVISAR")
        if sentido == "REVISAR":
            visao["revisar"] = "emissão própria sem tpNF 0 ou 1"
    elif destinada:
        sentido = "ENTRADA"
        if tpnf != "1":
            visao["revisar"] = "nota de terceiro destinada à filial com tpNF diferente de 1"
    else:
        sentido = "REVISAR"
        visao["revisar"] = "filial não é emitente nem destinatária"
    if doc.get("mod") == "65":
        grupo = f"NFCE_{sentido}" if propria else "NFCE_TERCEIROS"
    else:
        grupo = f"PROPRIA_{sentido}" if propria else "TERCEIROS"
    # Na entrada de emissão própria a mercadoria vem do destinatário da nota.
    origem, destino = emit.get("UF"), dest.get("UF")
    if propria and sentido == "ENTRADA":
        origem, destino = destino, origem
    visao.update(grupo=grupo, sentido=sentido)
    if origem is not None:
        visao["uf_origem"] = origem
    if destino is not None:
        visao["uf_destino"] = destino
    entrega, retirada = doc.get("uf_entrega"), doc.get("uf_retirada")
    visao["percurso_divergente"] = bool(
        (entrega is not None and destino is not None and entrega != destino)
        or (retirada is not None and origem is not None and retirada != origem))
    if propria and destinada:
        visao["filial_nos_dois_polos"] = True
    return visao


def linhas_itens(doc: dict, visao: dict, ref: str, arquivo: str) -> list[dict]:
    """Uma linha por item: cabeçalho do documento, visão da filial e o item."""
    cabecalho = {k: v for k, v in doc.items() if k != "itens" and not k.startswith("_")}
    cabecalho.update(visao)
    cabecalho["arquivo"] = arquivo
    linhas = []
    for n, item in enumerate(doc["itens"], 1):
        linha = dict(cabecalho)
        linha.update(item)
        linha["ref"] = f"{ref} / {item.get('nItem', n)}"
        linhas.append(linha)
    return linhas


# --------------------------------------------------------------------------
# CT-e (leitura simples, para análise de transporte em separado)
# --------------------------------------------------------------------------

def ler_cte(raiz, cnpj_filial: str) -> dict | None:
    inf = next(raiz.iter("infCte"), None)
    if inf is None or inf.find("ide") is None:
        return None
    ide = inf.find("ide")
    ident = inf.get("Id") or ""
    cte = {"chave": ident[3:] if ident.startswith("CTe") else ident}
    cte.update(copiar(ide, ("CFOP", "natOp", "mod", "serie", "nCT", "dhEmi", "tpAmb",
                            "tpCTe", "tpServ", "modal", "UFIni", "UFFim")))
    data = _data(ide)
    if data:
        cte["data"] = data
    partes = {
        "emit": ler_parte(inf.find("emit"), "enderEmit", ("IE", "CRT")),
        "rem": ler_parte(inf.find("rem"), "enderReme", ("IE",)),
        "exped": ler_parte(inf.find("exped"), "enderExped", ("IE",)),
        "receb": ler_parte(inf.find("receb"), "enderReceb", ("IE",)),
        "dest": ler_parte(inf.find("dest"), "enderDest", ("IE",)),
    }
    cte.update({nome: parte for nome, parte in partes.items() if parte is not None})
    # Tomador: toma3 aponta para uma das partes; toma4 (ou toma, no CT-e OS) traz os dados.
    toma = ide.findtext("toma3/toma")
    tomador = None
    if toma is not None:
        cte["toma"] = toma
        cte["tomador_papel"] = PAPEIS_TOMADOR.get(toma, "outro")
        tomador = partes.get(cte["tomador_papel"])
    else:
        outro = ide.find("toma4")
        outro = inf.find("toma") if outro is None else outro
        if outro is not None:
            cte["toma"] = outro.findtext("toma") or "4"
            cte["tomador_papel"] = "outro"
            tomador = ler_parte(outro, "enderToma", ("IE",))
    if tomador is not None:
        cte["tomador"] = tomador
        cte["tomador_e_filial"] = identificacao(tomador) == cnpj_filial
    cte.update(copiar(inf.find("vPrest"), ("vTPrest", "vRec")))
    imp = inf.find("imp")
    for filho in imp if imp is not None else ():
        if filho.tag in ("ICMS", "IBSCBS"):
            _por(cte, filho.tag, ler_tributo(filho, TRIBUTOS[filho.tag]))
        elif len(filho):
            _por(cte, filho.tag, ler_tributo(filho, None))     # ICMSUFFim etc.
        else:
            _por(cte, filho.tag, filho.text or "")              # vTotTrib, infAdFisco
    prot = next(raiz.iter("infProt"), None)
    if prot is not None and prot.findtext("cStat") is not None:
        cte["cStat"] = prot.findtext("cStat")
    return cte


# --------------------------------------------------------------------------
# Inventário
# --------------------------------------------------------------------------

def _marcar(reg: dict, tratamento: str, motivo: str) -> None:
    reg["tratamento"] = tratamento
    reg["motivo"] = motivo


def _alertar(reg: dict, alerta: str) -> None:
    alertas = reg.setdefault("alertas", [])
    if alerta not in alertas:
        alertas.append(alerta)
        alertas.sort()


def ler_lote(origem: str, cnpj_filial: str):
    """Classifica cada entrada e devolve (tipo, inventário, itens, ctes)."""
    registros, docs, ctes = [], {}, []
    canceladas, sem_registro = {}, {}

    with abrir_lote(origem) as (tipo, entradas):
        for ent in entradas:
            reg = {"posicao": ent.posicao, "ref": ent.ref, "nome": ent.nome,
                   "tamanho": ent.tamanho}
            registros.append(reg)
            if ent.pasta:
                _marcar(reg, "PASTA", "pasta")
                continue
            if not ent.nome.lower().endswith(".xml"):
                _marcar(reg, "AUXILIAR", "arquivo sem extensão .xml")
                continue
            if ent.tamanho == 0:
                _marcar(reg, "VAZIO", "arquivo com zero bytes")
                continue
            dados = ent.ler()
            reg["sha256"] = hashlib.sha256(dados).hexdigest()
            try:
                raiz, ns = analisar_xml(dados)
            except ValueError as erro:
                _marcar(reg, "REJEITADO", str(erro))
                continue
            if ns == NS_CTE:
                cte = ler_cte(raiz, cnpj_filial)
                _marcar(reg, "CTE", "CT-e separado para análise de transporte"
                        if cte else f"documento de CT-e sem infCte ({raiz.tag})")
                if cte:
                    reg["chave"] = cte["chave"]
                    ctes.append({"ref": ent.ref, "arquivo": ent.nome, **cte})
                continue
            if ns != NS_NFE:
                _marcar(reg, "REJEITADO", f"raiz não reconhecida ({raiz.tag})")
                continue
            for chave, registrado in eventos_cancelamento(raiz):
                (canceladas if registrado else sem_registro).setdefault(chave, ent.ref)
            if raiz.tag == "nfeProc":
                recusa = avaliar_nfe(raiz)
                inf = raiz.find("NFe/infNFe")
                if inf is not None and chave_nfe(inf):
                    reg["chave"] = chave_nfe(inf)
                if recusa:
                    _marcar(reg, *recusa)
                else:
                    docs[ent.posicao] = ler_nfe(raiz)
            elif raiz.tag in RAIZES_EVENTO:
                _marcar(reg, "EVENTO", f"evento de NF-e ({raiz.tag})")
            elif raiz.tag == "NFe":
                _marcar(reg, "REJEITADO", "NF-e sem protocolo de autorização")
            else:
                _marcar(reg, "REJEITADO", f"raiz não reconhecida ({raiz.tag})")

    # Segunda passada: cancelamentos e chaves repetidas dependem do lote inteiro.
    itens, primeiras = [], {}
    por_posicao = {reg["posicao"]: reg for reg in registros}
    for reg in registros:
        doc = docs.get(reg["posicao"])
        if doc is None:
            continue
        chave = doc["chave"]
        if chave in canceladas:
            _marcar(reg, "CANCELADO", f"evento de cancelamento em {canceladas[chave]}")
            continue
        primeira = primeiras.get(chave)
        if primeira is not None:
            reg["primeira_ocorrencia"] = primeira["ref"]
            if docs[primeira["posicao"]]["_sha_infnfe"] == doc["_sha_infnfe"]:
                _marcar(reg, "REPETIDO", f"repete a chave e o conteúdo de {primeira['ref']}")
            else:
                _marcar(reg, "DIVERGENTE",
                        f"mesma chave de {primeira['ref']} com conteúdo diferente")
                _alertar(por_posicao[primeira["posicao"]], "CHAVE_COM_CONTEUDO_DIVERGENTE")
            continue
        primeiras[chave] = reg
        visao = classificar(doc, cnpj_filial)
        _marcar(reg, "INCLUIDO", "documento autorizado, primeira ocorrência da chave")
        reg.update(modelo=doc.get("mod"), grupo=visao["grupo"], sentido=visao["sentido"],
                   itens=len(doc["itens"]))
        if "revisar" in visao:
            _alertar(reg, "REVISAR_SENTIDO")
        if chave in sem_registro:
            _alertar(reg, "EVENTO_CANCELAMENTO_SEM_REGISTRO")
        if re.search(r"canc", os.path.basename(reg["nome"]), re.IGNORECASE):
            _alertar(reg, "NOME_SUGERE_CANCELAMENTO")
        itens.extend(linhas_itens(doc, visao, reg["ref"], reg["nome"]))
    return tipo, registros, itens, ctes


# --------------------------------------------------------------------------
# Resumo
# --------------------------------------------------------------------------

class Contagem:
    """Conta documentos distintos e itens por rótulo."""

    def __init__(self):
        self.docs, self.itens = {}, {}

    def somar(self, rotulo, chave: str) -> None:
        self.docs.setdefault(rotulo, set()).add(chave)
        self.itens[rotulo] = self.itens.get(rotulo, 0) + 1

    def valor(self, rotulo) -> dict:
        return {"documentos": len(self.docs.get(rotulo, ())), "itens": self.itens.get(rotulo, 0)}

    def geral(self) -> dict:
        """Soma de todos os rótulos, sem contar o mesmo documento duas vezes."""
        return {"documentos": len(set().union(*self.docs.values())),
                "itens": sum(self.itens.values())}

    def tabela(self) -> dict:
        return {str(rotulo): self.valor(rotulo) for rotulo in self.itens}


def situacao_picms(item: dict) -> str:
    """Tag ausente é diferente de zero informado."""
    texto = (item.get("ICMS") or {}).get("pICMS")
    if texto is None:
        return "ausente"
    try:
        valor = Decimal(texto.strip())
    except InvalidOperation:
        return "invalido"
    return "positivo" if valor > 0 else "zero"


def resumir(tipo: str, origem: str, cnpj_filial: str, registros, itens, ctes) -> dict:
    eixos = {nome: Contagem() for nome in
             ("por_grupo", "por_sentido", "por_modelo", "por_mes", "por_finNFe",
              "por_crt_emitente", "polos", "divergente", "revisar", "csosn", "cfop")}
    tributos = {}
    picms = {"positivo": 0, "zero": 0, "ausente": 0}
    datas = set()

    for item in itens:
        chave = item["chave"]
        eixos["por_grupo"].somar(item["grupo"], chave)
        eixos["por_sentido"].somar(item["sentido"], chave)
        eixos["por_modelo"].somar(item.get("mod", ""), chave)
        eixos["por_mes"].somar(item.get("data", "")[:7], chave)
        eixos["por_finNFe"].somar(item.get("finNFe", ""), chave)
        eixos["por_crt_emitente"].somar(item.get("emit", {}).get("CRT", ""), chave)
        if "data" in item:
            datas.add(item["data"])
        if item.get("filial_nos_dois_polos"):
            eixos["polos"].somar(item["sentido"], chave)
        if item["percurso_divergente"]:
            eixos["divergente"].somar("total", chave)
        if "revisar" in item:
            eixos["revisar"].somar(item["revisar"], chave)
        eixos["cfop"].somar((item.get("CFOP", ""), item["grupo"], item["sentido"],
                             item.get("uf_origem"), item.get("uf_destino")), chave)
        situacao = situacao_picms(item)
        picms[situacao] = picms.get(situacao, 0) + 1
        if "CSOSN" in (item.get("ICMS") or {}):
            eixos["csosn"].somar(item["sentido"], chave)
        presentes = [(nome, item[nome]) for nome in TRIBUTOS if nome in item]
        presentes += list(item.get("outros_tributos", {}).items())
        for nome, tributo in presentes:
            t = tributos.setdefault(nome, {"por_grupo": Contagem()})
            t["por_grupo"].somar(tributo["grupo"], chave)
            for codigo in CODIGOS:
                if codigo in tributo:
                    t.setdefault(f"por_{codigo}", Contagem()).somar(tributo[codigo], chave)

    def contar(campo, filtro=lambda reg: True):
        saida = {}
        for reg in registros:
            if filtro(reg):
                for rotulo in (reg.get(campo) if campo == "alertas" else [reg[campo]]) or ():
                    saida[rotulo] = saida.get(rotulo, 0) + 1
        return saida

    def eh_xml(reg):
        return reg["tratamento"] != "PASTA" and reg["nome"].lower().endswith(".xml")

    cfop = [dict(zip(("CFOP", "grupo", "sentido", "uf_origem", "uf_destino"), rotulo),
                 **eixos["cfop"].valor(rotulo))
            for rotulo in sorted(eixos["cfop"].itens, key=lambda r: tuple(x or "" for x in r))]
    return {
        "origem": {"tipo": tipo, "nome": os.path.basename(os.path.normpath(origem)),
                   "entradas": len(registros)},
        "cnpj_filial": cnpj_filial,
        "arquivos": {
            "entradas": len(registros),
            "xml": sum(1 for reg in registros if eh_xml(reg)),
            "por_tratamento": contar("tratamento"),
            "xml_por_tratamento": contar("tratamento", eh_xml),
            "alertas": contar("alertas"),
        },
        "total": eixos["por_grupo"].geral(),
        "por_grupo": eixos["por_grupo"].tabela(),
        "por_sentido": eixos["por_sentido"].tabela(),
        "por_modelo": eixos["por_modelo"].tabela(),
        "por_mes": eixos["por_mes"].tabela(),
        "por_finNFe": eixos["por_finNFe"].tabela(),
        "por_crt_emitente": eixos["por_crt_emitente"].tabela(),
        "periodo": {"inicio": min(datas), "fim": max(datas)} if datas else {},
        "filial_nos_dois_polos": {**eixos["polos"].geral(),
                                  "por_sentido": eixos["polos"].tabela()},
        "percurso_divergente": eixos["divergente"].valor("total"),
        "revisar": eixos["revisar"].tabela(),
        "pICMS": picms,
        "csosn_por_sentido": eixos["csosn"].tabela(),
        "tributos": {nome: {**t["por_grupo"].geral(),
                            **{eixo: c.tabela() for eixo, c in t.items()}}
                     for nome, t in tributos.items()},
        "cfop": cfop,
        "cte": {"documentos": len(ctes)},
    }


# --------------------------------------------------------------------------
# Gravação e linha de comando
# --------------------------------------------------------------------------

def _gravar_json(caminho: str, dado) -> None:
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(dado, ensure_ascii=False, sort_keys=True, indent=2) + "\n")


def _gravar_jsonl(caminho: str, linhas) -> None:
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        for linha in linhas:
            f.write(json.dumps(linha, ensure_ascii=False, sort_keys=True,
                               separators=(",", ":")) + "\n")


def normalizar_cnpj(texto: str) -> str:
    cnpj = re.sub(r"[.\-/\s]", "", texto).upper()
    if not re.fullmatch(r"[0-9A-Z]{12}[0-9]{2}", cnpj):
        raise ErroLote("CNPJ da filial deve ter 14 posições")
    return cnpj


def extrair(origem: str, cnpj_filial: str, pasta_saida: str) -> dict:
    """Lê o lote, grava os quatro arquivos e devolve o resumo."""
    cnpj_filial = normalizar_cnpj(cnpj_filial)
    tipo, registros, itens, ctes = ler_lote(origem, cnpj_filial)
    resumo = resumir(tipo, origem, cnpj_filial, registros, itens, ctes)
    inventario = {"origem": resumo["origem"], "cnpj_filial": cnpj_filial, "entradas": registros}
    os.makedirs(pasta_saida, exist_ok=True)
    _gravar_json(os.path.join(pasta_saida, "inventario.json"), inventario)
    _gravar_jsonl(os.path.join(pasta_saida, "itens.jsonl"), itens)
    _gravar_json(os.path.join(pasta_saida, "resumo.json"), resumo)
    _gravar_jsonl(os.path.join(pasta_saida, "cte.jsonl"), ctes)
    return resumo


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        resumo = extrair(*argv)
    except ErroLote as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 1
    arquivos = resumo["arquivos"]
    print(f"entradas: {arquivos['entradas']}  xml: {arquivos['xml']}")
    for tratamento, n in sorted(arquivos["por_tratamento"].items()):
        print(f"  {tratamento}: {n}")
    print(f"documentos: {resumo['total']['documentos']}  itens: {resumo['total']['itens']}")
    for grupo, n in sorted(resumo["por_grupo"].items()):
        print(f"  {grupo}: {n['documentos']} documentos, {n['itens']} itens")
    for alerta, n in sorted(arquivos["alertas"].items()):
        print(f"alerta {alerta}: {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

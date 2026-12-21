#!/usr/bin/env python3
"""Mapa tributário por cenário, a partir do lote extraído.

Uso, a partir da raiz do repositório:

    python3 -I motor/mapa.py <pasta-execucao> [--uf percurso|detalhada]

Lê <pasta-execucao>/itens.jsonl e, quando existem, cte.jsonl e
conferencia/vinculos_tributos.jsonl (gerado por motor/conferir.py).

Grava em <pasta-execucao>/mapa/:
    cenarios.json    cada cenário com chave, contagens, NCMs, documentos-chave e pontos a validar
    mapa-<tipo>.tsv  linhas no layout de 28 colunas, uma por cenário, prontas para colar no Excel
    resumo.json      quantos documentos entraram, critérios de separação e pontos a validar

Um cenário reúne itens com todos os campos de parametrização iguais. O que o XML não informa
(estoque, poder de terceiros, crédito, livro fiscal) sai como VALIDAR: é interpretação do Fiscal.
O método está em conhecimento/50-metodo/mapa-tributario-por-cenario e criterios-de-cenario.
Nenhum dado de cliente neste arquivo.
"""

import argparse
import collections
import json
import os
import sys
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import comum  # noqa: E402

COLUNAS = (
    "CFOP", "DESCRIÇÃO", "ESTOQUE", "PODER DE TERCEIROS", "GERA DUPLICATA",
    "CALCULA(ICMS)", "ALIQ. ICMS", "RED. ICMS", "CREDITA(ICMS)", "LIVRO FISC. ICMS", "SIT.TRIB.(ICMS)", "OBS.",
    "CALCULA(IPI)", "ALIQ. IPI", "CREDITA(IPI)", "L.FISC. IPI", "SIT.TRIB.(IPI)", "OBS.",
    "CALCULA PIS/COFINS", "CREDITA PIS/COFINS", "PIS ALIQ", "COFINS ALIQ", "SIT.TRIB. PIS/COFINS",
    "CALCULA IBS/CBS", "CREDITA IBS/CBS", "ALIQ IBS", "ALIQ CBS", "SIT.TRIB. IBS/CBS",
)
TIPOS = {
    "PROPRIA_SAIDA": "nfe-saida",
    "PROPRIA_ENTRADA": "nfe-entrada-emissao-propria",
    "TERCEIROS": "nfe-entrada-terceiros",
    "NFCE_SAIDA": "nfce-saida",
    "CTE": "cte",
}
VALIDAR = "VALIDAR"
NAO_SE_APLICA = "N/A"
MAX_EXEMPLOS = 3
MAX_NCMS_NA_OBS = 12
SEM_PAGAMENTO = "90"

# Coerência entre a situação tributária e os valores do próprio XML. Não é regra fiscal:
# só aponta combinação que pede conferência.
ICMS_COM_DESTAQUE = {"00", "10", "20", "70"}
ICMS_SEM_DESTAQUE = {"30", "40", "41", "50", "60"}
ICMS_COM_REDUCAO = {"20", "70"}
PISCOFINS_TRIBUTADO = {"01", "02"}
IPI_TRIBUTADO = {"00", "50"}
VENDA_INTERESTADUAL_A_CONTRIBUINTE = {"6101": "6107", "6102": "6108"}


# ------------------------------------------------------------- formatação

def pct(valor):
    """'18.0000' vira '18,00%'. Tag ausente vira texto vazio: ausência não é zero."""
    d = comum.dec(valor)
    if d is None:
        return ""
    duas = comum.arredondar(d)
    texto = format(duas, "f") if duas == d else format(d.normalize(), "f")
    return texto.replace(".", ",") + "%"


def positivo(valor):
    d = comum.dec(valor)
    return d is not None and d > 0


def lista_curta(valores, limite=MAX_NCMS_NA_OBS):
    valores = list(valores)
    if len(valores) <= limite:
        return ", ".join(valores)
    return ", ".join(valores[:limite]) + " +%d" % (len(valores) - limite)


# ------------------------------------------------------------------ chave

def percurso(uf_origem, uf_destino):
    if not uf_origem or not uf_destino:
        return "SEM UF"
    if "EX" in (uf_origem, uf_destino):
        return "EXTERIOR"
    return "INTERNA" if uf_origem == uf_destino else "INTERESTADUAL"


def chave_do_item(item, uf="percurso"):
    """Campos de parametrização do item. None significa tag ausente."""
    icms, ipi = comum.tributo(item, "ICMS"), comum.tributo(item, "IPI")
    pis, cofins, ibs = comum.tributo(item, "PIS"), comum.tributo(item, "COFINS"), comum.tributo(item, "IBSCBS")
    difal = comum.tributo(item, "ICMSUFDest")
    n = comum.num
    chave = collections.OrderedDict()
    chave["tipo"] = item.get("grupo")
    chave["sentido"] = item.get("sentido")
    chave["finNFe"] = item.get("finNFe")
    chave["CFOP"] = item.get("CFOP")
    chave["percurso"] = percurso(item.get("uf_origem"), item.get("uf_destino"))
    if uf == "detalhada":
        chave["uf_origem"], chave["uf_destino"] = item.get("uf_origem"), item.get("uf_destino")
    chave["indIEDest"] = (item.get("dest") or {}).get("indIEDest")
    chave["indFinal"] = item.get("indFinal")
    chave["CRT"] = (item.get("emit") or {}).get("CRT")
    chave["icms_cst"] = icms.get("CST")
    chave["icms_csosn"] = icms.get("CSOSN")
    chave["pICMS"] = n(icms.get("pICMS"))
    chave["pRedBC"] = n(icms.get("pRedBC"))
    chave["pDif"] = n(icms.get("pDif"))
    chave["cBenef"] = item.get("cBenef")
    chave["pICMSST"] = n(icms.get("pICMSST"))
    chave["st_retido"] = "S" if "vICMSSTRet" in icms or "pST" in icms else None
    chave["difal"] = "S" if difal else None
    chave["fcp_destino"] = "S" if positivo(difal.get("pFCPUFDest")) or positivo(difal.get("vFCPUFDest")) else None
    chave["ipi_cst"] = ipi.get("CST")
    chave["cEnq"] = ipi.get("cEnq")
    chave["pIPI"] = n(ipi.get("pIPI"))
    chave["pis_cst"] = pis.get("CST")
    chave["pPIS"] = n(pis.get("pPIS"))
    chave["cofins_cst"] = cofins.get("CST")
    chave["pCOFINS"] = n(cofins.get("pCOFINS"))
    chave["ibscbs_cst"] = ibs.get("CST")
    chave["cClassTrib"] = ibs.get("cClassTrib")
    chave["pIBSUF"] = n(ibs.get("gIBSUF.pIBSUF"))
    chave["pIBSMun"] = n(ibs.get("gIBSMun.pIBSMun"))
    chave["pCBS"] = n(ibs.get("gCBS.pCBS"))
    chave["pRedAliqIBSCBS"] = n(ibs.get("gCBS.gRed.pRedAliq") or ibs.get("gIBSUF.gRed.pRedAliq"))
    chave["pDifIBSCBS"] = n(ibs.get("gCBS.gDif.pDif") or ibs.get("gIBSUF.gDif.pDif"))
    chave["trib_regular"] = "S" if "gTribRegular.CSTReg" in ibs else None
    return chave


def chave_do_cte(cte):
    icms, ibs = cte.get("ICMS") or {}, cte.get("IBSCBS") or {}
    n = comum.num
    chave = collections.OrderedDict()
    chave["tipo"] = "CTE"
    chave["sentido"] = "ENTRADA" if cte.get("tomador_e_filial") else "REVISAR"
    chave["finNFe"] = None
    chave["CFOP"] = cte.get("CFOP")
    chave["percurso"] = percurso(cte.get("UFIni"), cte.get("UFFim"))
    chave["tomador_papel"] = cte.get("tomador_papel")
    chave["CRT"] = (cte.get("emit") or {}).get("CRT")
    chave["icms_cst"] = icms.get("CST")
    chave["icms_csosn"] = icms.get("CSOSN")
    chave["pICMS"] = n(icms.get("pICMS"))
    chave["pRedBC"] = n(icms.get("pRedBC"))
    chave["ibscbs_cst"] = ibs.get("CST")
    chave["cClassTrib"] = ibs.get("cClassTrib")
    chave["pIBSUF"] = n(ibs.get("gIBSUF.pIBSUF"))
    chave["pIBSMun"] = n(ibs.get("gIBSMun.pIBSMun"))
    chave["pCBS"] = n(ibs.get("gCBS.pCBS"))
    return chave


CAMPOS_DA_OPERACAO = ("tipo", "sentido", "finNFe", "CFOP", "percurso", "uf_origem", "uf_destino",
                      "indIEDest", "indFinal", "CRT", "tomador_papel")


def operacao_da_chave(chave):
    """Parte da chave que descreve a operação, sem os tributos."""
    return tuple((campo, chave[campo]) for campo in CAMPOS_DA_OPERACAO if campo in chave)


# ---------------------------------------------------------------- cenário

class Cenario:
    def __init__(self, chave):
        self.chave = chave
        self.itens = 0
        self.documentos = {}                       # chave do documento -> (nDup, tPag)
        self.datas = set()
        self.ncms = collections.Counter()
        self.ufs_origem = collections.Counter()
        self.ufs_destino = collections.Counter()
        self.naturezas = collections.Counter()
        self.exemplos = []
        self.difal = collections.Counter()
        self.fcp = collections.Counter()
        self.mva = collections.Counter()
        self.linhas = collections.defaultdict(collections.Counter)   # tributo -> linha -> itens
        self.sem_linha = collections.Counter()                       # tributo -> itens
        self.validar = []
        self.ncm_determinante = False
        self.ncms_repetidos = []

    def somar(self, registro, vinculos=None):
        self.itens += 1
        self.documentos[registro.get("chave")] = (registro.get("nDup") or 0, tuple(registro.get("tPag") or ()))
        if registro.get("data"):
            self.datas.add(registro["data"])
        if registro.get("NCM"):
            self.ncms[registro["NCM"]] += 1
        self.ufs_origem[registro.get("uf_origem") or registro.get("UFIni") or ""] += 1
        self.ufs_destino[registro.get("uf_destino") or registro.get("UFFim") or ""] += 1
        if registro.get("natOp"):
            self.naturezas[comum.chave_texto(registro["natOp"])] += 1
        if len(self.exemplos) < MAX_EXEMPLOS and registro.get("ref") not in self.exemplos:
            self.exemplos.append(registro.get("ref"))
        difal = registro.get("ICMSUFDest") or {}
        if difal.get("pICMSUFDest") is not None:
            self.difal[comum.num(difal["pICMSUFDest"])] += 1
        if difal.get("pFCPUFDest") is not None:
            self.fcp[comum.num(difal["pFCPUFDest"])] += 1
        mva = (registro.get("ICMS") or {}).get("pMVAST")
        if mva is not None:
            self.mva[comum.num(mva)] += 1
        if vinculos is not None:
            for tributo, linhas in vinculos.items():
                if linhas:
                    for linha in linhas:
                        self.linhas[tributo][linha] += 1
                else:
                    self.sem_linha[tributo] += 1

    # leitura da duplicata: só indício, nunca conclusão
    def duplicata(self):
        com = sum(1 for dup, _ in self.documentos.values() if dup > 0)
        sem_pagamento = sum(1 for dup, pag in self.documentos.values() if dup == 0 and pag and set(pag) == {SEM_PAGAMENTO})
        total = len(self.documentos)
        if total and com == total:
            return "SIM"
        if total and sem_pagamento == total:
            return "NÃO"
        return VALIDAR

    def como_dict(self, identificador):
        datas = sorted(self.datas)
        return {
            "id": identificador,
            "chave": dict(self.chave),
            "itens": self.itens,
            "documentos": len(self.documentos),
            "primeira_data": datas[0] if datas else None,
            "ultima_data": datas[-1] if datas else None,
            "ncms": dict(sorted(self.ncms.items())),
            "ncm_determinante": self.ncm_determinante,
            "ncms_em_outro_cenario_da_operacao": self.ncms_repetidos,
            "ufs_origem": dict(sorted((u, q) for u, q in self.ufs_origem.items() if u)),
            "ufs_destino": dict(sorted((u, q) for u, q in self.ufs_destino.items() if u)),
            "naturezas": dict(self.naturezas.most_common(5)),
            "duplicata_indicio": self.duplicata(),
            "difal_pICMSUFDest": dict(sorted(self.difal.items())),
            "fcp_pFCPUFDest": dict(sorted(self.fcp.items())),
            "st_pMVAST": dict(sorted(self.mva.items())),
            "exemplos": list(self.exemplos),
            "linhas_da_jornada": {t: {str(l): q for l, q in sorted(c.items())} for t, c in sorted(self.linhas.items())},
            "itens_sem_linha_na_jornada": dict(sorted(self.sem_linha.items())),
            "validar": list(self.validar),
            "estado_dos_campos": {
                "observado_no_xml": "CFOP, descrição, cálculo, alíquotas, redução e situação tributária",
                "indicio": "gera duplicata (grupo de cobrança e forma de pagamento)",
                "interpretacao_do_fiscal": "estoque, poder de terceiros, crédito e livro fiscal",
            },
        }


# ------------------------------------------------------- pontos a validar

def pontos_a_validar(cenario):
    """Coerência interna do XML e avisos de método. Cada ponto é um texto curto com VALIDAR."""
    c, pontos = cenario.chave, []
    cst = c.get("icms_cst")
    if c["tipo"] in ("TERCEIROS", "CTE"):
        pontos.append("CFOP DE ENTRADA A DEFINIR NO ERP; O XML TRAZ O CFOP DO EMITENTE (%s). VALIDAR." % c.get("CFOP"))
    if cst in ICMS_COM_DESTAQUE and not positivo(c.get("pICMS")):
        pontos.append("CST %s SEM ALÍQUOTA DE ICMS DESTACADA. VALIDAR." % cst)
    if cst in ICMS_SEM_DESTAQUE and positivo(c.get("pICMS")):
        pontos.append("CST %s COM ALÍQUOTA DE ICMS DESTACADA. VALIDAR." % cst)
    if cst in ICMS_COM_REDUCAO and not positivo(c.get("pRedBC")):
        pontos.append("CST %s SEM REDUÇÃO DE BASE NO XML. VALIDAR." % cst)
    if positivo(c.get("pRedBC")):
        beneficio = (" (cBenef %s)" % c["cBenef"]) if c.get("cBenef") else ""
        if positivo(c.get("pICMS")):
            carga = comum.arredondar(comum.dec(c["pICMS"]) * (1 - comum.dec(c["pRedBC"]) / 100))
            pontos.append("REDUÇÃO DE BC DE %s PARA CARGA EFETIVA DE %s%s. VALIDAR BASE LEGAL." % (
                pct(c["pRedBC"]), pct(carga), beneficio))
        else:
            pontos.append("REDUÇÃO DE BC DE %s SEM ALÍQUOTA DESTACADA%s. VALIDAR." % (pct(c["pRedBC"]), beneficio))
    if c.get("indIEDest") == "9" and c.get("CFOP") in VENDA_INTERESTADUAL_A_CONTRIBUINTE and c["tipo"] == "PROPRIA_SAIDA":
        pontos.append(
            "XML EMITIDO COM CFOP %s PARA DESTINATÁRIO NÃO CONTRIBUINTE (indIEDest=9). VALIDAR POSSÍVEL "
            "RECLASSIFICAÇÃO PARA CFOP %s. TAGS DIFAL/FCP %s." % (
                c["CFOP"], VENDA_INTERESTADUAL_A_CONTRIBUINTE[c["CFOP"]],
                "PRESENTES" if c.get("difal") else "AUSENTES"))
    if c.get("pis_cst") in PISCOFINS_TRIBUTADO and not positivo(c.get("pPIS")):
        pontos.append("PIS CST %s COM ALÍQUOTA ZERO OU AUSENTE. VALIDAR." % c["pis_cst"])
    if c.get("cofins_cst") in PISCOFINS_TRIBUTADO and not positivo(c.get("pCOFINS")):
        pontos.append("COFINS CST %s COM ALÍQUOTA ZERO OU AUSENTE. VALIDAR." % c["cofins_cst"])
    if c.get("pis_cst") != c.get("cofins_cst"):
        pontos.append("CST DE PIS (%s) DIFERENTE DO CST DE COFINS (%s). VALIDAR." % (c.get("pis_cst"), c.get("cofins_cst")))
    if c.get("ipi_cst") in IPI_TRIBUTADO and not positivo(c.get("pIPI")):
        pontos.append("IPI CST %s COM ALÍQUOTA ZERO OU AUSENTE. VALIDAR." % c["ipi_cst"])
    if c.get("ibscbs_cst") is None and c["tipo"] != "CTE":
        pontos.append("ITEM SEM GRUPO IBS/CBS NO XML. VALIDAR.")
    if c.get("pRedAliqIBSCBS") is not None:
        pontos.append("IBS/CBS COM REDUÇÃO DE ALÍQUOTA DE %s NO XML. VALIDAR ENQUADRAMENTO." % pct(c["pRedAliqIBSCBS"]))
    if cenario.ncms_repetidos:
        pontos.append("MESMO NCM COM OUTRO TRATAMENTO NA MESMA OPERAÇÃO (%s). VALIDAR A CONDIÇÃO QUE DIFERENCIA." % (
            lista_curta(cenario.ncms_repetidos, 6)))
    for tributo, quantidade in sorted(cenario.sem_linha.items()):
        pontos.append("%d ITEM(NS) SEM LINHA DE %s NA JORNADA. VALIDAR." % (quantidade, tributo))
    return pontos


def marcar_ncm(cenarios):
    """Em cada operação, descobre se o NCM separa os cenários ou se o mesmo NCM tem tratamentos diferentes."""
    por_operacao = collections.defaultdict(list)
    for cenario in cenarios:
        por_operacao[operacao_da_chave(cenario.chave)].append(cenario)
    for grupo in por_operacao.values():
        if len(grupo) < 2:
            continue
        onde = collections.Counter()
        for cenario in grupo:
            onde.update(set(cenario.ncms))
        for cenario in grupo:
            repetidos = sorted(ncm for ncm in cenario.ncms if onde[ncm] > 1)
            cenario.ncms_repetidos = repetidos
            cenario.ncm_determinante = bool(cenario.ncms) and not repetidos
    return por_operacao


# ------------------------------------------------------------ linha do TSV

def linha_do_mapa(cenario):
    c = cenario.chave
    entrada = c["sentido"] == "ENTRADA"
    terceiros = c["tipo"] in ("TERCEIROS", "CTE")
    credita = VALIDAR if entrada else NAO_SE_APLICA
    descricao = cenario.naturezas.most_common(1)[0][0] if cenario.naturezas else ""
    if terceiros:
        descricao = ("CFOP DO EMITENTE %s - %s" % (c.get("CFOP"), descricao)).strip(" -")

    obs = []
    if cenario.ncm_determinante:
        obs.append("NCM: " + lista_curta(sorted(cenario.ncms)))
    if c.get("cBenef") and not positivo(c.get("pRedBC")):
        obs.append("cBenef %s" % c["cBenef"])
    if c.get("pDif") is not None:
        obs.append("DIFERIMENTO DE %s NO XML" % pct(c["pDif"]))
    if c.get("pICMSST") is not None:
        obs.append("ICMS ST DESTACADO: ALÍQUOTA %s%s" % (pct(c["pICMSST"]), (
            "; MVA " + lista_curta([pct(m) for m in sorted(cenario.mva, key=Decimal)], 6)) if cenario.mva else ""))
    if c.get("st_retido"):
        obs.append("ICMS RETIDO ANTERIORMENTE POR ST")
    if c.get("difal"):
        texto = "TAGS DIFAL PRESENTES (pICMSUFDest %s)" % lista_curta([pct(a) for a in sorted(cenario.difal, key=Decimal)], 8)
        if cenario.fcp:
            texto += "; FCP %s" % lista_curta([pct(a) for a in sorted(cenario.fcp, key=Decimal)], 4)
        obs.append(texto)
    if c.get("indIEDest"):
        obs.append("indIEDest=%s, indFinal=%s" % (c["indIEDest"], c.get("indFinal")))
    if c.get("finNFe") not in (None, "1"):
        obs.append("finNFe=%s" % c["finNFe"])
    if c["tipo"] in ("TERCEIROS", "CTE") and c.get("CRT") not in (None, "3"):
        obs.append("EMITENTE CRT=%s" % c["CRT"])
    if c.get("percurso") == "INTERESTADUAL":
        ufs = cenario.ufs_origem if entrada else cenario.ufs_destino
        obs.append("UF %s: %s" % ("ORIGEM" if entrada else "DESTINO", lista_curta(sorted(u for u in ufs if u), 27)))
    obs.extend(p for p in cenario.validar if "IPI CST" not in p)
    if c["tipo"] == "CTE":
        obs.append("%d CT-e; REF. %s" % (len(cenario.documentos), cenario.exemplos[0]))
    else:
        obs.append("%d ITEM(NS) EM %d DOCUMENTO(S); REF. %s" % (
            cenario.itens, len(cenario.documentos), cenario.exemplos[0]))

    obs_ipi = []
    if c.get("cEnq"):
        obs_ipi.append("cEnq %s" % c["cEnq"])
    obs_ipi.extend(p for p in cenario.validar if "IPI CST" in p)

    situacao_icms = c.get("icms_cst") or ("CSOSN %s" % c["icms_csosn"] if c.get("icms_csosn") else "")
    pis_cofins = c.get("pis_cst") or ""
    if c.get("cofins_cst") and c.get("cofins_cst") != c.get("pis_cst"):
        pis_cofins = "PIS %s / COFINS %s" % (c.get("pis_cst") or "", c["cofins_cst"])
    ibs_presente = c.get("ibscbs_cst") is not None
    aliq_ibs = ""
    if c.get("pIBSUF") is not None or c.get("pIBSMun") is not None:
        aliq_ibs = "UF %s | MUN %s" % (pct(c.get("pIBSUF")) or "-", pct(c.get("pIBSMun")) or "-")
    sem_ipi = c["tipo"] == "CTE"
    return [
        VALIDAR if terceiros else (c.get("CFOP") or ""),
        descricao,
        VALIDAR, VALIDAR, cenario.duplicata(),
        "SIM" if positivo(c.get("pICMS")) else "NÃO", pct(c.get("pICMS")), pct(c.get("pRedBC")),
        credita, VALIDAR, situacao_icms, " | ".join(obs),
        NAO_SE_APLICA if sem_ipi else ("SIM" if positivo(c.get("pIPI")) else "NÃO"),
        "" if sem_ipi else pct(c.get("pIPI")),
        NAO_SE_APLICA if sem_ipi else credita, NAO_SE_APLICA if sem_ipi else VALIDAR,
        "" if sem_ipi else (c.get("ipi_cst") or ""), " | ".join(obs_ipi),
        "SIM" if positivo(c.get("pPIS")) or positivo(c.get("pCOFINS")) else "NÃO", credita,
        pct(c.get("pPIS")), pct(c.get("pCOFINS")), pis_cofins,
        "SIM" if positivo(c.get("pIBSUF")) or positivo(c.get("pIBSMun")) or positivo(c.get("pCBS")) else "NÃO",
        credita if ibs_presente else "", aliq_ibs, pct(c.get("pCBS")),
        ("CST %s / cClassTrib %s" % (c["ibscbs_cst"], c.get("cClassTrib") or "")) if ibs_presente else "",
    ]


# -------------------------------------------------------------- principal

def _ordem(cenario):
    c = cenario.chave
    return (list(TIPOS).index(c["tipo"]) if c["tipo"] in TIPOS else 99, c.get("CFOP") or "", -cenario.itens,
            tuple("" if v is None else str(v) for v in c.values()))


def montar_cenarios(itens, ctes=(), vinculos=None, uf="percurso"):
    """Agrupa itens e CT-e em cenários, marca o papel do NCM e os pontos a validar."""
    por_chave = {}
    for item in itens:
        chave = chave_do_item(item, uf)
        cenario = por_chave.setdefault(tuple(chave.items()), Cenario(chave))
        cenario.somar(item, None if vinculos is None or not item.get("grupo", "").startswith("PROPRIA")
                      else vinculos.get(item.get("ref"), {}))
    for cte in ctes:
        chave = chave_do_cte(cte)
        por_chave.setdefault(tuple(chave.items()), Cenario(chave)).somar(cte)
    cenarios = sorted(por_chave.values(), key=_ordem)
    operacoes = marcar_ncm(cenarios)
    for cenario in cenarios:
        cenario.validar = pontos_a_validar(cenario)
    return cenarios, operacoes


def ler_jsonl(caminho):
    with open(caminho, encoding="utf-8") as arq:
        return [json.loads(linha) for linha in arq if linha.strip()]


def ler_vinculos(pasta_execucao):
    """ref -> tributo -> linhas da Jornada. Lista vazia: o item tem o tributo e não achou linha."""
    caminho = os.path.join(pasta_execucao, "conferencia", "vinculos_tributos.jsonl")
    if not os.path.exists(caminho):
        return None
    return {registro["ref"]: registro["linhas"] for registro in ler_jsonl(caminho)}


def celula_tsv(valor):
    """Texto de uma célula do TSV: sem tabulação nem quebra de linha, e sem virar fórmula no Excel.

    O mapa copia textos do XML (natureza da operação, códigos). Um texto que comece com =, +, - ou @ seria lido
    como fórmula ao colar ou abrir o TSV: ele ganha um apóstrofo na frente. Número com sinal e o traço sozinho
    ficam como estão.
    """
    texto = str(valor).replace("\t", " ").replace("\r", " ").replace("\n", " ")
    inicio = texto.lstrip()                      # o Excel ignora o espaço antes do sinal
    if inicio[:1] in ("=", "+", "-", "@") and inicio != "-" and comum.dec(inicio) is None:
        return "'" + inicio
    return texto


def executar(pasta_execucao, uf="percurso", tributos_principais=("ICMS", "IPI", "PIS", "COF", "CBSFED", "IBSEST")):
    destino = os.path.join(pasta_execucao, "mapa")
    itens = list(comum.ler_itens(pasta_execucao))
    caminho_cte = os.path.join(pasta_execucao, "cte.jsonl")
    ctes = ler_jsonl(caminho_cte) if os.path.exists(caminho_cte) else []
    vinculos = ler_vinculos(pasta_execucao)
    if vinculos is not None:
        vinculos = {ref: {t: l for t, l in por_tributo.items() if t in tributos_principais}
                    for ref, por_tributo in vinculos.items()}
    cenarios, operacoes = montar_cenarios(itens, ctes, vinculos, uf)

    saida, por_tipo = [], collections.defaultdict(list)
    for numero, cenario in enumerate(cenarios, 1):
        registro = cenario.como_dict("C%04d" % numero)
        saida.append(registro)
        por_tipo[cenario.chave["tipo"]].append(cenario)

    os.makedirs(destino, exist_ok=True)
    for tipo, grupo in por_tipo.items():
        nome = "mapa-%s.tsv" % TIPOS.get(tipo, tipo.lower())
        with open(os.path.join(destino, nome), "w", encoding="utf-8", newline="\n") as arq:
            arq.write("\t".join(COLUNAS) + "\n")
            for cenario in grupo:
                arq.write("\t".join(celula_tsv(v) for v in linha_do_mapa(cenario)) + "\n")

    documentos = collections.defaultdict(set)
    for item in itens:
        documentos[item.get("grupo")].add(item.get("chave"))
    motivos = collections.Counter()
    for cenario in cenarios:
        for ponto in cenario.validar:
            motivos[" ".join(p for p in ponto.split() if not any(ch.isdigit() for ch in p))[:90]] += 1
    mesmas = [op for op, grupo in operacoes.items() if any(c.ncms_repetidos for c in grupo)]
    resumo = {
        "parametros": {"uf": uf, "jornada_vinculada": vinculos is not None,
                       "tributos_vinculados": list(tributos_principais) if vinculos is not None else []},
        "documentos_analisados": dict(sorted(
            [(TIPOS.get(g, g), len(ch)) for g, ch in documentos.items()] + ([("cte", len(ctes))] if ctes else []))),
        "itens_analisados": len(itens),
        "criterios_de_separacao": [campo for campo in (cenarios[0].chave if cenarios else {})],
        "cenarios": {TIPOS.get(t, t): len(g) for t, g in por_tipo.items()},
        "total_de_cenarios": len(cenarios),
        "operacoes": len(operacoes),
        "operacoes_com_mais_de_um_cenario": sum(1 for g in operacoes.values() if len(g) > 1),
        "operacoes_com_o_mesmo_ncm_em_cenarios_diferentes": len(mesmas),
        "cenarios_com_ncm_determinante": sum(1 for c in cenarios if c.ncm_determinante),
        "cenarios_com_um_unico_documento": sum(1 for c in cenarios if len(c.documentos) == 1),
        "cenarios_com_ponto_a_validar": sum(1 for c in cenarios if c.validar),
        "pontos_a_validar_por_tipo": dict(motivos.most_common()),
        "cenarios_com_item_sem_linha_na_jornada": {
            t: sum(1 for c in cenarios if c.sem_linha.get(t)) for t in tributos_principais} if vinculos is not None else {},
    }
    comum.gravar_json(os.path.join(destino, "cenarios.json"), saida)
    comum.gravar_json(os.path.join(destino, "resumo.json"), resumo)
    return resumo


def main(argv=None):
    parser = argparse.ArgumentParser(description="Gera o mapa tributário por cenário a partir do lote extraído.")
    parser.add_argument("pasta_execucao")
    parser.add_argument("--uf", choices=("percurso", "detalhada"), default="percurso",
                        help="percurso: interna, interestadual ou exterior; detalhada: uma linha por par de UFs")
    args = parser.parse_args(argv)
    resumo = executar(args.pasta_execucao, args.uf)
    print("Documentos: %s" % resumo["documentos_analisados"])
    print("Cenários: %d %s" % (resumo["total_de_cenarios"], resumo["cenarios"]))
    print("Operações: %d; com mais de um cenário: %d; com o mesmo NCM em cenários diferentes: %d" % (
        resumo["operacoes"], resumo["operacoes_com_mais_de_um_cenario"],
        resumo["operacoes_com_o_mesmo_ncm_em_cenarios_diferentes"]))
    print("Cenários com ponto a validar: %d" % resumo["cenarios_com_ponto_a_validar"])
    return 0


if __name__ == "__main__":
    sys.exit(main())

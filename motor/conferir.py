#!/usr/bin/env python3
"""Conferência do lote extraído contra a planilha de mapeamento.

Uso, a partir da raiz do repositório:

    python3 -I motor/conferir.py <pasta-execucao> [--planilha <pasta>]
                                 [--piloto CFOP:UF_ORIGEM:UF_DESTINO]

Entradas:
    <pasta-execucao>/itens.jsonl                 gerado por motor/extrair.py
    <pasta-planilha>/jornada.json, regras_ncm.json  gerados por motor/planilha.py
    (a pasta da planilha é <pasta-execucao>/planilha quando --planilha não é informado)

Saídas, em <pasta-execucao>/conferencia/:
    ncm.json         cada linha de ICMS de Regras por NCM, com a evidência encontrada
    extras.json      combinações observadas que não estão na aba, com o contexto
    jornada.json     triagem de cada linha de ICMS da Jornada, nas leituras ampla e estrita do perfil
    vinculos.jsonl   item de emissão própria -> linhas candidatas, nas duas leituras
    sem_linha.json   itens de emissão própria que não cabem em nenhuma linha, nas duas leituras
    piloto.jsonl     itens do recorte piloto, com a memória de cálculo
    tributos.json    a mesma triagem para cada tributo da Jornada que o XML permite ler
    vinculos_tributos.jsonl  item de emissão própria -> linhas candidatas por tributo que o item traz
                             (lista vazia = o item tem o tributo e não achou linha)
    comparacao.json  resumo de todas as conferências

O método está descrito em conhecimento/50-metodo. Nenhum dado de cliente neste arquivo.
"""

import argparse
import collections
import os
import re
import sys
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import comum  # noqa: E402

UFS = {
    "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG", "PA", "PB",
    "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO", "EX",
}
PROPRIAS = ("PROPRIA_ENTRADA", "PROPRIA_SAIDA")
MAX_EXEMPLOS = 3

# Como cada tributo da Jornada é lido no item do XML.
#   grupo      objeto do item em itens.jsonl
#   cst        tags que trazem a situação tributária (a primeira presente vale); None = tributo sem CST
#   classtrib  tag comparada com a coluna de classificação tributária da linha, quando preenchida
#   reducao    tag comparada com a redução de base da linha
#   aliquota   tag comparada com a alíquota da linha
#   presenca   o item só tem o tributo quando traz uma destas tags
#   universo   "todos" = todo item de emissão própria entra na conta dos itens sem linha
# A leitura de CBSREG, IBSERG e IBSMRG pelo grupo gTribRegular é inferência a confirmar.
# Os três FCP são tributos distintos no cadastro (IDs 000040, 000041 e 000042): FECPIC é o FCP do ICMS próprio
# (pFCP), FCPST o da substituição (pFCPST) e FCPCMP o do diferencial de alíquotas (pFCPUFDest).
_IBSCBS = {"grupo": "IBSCBS", "cst": ("CST",), "classtrib": "cClassTrib"}
_REGULAR = {"grupo": "IBSCBS", "cst": ("gTribRegular.CSTReg",), "classtrib": "gTribRegular.cClassTribReg"}
TRIBUTOS = {
    "ICMS": {"grupo": "ICMS", "cst": ("CST",), "reducao": "pRedBC", "aliquota": "pICMS", "universo": "todos"},
    "ICMS SIMP.NAC": {"grupo": "ICMS", "cst": ("CSOSN",), "aliquota": "pCredSN"},
    "ICMSST": {"grupo": "ICMS", "cst": ("CST", "CSOSN"), "reducao": "pRedBC", "aliquota": "pICMSST",
               "presenca": ("vICMSST", "pICMSST", "vBCST")},
    "IPI": {"grupo": "IPI", "cst": ("CST",), "aliquota": "pIPI"},
    "PIS": {"grupo": "PIS", "cst": ("CST",), "aliquota": "pPIS"},
    "COF": {"grupo": "COFINS", "cst": ("CST",), "aliquota": "pCOFINS"},
    "CBSFED": dict(_IBSCBS, aliquota="gCBS.pCBS"),
    "IBSEST": dict(_IBSCBS, aliquota="gIBSUF.pIBSUF"),
    "IBSMUN": dict(_IBSCBS, aliquota="gIBSMun.pIBSMun"),
    "CBSREG": dict(_REGULAR, aliquota="gTribRegular.pAliqEfetRegCBS"),
    "IBSERG": dict(_REGULAR, aliquota="gTribRegular.pAliqEfetRegIBSUF"),
    "IBSMRG": dict(_REGULAR, aliquota="gTribRegular.pAliqEfetRegIBSMun"),
    "II": {"grupo": "II", "cst": None, "aliquota": None, "presenca": ("vII",)},
    "DIFAL": {"grupo": "ICMSUFDest", "cst": None, "aliquota": "pICMSUFDest", "presenca": ("vICMSUFDest",)},
    "FCPCMP": {"grupo": "ICMSUFDest", "cst": None, "aliquota": "pFCPUFDest",
               "presenca": ("vFCPUFDest", "pFCPUFDest")},
    "FECPIC": {"grupo": "ICMS", "cst": None, "aliquota": "pFCP", "presenca": ("vFCP", "pFCP")},
    "FCPST": {"grupo": "ICMS", "cst": None, "aliquota": "pFCPST", "presenca": ("vFCPST", "pFCPST")},
}

SEM_LEITURA = "Tributo sem leitura no XML do lote"
CLASSES = (
    "Evidência parcial",
    "Candidato com perfil a confirmar",
    "CFOP interno a confirmar",
    "CST e perfis pendentes",
    "Sem item compatível no filtro",
)
QUATRO_CASAS = Decimal("0.0001")


def cst_do_item(item, cfg):
    """Situação tributária do item para o tributo, ou None."""
    trib = comum.tributo(item, cfg["grupo"])
    for tag in cfg.get("cst") or ():
        if trib.get(tag) is not None:
            return trib[tag]
    return None


def tem_tributo(item, cfg):
    """O item traz o tributo? Serve para contar os itens que deveriam achar uma linha."""
    if cfg.get("universo") == "todos":
        return True
    trib = comum.tributo(item, cfg["grupo"])
    if not trib:
        return False
    if cfg.get("presenca") and not any(tag in trib for tag in cfg["presenca"]):
        return False
    return not cfg.get("cst") or cst_do_item(item, cfg) is not None


def aliquota_do_item(item, cfg):
    """Alíquota do item em texto canônico; 'ausente' quando a tag não existe."""
    if not cfg.get("aliquota"):
        return None
    bruto = comum.dec(comum.tributo(item, cfg["grupo"]).get(cfg["aliquota"]))
    return "ausente" if bruto is None else comum.num(comum.arredondar(bruto, QUATRO_CASAS))


# ------------------------------------------------------------ acumulador

class Evidencia:
    """Conta itens e documentos de um grupo e guarda período e exemplos."""

    def __init__(self):
        self.itens = 0
        self.documentos = set()
        self.datas = set()
        self.exemplos = []

    def somar(self, item):
        self.itens += 1
        self.documentos.add(item.get("chave"))
        if item.get("data"):
            self.datas.add(item["data"])
        if len(self.exemplos) < MAX_EXEMPLOS:
            self.exemplos.append(item.get("ref"))

    def como_dict(self):
        datas = sorted(self.datas)
        return {
            "itens": self.itens,
            "documentos": len(self.documentos),
            "primeira_data": datas[0] if datas else None,
            "ultima_data": datas[-1] if datas else None,
            "meses": sorted({d[:7] for d in datas}),
            "exemplos": list(self.exemplos),
        }


# --------------------------------------------------- 1. alíquotas por NCM

def chave_ncm(item):
    return (
        item.get("sentido"),
        item.get("NCM"),
        item.get("uf_origem"),
        item.get("uf_destino"),
        comum.tributo(item, "ICMS").get("orig"),
    )


def contexto_do_item(item):
    """Em que parte do recorte o item cai. Ver conhecimento/50-metodo/reconstrucao-de-aliquotas-por-ncm."""
    if item.get("mod") != "55":
        return "OUTRO_MODELO"
    if item.get("NCM") == "00000000":
        return "NCM_ZERADA"
    if item.get("grupo") == "PROPRIA_ENTRADA" and item.get("finNFe") == "4":
        return "DEVOLUCAO_EMISSAO_PROPRIA"
    return "NO_RECORTE"


def regras_ncm_do_tributo(registros, tributo="ICMS"):
    linhas = []
    for reg in registros:
        if reg.texto("TRIBUTO") != tributo:
            continue
        linhas.append({
            "linha": reg.linha,
            "sentido": comum.sentido_canonico(reg.texto("TIPO_MOV")),
            "ncm": reg.texto("N.C.M"),
            "uf_origem": reg.texto("UF_ORIGEM") or None,
            "uf_destino": reg.texto("UF_DESTINO") or None,
            "orig": reg.texto("ORIG_PROD") or None,
            "aliquota": comum.num(reg.numero("ALIQUOTA") if reg.numero("ALIQUOTA") is not None
                                  else reg.texto("ALIQUOTA").replace(",", ".")),
            "situacao_planilha": reg.texto("SITUACAO"),
        })
    return linhas


def reconstruir_ncm(itens, linhas):
    situacao = collections.Counter()
    observado = {}          # (chave, aliquota) -> contexto -> Evidencia
    for item in itens:
        sit = comum.situacao_aliquota(item)
        situacao[sit] += 1
        if sit != "positivo":
            continue
        combo = (chave_ncm(item), comum.num(comum.tributo(item, "ICMS").get("pICMS")))
        observado.setdefault(combo, {}).setdefault(contexto_do_item(item), Evidencia()).somar(item)

    def completa(chave):
        return all(parte is not None for parte in chave)

    no_recorte = {c for c, ctx in observado.items() if "NO_RECORTE" in ctx and completa(c[0])}

    da_planilha = collections.defaultdict(list)
    for linha in linhas:
        combo = ((linha["sentido"], linha["ncm"], linha["uf_origem"], linha["uf_destino"], linha["orig"]),
                 linha["aliquota"])
        da_planilha[combo].append(linha["linha"])

    aliquotas_por_chave = collections.defaultdict(set)
    for chave, aliquota in da_planilha:
        aliquotas_por_chave[chave].add(aliquota)

    saida_linhas = []
    for linha in linhas:
        chave = (linha["sentido"], linha["ncm"], linha["uf_origem"], linha["uf_destino"], linha["orig"])
        combo = (chave, linha["aliquota"])
        contextos = observado.get(combo, {})
        registro = dict(linha)
        registro["situacao"] = "COM_EVIDENCIA" if combo in no_recorte else (
            "SO_FORA_DO_RECORTE" if contextos else "SEM_EVIDENCIA")
        registro["evidencia"] = contextos["NO_RECORTE"].como_dict() if "NO_RECORTE" in contextos else None
        registro["fora_do_recorte"] = {c: e.como_dict() for c, e in sorted(contextos.items()) if c != "NO_RECORTE"}
        registro["aliquotas_da_chave"] = sorted(aliquotas_por_chave[chave], key=Decimal)
        registro["conflito_de_aliquota"] = len(aliquotas_por_chave[chave]) > 1
        registro["linha_repetida"] = len(da_planilha[combo]) > 1
        saida_linhas.append(registro)

    extras = []
    for combo in sorted(observado, key=lambda c: tuple("" if p is None else p for p in c[0]) + (Decimal(c[1]),)):
        if combo in da_planilha:
            continue
        chave, aliquota = combo
        contextos = observado[combo]
        extras.append({
            "sentido": chave[0], "ncm": chave[1], "uf_origem": chave[2], "uf_destino": chave[3],
            "orig": chave[4], "aliquota": aliquota,
            "contexto": "+".join(sorted(contextos)),
            "por_contexto": {c: e.como_dict() for c, e in sorted(contextos.items())},
            "itens": sum(e.itens for e in contextos.values()),
        })

    extras_por_contexto = collections.defaultdict(lambda: {"combinacoes": 0, "itens": 0})
    for extra in extras:
        extras_por_contexto[extra["contexto"]]["combinacoes"] += 1
        extras_por_contexto[extra["contexto"]]["itens"] += extra["itens"]

    um_mes = [l["linha"] for l in saida_linhas if l["evidencia"] and len(l["evidencia"]["meses"]) == 1]
    meses_do_lote = sorted({d[:7] for item in itens if (d := item.get("data"))})
    so_primeiro_mes = [l["linha"] for l in saida_linhas
                       if l["evidencia"] and len(meses_do_lote) > 1 and l["evidencia"]["meses"] == meses_do_lote[:1]]
    conflitos = sorted(
        ({"sentido": c[0], "ncm": c[1], "uf_origem": c[2], "uf_destino": c[3], "orig": c[4],
          "aliquotas": sorted(a, key=Decimal),
          "linhas": sorted(n for (ch, _), ls in da_planilha.items() if ch == c for n in ls)}
         for c, a in aliquotas_por_chave.items() if len(a) > 1),
        key=lambda x: x["linhas"])

    resumo = {
        "situacao_pICMS": dict(sorted(situacao.items())),
        "combinacoes_observadas_com_aliquota_positiva": len(observado),
        "combinacoes_no_recorte": len(no_recorte),
        "linhas_da_planilha": len(linhas),
        "ncms_na_planilha": len({l["ncm"] for l in linhas}),
        "chaves_na_planilha": len(aliquotas_por_chave),
        "combinacoes_na_planilha": len(da_planilha),
        "linhas_com_evidencia": sum(1 for l in saida_linhas if l["situacao"] == "COM_EVIDENCIA"),
        "linhas_so_fora_do_recorte": [l["linha"] for l in saida_linhas if l["situacao"] == "SO_FORA_DO_RECORTE"],
        "linhas_sem_evidencia": [l["linha"] for l in saida_linhas if l["situacao"] == "SEM_EVIDENCIA"],
        "linhas_repetidas": sorted({l["linha"] for l in saida_linhas if l["linha_repetida"]}),
        "recorte_igual_a_planilha": no_recorte == set(da_planilha),
        "no_recorte_e_fora_da_planilha": len(no_recorte - set(da_planilha)),
        "chaves_com_mais_de_uma_aliquota": conflitos,
        "extras": {"combinacoes": len(extras), "por_contexto": dict(sorted(extras_por_contexto.items()))},
        "linhas_com_evidencia_em_um_so_mes": len(um_mes),
        "linhas_com_evidencia_so_no_primeiro_mes": so_primeiro_mes,
        "linhas_por_aliquota": _linhas_por_aliquota(linhas),
    }
    return saida_linhas, extras, resumo


def _linhas_por_aliquota(linhas):
    conta = collections.defaultdict(collections.Counter)
    for linha in linhas:
        conta[linha["aliquota"]][linha["sentido"]] += 1
    return {a: dict(sorted(c.items())) for a, c in sorted(conta.items(), key=lambda x: -Decimal(x[0] or 0))}


# ------------------------------------------------- 2. triagem da Jornada

def analisar_perfil_uf(texto):
    t = comum.chave_texto(texto)
    m = re.search(r"ORIGEM\s+(.*?)\s*\|\s*DESTINO\s+(.*)$", t)
    if not m:
        return None
    return {"origem": _lado_uf(m.group(1)), "destino": _lado_uf(m.group(2))}


def _lado_uf(t):
    if "TODAS" in t or "TODOS" in t:
        resto = t.split("EXCETO", 1)[1] if "EXCETO" in t else ""
        return {"modo": "TODAS", "exceto": sorted({u for u in re.findall(r"\b[A-Z]{2}\b", resto) if u in UFS})}
    return {"modo": "LISTA", "ufs": sorted({u for u in re.findall(r"\b[A-Z]{2}\b", t) if u in UFS})}


def _uf_casa(lado, uf):
    if uf is None:
        return False
    if lado["modo"] == "TODAS":
        return uf not in lado["exceto"]
    return uf in lado["ufs"]


def analisar_perfil_produto(texto):
    """Lê o texto livre do perfil de produto. Ver conhecimento/50-metodo/triagem-da-jornada."""
    t = comum.chave_texto(texto)
    ncms = sorted(set(re.findall(r"(?<!\d)\d{8}(?!\d)", t)))
    perfil = {"texto": texto or "", "validar": "VALIDAR" in t, "ncms": ncms, "orig": None,
              "produtos": [], "modo": "INDEFINIDO"}
    m = re.search(r"\bORIGEM\s+((?:\d\b(?:\s*,\s*|\s+E\s+)?)+)", t)
    if m:
        perfil["orig"] = sorted(set(re.findall(r"\b\d\b", m.group(1))))
    produtos = []
    mp = re.search(r"\bPRODUTOS?\b([^|]*)", t)
    if mp:
        produtos = [c for c in re.findall(r"(?<!\d)\d+(?!\d)", mp.group(1)) if c not in ncms]
    if produtos:
        perfil["modo"], perfil["produtos"] = "PRODUTOS", produtos
    elif "EXCETO" in t:
        perfil["modo"] = "EXCETO"
    elif "SOMENTE" in t or ncms:
        perfil["modo"] = "SOMENTE" if ncms else "INDEFINIDO"
    elif "TODOS" in t or "TODAS" in t or perfil["orig"]:
        perfil["modo"] = "TODOS"
    return perfil


def analisar_perfil_participante(texto):
    t = comum.chave_texto(texto)
    cnpjs = sorted(set(re.findall(r"(?<!\d)\d{14}(?!\d)", t)))
    modo = "TODOS"
    if cnpjs and "EXCETO" in t:
        modo = "EXCETO_CNPJ"
    elif cnpjs:
        modo = "SOMENTE_CNPJ"
    elif not t or "VALIDAR" in t:
        modo = "INDEFINIDO"
    return {"texto": texto or "", "validar": "VALIDAR" in t, "cnpjs": cnpjs, "modo": modo,
            "regime_nao_conferido": "SIMPLES" in t or "EXTERIOR" in t}


def analisar_reducao(reg, coluna="REDUCAO BC"):
    """Percentual de redução da linha, em pontos percentuais. None quando a célula não informa."""
    n = reg.numero(coluna)
    if n is not None:
        return n
    texto = reg.texto(coluna)
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*%", texto)
    if m:
        return comum.dec(m.group(1).replace(",", "."))
    return comum.dec(texto.replace(",", "."))


def montar_linhas_jornada(registros, tributo="ICMS"):
    linhas = []
    for reg in registros:
        if reg.texto("TRIBUTO") != tributo:
            continue
        cst = reg.texto("CST")
        sem_cst = tributo in TRIBUTOS and not TRIBUTOS[tributo].get("cst")
        linhas.append({
            "linha": reg.linha,
            "sentido": comum.sentido_canonico(reg.texto("E/S")),
            "cfop": reg.texto("CFOP"),
            "tributo": tributo,
            "cst": cst,
            "cst_definido": sem_cst or bool(re.fullmatch(r"\d{2,3}", cst)),
            "classtrib": reg.texto("Class trib (cClassTrib)"),
            "reducao": analisar_reducao(reg),
            "aliquota_modo": reg.texto("ALIQUOTA") if reg.numero("ALIQUOTA") is None else "NUMERO",
            "aliquota_numero": reg.numero("ALIQUOTA"),
            "status": reg.texto("STATUS"),
            "uf": analisar_perfil_uf(reg.texto("ORIGEM_DESTINO(UF)", -1)),
            "uf_texto": reg.texto("ORIGEM_DESTINO(UF)", -1),
            "participante": analisar_perfil_participante(reg.texto("PARTICIPANTE", -1)),
            "produto": analisar_perfil_produto(reg.texto("PRODUTO", -1)),
            "colunas_com_validar": reg.colunas_com("VALIDAR"),
        })
    return linhas


def ncms_dos_irmaos(linhas):
    """NCMs citados como 'somente' nas linhas do mesmo sentido e CFOP: servem ao 'exceto' sem lista."""
    irmaos = collections.defaultdict(set)
    for linha in linhas:
        if linha["produto"]["modo"] == "SOMENTE":
            irmaos[(linha["sentido"], linha["cfop"])].update(linha["produto"]["ncms"])
    return irmaos


def motivo_de_nao_casar(item, linha, irmaos, cfg, estrita=False):
    """None quando o item passa por todos os critérios conferíveis; senão, o primeiro critério que falha.

    Leitura ampla (padrão): "exceto" sem lista não exclui nada, lista de produtos citada no perfil é
    tratada como observação e a redução só é exigida quando a linha tem redução.
    Leitura estrita: "exceto" sem lista exclui os NCMs que as linhas irmãs declaram como "somente",
    a lista de produtos restringe e a redução do item tem de ser igual à da linha, inclusive zero.
    """
    trib = comum.tributo(item, cfg["grupo"])
    if cfg.get("presenca") and not any(tag in trib for tag in cfg["presenca"]):
        return "item sem o tributo"
    if cfg.get("cst"):
        cst = cst_do_item(item, cfg)
        if cst is None:
            return "item sem situação tributária do tributo"
        if cst != linha["cst"]:
            return "CST diferente"
    if cfg.get("classtrib") and linha.get("classtrib") and trib.get(cfg["classtrib"]) != linha["classtrib"]:
        return "cClassTrib diferente"
    if linha["uf"] is not None:
        if not _uf_casa(linha["uf"]["origem"], item.get("uf_origem")) or \
                not _uf_casa(linha["uf"]["destino"], item.get("uf_destino")):
            return "UF fora do perfil"
    produto = linha["produto"]
    if produto["orig"] and comum.tributo(item, "ICMS").get("orig") not in produto["orig"]:
        return "origem da mercadoria fora do perfil"
    if produto["modo"] == "SOMENTE" and item.get("NCM") not in produto["ncms"]:
        return "NCM fora da lista do perfil"
    if produto["modo"] == "EXCETO":
        excluidos = produto["ncms"] or (irmaos.get((linha["sentido"], linha["cfop"]), set()) if estrita else set())
        if item.get("NCM") in excluidos:
            return "NCM excluído pelo perfil"
    if estrita and produto["modo"] == "PRODUTOS" and item.get("cProd") not in produto["produtos"]:
        return "produto fora da lista do perfil"
    participante = linha["participante"]
    if participante["cnpjs"]:
        outra_parte = (item.get("dest") or {}).get("CNPJ")
        if participante["modo"] == "SOMENTE_CNPJ" and outra_parte not in participante["cnpjs"]:
            return "participante fora do perfil"
        if participante["modo"] == "EXCETO_CNPJ" and outra_parte in participante["cnpjs"]:
            return "participante excluído pelo perfil"
    if cfg.get("reducao") and linha["reducao"] is not None and (estrita or linha["reducao"] > 0):
        reducao_item = comum.dec(trib.get(cfg["reducao"])) or Decimal(0)
        if comum.arredondar(reducao_item) != comum.arredondar(linha["reducao"]):
            return "redução de base diferente"
    return None


def triar_jornada(itens_proprios, linhas, tributo="ICMS", estrita=False):
    cfg = TRIBUTOS[tributo]
    irmaos = ncms_dos_irmaos(linhas)
    por_operacao = collections.defaultdict(list)
    for item in itens_proprios:
        por_operacao[(item.get("sentido"), item.get("CFOP"))].append(item)

    vinculos = collections.defaultdict(list)       # ref -> linhas
    falhas = collections.defaultdict(dict)         # ref -> linha -> motivo
    saida = []
    for linha in linhas:
        base = por_operacao.get((linha["sentido"], linha["cfop"]), [])
        evid = Evidencia()
        motivos = collections.Counter()
        observadas = collections.Counter()
        if linha["cst_definido"]:
            for item in base:
                motivo = motivo_de_nao_casar(item, linha, irmaos, cfg, estrita)
                if motivo is None:
                    evid.somar(item)
                    vinculos[item["ref"]].append(linha["linha"])
                    if cfg.get("aliquota"):
                        observadas[aliquota_do_item(item, cfg)] += 1
                else:
                    motivos[motivo] += 1
                    falhas[item["ref"]][linha["linha"]] = motivo
        if not linha["cst_definido"]:
            classe = "CST e perfis pendentes"
        elif linha["sentido"] == "ENTRADA" and not base:
            classe = "CFOP interno a confirmar"
        elif evid.itens and linha["colunas_com_validar"]:
            classe = "Candidato com perfil a confirmar"
        elif evid.itens:
            classe = "Evidência parcial"
        else:
            classe = "Sem item compatível no filtro"
        produto = linha["produto"]
        registro = {
            "linha": linha["linha"], "sentido": linha["sentido"], "cfop": linha["cfop"],
            "cst": linha["cst"], "classtrib": linha["classtrib"], "reducao": comum.num(linha["reducao"]),
            "aliquota_modo": linha["aliquota_modo"], "status": linha["status"],
            "aliquota": comparar_aliquota(linha, observadas),
            "perfil_uf": linha["uf_texto"],
            "perfil_produto": {"modo": produto["modo"], "ncms": produto["ncms"], "orig": produto["orig"],
                               "produtos": produto["produtos"], "texto": produto["texto"]},
            "perfil_participante": {"modo": linha["participante"]["modo"],
                                    "texto": linha["participante"]["texto"],
                                    "regime_nao_conferido": linha["participante"]["regime_nao_conferido"]},
            "ncms_excluidos_por_irmaos": sorted(irmaos.get((linha["sentido"], linha["cfop"]), set()))
            if produto["modo"] == "EXCETO" and not produto["ncms"] else [],
            "colunas_com_validar": linha["colunas_com_validar"],
            "classe": classe,
            "itens_proprios_no_cfop": len(base),
            "candidatos": evid.como_dict(),
            "motivos_de_nao_casar": dict(sorted(motivos.items())),
        }
        saida.append(registro)

    sem_linha = []
    mais_de_uma = []
    universo = [item for item in itens_proprios if tem_tributo(item, cfg)]
    for item in universo:
        ligadas = vinculos.get(item["ref"], [])
        if not ligadas:
            trib = comum.tributo(item, cfg["grupo"])
            sem_linha.append({
                "ref": item["ref"], "data": item.get("data"), "sentido": item.get("sentido"),
                "CFOP": item.get("CFOP"), "CST": cst_do_item(item, cfg),
                "cClassTrib": trib.get(cfg["classtrib"]) if cfg.get("classtrib") else None,
                "NCM": item.get("NCM"), "cProd": item.get("cProd"),
                "orig": comum.tributo(item, "ICMS").get("orig"),
                "pRedBC": trib.get(cfg["reducao"]) if cfg.get("reducao") else None,
                "aliquota": aliquota_do_item(item, cfg), "cBenef": item.get("cBenef"),
                "uf_origem": item.get("uf_origem"), "uf_destino": item.get("uf_destino"),
                "linhas_do_cfop": {str(n): m for n, m in sorted(falhas.get(item["ref"], {}).items())},
            })
        elif len(ligadas) > 1:
            mais_de_uma.append({"ref": item["ref"], "linhas": ligadas})

    classes = collections.Counter()
    por_sentido = collections.defaultdict(collections.Counter)
    for registro in saida:
        classes[registro["classe"]] += 1
        por_sentido[registro["classe"]][registro["sentido"]] += 1
    grupos_sem_linha = {}
    for s in sem_linha:
        chave = (s["sentido"] or "", s["CFOP"] or "", s["CST"] or "", s["cClassTrib"] or "",
                 s["cBenef"] or "", comum.num(s["pRedBC"]) or "", s["aliquota"] or "")
        grupo = grupos_sem_linha.setdefault(chave, {"itens": 0, "ncms": set(), "exemplos": []})
        grupo["itens"] += 1
        grupo["ncms"].add(s["NCM"])
        if len(grupo["exemplos"]) < MAX_EXEMPLOS:
            grupo["exemplos"].append(s["ref"])
    divergentes = [
        {"linha": r["linha"], "cfop": r["cfop"], "cst": r["cst"], "esperada": r["aliquota"]["esperada"],
         "iguais": r["aliquota"]["iguais"], "diferentes": r["aliquota"]["diferentes"],
         "observadas": r["aliquota"]["observadas"]}
        for r in saida if r["aliquota"]["diferentes"]]
    resumo = {
        "tributo": tributo,
        "leitura": "estrita" if estrita else "ampla",
        "linhas": len(saida),
        "cfops_distintos": len({l["cfop"] for l in linhas}),
        "por_classe": {c: {"total": classes.get(c, 0), **dict(sorted(por_sentido[c].items()))} for c in CLASSES},
        "linhas_com_candidatos": sum(1 for r in saida if r["candidatos"]["itens"]),
        "linhas_sem_item": [r["linha"] for r in saida if r["classe"] == "Sem item compatível no filtro"],
        "linhas_com_validar": [r["linha"] for r in saida if r["colunas_com_validar"]],
        "linhas_por_modo_de_aliquota": dict(sorted(collections.Counter(
            (l["aliquota_modo"] + " / " + l["sentido"]) for l in linhas).items())),
        "itens_de_emissao_propria": len(itens_proprios),
        "itens_com_o_tributo": len(universo),
        "itens_com_linha": len(universo) - len(sem_linha),
        "itens_sem_linha": len(sem_linha),
        "itens_com_mais_de_uma_linha": len(mais_de_uma),
        "sem_linha_por_grupo": [
            {"sentido": g[0], "CFOP": g[1], "CST": g[2], "cClassTrib": g[3], "cBenef": g[4], "pRedBC": g[5],
             "aliquota": g[6], "itens": d["itens"], "ncms": sorted(d["ncms"])[:12],
             "total_de_ncms": len(d["ncms"]), "exemplos": d["exemplos"]}
            for g, d in sorted(grupos_sem_linha.items())],
        "linhas_com_aliquota_divergente": divergentes,
        "linha_com_mais_itens": max(
            ({"linha": r["linha"], "cfop": r["cfop"], "itens": r["candidatos"]["itens"]} for r in saida),
            key=lambda x: x["itens"], default=None),
        "linhas_com_campos_iguais": _linhas_iguais(linhas),
    }
    return saida, vinculos, sem_linha, mais_de_uma, resumo


def comparar_aliquota(linha, observadas):
    """Compara a alíquota da linha com as alíquotas dos itens candidatos.

    Linha com número: iguais são os itens com o mesmo percentual. Linha com zero ou "ZERO": iguais
    são os itens sem a tag ou com zero. Linha que remete a outra tabela não é comparada aqui.
    """
    total = sum(observadas.values())
    numero = linha.get("aliquota_numero")
    modo = comum.chave_texto(linha.get("aliquota_modo"))
    resultado = {"esperada": None, "comparada": False, "iguais": 0, "diferentes": 0,
                 "observadas": dict(sorted(observadas.items()))}
    if numero is not None and numero != 0:
        esperada = comum.num(comum.arredondar(numero, QUATRO_CASAS))
        resultado.update(esperada=esperada, comparada=True, iguais=observadas.get(esperada, 0))
    elif numero is not None or modo == "ZERO":
        resultado.update(esperada="0", comparada=True,
                         iguais=observadas.get("0", 0) + observadas.get("ausente", 0))
    else:
        resultado["esperada"] = linha.get("aliquota_modo") or None
    if resultado["comparada"]:
        resultado["diferentes"] = total - resultado["iguais"]
    return resultado


def _linhas_iguais(linhas):
    """Linhas do mesmo sentido e CFOP com CST, redução e perfis idênticos: possíveis duplicatas."""
    grupos = collections.defaultdict(list)
    for l in linhas:
        assinatura = (l["sentido"], l["cfop"], l["cst"], comum.num(l["reducao"]), l["uf_texto"],
                      l["participante"]["texto"], l["produto"]["texto"])
        grupos[assinatura].append(l["linha"])
    return sorted(g for g in grupos.values() if len(g) > 1)


# ------------------------------------------ 3. piloto e memória de cálculo

def memoria_de_calculo(item):
    """Recalcula a base do ICMS com e sem IPI. None quando faltam base, alíquota ou imposto."""
    icms = comum.tributo(item, "ICMS")
    vbc, aliquota, vicms = (comum.dec(icms.get(t)) for t in ("vBC", "pICMS", "vICMS"))
    if vbc is None or aliquota is None or vicms is None:
        return None
    zero = Decimal(0)
    subtotal = sum((comum.dec(item.get(t)) or zero) for t in ("vProd", "vFrete", "vSeg", "vOutro")) \
        - (comum.dec(item.get("vDesc")) or zero)
    fator = 1 - (comum.dec(icms.get("pRedBC")) or zero) / 100
    vipi = comum.dec(comum.tributo(item, "IPI").get("vIPI")) or zero
    base_sem = comum.arredondar(subtotal * fator)
    base_com = comum.arredondar((subtotal + vipi) * fator)
    icms_calculado = comum.arredondar(vbc * aliquota / 100)
    if base_com == vbc and base_sem == vbc:
        resultado = "AMBAS"
    elif base_com == vbc:
        resultado = "SO_COM_IPI"
    elif base_sem == vbc:
        resultado = "SO_SEM_IPI"
    else:
        resultado = "NENHUMA"
    return {
        "subtotal": str(subtotal), "vIPI": str(vipi), "base_sem_ipi": str(base_sem),
        "base_com_ipi": str(base_com), "vBC": str(vbc), "resultado": resultado,
        "icms_calculado": str(icms_calculado), "vICMS": str(vicms), "icms_confere": icms_calculado == vicms,
    }


def conferir_piloto(itens, vinculos, cfop, uf_origem, uf_destino):
    presenca = collections.Counter()
    selecionados = []
    for item in itens:
        if item.get("CFOP") != cfop:
            continue
        no_piloto = (item.get("grupo") == "PROPRIA_SAIDA" and item.get("uf_origem") == uf_origem
                     and item.get("uf_destino") == uf_destino)
        presenca["piloto" if no_piloto else item.get("grupo", "") + " / " + item.get("sentido", "")] += 1
        if no_piloto:
            selecionados.append(item)

    registros = []
    por_grupo = collections.Counter()
    aliquotas = collections.defaultdict(collections.Counter)
    csts_por_produto = collections.defaultdict(collections.Counter)
    memoria_por_cst = collections.defaultdict(collections.Counter)
    memoria_por_indicador = collections.defaultdict(collections.Counter)
    imposto = collections.Counter()
    documentos = set()
    for item in selecionados:
        icms = comum.tributo(item, "ICMS")
        ligadas = vinculos.get(item["ref"], [])
        memoria = memoria_de_calculo(item) if icms.get("CST") in ("00", "20") else None
        documentos.add(item.get("chave"))
        chave_grupo = (",".join(str(n) for n in ligadas) or "sem linha", icms.get("CST") or "",
                       item.get("cBenef") or "", comum.num(icms.get("pRedBC")) or "")
        por_grupo[chave_grupo] += 1
        aliquotas[icms.get("CST") or ""][comum.num(icms.get("pICMS")) or "ausente"] += 1
        csts_por_produto[(item.get("cProd"), item.get("NCM"), icms.get("orig"))][icms.get("CST") or ""] += 1
        indicadores = "indFinal %s / indIEDest %s" % (item.get("indFinal"), (item.get("dest") or {}).get("indIEDest"))
        if memoria:
            memoria_por_cst[memoria["resultado"]][icms.get("CST")] += 1
            memoria_por_indicador[memoria["resultado"]][indicadores] += 1
            imposto["confere" if memoria["icms_confere"] else "nao_confere"] += 1
        registros.append({
            "ref": item["ref"], "data": item.get("data"), "cProd": item.get("cProd"), "NCM": item.get("NCM"),
            "orig": icms.get("orig"), "CST": icms.get("CST"), "cBenef": item.get("cBenef"),
            "pRedBC": icms.get("pRedBC"), "pICMS": icms.get("pICMS"), "indFinal": item.get("indFinal"),
            "indIEDest": (item.get("dest") or {}).get("indIEDest"), "linhas": ligadas, "memoria": memoria,
        })

    mais_de_um_cst = {g: c for g, c in csts_por_produto.items() if len(c) > 1}
    resumo = {
        "recorte": {"cfop": cfop, "uf_origem": uf_origem, "uf_destino": uf_destino,
                    "criterio": "NF-e de emissão própria, saída"},
        "itens_com_o_cfop_no_lote": sum(presenca.values()),
        "fora_do_recorte": {k: v for k, v in sorted(presenca.items()) if k != "piloto"},
        "documentos": len(documentos),
        "itens": len(selecionados),
        "por_linha_cst_beneficio_reducao": [
            {"linhas": g[0], "CST": g[1], "cBenef": g[2], "pRedBC": g[3], "itens": n}
            for g, n in sorted(por_grupo.items())],
        "aliquotas_por_cst": {c: dict(sorted(a.items())) for c, a in sorted(aliquotas.items())},
        "grupos_produto_ncm_origem": len(csts_por_produto),
        "grupos_com_mais_de_um_cst": len(mais_de_um_cst),
        "itens_em_grupos_com_mais_de_um_cst": sum(sum(c.values()) for c in mais_de_um_cst.values()),
        "memoria": {
            "itens_testados": sum(imposto.values()),
            "imposto": dict(sorted(imposto.items())),
            "base_por_cst": {r: dict(sorted(c.items())) for r, c in sorted(memoria_por_cst.items())},
            "base_por_indicador": {r: dict(sorted(c.items())) for r, c in sorted(memoria_por_indicador.items())},
        },
    }
    return registros, resumo


# -------------------------------------------------------------- principal

def executar(pasta_execucao, pasta_planilha=None, piloto="5102:SP:SP"):
    pasta_planilha = pasta_planilha or os.path.join(pasta_execucao, "planilha")
    destino = os.path.join(pasta_execucao, "conferencia")
    itens = list(comum.ler_itens(pasta_execucao))
    jornada = comum.ler_registros(pasta_planilha, "jornada.json")
    regras = comum.ler_registros(pasta_planilha, "regras_ncm.json")

    linhas_ncm, extras, resumo_ncm = reconstruir_ncm(itens, regras_ncm_do_tributo(regras))
    comum.gravar_json(os.path.join(destino, "ncm.json"), linhas_ncm)
    comum.gravar_json(os.path.join(destino, "extras.json"), extras)

    proprios = [i for i in itens if i.get("grupo") in PROPRIAS]
    linhas_jornada = montar_linhas_jornada(jornada)
    triagem, vinculos, sem_linha, mais_de_uma, resumo_jornada = triar_jornada(proprios, linhas_jornada)
    triagem_e, vinculos_e, sem_linha_e, mais_de_uma_e, resumo_e = triar_jornada(
        proprios, linhas_jornada, estrita=True)
    for ampla, estrita in zip(triagem, triagem_e):
        ampla["leitura_estrita"] = {"classe": estrita["classe"], "candidatos": estrita["candidatos"],
                                    "motivos_de_nao_casar": estrita["motivos_de_nao_casar"]}
    resumo_jornada["leitura_estrita"] = {
        chave: resumo_e[chave] for chave in (
            "por_classe", "linhas_com_candidatos", "linhas_sem_item", "itens_com_linha", "itens_sem_linha",
            "itens_com_mais_de_uma_linha", "sem_linha_por_grupo")}
    comum.gravar_json(os.path.join(destino, "jornada.json"), triagem)
    comum.gravar_jsonl(os.path.join(destino, "vinculos.jsonl"),
                       ({"ref": i["ref"], "linhas": vinculos.get(i["ref"], []),
                         "linhas_leitura_estrita": vinculos_e.get(i["ref"], [])} for i in proprios))
    comum.gravar_json(os.path.join(destino, "sem_linha.json"),
                      {"sem_linha": sem_linha, "mais_de_uma_linha": mais_de_uma,
                       "sem_linha_leitura_estrita": sem_linha_e, "mais_de_uma_linha_leitura_estrita": mais_de_uma_e})

    cfop, uf_origem, uf_destino = piloto.split(":")
    registros_piloto, resumo_piloto = conferir_piloto(itens, vinculos, cfop, uf_origem, uf_destino)
    comum.gravar_jsonl(os.path.join(destino, "piloto.jsonl"), registros_piloto)

    tributos_jornada = collections.Counter(r.texto("TRIBUTO") for r in jornada)
    por_tributo, resumo_tributos = {}, {}
    for tributo, _ in tributos_jornada.most_common():
        linhas_t = montar_linhas_jornada(jornada, tributo)
        if tributo not in TRIBUTOS:
            resumo_tributos[tributo] = {"tributo": tributo, "linhas": len(linhas_t), "classe": SEM_LEITURA,
                                        "numeros_das_linhas": [l["linha"] for l in linhas_t]}
            continue
        ampla = triar_jornada(proprios, linhas_t, tributo)
        estrita = triar_jornada(proprios, linhas_t, tributo, estrita=True)
        for a, e in zip(ampla[0], estrita[0]):
            a["leitura_estrita"] = {"classe": e["classe"], "candidatos": e["candidatos"],
                                    "motivos_de_nao_casar": e["motivos_de_nao_casar"]}
        resumo_t = ampla[4]
        resumo_t["leitura_estrita"] = {chave: estrita[4][chave] for chave in (
            "por_classe", "linhas_com_candidatos", "itens_com_linha", "itens_sem_linha",
            "itens_com_mais_de_uma_linha")}
        por_tributo[tributo] = {"linhas": ampla[0], "vinculos": dict(ampla[1]),
                                "universo": {i["ref"] for i in proprios if tem_tributo(i, TRIBUTOS[tributo])}}
        resumo_tributos[tributo] = resumo_t
    comum.gravar_json(os.path.join(destino, "tributos.json"),
                      {t: d["linhas"] for t, d in por_tributo.items()})
    comum.gravar_jsonl(os.path.join(destino, "vinculos_tributos.jsonl"), (
        {"ref": i["ref"], "linhas": {t: d["vinculos"].get(i["ref"], []) for t, d in por_tributo.items()
                                     if i["ref"] in d["universo"]}} for i in proprios))
    tributos_ncm = collections.Counter(r.texto("TRIBUTO") for r in regras)
    comparacao = {
        "planilha": {
            "jornada_registros": len(jornada),
            "jornada_por_tributo": dict(sorted(tributos_jornada.items())),
            "regras_ncm_registros": len(regras),
            "regras_ncm_por_tributo": dict(sorted(tributos_ncm.items())),
        },
        "lote": {"itens": len(itens), "itens_de_emissao_propria": len(proprios)},
        "ncm": resumo_ncm,
        "jornada": resumo_jornada,
        "piloto": resumo_piloto,
        "tributos": resumo_tributos,
    }
    comum.gravar_json(os.path.join(destino, "comparacao.json"), comparacao)
    return comparacao


def main(argv=None):
    parser = argparse.ArgumentParser(description="Confere o lote extraído contra a planilha de mapeamento.")
    parser.add_argument("pasta_execucao")
    parser.add_argument("--planilha", help="pasta com jornada.json e regras_ncm.json")
    parser.add_argument("--piloto", default="5102:SP:SP", help="CFOP:UF_ORIGEM:UF_DESTINO do recorte piloto")
    args = parser.parse_args(argv)
    comparacao = executar(args.pasta_execucao, args.planilha, args.piloto)
    ncm, jornada, piloto = comparacao["ncm"], comparacao["jornada"], comparacao["piloto"]
    print("Regras por NCM: %d de %d linhas com evidência; recorte igual à planilha: %s; extras: %d" % (
        ncm["linhas_com_evidencia"], ncm["linhas_da_planilha"], ncm["recorte_igual_a_planilha"],
        ncm["extras"]["combinacoes"]))
    print("Jornada: %d de %d linhas com candidatos; itens próprios sem linha: %d na leitura ampla, %d na estrita" % (
        jornada["linhas_com_candidatos"], jornada["linhas"], jornada["itens_sem_linha"],
        jornada["leitura_estrita"]["itens_sem_linha"]))
    print("Piloto %s: %d itens em %d documentos" % (args.piloto, piloto["itens"], piloto["documentos"]))
    for tributo, r in comparacao["tributos"].items():
        if "classe" in r:
            print("%-14s %3d linhas: %s" % (tributo, r["linhas"], r["classe"]))
        else:
            print("%-14s %3d linhas, %d com candidatos; itens com o tributo %d, sem linha %d" % (
                tributo, r["linhas"], r["linhas_com_candidatos"], r["itens_com_o_tributo"], r["itens_sem_linha"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Gera a planilha de mapeamento (Jornada Unificada e Regras por NCM) a partir do lote extraído.

Uso, a partir da raiz do repositório:

    python3 -I motor/gerar.py <pasta-execucao>
        [--modelo "docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx"]
        [--parametros <arq>]      padrão: <pasta-execucao>/parametros.json, se existir
        [--saida <pasta>]         padrão: <pasta-execucao>/geracao
        [--substituir] [--sem-difal]

Lê itens.jsonl (dois passes em streaming), inventario.json e resumo.json da pasta de execução
e o modelo da planilha, só para leitura. Grava em <saida>/: a planilha preenchida, linhas.json,
estado.jsonl, pendencias.tsv, perfis.json, candidatos_terceiros.json e resumo.json.

Cada célula tem estado Observado (O), Sugerido (S) ou Pendente Fiscal (P). Célula pendente fica
vazia e a pergunta vai para estado.jsonl e pendencias.tsv. A gravação do .xlsx é feita só por
motor/xlsx.py. Códigos de saída: 0 ok; 2 uso; 3 modelo alterado; 4 sobreposição ou verificação
que falhou (o .xlsx não é gravado); 5 modelo com assinatura inesperada.

Com --substituir só se apaga uma saída que seja geração anterior deste gerador (os arquivos acima e
resumo.json com versao_gerador gerar/…); a saída nunca pode ser nem conter a pasta de execução.

O método está em conhecimento/50-metodo. Nenhum dado de cliente neste arquivo.
"""

import argparse
import collections
import hashlib
import itertools
import json
import os
import re
import shutil
import sys
import tempfile
from decimal import Decimal

MOTOR = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(MOTOR)
sys.path.insert(0, MOTOR)

import comum  # noqa: E402
import conferir  # noqa: E402
import mapa  # noqa: E402
import planilha  # noqa: E402

try:
    import xlsx  # noqa: E402
except ModuleNotFoundError as _erro:
    if _erro.name != "xlsx":
        raise
    xlsx = None

VERSAO = "gerar/2"
MODELO_PADRAO = os.path.join(RAIZ, "docs", "(Cliente) - Mapeamento Configurador de Tributos.xlsx")
PASTA_DOCS = os.path.join(RAIZ, "docs")
AUTOR = "motor/gerar.py"

OK, USO, MODELO_ALTERADO, VERIFICACAO, ASSINATURA = 0, 2, 3, 4, 5

PROPRIOS = ("PROPRIA_SAIDA", "NFCE_SAIDA", "PROPRIA_ENTRADA")
DE_TERCEIROS = ("TERCEIROS", "NFCE_TERCEIROS")
ORDEM_TRIBUTOS = ("ICMS", "ICMS SIMP.NAC", "ICMSST", "IPI", "PIS", "COF", "CBSFED", "IBSEST", "IBSMUN",
                  "CBSREG", "IBSERG", "IBSMRG", "II", "DIFAL", "FCPCMP")
SO_COM_DIFAL = ("DIFAL", "FCPCMP")
# Tributos da aba Regras por NCM, na ordem da aba: (código de tbListaTributo, grupo do XML, tag da alíquota).
# FECPIC é o FCP do ICMS próprio, FCPST o FCP da substituição e FCPCMP o FCP do diferencial (UF de destino).
# O II não traz alíquota no XML: a linha existe quando há vII positivo.
TRIBUTOS_NCM = (("ICMS", "ICMS", "pICMS"), ("ICMSST", "ICMS", "pICMSST"), ("FECPIC", "ICMS", "pFCP"),
                ("FCPST", "ICMS", "pFCPST"), ("IPI", "IPI", "pIPI"), ("II", "II", None),
                ("DIFAL", "ICMSUFDest", "pICMSUFDest"), ("FCPCMP", "ICMSUFDest", "pFCPUFDest"))
ORDEM_TRIBUTOS_NCM = tuple(t for t, _, _ in TRIBUTOS_NCM)
GRUPOS_IBSCBS = {"CBSFED": "gCBS", "IBSEST": "gIBSUF", "IBSMUN": "gIBSMun"}
REGULARES = ("CBSREG", "IBSERG", "IBSMRG")
ALIQUOTA_POR_NCM = ("ICMS", "ICMSST", "IPI", "DIFAL", "FCPCMP")
SENTIDO = {"ENTRADA": "ENTRADA", "SAIDA": "SAÍDA"}

STATUS_PADRAO = "Aguardando Validação Fiscal"
STATUS_NCM = "Regra Criada, Pendente Validação"          # status inicial das linhas da aba Regras por NCM
VALIDAR_NCM = "VALIDAR REGRA POR NCM E CONDIÇÕES DA OPERAÇÃO."
VALIDAR_CONFLITO = "VALIDAR: MESMO CENÁRIO COM ALÍQUOTA, MVA OU PAUTA DIFERENTE."
STATUS_PROIBIDO = "Regra Aprovada Fiscalmente"
LIMITE_AU = 32000           # em unidades UTF-16, como o Excel conta
LIMITE_CELULA = 32767       # limite de caracteres de uma célula no Excel
SEM_TRIBUTO = ("SEM_TRIBUTO",)
PAUTA = {"PIS": "vAliqProd", "COF": "vAliqProd", "IPI": "vUnid"}
ARQUIVOS_DA_SAIDA = ("linhas.json", "estado.jsonl", "pendencias.tsv", "perfis.json", "candidatos_terceiros.json",
                     "resumo.json")
SUFIXO_XLSX = " - Mapeamento Configurador de Tributos.xlsx"
MAX_EXEMPLOS = conferir.MAX_EXEMPLOS
SEM_DEST = "SEM_DEST"

ICMS_COM_IPI = "(MERCADORIA + FRETE + SEGURO + DESPESAS + VAL:IPI ) - ( DESCONTO )"
ST_COM_IPI = "((MERCADORIA + FRETE + SEGURO + DESPESAS + VAL:IPI) - DESCONTO) * I:MVA"
ST_SEM_IPI = "((MERCADORIA + FRETE + SEGURO + DESPESAS) - DESCONTO) * I:MVA"
IBSCBS = ("( O:VAL_MERCADORIA + O:FRETE + O:SEGURO + O:DESPESAS + O:VAL_II ) - ( O:DESCONTO  + O:VAL_PS2 + "
          "O:VAL_CF2 + O:VAL_ICMS + O:VAL_DIFAL + O:VAL_FECP + O:VAL_FCPDIF + O:VAL_ISS + O:VAL_CPRB )")
MEMORIA_PADRAO = "(Base * Alíquota)"

ICMS_TRIBUTADO = ("00", "10", "20", "70")
ICMS_SEM_BASE = ("40", "41", "50")
IPI_SEM_BASE = ("02", "03", "04", "05", "52", "53", "54", "55")
PISCOFINS_SEM_BASE = ("04", "05", "06", "07", "08", "09")
PREFIXO_AE = {"ICMS": "IC", "ICMS SIMP.NAC": "IC", "ICMSST": "IC", "IPI": "IP", "PIS": "PI", "COF": "CF",
              "II": "II"}
NOME_AE = {"IC": "ICMS", "IP": "IPI", "PI": "PIS", "CF": "COFINS", "II": "IMPORTAÇÃO"}
_ITEM_AE = re.compile(r"^([A-Z]{2})\d{4}\s*-\s*\S+\s*\|\s*(CST|CSOSN)\s*(\d+)\s*$")

COLUNAS_JORNADA = [planilha.numero_para_coluna(n) for n in range(2, 48)]          # B..AU
COLUNAS_NCM = [planilha.numero_para_coluna(n) for n in range(1, 13)]              # A..L
GLOBAIS_JORNADA = ["C", "M"] + [planilha.numero_para_coluna(n) for n in range(15, 31)] + ["AF", "AQ"]
GLOBAIS_NCM = ["H", "I"]
PRIMEIRA = {"jornada": 6, "regras_ncm": 5}
NAO_NUMERO = ("B", "C", "AK", "AL", "AM", "AT")
# Colunas de descrição: o texto vem de fora (tabela do CFOP, xProd) e a DESCRIÇÃO da aba NCM leva a marca
# VALIDAR do método. As proibições de "VALIDAR" e "EXCETO" não valem para elas.
TEXTO_LIVRE = (("jornada", "G"), ("regras_ncm", "D"))

PERGUNTA = {
    "G2": "Tag de alíquota ausente no XML: ausência não é zero (G2). Confirmar se a regra é de alíquota zero.",
    "C1": "C1: a base do XML inclui o IPI. Confirmar o operando (VAL:<código da regra de IPI>; 'IPI' é código "
          "recusado em F2B_REGRA) e se o IPI integra a base para todos os participantes deste perfil.",
    "R13": "Base ZERO exige O:ZERO na fórmula; sem fórmula própria de isento/outros a coluna do livro sai "
           "zero (R13).",
    "R17": "Diferimento no XML: CJ2_PERDIF > 0 insere I:PERC_DIFERIMENTO na fórmula de valor (R17). "
           "Informar a memória de cálculo.",
    "R18": "Redução de base: definir a incidência da parcela reduzida (CJ2_IREDBS); vazio vira Outros (R18).",
    "R20": "CST de devolução: vazio vira devolução sem CST (R20). Informar o CST de devolução.",
    "PAUTA": "Tributação por unidade (pauta) no XML: informar a regra de alíquota por unidade (CIU tipo 2, "
             "PAUTA) e o valor; não é alíquota zero.",
    "DEVOLUCAO": "Linha de devolução (finNFe 4): a regra só atua em devolução lançada sem item de origem. "
                 "Com vínculo à nota original, o motor carrega os tributos da nota original e a linha é "
                 "desnecessária (vale o CST e a incidência de devolução da regra original); nota original "
                 "anterior à reforma exige a regra IBS/CBS 410/410031. A devolução é lançada com vínculo?",
}
# Pontos do XML que se repetiram nos projetos e que o Fiscal precisa ver (tipo PONTO_DO_LOTE): código -> pergunta.
PONTOS_DO_LOTE = {
    "CST_SAIDA_NA_ENTRADA": "Nota de entrada de emissão própria com CST de saída (IPI 50 a 99; PIS e COFINS 01 a 49). "
                            "Qual CST de entrada vale?",
    "CREDITO_COM_ALIQUOTA_CUMULATIVA": "PIS ou COFINS com CST de crédito (50 a 66) e alíquota do regime cumulativo "
                                       "(0,65% ou 3%). Qual CST e qual alíquota valem?",
    "CST_00_COM_ICMS_MENOR": "ICMS CST 00 com imposto menor que a alíquota sobre o valor da operação, sem redução de base "
                             "no XML. Há redução ou desconto, com outro CST?",
    "COFINS_IMPORTACAO_DUAS_ALIQUOTAS": "Importação (CFOP 3xxx) da mesma NCM com mais de uma alíquota de COFINS. Qual vale?",
    "IE_COMO_NAO_CONTRIBUINTE": "Destinatário com inscrição estadual marcado como não contribuinte (indIEDest 9). O cadastro "
                                "do cliente está certo? Muda DIFAL e FCP.",
    "SUSPENSAO_COM_ICMS": "As informações complementares citam suspensão do ICMS, mas o XML traz o imposto destacado. "
                          "A operação é suspensa ou tributada?",
    "SEM_GRUPO_IBSCBS": "Nota de 2026 em diante, de emitente do regime normal, sem o grupo de IBS e CBS. "
                        "Há dispensa ou o grupo faltou na emissão?",
}
CRITERIOS = [
    "Operação = (tributo, sentido, CFOP); o percurso não entra: o perfil de UF sai da cobertura dos pares.",
    "Tratamento T por tributo: CST/CSOSN, modo ou valor da alíquota, reduções e diferimento (seção 4.2).",
    "Um tratamento na operação: uma linha com produtos e participantes ALL.",
    "Mais de um tratamento: uma linha por tratamento com a lista dos produtos exclusivos dele.",
    "Produto com dois ou mais tratamentos na mesma operação não entra em linha: pendência PERFIL_INSEPARAVEL.",
    "Tratamentos diferentes nunca se fundem; cBenef, hipótese de base e indicadores ficam na evidência.",
    "Itens de terceiros não geram linha: vão para candidatos_terceiros.json.",
    "Item próprio sem o tributo na operação conta como tratamento SEM_TRIBUTO: não gera linha, impede o ALL e "
    "manda para PERFIL_INSEPARAVEL o produto que aparece com e sem o tributo.",
]


class ErroGerador(Exception):
    def __init__(self, codigo, mensagem):
        super().__init__(mensagem)
        self.codigo = codigo


class ErroSobreposicao(Exception):
    def __init__(self, pares):
        super().__init__("%d par(es) de linhas sobrepostos" % len(pares))
        self.pares = pares


# ------------------------------------------------------------- propostas

class Proposta:
    """Valor proposto para uma célula, com estado, origem e pergunta."""

    __slots__ = ("valor", "tipo", "estado", "origem", "regra", "justificativa", "pergunta", "sugestao",
                 "pendencia", "observados", "alerta")

    def __init__(self, valor=None, estado="P", origem="método", regra="", justificativa=None, pergunta=None,
                 sugestao=None, pendencia="CAMPO_FISCAL", observados=None, alerta=None, tipo=None):
        self.valor = valor
        if tipo is None:
            tipo = "vazio" if valor is None else ("texto" if isinstance(valor, str) else "número")
        self.tipo = tipo
        self.estado, self.origem, self.regra = estado, origem, regra
        self.justificativa, self.pergunta, self.sugestao = justificativa, pergunta, sugestao
        self.pendencia, self.observados, self.alerta = pendencia, observados, alerta

    def __repr__(self):
        return "Proposta(%r, %s, %s)" % (self.valor, self.estado, self.regra)


def observado(valor, regra, **extra):
    extra.setdefault("origem", "xml")
    return Proposta(valor, "O", regra=regra, **extra)


def sugerido(valor, regra, **extra):
    return Proposta(valor, "S", regra=regra, **extra)


def pendente(regra, pergunta, **extra):
    return Proposta(None, "P", regra=regra, pergunta=pergunta, **extra)


def modo(valor):
    """POSITIVO, ZERO ou AUSENTE (ausência não é zero)."""
    d = comum.dec(valor)
    if d is None:
        return "AUSENTE"
    return "POSITIVO" if d > 0 else "ZERO"


def _pauta(trib, tributo):
    """'UNIDADE:<valor unitário>' quando o tributo vem por unidade (vAliqProd ou vUnid), senão None."""
    valor = comum.num(trib.get(PAUTA.get(tributo, "")))
    return None if valor is None else "UNIDADE:" + valor


def _eh_pauta(parte):
    return isinstance(parte, str) and parte.startswith("UNIDADE:")


def _positivo(texto):
    d = comum.dec(texto) if texto not in (None, "ausente") else None
    return d is not None and d > 0


def _fracao(texto):
    return Decimal(comum.num(texto)) / 100


def _inteiro(texto):
    return int(texto) if str(texto or "").isdigit() else 0


def unidades_utf16(texto):
    """Tamanho do texto como o Excel conta: unidades UTF-16."""
    return len(str(texto).encode("utf-16-le")) // 2


def _ordem_cprod(c):
    return (len(c), c)


def _sha1(objeto):
    return hashlib.sha1(json.dumps(objeto, sort_keys=True).encode("utf-8")).hexdigest()[:10]


# ----------------------------------------------------------------- modelo

class Modelo:
    def __init__(self, caminho, sha256, saidas):
        self.caminho, self.sha256 = caminho, sha256
        self.listas = {t["nome"]: list(t["valores"]) for t in saidas["listas.json"].get("tabelas", [])}
        self.csts = []
        for reg in saidas["csts.json"].get("registros", []):
            col = reg["colunas"]
            self.csts.append((str(col.get("C", {}).get("valor") or ""), col.get("D", {}).get("valor")))
        self.cabecalhos = {}
        for papel in ("jornada", "regras_ncm"):
            self.cabecalhos[papel] = {c["letra"]: c["cabecalho"] for c in saidas[papel + ".json"].get("colunas", [])}
        self.validadas = {"jornada": {}, "regras_ncm": {}}
        for aba in saidas["layout.json"]["abas"]:
            if aba.get("papel") not in self.validadas:
                continue
            for val in aba.get("validacoes", []):
                origem = val.get("origem") or {}
                if origem.get("tipo") != "tabela":
                    continue
                for trecho in val["intervalo"].split():
                    ref = planilha.separar_ref(trecho.split(":")[0])
                    if ref and ref[1] == PRIMEIRA[aba["papel"]]:
                        self.validadas[aba["papel"]][ref[0]] = origem["tabela"]

    def item(self, lista, prefixo):
        for valor in self.listas.get(lista, []):
            if isinstance(valor, str) and valor.startswith(prefixo):
                return valor
        raise ErroGerador(ASSINATURA, "o modelo não tem o item '%s…' em %s" % (prefixo, lista))


LISTAS_EXIGIDAS = ("tbListaStatus", "tbListaEntradaSaida", "tbListaTributo", "tbListaBaseCalculo",
                   "tbListaRegraAliquota", "tbListaIncidencia", "tbListaTotalNota", "tbListaIncParcRed",
                   "tbListaRegraEscrituracao", "tbListaOrigemDestino", "tbListaPerfilParticipante",
                   "tbListaPerfilProduto")


def carregar_modelo(caminho, assinatura=True):
    """Lê o modelo só para leitura, confere a assinatura e devolve listas, csts e cabeçalhos."""
    with open(caminho, "rb") as arq:
        dados = arq.read()
    if assinatura:
        modulo = _xlsx()
        try:
            modulo.assinatura_do_modelo(dados)
        except modulo.ErroModelo as erro:
            raise ErroGerador(ASSINATURA, "modelo com assinatura inesperada: %s" % erro)
    try:
        saidas = planilha.montar_saidas(caminho)
    except Exception as erro:  # noqa: BLE001 - qualquer falha de leitura é assinatura inesperada
        raise ErroGerador(ASSINATURA, "modelo ilegível: %s" % erro)
    modelo = Modelo(caminho, hashlib.sha256(dados).hexdigest(), saidas)
    faltam = [nome for nome in LISTAS_EXIGIDAS if not modelo.listas.get(nome)]
    if faltam:
        raise ErroGerador(ASSINATURA, "modelo sem as listas: " + ", ".join(faltam))
    return modelo


def _xlsx():
    if xlsx is None:
        raise ErroGerador(USO, "motor/xlsx.py não está disponível")
    return xlsx


def sha256_arquivo(caminho):
    with open(caminho, "rb") as arq:
        return hashlib.sha256(arq.read()).hexdigest()


# -------------------------------------------------------------- parâmetros

CHAVES_PARAMETROS = ("cliente", "filiais", "status_inicial", "descricoes_cfop", "descricoes_ncm")


def ler_parametros(caminho=None):
    """Parâmetros opcionais: cliente, filiais {cnpj: código}, status_inicial e descrições."""
    params = {"cliente": None, "filiais": {}, "status_inicial": None, "descricoes_cfop": {},
              "descricoes_ncm": {}, "chaves": [], "avisos": []}
    if not caminho:
        return params
    try:
        dados = comum.ler_json(caminho)
    except (OSError, ValueError) as erro:
        raise ErroGerador(USO, "parâmetros ilegíveis (%s): %s" % (caminho, erro))
    if not isinstance(dados, dict):
        raise ErroGerador(USO, "parâmetros devem ser um objeto JSON")
    for chave in sorted(dados):
        if chave not in CHAVES_PARAMETROS:
            params["avisos"].append("chave desconhecida nos parâmetros: %s" % chave)
            continue
        valor = dados[chave]
        if chave in ("cliente", "status_inicial"):
            if valor is not None and not isinstance(valor, str):
                raise ErroGerador(USO, "parâmetro %s deve ser texto" % chave)
        elif not isinstance(valor, dict) or not all(isinstance(v, str) for v in valor.values()):
            raise ErroGerador(USO, "parâmetro %s deve ser um objeto de textos" % chave)
        elif chave.startswith("descricoes_"):
            longas = sorted(k for k, v in valor.items() if unidades_utf16(v.strip()) > LIMITE_CELULA)
            if longas:
                raise ErroGerador(USO, "parâmetro %s com texto acima de %d caracteres (limite da célula): %s" % (
                    chave, LIMITE_CELULA, ", ".join(longas[:5])))
        params[chave] = {str(k): v for k, v in valor.items()} if isinstance(valor, dict) else valor
        params["chaves"].append(chave)
    return params


def _ler_dados(nome):
    """Tabela de motor/dados (código -> descrição). Chave que começa com "_" é nota do arquivo, como a fonte."""
    caminho = os.path.join(MOTOR, "dados", nome)
    if not os.path.exists(caminho):
        return {}
    dados = comum.ler_json(caminho)
    if not isinstance(dados, dict):
        return {}
    return {str(k): v for k, v in dados.items() if isinstance(v, str) and not str(k).startswith("_")}


class Contexto:
    """O que as regras de célula precisam saber além da linha."""

    def __init__(self, modelo, params, cnpj_filial=None, uf_filial=None, periodo=None, sem_difal=False):
        self.modelo, self.params = modelo, params
        self.cnpj_filial, self.uf_filial, self.periodo, self.sem_difal = cnpj_filial, uf_filial, periodo, sem_difal
        status = params.get("status_inicial")
        self.status_do_parametro = bool(status)
        self.status = status or STATUS_PADRAO
        if self.status not in modelo.listas["tbListaStatus"] or self.status == STATUS_PROIBIDO:
            raise ErroGerador(USO, "status_inicial fora da lista ou aprovado: %r" % self.status)
        self.status_ncm = status or STATUS_NCM
        if self.status_ncm not in modelo.listas["tbListaStatus"]:
            raise ErroGerador(USO, "o modelo não tem o status %r em tbListaStatus" % self.status_ncm)
        self.filiais = params.get("filiais") or {}
        self.cfop = dict(_ler_dados("cfop.json"), **(params.get("descricoes_cfop") or {}))
        self.ncm = dict(_ler_dados("ncm.json"), **(params.get("descricoes_ncm") or {}))
        self.origem_cfop = {k: ("parâmetro" if k in (params.get("descricoes_cfop") or {}) else "método")
                            for k in self.cfop}
        self.origem_ncm = {k: ("parâmetro" if k in (params.get("descricoes_ncm") or {}) else "método")
                           for k in self.ncm}

    def tributos_ativos(self):
        return [t for t in ORDEM_TRIBUTOS if not (self.sem_difal and t in SO_COM_DIFAL)]


def tributos_ativos(sem_difal=False):
    return [t for t in ORDEM_TRIBUTOS if not (sem_difal and t in SO_COM_DIFAL)]


# ------------------------------------------------------------ acumulador

def tratamento(item, tributo, cfg=None):
    """Tratamento T do item no tributo (seção 4.2)."""
    cfg = cfg or conferir.TRIBUTOS[tributo]
    trib = comum.tributo(item, cfg["grupo"])
    cst = conferir.cst_do_item(item, cfg)
    if tributo == "ICMS":
        return (cst, modo(trib.get("pICMS")), comum.num(trib.get("pRedBC")), comum.num(trib.get("pDif")))
    if tributo == "ICMS SIMP.NAC":
        return (cst, modo(trib.get("pCredSN")))
    if tributo == "ICMSST":
        return (cst, modo(trib.get("pICMSST")), comum.num(trib.get("pRedBCST")))
    if tributo == "IPI":
        m = modo(trib.get("pIPI"))
        return (cst, _pauta(trib, tributo) or m) if m == "AUSENTE" else (cst, m)
    if tributo in ("PIS", "COF"):
        aliquota = conferir.aliquota_do_item(item, cfg)
        return (cst, _pauta(trib, tributo) or aliquota) if aliquota == "ausente" else (cst, aliquota)
    if tributo in GRUPOS_IBSCBS:
        g = GRUPOS_IBSCBS[tributo]
        return (cst, trib.get(cfg["classtrib"]), conferir.aliquota_do_item(item, cfg),
                comum.num(trib.get(g + ".gRed.pRedAliq")), comum.num(trib.get(g + ".gDif.pDif")))
    if tributo in REGULARES:
        return (cst, trib.get(cfg["classtrib"]), conferir.aliquota_do_item(item, cfg))
    if tributo == "II":
        return ()
    return (modo(trib.get(cfg["aliquota"])),)


def tributos_do_item(item, ativos):
    """Tributos da Jornada que o item traz, com a situação tributária quando o tributo tem CST."""
    for tributo in ativos:
        cfg = conferir.TRIBUTOS[tributo]
        if conferir.tem_tributo(item, cfg) and (not cfg.get("cst") or conferir.cst_do_item(item, cfg) is not None):
            yield tributo, cfg


def participante(item):
    dest = item.get("dest") or {}
    return dest.get("CNPJ") or dest.get("CPF") or dest.get("idEstrangeiro") or SEM_DEST


def par_do_item(item, uf_filial):
    """Par de UF normalizado. NFC-e sem UF de destino usa a UF da filial nos dois lados."""
    if item.get("mod") == "65" and not item.get("uf_destino"):
        return (uf_filial, uf_filial), True
    return (item.get("uf_origem"), item.get("uf_destino")), False


def _subtotal(item):
    zero = Decimal(0)
    return sum((comum.dec(item.get(t)) or zero) for t in ("vProd", "vFrete", "vSeg", "vOutro")) \
        - (comum.dec(item.get("vDesc")) or zero)


def _base_zerada(valor):
    d = comum.dec(valor)
    return "VBC:ZERO" if d is None or d == 0 else "VBC:POS"


def _testes(item, tributo, T):
    """Hipóteses de base testadas no item, como chaves de contagem."""
    if tributo == "ICMS":
        if T[1] == "POSITIVO":
            memoria = conferir.memoria_de_calculo(item)
            resultado = memoria["resultado"] if memoria else "SEM"
            ind = "indFinal=%s/indIEDest=%s" % (item.get("indFinal"), (item.get("dest") or {}).get("indIEDest"))
            return ["MEM:" + resultado, "IND:%s:%s" % (resultado, ind)]
        return [_base_zerada(comum.tributo(item, "ICMS").get("vBC"))]
    if tributo == "IPI":
        ipi = comum.tributo(item, "IPI")
        if T[1] == "POSITIVO":
            vbc = comum.dec(ipi.get("vBC"))
            igual = vbc is not None and comum.arredondar(vbc) == comum.arredondar(_subtotal(item))
            return ["BC:SUBTOTAL" if igual else "BC:OUTRA"]
        return [_base_zerada(ipi.get("vBC"))]
    if tributo in ("PIS", "COF"):
        trib = comum.tributo(item, "PIS" if tributo == "PIS" else "COFINS")
        if _positivo(T[1]):
            vbc = comum.dec(trib.get("vBC"))
            if vbc is None:
                return ["PC:-"]
            subtotal = comum.arredondar(_subtotal(item))
            vicms = comum.dec(comum.tributo(item, "ICMS").get("vICMS")) or Decimal(0)
            h1 = comum.arredondar(vbc) == subtotal
            h2 = comum.arredondar(vbc) == comum.arredondar(subtotal - vicms)
            return ["PC:" + (("1" if h1 else "") + ("2" if h2 else "") or "-")]
        return [_base_zerada(trib.get("vBC"))]
    return []


_NATOP = {}


def _chave_natop(texto):
    chave = _NATOP.get(texto)
    if chave is None:
        chave = _NATOP[texto] = comum.chave_texto(texto)
    return chave


class Grupo(conferir.Evidencia):
    """Evidência de um (operação, cProd, tratamento), com o que as regras de célula consultam."""

    def __init__(self):
        super().__init__()
        self.primeiros = []
        self.por_grupo = collections.Counter()
        self.participantes = set()
        self.pares = collections.Counter()
        self.inferir = 0
        self.orig = collections.Counter()
        self.ncm = collections.Counter()
        self.natop = collections.Counter()
        self.cbenef = collections.Counter()
        self.indicadores = collections.Counter()
        self.testes = collections.Counter()
        self.vipi = False
        self.devolucao = 0
        self.docs = {}

    def somar(self, item, seq=0, testes=()):
        super().somar(item)
        if len(self.primeiros) < MAX_EXEMPLOS:
            self.primeiros.append((seq, item.get("ref")))
        self.por_grupo[item.get("grupo")] += 1
        self.participantes.add(participante(item))
        if item.get("mod") == "65" and not item.get("uf_destino"):
            self.inferir += 1
        else:
            self.pares[(item.get("uf_origem"), item.get("uf_destino"))] += 1
        self.orig[comum.tributo(item, "ICMS").get("orig") or "-"] += 1
        self.ncm[item.get("NCM") or "-"] += 1
        if item.get("natOp"):
            self.natop[_chave_natop(item["natOp"])] += 1
        self.cbenef[item.get("cBenef") or "-"] += 1
        self.indicadores["indIEDest=%s/indFinal=%s" % ((item.get("dest") or {}).get("indIEDest"),
                                                        item.get("indFinal"))] += 1
        self.testes.update(testes)
        vipi = comum.dec(comum.tributo(item, "IPI").get("vIPI"))
        self.vipi = self.vipi or (vipi is not None and vipi > 0)
        if item.get("finNFe") == "4":
            self.devolucao += 1
        self.docs[item.get("chave")] = (item.get("nDup") or 0, tuple(item.get("tPag") or ()))

    @classmethod
    def juntar(cls, grupos):
        novo = cls()
        for g in grupos:
            novo.itens += g.itens
            novo.documentos |= g.documentos
            novo.datas |= g.datas
            novo.primeiros.extend(g.primeiros)
            for nome in ("por_grupo", "pares", "orig", "ncm", "natop", "cbenef", "indicadores", "testes"):
                getattr(novo, nome).update(getattr(g, nome))
            novo.participantes |= g.participantes
            novo.inferir += g.inferir
            novo.vipi = novo.vipi or g.vipi
            novo.devolucao += g.devolucao
            novo.docs.update(g.docs)
        novo.primeiros = sorted(novo.primeiros)[:MAX_EXEMPLOS]
        novo.exemplos = [ref for _, ref in novo.primeiros]
        return novo

    def duplicata(self):
        """SIM, NAO ou MISTA, pela cobrança e pela forma de pagamento dos documentos."""
        if self.docs and all(dup > 0 for dup, _ in self.docs.values()):
            return "SIM"
        if self.docs and all(dup == 0 and pag and set(pag) == {mapa.SEM_PAGAMENTO}
                             for dup, pag in self.docs.values()):
            return "NAO"
        return "MISTA"


class GrupoNcm:
    def __init__(self):
        self.ev = conferir.Evidencia()
        self.terceiros = 0
        self.descricoes = collections.Counter()     # xProd dos itens da linha
        self.observados = collections.Counter()     # modBCST (ST sem MVA), vII/vBC (II) ou uTrib (pauta)


class Acumulado:
    def __init__(self, ativos, ncm_ativos):
        self.ativos, self.ncm_ativos = ativos, ncm_ativos
        self.jornada = {}              # (tributo, sentido, CFOP) -> cProd -> T -> Grupo
        self.ausentes = {}             # (sentido, CFOP) -> cProd -> tributos que o item não traz -> Grupo
        self.ncm = {}                  # (chave_ncm, tributo, alíquota, MVA, pauta) -> GrupoNcm
        self.terceiros = {}            # (tributo, CFOP, CST) -> [Evidencia, NCMs]
        self.itens = 0
        self.por_grupo = collections.Counter()
        self.documentos = collections.defaultdict(set)
        self.datas = set()
        self.ufs_filial = collections.Counter()
        self.proprios = 0
        self.pontos = {}               # código de PONTOS_DO_LOTE -> Evidencia
        self.cofins_importacao = {}    # NCM -> alíquota de COFINS -> Evidencia


def _grupo(dicionario, chave):
    g = dicionario.get(chave)
    if g is None:
        g = dicionario[chave] = Grupo()
    return g


def acumular(itens, cnpj_filial=None, sem_difal=False):
    """Passe 1: acumula a aba NCM, a Jornada, os candidatos de terceiros e o escopo."""
    ativos = tributos_ativos(sem_difal)
    ncm_ativos = [t for t in TRIBUTOS_NCM if not (sem_difal and t[0] in SO_COM_DIFAL)]
    acc = Acumulado(ativos, ncm_ativos)
    for seq, item in enumerate(itens):
        acc.itens += 1
        grupo = item.get("grupo")
        acc.por_grupo[grupo] += 1
        acc.documentos[grupo].add(item.get("chave"))
        if item.get("data"):
            acc.datas.add(item["data"])
        emit = item.get("emit") or {}
        if grupo in PROPRIOS and (cnpj_filial is None or emit.get("CNPJ") == cnpj_filial):
            acc.ufs_filial[emit.get("UF")] += 1
        _acumular_ncm(acc, item)
        if grupo in PROPRIOS:
            acc.proprios += 1
            for codigo in pontos_do_item(item):
                acc.pontos.setdefault(codigo, conferir.Evidencia()).somar(item)
            _somar_cofins_importacao(acc, item)
            presentes = set()
            for tributo, cfg in tributos_do_item(item, ativos):
                presentes.add(tributo)
                T = tratamento(item, tributo, cfg)
                op = (tributo, item.get("sentido"), item.get("CFOP"))
                por_produto = acc.jornada.setdefault(op, {}).setdefault(item.get("cProd") or "", {})
                _grupo(por_produto, T).somar(item, seq, _testes(item, tributo, T))
            ausentes = frozenset(t for t in ativos if t not in presentes)
            if ausentes:
                por_produto = acc.ausentes.setdefault((item.get("sentido"), item.get("CFOP")), {}).setdefault(
                    item.get("cProd") or "", {})
                _grupo(por_produto, ausentes).somar(item, seq)
        elif grupo in DE_TERCEIROS:
            for tributo, cfg in tributos_do_item(item, ativos):
                chave = (tributo, item.get("CFOP") or "", conferir.cst_do_item(item, cfg) or "")
                ev, ncms = acc.terceiros.setdefault(chave, (conferir.Evidencia(), set()))
                ev.somar(item)
                ncms.add(item.get("NCM"))
    return acc


def pontos_do_item(item):
    """Códigos de PONTOS_DO_LOTE que um item de emissão própria levanta."""
    icms, ipi, pis, cofins = (comum.tributo(item, t) for t in ("ICMS", "IPI", "PIS", "COFINS"))
    entre = lambda cst, a, b: bool(cst) and cst.isdigit() and a <= int(cst) <= b
    if item.get("sentido") == "ENTRADA" and (
            entre(ipi.get("CST"), 50, 99) or entre(pis.get("CST"), 1, 49) or entre(cofins.get("CST"), 1, 49)):
        yield "CST_SAIDA_NA_ENTRADA"
    if (entre(pis.get("CST"), 50, 66) and comum.dec(pis.get("pPIS")) == Decimal("0.65")) or (
            entre(cofins.get("CST"), 50, 66) and comum.dec(cofins.get("pCOFINS")) == 3):
        yield "CREDITO_COM_ALIQUOTA_CUMULATIVA"
    aliquota, valor = comum.dec(icms.get("pICMS")), comum.dec(icms.get("vICMS"))
    if icms.get("CST") == "00" and aliquota and valor is not None and not _positivo(icms.get("pRedBC")):
        if _subtotal(item) * aliquota / 100 - valor > Decimal("0.05"):
            yield "CST_00_COM_ICMS_MENOR"
    dest = item.get("dest") or {}
    if item.get("sentido") == "SAIDA" and dest.get("indIEDest") == "9" and re.search(r"\d", dest.get("IE") or ""):
        yield "IE_COMO_NAO_CONTRIBUINTE"
    if item.get("cita_suspensao_icms") and _positivo(icms.get("vICMS")):
        yield "SUSPENSAO_COM_ICMS"
    crt = (item.get("emit") or {}).get("CRT")
    if (item.get("data") or "") >= "2026-01-01" and "IBSCBS" not in item and crt not in ("1", "4"):
        yield "SEM_GRUPO_IBSCBS"


def _somar_cofins_importacao(acc, item):
    aliquota = comum.num(comum.tributo(item, "COFINS").get("pCOFINS"))
    if (item.get("CFOP") or "").startswith("3") and aliquota is not None and item.get("NCM"):
        acc.cofins_importacao.setdefault(item["NCM"], {}).setdefault(aliquota, conferir.Evidencia()).somar(item)


def pendencias_do_lote(acc):
    """Uma pendência PONTO_DO_LOTE por ponto encontrado e, na COFINS da importação, por NCM."""
    achados = [(codigo, PONTOS_DO_LOTE[codigo], [acc.pontos[codigo]], "") for codigo in PONTOS_DO_LOTE if codigo in acc.pontos]
    codigo = "COFINS_IMPORTACAO_DUAS_ALIQUOTAS"
    for ncm, por_aliquota in sorted(acc.cofins_importacao.items()):
        if len(por_aliquota) > 1:
            aliquotas = " e ".join("%s%%" % a for a in sorted(por_aliquota, key=Decimal))
            achados.append((codigo + ncm, "%s NCM %s: %s." % (PONTOS_DO_LOTE[codigo], ncm, aliquotas), list(por_aliquota.values()), ""))
    return [{"id": "P" + _sha1(["PONTO_DO_LOTE", codigo]), "tipo": "PONTO_DO_LOTE", "aba": "jornada", "escopo": "global",
             "linha_id": "", "celula": "", "itens": sum(ev.itens for ev in evidencias),
             "documentos": len(set().union(*(ev.documentos for ev in evidencias))),
             "exemplos": [r for ev in evidencias for r in ev.exemplos][:MAX_EXEMPLOS], "pergunta": pergunta, "sugestao": sugestao}
            for codigo, pergunta, evidencias, sugestao in achados]


def _taxa_ii(trib):
    """vII ÷ vBC em pontos percentuais, com duas casas: o XML não traz a alíquota do II."""
    base, valor = comum.dec(trib.get("vBC")), comum.dec(trib.get("vII"))
    if base is None or valor is None or base <= 0:
        return "vBC ausente ou zero"
    return comum.num(comum.arredondar(valor / base * 100))


def regras_ncm_do_item(item, ativos):
    """(tributo, alíquota, MVA, pauta, observado) de cada regra por NCM que o item sustenta.

    Alíquota, MVA e pauta são textos canônicos ou None (o XML não informa, ou não se aplica). 'observado' é
    o que o item mostra sobre o campo que ficou sem valor: a modalidade da base do ST sem pMVAST, a conta
    vII ÷ vBC do II e a unidade tributável da pauta.
    """
    for tributo, grupo, tag in ativos:
        trib = comum.tributo(item, grupo)
        if tributo == "II":
            if _positivo(trib.get("vII")):
                yield tributo, None, None, None, _taxa_ii(trib)
        elif comum.situacao_aliquota(item, grupo, tag) == "positivo":
            aliquota = comum.num(trib.get(tag))
            if tributo != "ICMSST":
                yield tributo, aliquota, None, None, None
            else:
                mva = comum.num(trib.get("pMVAST"))
                yield tributo, aliquota, mva, None, (
                    None if mva is not None else "modBCST=%s" % (trib.get("modBCST") or "ausente"))
        elif tributo == "IPI" and _positivo(trib.get("vUnid")):
            yield tributo, None, None, comum.num(trib.get("vUnid")), "uTrib=%s" % (item.get("uTrib") or "ausente")


def _acumular_ncm(acc, item):
    if conferir.contexto_do_item(item) != "NO_RECORTE":
        return
    chave = conferir.chave_ncm(item)
    if any(parte is None for parte in chave):
        return
    descricao = " ".join(str(item.get("xProd") or "").split())
    for tributo, aliquota, mva, pauta, observado_ in regras_ncm_do_item(item, acc.ncm_ativos):
        k = (chave, tributo, aliquota, mva, pauta)
        g = acc.ncm.get(k)
        if g is None:
            g = acc.ncm[k] = GrupoNcm()
        g.ev.somar(item)
        if item.get("grupo") in DE_TERCEIROS:
            g.terceiros += 1
        if descricao:
            g.descricoes[descricao] += 1
        if observado_ is not None:
            g.observados[observado_] += 1


def ler_itens(pasta):
    """Itens de itens.jsonl em streaming; linha que não é objeto JSON é erro de uso (código 2), com o número."""
    with open(os.path.join(pasta, "itens.jsonl"), encoding="utf-8") as arq:
        numero = 0
        while True:
            try:
                linha = arq.readline()
            except UnicodeDecodeError as erro:
                raise ErroGerador(USO, "itens.jsonl linha %d: texto fora de UTF-8 (%s)" % (numero + 1, erro))
            if not linha:
                return
            numero += 1
            if not linha.strip():
                continue
            try:
                item = json.loads(linha)
            except ValueError as erro:
                raise ErroGerador(USO, "itens.jsonl linha %d: JSON inválido (%s)" % (numero, erro))
            if not isinstance(item, dict):
                raise ErroGerador(USO, "itens.jsonl linha %d: não é um objeto JSON" % numero)
            yield item


def passe1(pasta, cnpj_filial=None, sem_difal=False):
    return acumular(ler_itens(pasta), cnpj_filial, sem_difal)


def uf_da_filial(acc, cnpj_filial=None):
    """emit.UF dos itens próprios da filial; aborta (código 2) com mais de uma UF ou sem UF havendo item próprio."""
    ufs = sorted(u for u in acc.ufs_filial if u)
    if len(ufs) > 1:
        raise ErroGerador(USO, "a filial emite com mais de uma UF: %s" % ", ".join(ufs))
    if not ufs and acc.proprios:
        raise ErroGerador(USO, "UF da filial não determinada: nenhum item próprio com emit.CNPJ = %s e emit.UF "
                          "(inventario.json de outra filial?)" % (cnpj_filial or "?"))
    return ufs[0] if ufs else None


# ------------------------------------------------------------- perfis de UF

TODOS_OS_PARES = frozenset(itertools.product(sorted(conferir.UFS), repeat=2))


def _lado_cobre(lado, uf):
    # EX só é coberto por "TODAS" sem exceção: não se sabe se EX está na tabela 12 do SX5 (R7).
    if uf == "EX" and lado["modo"] == "TODAS":
        return not lado["exceto"]
    return conferir._uf_casa(lado, uf)


def cobre(perfil, par):
    return _lado_cobre(perfil["origem"], par[0]) and _lado_cobre(perfil["destino"], par[1])


_COBERTURA = {}


def _pares_cobertos(texto):
    """Pares de UF que o rótulo cobre; AR vazio cobre tudo."""
    if texto is None:
        return TODOS_OS_PARES
    if texto not in _COBERTURA:
        perfil = conferir.analisar_perfil_uf(texto)
        _COBERTURA[texto] = TODOS_OS_PARES if perfil is None else frozenset(
            p for p in TODOS_OS_PARES if cobre(perfil, p))
    return _COBERTURA[texto]


def escolher_ar(pares, inferidos, rotulos, uf_filial):
    """Item de tbListaOrigemDestino que cobre todos os pares de UF da linha (seção 4.4)."""
    regra = "AR.perfil_uf.v1"
    observados = {"%s>%s" % (o or "?", d or "?"): n for (o, d), n in sorted(pares.items(), key=lambda x: (
        x[0][0] or "", x[0][1] or ""))}
    analisados = [(r, conferir.analisar_perfil_uf(r)) for r in rotulos]
    analisados = [(r, p) for r, p in analisados if p is not None]
    base = set()
    for _, p in analisados:
        for lado in (p["origem"], p["destino"]):
            base.update(lado.get("ufs", ()))
            base.update(lado.get("exceto", ()))
    if uf_filial and base and uf_filial not in base:
        return pendente(regra, "Os rótulos de tbListaOrigemDestino citam %s e a filial é de %s: os códigos "
                        "000001 a 000004 dependem de MV_ESTADO (C9). Informar o perfil de UF." % (
                            "/".join(sorted(base)), uf_filial), observados=observados, pendencia="PERFIL_UF")
    cobrem = []
    for posicao, (rotulo, perfil) in enumerate(analisados):
        if pares and all(cobre(perfil, par) for par in pares):
            rank = [perfil["origem"]["modo"], perfil["destino"]["modo"]].count("TODAS")
            cobrem.append((rank, posicao, rotulo, perfil))
    if not cobrem:
        return pendente(regra, "Nenhum perfil de tbListaOrigemDestino cobre os pares de UF observados (%s). "
                        "Informar o perfil." % ", ".join(observados), observados=observados, pendencia="PERFIL_UF")
    rank, _, rotulo, perfil = min(cobrem)
    tem_ex = any("EX" in par for par in pares)
    exato = rank == 0 and set(pares) == set(itertools.product(perfil["origem"]["ufs"], perfil["destino"]["ufs"]))
    justificativa = "primeiro perfil que cobre todos os pares de UF, preferindo listas a TODAS"
    if inferidos:
        justificativa += "; %d item(ns) de NFC-e sem UF de destino contados como %s>%s" % (
            inferidos, uf_filial, uf_filial)
    pergunta = None
    if tem_ex:
        pergunta = ("Par com exterior (EX): confirmar que o perfil cadastrado inclui EX (tabela 12 do SX5, R7).")
    estado = "O" if exato and not inferidos and not tem_ex else "S"
    return Proposta(rotulo, estado, origem="lista", regra=regra, justificativa=justificativa, pergunta=pergunta,
                    observados=observados)


# ---------------------------------------------------------------- Jornada

def _nova_linha(op, T, produtos, grupo, ctx):
    tributo, sentido, cfop = op
    pares = collections.Counter(grupo.pares)
    if grupo.inferir:
        pares[(ctx.uf_filial, ctx.uf_filial)] += grupo.inferir
    return {
        "id": "L" + _sha1(["jornada", tributo, sentido, cfop, list(T), produtos]),
        "aba": "jornada", "tributo": tributo, "sentido": sentido, "cfop": cfop, "T": T,
        "produtos": produtos, "participantes": "ALL", "grupo": grupo, "pares": pares,
        "inferidos": grupo.inferir, "ar": None, "celulas": {},
    }


def _ordem_jornada(linha):
    return (0 if linha["sentido"] == "ENTRADA" else 1, _inteiro(linha["cfop"]), linha["cfop"] or "",
            ORDEM_TRIBUTOS.index(linha["tributo"]), 0 if linha["produtos"] == "ALL" else 1,
            -linha["grupo"].itens, repr(linha["T"]))


def _disjuntos(conjuntos):
    return sum(len(c) for c in conjuntos) == len(set().union(*conjuntos)) if conjuntos else True


def _texto_T(T):
    return " / ".join("-" if parte is None else str(parte) for parte in T) or "-"


def _pendencia_inseparavel(op, conjunto, cprods, produtos, ctx):
    tributo, sentido, cfop = op
    tratamentos = sorted(conjunto, key=repr)
    por_T, grupos = [], {}
    for T in tratamentos:
        g = Grupo.juntar(produtos[c][T] for c in cprods if T in produtos[c])
        grupos[T] = g
        por_T.append({"tratamento": list(T), "itens": g.itens, "documentos": len(g.documentos),
                      "exemplos": g.exemplos, "participantes": len(g.participantes)})
    total = Grupo.juntar(grupos.values())
    por_par = sum(1 for c in cprods
                  if _disjuntos([produtos[c][T].participantes for T in tratamentos if T in produtos[c]])
                  and not any(SEM_DEST in produtos[c][T].participantes for T in tratamentos if T in produtos[c]))
    separadores = {
        "a_participante_por_par": "%d de %d produtos" % (por_par, len(cprods)),
        "b_participante_por_operacao": _disjuntos([g.participantes for g in grupos.values()])
        and not any(SEM_DEST in g.participantes for g in grupos.values()),
        "c_indIEDest_indFinal": _disjuntos([set(g.indicadores) for g in grupos.values()]),
        "d_cBenef": _disjuntos([set(g.cbenef) for g in grupos.values()]),
        "e_orig": _disjuntos([set(g.orig) for g in grupos.values()]),
        "f_par_de_uf": _disjuntos([set(g.pares) | ({(ctx.uf_filial, ctx.uf_filial)} if g.inferir else set())
                                   for g in grupos.values()]),
        "g_grupo_da_nota": _disjuntos([set(g.por_grupo) for g in grupos.values()]),
    }
    nomes = {"b_participante_por_operacao": "participante por operação", "c_indIEDest_indFinal": "indIEDest/indFinal",
             "d_cBenef": "cBenef", "e_orig": "origem da mercadoria", "f_par_de_uf": "par de UF (perfil AR)",
             "g_grupo_da_nota": "grupo da nota (NF-e ou NFC-e)"}
    possiveis = [nomes[k] for k in nomes if separadores[k] is True]
    cprods = sorted(cprods, key=_ordem_cprod)
    pergunta = ("%d produto(s) com %d tratamentos em %s %s CFOP %s: nenhum perfil de produto separa. "
                "Definir o separador (participante, tipo de operação ou vigência) ou corrigir a nota." % (
                    len(cprods), len(tratamentos), tributo, SENTIDO.get(sentido, sentido), cfop))
    if SEM_TRIBUTO in conjunto:
        pergunta += (" %d item(ns) não trazem %s no XML: no ERP a regra da operação os enquadra e calcula o "
                     "tributo." % (grupos[SEM_TRIBUTO].itens, tributo))
    return {
        "id": "P" + _sha1(["PERFIL_INSEPARAVEL", tributo, sentido, cfop, [list(T) for T in tratamentos], cprods]),
        "tipo": "PERFIL_INSEPARAVEL", "aba": "jornada", "escopo": "operacao", "linha_id": "", "celula": "",
        "tributo": tributo, "operacao": {"tributo": tributo, "sentido": sentido, "cfop": cfop},
        "produtos": cprods, "por_tratamento": por_T, "separadores": separadores,
        "itens": total.itens, "documentos": len(total.documentos), "exemplos": total.exemplos,
        "pergunta": pergunta,
        "sugestao": ("separador possível no XML: " + ", ".join(possiveis)) if possiveis
        else "nenhum separador no XML",
    }


def produtos_da_operacao(acc, op):
    """cProd -> T -> Grupo da operação, com SEM_TRIBUTO para os itens próprios dela que não trazem o tributo.

    No ERP a regra enquadra pelo CFOP, UF, participante e produto, traga o XML o tributo ou não: o item sem o
    tributo é um tratamento a separar como qualquer outro.
    """
    tributo, sentido, cfop = op
    produtos = {c: dict(ts) for c, ts in acc.jornada[op].items()}
    for c, por_ausencia in acc.ausentes.get((sentido, cfop), {}).items():
        grupos = [g for ausentes, g in sorted(por_ausencia.items(), key=lambda x: sorted(x[0])) if tributo in ausentes]
        if grupos:
            produtos.setdefault(c, {})[SEM_TRIBUTO] = Grupo.juntar(grupos)
    return produtos


def montar_jornada(acc, modelo, params, ctx):
    """Linhas da Jornada sem sobreposição, pendências PERFIL_INSEPARAVEL e instruções de perfil."""
    linhas, pendencias = [], []
    for op in sorted(acc.jornada, key=lambda o: (ORDEM_TRIBUTOS.index(o[0]), o[1] or "", o[2] or "")):
        produtos = produtos_da_operacao(acc, op)
        P = {c: frozenset(ts) for c, ts in produtos.items()}
        todos = set().union(*P.values())
        if len(todos) == 1:
            T = next(iter(todos))
            grupo = Grupo.juntar(produtos[c][T] for c in sorted(produtos))
            linhas.append(_nova_linha(op, T, "ALL", grupo, ctx))
            continue
        exclusivos = collections.defaultdict(list)
        conflitos = collections.defaultdict(list)
        for c in sorted(P):
            if len(P[c]) == 1:
                exclusivos[next(iter(P[c]))].append(c)
            else:
                conflitos[P[c]].append(c)
        for T in sorted(exclusivos, key=repr):
            if T == SEM_TRIBUTO:
                continue
            cprods = sorted(exclusivos[T], key=_ordem_cprod)
            linhas.append(_nova_linha(op, T, cprods, Grupo.juntar(produtos[c][T] for c in cprods), ctx))
        for conjunto in sorted(conflitos, key=lambda s: sorted(repr(T) for T in s)):
            pendencias.append(_pendencia_inseparavel(op, conjunto, conflitos[conjunto], produtos, ctx))
    linhas.sort(key=_ordem_jornada)
    for numero, linha in enumerate(linhas, PRIMEIRA["jornada"]):
        linha["linha_planilha"] = numero
        linha["celulas"] = propor_celulas(linha, ctx)
        linha["ar"] = linha["celulas"]["AR"].valor
    atribuir_escrituracao(linhas, ctx)
    for linha in linhas:
        _formulas(linha, ctx)
    perfis = {}
    for linha in linhas:
        if linha["produtos"] != "ALL":
            perfis[linha["id"]] = _perfil_de_produto(linha, ctx)
    return linhas, pendencias, perfis


def _perfil_de_produto(linha, ctx):
    g, T = linha["grupo"], linha["T"]
    sentido = SENTIDO.get(linha["sentido"], linha["sentido"])
    periodo = ("%s a %s" % ctx.periodo) if ctx.periodo else "sem data"
    au = linha["celulas"]["AU"]
    return {
        "linha_planilha": linha["linha_planilha"], "tributo": linha["tributo"], "sentido": sentido,
        "cfop": linha["cfop"],
        "perfil_sugerido": "%s %s CFOP %s - produtos com tratamento %s" % (
            linha["tributo"], sentido, linha["cfop"], _texto_T(T)),
        "produtos": linha["produtos"],
        "origens_observadas": sorted(o for o in g.orig if o != "-"),
        "ncms": sorted(n for n in g.ncm if n != "-"),
        "criterio_inclusao": "cProd com tratamento %s em %s %s no lote %s" % (
            _texto_T(T), sentido, linha["cfop"], periodo),
        "criterio_remocao": "cProd que aparecer com outro tratamento nesta operação (vira pendência "
                            "PERFIL_INSEPARAVEL)",
        "alerta": "lista estática; produto novo não entra (vai pela TES)",
        "pergunta": "Confirmar a lista estática de produtos deste perfil e o código do perfil no ERP.",
        "texto_excede_celula": au.estado == "P",
    }


def propor_celulas(linha, ctx):
    """Proposta de cada coluna da linha (seções 3 e 5)."""
    if linha["aba"] == "regras_ncm":
        return _propor_ncm(linha, ctx)
    return _propor_jornada(linha, ctx)


def _propor_jornada(linha, ctx):
    t, T, g, cfop = linha["tributo"], linha["T"], linha["grupo"], linha["cfop"]
    modelo = ctx.modelo
    c = {}
    codigo = ctx.filiais.get(ctx.cnpj_filial or "")
    c["B"] = sugerido(codigo, "B.filial.v1", origem="parâmetro", justificativa="filiais[cnpj_filial]") if codigo \
        else pendente("B.filial.v1", "Código da filial no ERP para o CNPJ %s (parâmetro filiais)." % (
            ctx.cnpj_filial or "?"), pendencia="CADASTRO")
    c["D"] = sugerido(ctx.status, "D.status.v1", origem="parâmetro" if ctx.status_do_parametro else "método",
                      justificativa="status inicial de linha gerada; nunca aprovada")
    c["E"] = observado(SENTIDO.get(linha["sentido"], linha["sentido"]), "E.sentido.v1")
    c["F"] = observado(int(cfop), "F.cfop.v1") if str(cfop or "").isdigit() else \
        pendente("F.cfop.v1", "CFOP não numérico no XML.")
    descricao = (ctx.cfop.get(cfop) or "").strip()
    c["G"] = sugerido(descricao, "G.descricao_cfop.v1", origem=ctx.origem_cfop.get(cfop, "método"),
                      justificativa="descrição oficial do CFOP (Anexo II do Convênio s/nº de 1970, CONFAZ); "
                                    "natOp não é usada") if descricao else \
        pendente("G.descricao_cfop.v1", "Descrição oficial do CFOP %s (natOp não serve)." % cfop)
    c["H"] = observado(t, "H.tributo.v1")
    c["I"] = _memoria(linha, ctx)
    if t in ("ICMS", "ICMSST"):
        reducao = T[2]
        c["J"] = observado(_fracao(reducao), "J.reducao.v1") if reducao is not None else \
            observado(None, "J.reducao.v1", justificativa="tag de redução ausente no XML; ausência não é zero")
    c["K"] = _aliquota(t, T, modelo)
    if t in GRUPOS_IBSCBS:
        c["L"] = observado(_fracao(T[3]), "L.reducao_aliquota.v1") if T[3] is not None else \
            observado(None, "L.reducao_aliquota.v1", justificativa="gRed.pRedAliq ausente no XML")
    diferimento = T[3] if t == "ICMS" else (T[4] if t in GRUPOS_IBSCBS else None)
    if _positivo(diferimento):
        c["N"] = pendente("N.memoria_calculo.v1", PERGUNTA["R17"], pendencia="DIFERIMENTO",
                          observados={"pDif": diferimento})
    else:
        c["N"] = sugerido(MEMORIA_PADRAO, "N.memoria_calculo.v1", justificativa="memória padrão da equipe")
    c["AG"] = _livro(linha, modelo)
    c["AH"] = _total_nota(linha, modelo)
    if t == "ICMS" or t in GRUPOS_IBSCBS:
        c["AI"] = observado(_fracao(diferimento), "AI.diferimento.v1") if diferimento is not None else \
            observado(None, "AI.diferimento.v1", justificativa="tag de diferimento ausente no XML")
    j = c.get("J")
    if j is not None and j.tipo == "número" and j.valor > 0:
        parcela = modelo.item("tbListaIncParcRed", "1-")
        for col in ("AJ", "AP"):
            c[col] = pendente(col + ".parcela_reduzida.v1", PERGUNTA["R18"], sugestao=parcela,
                              pendencia="PARCELA_REDUZIDA")
    if t in GRUPOS_IBSCBS or t in REGULARES:
        if T[1] is not None:
            c["AK"] = observado(str(T[1]), "AK.classtrib.v1")
    if t not in ("II", "DIFAL", "FCPCMP") and T and T[0] is not None:
        c["AL"] = observado(str(T[0]), "AL.cst.v1")
    al = c.get("AL")
    c["AM"] = pendente("AM.cst_devolucao.v1", PERGUNTA["R20"], pendencia="CST_DEVOLUCAO",
                       sugestao=("= AL (%s)" % al.valor) if al is not None else None)
    c["AR"] = escolher_ar(linha["pares"], linha["inferidos"], modelo.listas["tbListaOrigemDestino"], ctx.uf_filial)
    c["AS"] = sugerido(modelo.item("tbListaPerfilParticipante", "ALL -"), "AS.participante.v1", origem="lista",
                       justificativa="mesmo tratamento para todos os participantes da linha")
    c["AT"] = sugerido(str(cfop), "AT.operacao.v1", justificativa="um perfil de operação por CFOP")
    c["AU"] = _perfil_produto(linha, modelo)
    if g.devolucao:
        for col in ("AR", "K"):
            if c[col].estado == "O":
                c[col].estado = "S"
                c[col].justificativa = "; ".join(filter(None, [
                    c[col].justificativa, "linha de devolução: a regra só atua em devolução sem item de origem"]))
    return c


def _aliquota(t, T, modelo):
    regra = "K.aliquota.v1"
    zero = modelo.item("tbListaRegraAliquota", "ALQ007")
    if t in ALIQUOTA_POR_NCM:
        m = T[1] if t in ("ICMS", "ICMSST", "IPI") else T[0]
        if _eh_pauta(m):
            return pendente(regra, PERGUNTA["PAUTA"], pendencia="ALIQUOTA_UNIDADE", observados={"pauta": m[8:]})
        if m == "POSITIVO":
            return sugerido(modelo.item("tbListaRegraAliquota", "ALQ001"), regra, origem="lista",
                            justificativa="alíquota positiva varia por NCM e UF: linhas na aba Regras por NCM")
        if m == "ZERO":
            return observado(Decimal(0), regra, justificativa="tag presente com valor zero")
        return pendente(regra, PERGUNTA["G2"], sugestao=zero, pendencia="ALIQUOTA_AUSENTE")
    if t in ("PIS", "COF") or t in GRUPOS_IBSCBS or t in REGULARES:
        aliquota = T[1] if t in ("PIS", "COF") else T[2]
        if _eh_pauta(aliquota):
            return pendente(regra, PERGUNTA["PAUTA"], pendencia="ALIQUOTA_UNIDADE",
                            observados={"pauta": aliquota[8:]})
        if aliquota in (None, "ausente"):
            return pendente(regra, PERGUNTA["G2"], sugestao=zero, pendencia="ALIQUOTA_AUSENTE")
        return observado(_fracao(aliquota), regra, justificativa="alíquota única da linha, em fração")
    return pendente(regra, "Alíquota do tributo %s: o XML não informa a regra." % t)


def _memoria(linha, ctx):
    t, T, g = linha["tributo"], linha["T"], linha["grupo"]
    regra = "I.memoria.v1"
    modelo = ctx.modelo
    bc = {codigo: modelo.item("tbListaBaseCalculo", codigo) for codigo in ("BC0001", "BC0002", "BC0003")}
    testes = g.testes
    nao_demonstra = "Memória de cálculo da base: o XML não demonstra uma fórmula única. Informar."
    if t == "ICMS":
        if T[1] == "POSITIVO":
            contagem = {k[4:]: n for k, n in sorted(testes.items()) if k.startswith("MEM:")}
            com, sem = contagem.get("SO_COM_IPI", 0), contagem.get("SO_SEM_IPI", 0)
            if com and sem:
                indicadores = {k[4:]: n for k, n in sorted(testes.items()) if k.startswith("IND:")}
                return pendente(regra, "Base com IPI em %d itens e sem IPI em %d no mesmo perfil. Definir o "
                                "separador ou a fórmula (C1)." % (com, sem), observados=indicadores,
                                pendencia="MEMORIA_MISTA")
            if contagem.get("NENHUMA") or contagem.get("SEM"):
                return pendente(regra, nao_demonstra, observados=contagem)
            if com:
                return sugerido(ICMS_COM_IPI, regra, justificativa="vBC fecha com o IPI na base em todos os itens",
                                pergunta=PERGUNTA["C1"], observados=contagem)
            return sugerido(bc["BC0001"], regra, justificativa="vBC fecha sem o IPI em todos os itens",
                            observados=contagem)
        if T[0] in ICMS_SEM_BASE and testes["VBC:POS"] == 0:
            return sugerido(bc["BC0003"], regra, justificativa="CST sem incidência e vBC ausente ou zero",
                            alerta=PERGUNTA["R13"])
        return pendente(regra, nao_demonstra)
    if t == "ICMSST" and T[1] == "POSITIVO":
        if g.vipi:
            return sugerido(ST_COM_IPI, regra, justificativa="há itens com vIPI", pergunta=PERGUNTA["C1"])
        return sugerido(ST_SEM_IPI, regra, justificativa="nenhum item com vIPI")
    if t == "IPI":
        if T[1] == "POSITIVO":
            if testes["BC:SUBTOTAL"] == g.itens:
                return sugerido(bc["BC0001"], regra, justificativa="IPI.vBC igual ao subtotal em todos os itens")
            return pendente(regra, nao_demonstra, observados=dict(sorted(testes.items())))
        if T[0] in IPI_SEM_BASE and testes["VBC:POS"] == 0:
            return sugerido(bc["BC0003"], regra, justificativa="CST sem incidência e vBC ausente ou zero",
                            alerta=PERGUNTA["R13"])
        return pendente(regra, nao_demonstra)
    if t in ("PIS", "COF"):
        if _positivo(T[1]):
            c1, c2, c12, nenhuma = (testes["PC:1"], testes["PC:2"], testes["PC:12"], testes["PC:-"])
            observados = {"so_bc0001": c1, "so_bc0002": c2, "as_duas": c12, "nenhuma": nenhuma}
            if nenhuma or (c1 and c2):
                return pendente(regra, nao_demonstra, observados=observados)
            if c1:
                return sugerido(bc["BC0001"], regra, justificativa="vBC igual ao subtotal", observados=observados)
            if c2:
                return sugerido(bc["BC0002"], regra, justificativa="vBC igual ao subtotal menos o ICMS",
                                observados=observados)
            return sugerido(bc["BC0002"], regra, observados=observados,
                            justificativa="as duas hipóteses fecham (ICMS zero nos itens); segue a base sem ICMS")
        if T[0] in PISCOFINS_SEM_BASE and testes["VBC:POS"] == 0:
            return sugerido(bc["BC0003"], regra, justificativa="CST sem incidência e vBC ausente ou zero",
                            alerta=PERGUNTA["R13"])
        return pendente(regra, nao_demonstra)
    if t in GRUPOS_IBSCBS:
        if _positivo(T[2]):
            return sugerido(IBSCBS, regra, justificativa="fórmula da equipe para IBS/CBS; hipótese não testada")
        return pendente(regra, nao_demonstra, sugestao=bc["BC0003"])
    return pendente(regra, nao_demonstra)


def _livro(linha, modelo):
    regra = "AG.livro.v1"
    t, T = linha["tributo"], linha["T"]
    tributado = modelo.item("tbListaIncidencia", "1-")
    isento = modelo.item("tbListaIncidencia", "2-")
    valor = None
    if linha["sentido"] == "SAIDA":
        if t == "ICMS":
            if T[0] in ICMS_TRIBUTADO and T[1] == "POSITIVO":
                valor = tributado
            elif T[0] in ("40", "41"):
                valor = isento
        elif t == "IPI":
            if T[0] == "50" and T[1] == "POSITIVO":
                valor = tributado
            elif T[0] == "52":
                valor = isento
        elif t in ("PIS", "COF"):
            if T[0] in ("01", "02") and _positivo(T[1]):
                valor = tributado
        elif t in GRUPOS_IBSCBS:
            if T[0] == "000" and _positivo(T[2]):
                valor = tributado
    if valor is None:
        return pendente(regra, "Livro (incidência) da regra: o CST sozinho não decide. Informar.")
    return sugerido(valor, regra, origem="lista", justificativa="sugerido pelo CST e pela alíquota da saída")


def _total_nota(linha, modelo):
    regra = "AH.total_nota.v1"
    t, T, g = linha["tributo"], linha["T"], linha["grupo"]
    if t in ("IPI", "ICMSST"):
        if T[1] == "POSITIVO":
            duplicata = g.duplicata()
            if duplicata == "SIM":
                return sugerido(modelo.item("tbListaTotalNota", "6-"), regra, origem="lista",
                                justificativa="todos os documentos têm duplicata", observados={"duplicata": duplicata})
            if duplicata == "NAO":
                return sugerido(modelo.item("tbListaTotalNota", "5-"), regra, origem="lista",
                                justificativa="nenhum documento tem duplicata e o pagamento é 90",
                                observados={"duplicata": duplicata})
            return pendente(regra, "Documentos com e sem duplicata na mesma linha. Informar o reflexo no total.",
                            observados={"duplicata": duplicata})
        return pendente(regra, "Reflexo do tributo no total da nota e na duplicata. Informar.")
    if t in ("ICMS", "ICMS SIMP.NAC", "PIS", "COF", "DIFAL", "FCPCMP") or t in GRUPOS_IBSCBS:
        return sugerido(modelo.item("tbListaTotalNota", "1-"), regra, origem="lista",
                        justificativa="tributo que não soma no total da nota")
    return pendente(regra, "Reflexo do tributo no total da nota e na duplicata. Informar.")


def _perfil_produto(linha, modelo):
    regra = "AU.perfil_produto.v1"
    if linha["produtos"] == "ALL":
        return sugerido(modelo.item("tbListaPerfilProduto", "ALL -"), regra, origem="lista",
                        justificativa="um só tratamento na operação")
    texto = "PRODUTOS: " + ", ".join(sorted(linha["produtos"], key=_ordem_cprod))
    if unidades_utf16(texto) > LIMITE_AU:
        return pendente(regra, "Lista de %d produtos passa de %d caracteres: cadastrar o perfil pela lista de "
                        "perfis.json." % (len(linha["produtos"]), LIMITE_AU), pendencia="LISTA_PRODUTOS_LONGA")
    return sugerido(texto, regra, justificativa="produtos com este tratamento e nenhum outro na operação",
                    alerta="lista estática; produto novo não entra (vai pela TES)")


def atribuir_escrituracao(linhas, ctx):
    """AE: só item existente de uso único e com a mesma configuração; senão vazio e sugestão no estado."""
    regra = "AE.escrituracao.v1"
    lista = ctx.modelo.listas["tbListaRegraEscrituracao"]
    candidatos = collections.defaultdict(list)
    for valor in lista:
        m = _ITEM_AE.match(valor) if isinstance(valor, str) else None
        if not m:
            continue
        prefixo, tipo, codigo = m.groups()
        tributo = {"IP": "IPI", "PI": "PIS", "CF": "COF"}.get(prefixo)
        if prefixo == "IC":
            tributo = "ICMS" if tipo == "CST" else "ICMS SIMP.NAC"
        if tributo:
            candidatos[(tributo, codigo)].append(valor)

    def configuracao(linha):
        return tuple(linha["celulas"][col].valor if col in linha["celulas"] else None for col in ("AG", "AH", "AJ"))

    def cst(linha):
        al = linha["celulas"].get("AL")
        return al.valor if al is not None else None

    por_candidato = collections.defaultdict(set)
    for linha in linhas:
        achados = candidatos.get((linha["tributo"], cst(linha)), [])
        if len(achados) == 1:
            por_candidato[achados[0]].add(configuracao(linha))
    sequencias = {}
    for linha in linhas:
        t, codigo = linha["tributo"], cst(linha)
        achados = candidatos.get((t, codigo), [])
        sugestao = None
        prefixo = PREFIXO_AE.get(t)
        if prefixo:
            codigo_ae = codigo if codigo is not None else "00"
            chave = (prefixo, codigo_ae)
            confs = sequencias.setdefault(chave, [])
            conf = (t,) + configuracao(linha)
            if conf not in confs:
                confs.append(conf)
            seq = confs.index(conf) + 1
            numero = ("%s%d" % (codigo_ae, seq)) if len(codigo_ae) == 3 else ("%s%02d" % (codigo_ae[-2:].zfill(2), seq))
            rotulo = "CSOSN" if len(codigo_ae) == 3 else "CST"
            sugestao = "%s%s - %s | %s %s" % (prefixo, numero, NOME_AE[prefixo], rotulo, codigo_ae)
        if len(achados) == 1 and len(por_candidato[achados[0]]) == 1:
            linha["celulas"]["AE"] = sugerido(
                achados[0], regra, origem="lista", justificativa="único item da lista para o tributo e o CST",
                pergunta="Confirmar que a regra cadastrada tem esta escrituração (AG, AH, AJ).")
        elif len(achados) == 1:
            linha["celulas"]["AE"] = pendente(
                regra, "O item %s da lista serve a linhas com escrituração diferente (AG, AH, AJ): informar o "
                "código de cada configuração." % achados[0], sugestao=sugestao, pendencia="CADASTRO")
        else:
            linha["celulas"]["AE"] = pendente(
                regra, "Código da regra de escrituração: não há item único na lista para %s %s." % (t, codigo or "-"),
                sugestao=sugestao, pendencia="CADASTRO")


def cache_an(am, h, csts):
    """Resultado de AN calculado como o PROCV do modelo: AM+H, depois AM+H+' SIMPLES'."""
    for chave in (((am or "") + (h or "")).upper(), ((am or "") + (h or "") + " SIMPLES").upper()):
        for c, d in csts:
            if c.upper() == chave:
                return "" if d is None else str(d)
    return ""


def _formulas(linha, ctx):
    c = linha["celulas"]
    c["AN"] = Proposta(cache_an(c["AM"].valor, c["H"].valor, ctx.modelo.csts), "S", origem="fórmula",
                       regra="AN.descricao_cst.v1", tipo="fórmula",
                       justificativa="fórmula da coluna calculada; cache calculado pelo gerador")
    ag = c["AG"].valor
    c["AO"] = Proposta(ag if ag else 0, "S", origem="fórmula", regra="AO.incidencia_dev.v1", tipo="fórmula",
                       justificativa="fórmula estruturada que repete AG")


# -------------------------------------------------------------- aba NCM

def _variacao(linha):
    """O que distingue duas linhas da mesma chave: (alíquota, MVA, pauta)."""
    return (linha["aliquota"], linha["mva"], linha["pauta"])


def _ordem_variacao(variacao):
    return tuple(Decimal(-1) if parte is None else Decimal(parte) for parte in variacao)


def _texto_variacao(variacao):
    nomes = ("alíquota", "MVA", "pauta")
    return " ".join("%s %s" % (nome, parte) for nome, parte in zip(nomes, variacao) if parte is not None) \
        or "sem alíquota no XML"


def montar_ncm(acc, ctx):
    """Linhas da aba Regras por NCM, pendências de conflito e avisos de CIU.

    Uma linha por (movimento, NCM, tributo, UF de origem, UF de destino, origem) e por variação de alíquota,
    MVA e pauta. Mesma chave com mais de uma variação: todas as linhas ficam, marcadas com VALIDAR na
    descrição, e sai uma pendência.
    """
    linhas = []
    for (chave, tributo, aliquota, mva, pauta), g in acc.ncm.items():
        sentido, ncm, uf_o, uf_d, orig = chave
        extra = [par for par in (("mva", mva), ("pauta", pauta)) if par[1] is not None]
        linhas.append({
            "id": "N" + _sha1(["regras_ncm", tributo, sentido, ncm, uf_o, uf_d, orig, aliquota] + extra),
            "aba": "regras_ncm", "tributo": tributo, "sentido": sentido, "ncm": ncm, "uf_origem": uf_o,
            "uf_destino": uf_d, "orig": orig, "aliquota": aliquota, "mva": mva, "pauta": pauta,
            "conflito": False, "grupo": g, "celulas": {},
        })
    linhas.sort(key=lambda l: (0 if l["sentido"] == "ENTRADA" else 1, l["ncm"], ORDEM_TRIBUTOS_NCM.index(l["tributo"]),
                               l["uf_origem"], l["uf_destino"], l["orig"], _ordem_variacao(_variacao(l))))

    pendencias, avisos = [], []
    por_chave = collections.defaultdict(list)
    por_ciu = collections.defaultdict(lambda: collections.defaultdict(list))
    for linha in linhas:
        por_chave[(linha["sentido"], linha["ncm"], linha["uf_origem"], linha["uf_destino"], linha["orig"],
                   linha["tributo"])].append(linha)
        por_ciu[(linha["ncm"], linha["tributo"], linha["uf_origem"], linha["uf_destino"], linha["orig"])][
            linha["sentido"]].append(linha)
    for chave, grupo in sorted(por_chave.items()):
        if len(grupo) < 2:
            continue
        for linha in grupo:
            linha["conflito"] = True
        ids = [l["id"] for l in grupo]
        exemplos = [r for l in grupo for r in l["grupo"].ev.exemplos][:MAX_EXEMPLOS]
        pendencias.append({
            "id": "P" + _sha1(["CONFLITO_ALIQUOTA_NCM"] + ids), "tipo": "CONFLITO_ALIQUOTA_NCM",
            "aba": "regras_ncm", "escopo": "linhas", "linha_id": ",".join(ids), "celula": "", "tributo": chave[5],
            "itens": sum(l["grupo"].ev.itens for l in grupo),
            "documentos": len(set().union(*(l["grupo"].ev.documentos for l in grupo))),
            "exemplos": exemplos,
            "variacoes": [{"aliquota": l["aliquota"], "mva": l["mva"], "pauta": l["pauta"],
                           "itens": l["grupo"].ev.itens} for l in grupo],
            "pergunta": "%s com %s para a mesma chave (NCM %s, %s>%s, origem %s, %s): nenhum campo do XML "
                        "separa. Qual vale?" % (chave[5], "; ".join(_texto_variacao(_variacao(l)) for l in grupo),
                                                chave[1], chave[2], chave[3], chave[4],
                                                SENTIDO.get(chave[0], chave[0])),
            "sugestao": "",
        })
    for chave, sentidos in sorted(por_ciu.items()):
        if len(sentidos) < 2:
            continue
        entrada = {_variacao(l) for l in sentidos.get("ENTRADA", [])}
        saida = {_variacao(l) for l in sentidos.get("SAIDA", [])}
        ids = [l["id"] for s in sorted(sentidos) for l in sentidos[s]]
        for variacao in sorted(entrada & saida, key=_ordem_variacao):
            avisos.append({"tipo": "DUPLICIDADE_CIU", "ncm": chave[0], "tributo": chave[1], "uf_origem": chave[2],
                           "uf_destino": chave[3], "orig": chave[4], "aliquota": variacao[0], "mva": variacao[1],
                           "pauta": variacao[2],
                           "linhas": [l["id"] for s in sorted(sentidos) for l in sentidos[s]
                                      if _variacao(l) == variacao],
                           "mensagem": "mesma chave da CIU nos dois sentidos: cadastrar uma vez"})
        if any(a != b for a in entrada for b in saida):
            exemplos = [r for l in (sentidos.get("ENTRADA", []) + sentidos.get("SAIDA", [])) for r in l["grupo"].ev.exemplos]
            pendencias.append({
                "id": "P" + _sha1(["CONFLITO_CIU"] + ids), "tipo": "CONFLITO_CIU", "aba": "regras_ncm",
                "escopo": "linhas", "linha_id": ",".join(ids), "celula": "", "tributo": chave[1],
                "itens": sum(l["grupo"].ev.itens for s in sentidos.values() for l in s),
                "documentos": len(set().union(*(l["grupo"].ev.documentos for s in sentidos.values() for l in s))),
                "exemplos": exemplos[:MAX_EXEMPLOS],
                "pergunta": "%s NCM %s %s>%s origem %s: entrada com %s e saída com %s. A CIU não tem sentido: as "
                            "linhas conflitam no cadastro." % (
                                chave[1], chave[0], chave[2], chave[3], chave[4],
                                " / ".join(_texto_variacao(v) for v in sorted(entrada, key=_ordem_variacao)),
                                " / ".join(_texto_variacao(v) for v in sorted(saida, key=_ordem_variacao))),
                "sugestao": "",
            })
    for numero, linha in enumerate(linhas, PRIMEIRA["regras_ncm"]):
        linha["linha_planilha"] = numero
        linha["celulas"] = propor_celulas(linha, ctx)
    return linhas, pendencias, avisos


def _contagem(contador):
    """'18 (3 itens); 20 (1 item)', do mais frequente para o menos."""
    return "; ".join("%s (%d %s)" % (valor, n, "item" if n == 1 else "itens")
                     for valor, n in sorted(contador.items(), key=lambda x: (-x[1], x[0])))


def _descricao_ncm(linha, ctx, marcas):
    """Coluna D: a descrição informada nos parâmetros ou, sem ela, o xProd mais frequente da linha.

    As marcas VALIDAR vão no fim do texto. Sem descrição nenhuma, a célula leva só a marca.
    """
    g = linha["grupo"]
    regra = "D.descricao_ncm.v2"
    informada = (ctx.ncm.get(linha["ncm"]) or "").strip()
    if informada:
        texto, estado, origem = informada, "S", ctx.origem_ncm.get(linha["ncm"], "método")
        justificativa = "descrição informada para a NCM"
    elif g.descricoes:
        ordenadas = sorted(g.descricoes.items(), key=lambda x: (-x[1], x[0]))
        texto, outras = ordenadas[0][0], len(ordenadas) - 1
        if outras:
            texto += " (e mais %d %s)" % (outras, "descrição" if outras == 1 else "descrições")
        estado, origem = "O", "xml"
        justificativa = "xProd mais frequente entre os itens da linha (%d de %d)" % (ordenadas[0][1], g.ev.itens)
    else:
        texto, estado, origem, justificativa = "", "S", "método", "nenhum item da linha traz xProd"
        if VALIDAR_NCM not in marcas:
            marcas = [VALIDAR_NCM] + marcas
    if not marcas:
        return Proposta(texto, estado, origem=origem, regra=regra, justificativa=justificativa)
    return sugerido(" | ".join(filter(None, [texto] + marcas)), regra, origem="método" if estado == "S" else "xml",
                    justificativa=justificativa + "; marca de validação acrescentada pelo método",
                    alerta=" ".join(marcas))


def _propor_ncm(linha, ctx):
    g, t = linha["grupo"], linha["tributo"]
    observados = dict(sorted(g.observados.items())) or None
    c = {}
    c["A"] = observado(SENTIDO.get(linha["sentido"], linha["sentido"]), "A.tipo_mov.v1")
    c["B"] = sugerido(ctx.status_ncm, "B.situacao.v2", origem="parâmetro" if ctx.status_do_parametro else "método",
                      justificativa="status inicial de linha gerada; nunca aprovada")
    c["C"] = observado(linha["ncm"], "C.ncm.v1")
    c["E"] = observado(t, "E.tributo.v1")
    faltas = []
    if linha["aliquota"] is not None:
        c["F"] = observado(Decimal(linha["aliquota"]), "F.aliquota.v1", justificativa="em pontos percentuais")
    elif t == "II":
        faltas.append("alíquota do II")
        c["F"] = pendente("F.aliquota.v1", "O XML não traz a alíquota do Imposto de Importação (só vBC e vII). "
                                          "Informar a alíquota da NCM %s." % linha["ncm"],
                          sugestao="vII ÷ vBC no lote: %s" % _contagem(g.observados), observados=observados)
    if t == "ICMSST":
        if linha["mva"] is not None:
            c["G"] = observado(Decimal(linha["mva"]), "G.mva.v2", justificativa="pMVAST do XML")
        else:
            faltas.append("MVA do ICMS-ST")
            c["G"] = pendente("G.mva.v2", "ICMS-ST sem pMVAST no XML (%s). Informar a MVA, ou a pauta, se a base do "
                                          "ST não usar margem." % _contagem(g.observados), observados=observados)
    if linha["pauta"] is not None:
        c["H"] = observado(Decimal(linha["pauta"]), "H.pauta.v1", observados=observados,
                           justificativa="valor por unidade tributável do XML (vUnid do IPI)")
    c["J"] = observado(linha["uf_origem"], "J.uf_origem.v1")
    c["K"] = observado(linha["uf_destino"], "K.uf_destino.v1")
    c["L"] = observado(linha["orig"], "L.orig.v1")
    marcas = ([VALIDAR_NCM] if faltas else []) + ([VALIDAR_CONFLITO] if linha.get("conflito") else [])
    c["D"] = _descricao_ncm(linha, ctx, marcas)
    return c


# ------------------------------------------------------------ verificações

def verificar_sobreposicao(linhas):
    """Levanta ErroSobreposicao se duas linhas do mesmo tributo se cruzam nas cinco dimensões."""
    grupos = collections.defaultdict(list)
    for linha in linhas:
        grupos[(linha["tributo"], linha["cfop"])].append(linha)
    pares = []
    for chave in sorted(grupos, key=lambda k: (k[0], k[1] or "")):
        lista = grupos[chave]
        for a, b in itertools.combinations(lista, 2):
            if not (_pares_cobertos(a.get("ar")) & _pares_cobertos(b.get("ar"))):
                continue
            if not _cruzam(a["participantes"], b["participantes"]):
                continue
            if not _cruzam(a["produtos"], b["produtos"]):
                continue
            pares.append((a["id"], b["id"]))
    if pares:
        raise ErroSobreposicao(pares)
    return 0


def _cruzam(x, y):
    if x == "ALL" or y == "ALL":
        return True
    return bool(set(x) & set(y))


def autoconferir(pasta, linhas, pendencias, ctx=None, itens=None, linhas_ncm=None):
    """Segundo passe: enquadra cada item próprio pela semântica do ERP e confere o resultado (seção 6.2).

    Percorre todos os tributos ativos de cada item: o item que não traz o tributo e cai numa linha dele é
    reprovado (o ERP calcularia o que o XML não mostra). Com linhas_ncm, levanta também os itens enquadrados
    em linha ALQ001 sem a chave da CIU com a mesma alíquota (informativo: vira pendência NCM_SEM_REGRA).
    """
    uf_filial = ctx.uf_filial if ctx else None
    ativos = ctx.tributos_ativos() if ctx else tributos_ativos()
    indice = collections.defaultdict(list)
    for linha in linhas:
        perfil = conferir.analisar_perfil_uf(linha["ar"]) if linha.get("ar") else None
        produtos = None if linha["produtos"] == "ALL" else set(linha["produtos"])
        participantes = None if linha["participantes"] == "ALL" else set(linha["participantes"])
        indice[(linha["tributo"], linha["sentido"], linha["cfop"])].append((linha, perfil, produtos, participantes))
    pendentes = set()
    itens_pendentes = collections.Counter()
    for p in pendencias:
        if p["tipo"] != "PERFIL_INSEPARAVEL":
            continue
        op = p["operacao"]
        for c in p["produtos"]:
            pendentes.add((op["tributo"], op["sentido"], op["cfop"], c))
        itens_pendentes[op["tributo"]] += p["itens"]
    ciu = None
    if linhas_ncm is not None:
        ciu = collections.defaultdict(set)
        for l in linhas_ncm:
            ciu[(l["ncm"], l["tributo"], l["uf_origem"], l["uf_destino"], l["orig"])].add(l["aliquota"])
    tags_ncm = {t: (grupo, tag) for t, grupo, tag in TRIBUTOS_NCM if tag}
    faltas_ncm = {}
    mais_de_uma, divergentes, sem_linha = (collections.Counter() for _ in range(3))
    sem_linha_fora, com_linha_pendente, sem_tributo = (collections.Counter() for _ in range(3))
    exemplos = collections.defaultdict(list)
    fonte = itens if itens is not None else ler_itens(pasta)
    for item in fonte:
        if item.get("grupo") not in PROPRIOS:
            continue
        par, _ = par_do_item(item, uf_filial)
        cprod = item.get("cProd") or ""
        dono = participante(item)
        presentes = dict(tributos_do_item(item, ativos))
        for tributo in ativos:
            chave = (tributo, item.get("sentido"), item.get("CFOP"))
            candidatas = indice.get(chave, [])
            pendente_ = chave + (cprod,) in pendentes
            if tributo not in presentes and not candidatas and not pendente_:
                continue
            achadas = [l for l, perfil, produtos, participantes in candidatas
                       if (perfil is None or cobre(perfil, par))
                       and (participantes is None or dono in participantes)
                       and (produtos is None or cprod in produtos)]
            motivo = None
            if tributo not in presentes:
                if achadas:
                    sem_tributo[tributo] += 1
                    motivo = "sem_tributo_enquadrado"
                elif pendente_:
                    sem_linha[tributo] += 1
            elif len(achadas) > 1:
                mais_de_uma[tributo] += 1
                motivo = "mais_de_uma_linha"
            elif not achadas:
                sem_linha[tributo] += 1
                if not pendente_:
                    sem_linha_fora[tributo] += 1
                    motivo = "sem_linha_fora_de_pendencia"
            else:
                if pendente_:
                    com_linha_pendente[tributo] += 1
                    motivo = "com_linha_e_pendente"
                if tratamento(item, tributo, presentes[tributo]) != achadas[0]["T"]:
                    divergentes[tributo] += 1
                    motivo = "tratamento_divergente"
                elif ciu is not None and tributo in tags_ncm:
                    _conferir_ciu(item, tributo, tags_ncm[tributo], par, achadas[0], ciu, faltas_ncm)
            if motivo and len(exemplos[motivo]) < MAX_EXEMPLOS:
                exemplos[motivo].append({"ref": item.get("ref"), "tributo": tributo})
    tributos = sorted(set(sem_linha) | set(itens_pendentes), key=ORDEM_TRIBUTOS.index)
    soma_diverge = {t: {"sem_linha": sem_linha[t], "pendencias": itens_pendentes[t]}
                    for t in tributos if sem_linha[t] != itens_pendentes[t]}
    resultado = {
        "itens_em_mais_de_uma_linha": dict(sorted(mais_de_uma.items())),
        "tratamento_divergente": dict(sorted(divergentes.items())),
        "itens_sem_linha": {t: sem_linha[t] for t in tributos},
        "itens_em_pendencias": {t: itens_pendentes[t] for t in tributos},
        "sem_linha_fora_de_pendencia": dict(sorted(sem_linha_fora.items())),
        "com_linha_e_pendente": dict(sorted(com_linha_pendente.items())),
        "sem_tributo_enquadrado": dict(sorted(sem_tributo.items())),
        "soma_divergente": soma_diverge,
        "exemplos": {k: v for k, v in sorted(exemplos.items())},
    }
    resultado["ok"] = not (mais_de_uma or divergentes or sem_linha_fora or com_linha_pendente or sem_tributo
                           or soma_diverge)
    if ciu is not None:
        resultado["ncm_sem_regra"] = [faltas_ncm[k] for k in sorted(faltas_ncm, key=repr)]
    return resultado


def _conferir_ciu(item, tributo, grupo_tag, par, linha, ciu, faltas):
    """Item em linha ALQ001: a CIU precisa ter (NCM, tributo, UFs, orig) com a alíquota do XML (sem sentido)."""
    k = linha.get("celulas", {}).get("K")
    if k is None or not isinstance(k.valor, str) or not k.valor.startswith("ALQ001"):
        return
    grupo, tag = grupo_tag
    if comum.situacao_aliquota(item, grupo, tag) != "positivo":
        return
    aliquota = comum.num(comum.tributo(item, grupo).get(tag))
    chave = (item.get("NCM"), tributo, par[0], par[1], comum.tributo(item, "ICMS").get("orig"))
    existentes = ciu.get(chave, set())
    if aliquota in existentes:
        return
    falta = faltas.get((chave, aliquota))
    if falta is None:
        falta = faltas[(chave, aliquota)] = {
            "tributo": tributo, "ncm": chave[0], "uf_origem": chave[2], "uf_destino": chave[3], "orig": chave[4],
            "aliquota": aliquota, "aliquotas_na_aba": sorted((a for a in existentes if a is not None), key=Decimal),
            "linhas": [],
            "modelos": {}, "_ev": conferir.Evidencia()}
    falta["_ev"].somar(item)
    if linha["id"] not in falta["linhas"]:
        falta["linhas"].append(linha["id"])
    modelo = item.get("mod") or "-"
    falta["modelos"][modelo] = falta["modelos"].get(modelo, 0) + 1


def pendencias_ncm_sem_regra(faltas):
    """Uma pendência NCM_SEM_REGRA por chave da CIU que falta para itens enquadrados em linha ALQ001."""
    saida = []
    for f in faltas:
        ev = f["_ev"]
        chave = "NCM %s %s>%s origem %s" % (f["ncm"], f["uf_origem"] or "?", f["uf_destino"] or "?", f["orig"] or "?")
        if f["aliquotas_na_aba"]:
            situacao = "a aba Regras por NCM tem essa chave só com %s" % "/".join(f["aliquotas_na_aba"])
        else:
            situacao = "a aba Regras por NCM não tem essa chave (o índice fica zero)"
        nfce = " Itens de NFC-e ficam fora do recorte da aba NCM." if f["modelos"].get("65") else ""
        saida.append({
            "id": "P" + _sha1(["NCM_SEM_REGRA", f["tributo"], f["ncm"], f["uf_origem"], f["uf_destino"], f["orig"],
                               f["aliquota"]]),
            "tipo": "NCM_SEM_REGRA", "aba": "regras_ncm", "escopo": "linhas", "linha_id": ",".join(sorted(f["linhas"])),
            "celula": "", "tributo": f["tributo"], "itens": ev.itens, "documentos": len(ev.documentos),
            "exemplos": list(ev.exemplos),
            "pergunta": "%s %s%% no XML para %s em linha da Jornada com ALQ001, mas %s.%s Incluir a linha na aba NCM "
                        "ou separar a regra." % (f["tributo"], f["aliquota"], chave, situacao, nfce),
            "sugestao": "linha NCM: %s %s %s>%s origem %s alíquota %s" % (
                f["tributo"], f["ncm"], f["uf_origem"] or "?", f["uf_destino"] or "?", f["orig"] or "?",
                f["aliquota"]),
        })
    return saida


def ncm_sem_regra_json(faltas):
    return [dict({k: v for k, v in f.items() if k != "_ev"}, itens=f["_ev"].itens) for f in faltas]


def pendencias_devolucao(linhas):
    """Linhas com itens de devolução (finNFe 4): a regra só atua em devolução sem item de origem."""
    saida = []
    for linha in linhas:
        g = linha["grupo"]
        if not g.devolucao:
            continue
        saida.append({
            "id": "P" + _sha1(["DEVOLUCAO", linha["id"]]), "tipo": "DEVOLUCAO", "aba": "jornada", "escopo": "linha",
            "linha_id": linha["id"], "celula": "", "tributo": linha["tributo"], "itens": g.devolucao,
            "documentos": len(g.documentos), "exemplos": list(g.exemplos), "pergunta": PERGUNTA["DEVOLUCAO"],
            "sugestao": "",
        })
    return saida


def verificar_celulas(linhas_j, linhas_n, ctx):
    """Consistência das células (seção 6.3). Devolve a lista de falhas."""
    falhas = []
    listas = ctx.modelo.listas
    for aba, linhas in (("jornada", linhas_j), ("regras_ncm", linhas_n)):
        validadas = ctx.modelo.validadas[aba]
        for linha in linhas:
            c = linha["celulas"]
            onde = "%s linha %d" % (aba, linha["linha_planilha"])
            for col, p in c.items():
                valor = p.valor
                if p.estado == "P" and valor is not None:
                    falhas.append("%s %s: célula pendente com valor" % (onde, col))
                if isinstance(valor, str):
                    if unidades_utf16(valor) > LIMITE_CELULA:
                        falhas.append("%s %s: texto acima de %d caracteres" % (onde, col, LIMITE_CELULA))
                    texto = "" if (aba, col) in TEXTO_LIVRE else comum.chave_texto(valor)
                    if "VALIDAR" in texto:
                        falhas.append("%s %s: VALIDAR na célula" % (onde, col))
                    if "EXCETO" in texto and not (aba == "jornada" and col == "AR"):
                        falhas.append("%s %s: EXCETO fora de AR" % (onde, col))
                if aba == "jornada" and col in NAO_NUMERO and p.tipo == "número":
                    falhas.append("%s %s: número em coluna de código" % (onde, col))
                if col in validadas and p.tipo == "texto" and valor not in listas.get(validadas[col], []):
                    falhas.append("%s %s: valor fora da lista %s" % (onde, col, validadas[col]))
            if aba == "jornada":
                k, i = c.get("K"), c.get("I")
                if k is not None and k.tipo == "número" and k.valor == 0 and i is not None and i.valor and \
                        not str(i.valor).startswith("BC0003"):
                    falhas.append("%s: K zero com base %r" % (onde, i.valor))
                j = c.get("J")
                if j is not None and j.tipo == "número" and j.valor > 0 and \
                        (c.get("AJ") is None or c["AJ"].estado != "P"):
                    falhas.append("%s: J > 0 sem pendência em AJ" % onde)
    return falhas


def verificar_ncm(linhas_j, linhas_n):
    """Chave completa sem repetição (falha); ALQ001 sem linha na aba NCM e tributo da aba sem regra (avisos)."""
    falhas, avisos = [], []
    vistas = collections.Counter((l["sentido"], l["ncm"], l["uf_origem"], l["uf_destino"], l["orig"], l["tributo"],
                                  l["aliquota"], l.get("mva"), l.get("pauta")) for l in linhas_n)
    falhas.extend("chave NCM repetida: %s" % "/".join("-" if parte is None else str(parte) for parte in k)
                  for k, n in sorted(vistas.items(), key=repr) if n > 1)
    presentes = {(l["tributo"], l["sentido"]) for l in linhas_n}
    for linha in linhas_j:
        k = linha["celulas"].get("K")
        if k is not None and isinstance(k.valor, str) and k.valor.startswith("ALQ001") and \
                (linha["tributo"], linha["sentido"]) not in presentes:
            avisos.append({"tipo": "ALQ001_SEM_LINHA_NCM", "linha": linha["id"], "tributo": linha["tributo"],
                           "sentido": SENTIDO.get(linha["sentido"], linha["sentido"])})
    na_jornada = {l["tributo"] for l in linhas_j}
    por_tributo = collections.Counter(l["tributo"] for l in linhas_n)
    for tributo in ORDEM_TRIBUTOS_NCM:
        if por_tributo[tributo] and tributo not in na_jornada:
            avisos.append({"tipo": "NCM_SEM_REGRA_NA_JORNADA", "tributo": tributo, "linhas": por_tributo[tributo],
                           "mensagem": "a aba Regras por NCM tem linhas de tributo sem regra na Jornada Unificada: "
                                       "o gerador não monta a regra de FCP próprio (FECPIC) nem de FCP-ST (FCPST), "
                                       "e nota de terceiros não gera linha na Jornada"})
    return falhas, avisos


# --------------------------------------------------------- estado e saídas

def _valor_json(p):
    if p.valor is None:
        return None
    if p.tipo == "número" or (p.tipo == "fórmula" and not isinstance(p.valor, str)):
        return comum.num(p.valor)
    return p.valor


def _evidencia_da_linha(linha):
    g = linha["grupo"]
    ev = g.ev if isinstance(g, GrupoNcm) else g
    return {"itens": ev.itens, "documentos": len(ev.documentos), "exemplos": list(ev.exemplos)[:MAX_EXEMPLOS]}


def registros_de_estado(linhas_j, linhas_n, modelo):
    """Um registro por célula escrita ou pendente, mais um registro global por coluna vazia por desenho."""
    registros = []
    for aba, linhas, globais, colunas in (("jornada", linhas_j, GLOBAIS_JORNADA, COLUNAS_JORNADA),
                                          ("regras_ncm", linhas_n, GLOBAIS_NCM, COLUNAS_NCM)):
        cabecalhos = modelo.cabecalhos.get(aba, {})
        primeira = PRIMEIRA[aba]
        ultima = primeira + max(len(linhas), 1) - 1
        for col in globais:
            registros.append(_registro(modelo, aba, "%s%d:%s%d" % (col, primeira, col, ultima), primeira, None, col,
                                       cabecalhos.get(col), pendente("%s.global.v1" % col, _pergunta_global(aba, col)),
                                       None))
        for linha in linhas:
            ev = _evidencia_da_linha(linha)
            for col in sorted(linha["celulas"], key=planilha.coluna_para_numero):
                p = linha["celulas"][col]
                registros.append(_registro(modelo, aba, "%s%d" % (col, linha["linha_planilha"]),
                                           linha["linha_planilha"], linha["id"], col, cabecalhos.get(col), p, ev))
    registros.sort(key=lambda r: (r["aba"], r["_linha"], planilha.coluna_para_numero(r["coluna"]), r["celula"]))
    for r in registros:
        del r["_linha"]
    return registros


def _pergunta_global(aba, col):
    if aba == "regras_ncm":
        if col == "H":
            return ("PAUTA: o gerador só preenche quando o XML traz o valor por unidade (vUnid do IPI). Nas demais "
                    "linhas o XML não informa pauta: é decisão do Fiscal.")
        return "MAJORAÇÃO é decisão do Fiscal: o XML não informa."
    textos = {
        "C": "Código da regra (F2B_REGRA): só código existente; o gerador não cria código.",
        "M": "Majoração: o mecanismo (F2B_TRBMAJ ou CIU_MAJORA) é decisão do Fiscal.",
        "AF": "Regra de apuração (cumulativo ou não cumulativo) é decisão do Fiscal.",
        "AQ": "Indicador de operação: fora do piloto.",
    }
    return textos.get(col, "Regra financeira, de título ou de retenção: fora do piloto (NF-e não informa).")


def _registro(modelo, aba, celula, numero, linha_id, col, cabecalho, p, ev):
    evidencia = None
    if ev is not None:
        evidencia = dict(ev, linha_id=linha_id, valores_observados=p.observados)
    return {
        "_linha": numero, "modelo_sha256": modelo.sha256, "gerador": VERSAO, "aba": aba, "celula": celula,
        "linha_id": linha_id, "coluna": col, "cabecalho": cabecalho, "valor_modelo": None, "valor": _valor_json(p),
        "tipo": p.tipo, "estado": p.estado, "origem": p.origem, "regra": p.regra, "justificativa": p.justificativa,
        "alerta": p.alerta, "evidencia": evidencia, "pergunta": p.pergunta, "sugestao": p.sugestao,
        "pendencia": p.pendencia if p.estado == "P" else None, "responsavel": None, "data_decisao": None,
    }


def pendencias_de_celulas(registros):
    saida = []
    for r in registros:
        if r["estado"] != "P":
            continue
        ev = r["evidencia"] or {}
        saida.append({
            "id": "P" + _sha1([r["aba"], r["celula"], r["regra"]]), "tipo": r["pendencia"] or "CAMPO_FISCAL",
            "aba": r["aba"], "escopo": "global" if r["linha_id"] is None else "celula",
            "linha_id": r["linha_id"] or "", "celula": r["celula"], "pergunta": r["pergunta"],
            "itens": ev.get("itens", ""), "documentos": ev.get("documentos", ""), "exemplos": ev.get("exemplos", []),
            "sugestao": r["sugestao"] or "",
        })
    return saida


def pendencias_globais(acc):
    saida = []
    if acc.terceiros:
        itens = sum(ev.itens for ev, _ in acc.terceiros.values())
        docs = set().union(*(ev.documentos for ev, _ in acc.terceiros.values()))
        exemplos = [r for chave in sorted(acc.terceiros) for r in acc.terceiros[chave][0].exemplos][:MAX_EXEMPLOS]
        saida.append({"id": "P" + _sha1(["TERCEIROS_CFOP_INTERNO"]), "tipo": "TERCEIROS_CFOP_INTERNO",
                      "aba": "jornada", "escopo": "global", "linha_id": "", "celula": "", "itens": itens,
                      "documentos": len(docs), "exemplos": exemplos,
                      "pergunta": "Notas de terceiros trazem o CFOP do emitente: informar o CFOP de entrada e o "
                                  "código interno do produto para gerar as linhas de ENTRADA.",
                      "sugestao": "ver candidatos_terceiros.json"})
    saida.append({"id": "P" + _sha1(["ISS_RETENCOES"]), "tipo": "ISS_RETENCOES", "aba": "jornada", "escopo": "global",
                  "linha_id": "", "celula": "", "itens": "", "documentos": "", "exemplos": [],
                  "pergunta": "ISS e retenções (PIS, COFINS, CSLL, IR, INSS) não vêm na NF-e do lote: informar as "
                              "linhas de serviço tomado.", "sugestao": ""})
    saida.append({"id": "P" + _sha1(["VIGENCIA"]), "tipo": "VIGENCIA", "aba": "jornada", "escopo": "global",
                  "linha_id": "", "celula": "", "itens": "", "documentos": "", "exemplos": [],
                  "pergunta": "Vigência inicial das regras: a Jornada não tem coluna (R10). Informar.", "sugestao": ""})
    return saida


CAMPOS_TSV = ("id", "aba", "escopo", "linha_id", "tipo", "pergunta", "itens", "documentos", "exemplos", "sugestao")


def _tsv(valor):
    if isinstance(valor, (list, tuple)):
        valor = "; ".join(str(v) for v in valor)
    return re.sub(r"[\t\r\n]+", " ", "" if valor is None else str(valor))


def gravar_pendencias(caminho, pendencias):
    with open(caminho, "w", encoding="utf-8", newline="\n") as arq:
        arq.write("\t".join(CAMPOS_TSV) + "\n")
        for p in sorted(pendencias, key=lambda x: x["id"]):
            arq.write("\t".join(_tsv(p.get(campo)) for campo in CAMPOS_TSV) + "\n")


def _linha_json(linha):
    if linha["aba"] == "regras_ncm":
        g = linha["grupo"]
        ev = g.ev.como_dict()
        ev.update({"terceiros": g.terceiros, "descricoes": len(g.descricoes),
                   "observados": dict(sorted(g.observados.items()))})
        d = linha["celulas"].get("D")
        return {"id": linha["id"], "aba": "regras_ncm", "linha_planilha": linha["linha_planilha"],
                "tributo": linha["tributo"], "sentido": SENTIDO.get(linha["sentido"], linha["sentido"]), "cfop": None,
                "ncm": linha["ncm"], "uf_origem": linha["uf_origem"], "uf_destino": linha["uf_destino"],
                "orig": linha["orig"], "aliquota": linha["aliquota"], "mva": linha.get("mva"),
                "pauta": linha.get("pauta"), "validar": bool(d is not None and d.alerta), "evidencia": ev,
                "evidencia_unica": g.ev.itens == 1}
    g = linha["grupo"]
    ev = g.como_dict()
    ev.update({
        "por_grupo": dict(sorted(g.por_grupo.items())), "ncms": len([n for n in g.ncm if n != "-"]),
        "orig": dict(sorted(g.orig.items())),
        "natOp": dict(sorted(g.natop.items(), key=lambda x: (-x[1], x[0]))[:3]),
        "cBenef": dict(sorted(g.cbenef.items())), "memoria": dict(sorted(g.testes.items())),
        "duplicata": g.duplicata(), "participantes": len(g.participantes),
    })
    return {"id": linha["id"], "aba": "jornada", "linha_planilha": linha["linha_planilha"], "tributo": linha["tributo"],
            "sentido": SENTIDO.get(linha["sentido"], linha["sentido"]), "cfop": linha["cfop"],
            "tratamento": list(linha["T"]), "produtos": linha["produtos"], "participantes": linha["participantes"],
            "pares_uf": {"%s>%s" % (o or "?", d or "?"): n for (o, d), n in sorted(
                linha["pares"].items(), key=lambda x: (x[0][0] or "", x[0][1] or ""))},
            "pares_uf_inferidos": linha["inferidos"], "evidencia": ev, "evidencia_unica": g.itens == 1}


def candidatos_terceiros(acc):
    saida = []
    for (tributo, cfop, cst), (ev, ncms) in sorted(acc.terceiros.items(),
                                                     key=lambda x: (ORDEM_TRIBUTOS.index(x[0][0]), x[0][1], x[0][2])):
        registro = {"tributo": tributo, "cfop_emitente": cfop, "cst": cst or None, "ncms": len(ncms)}
        registro.update(ev.como_dict())
        saida.append(registro)
    return saida


def sugestoes_perfil_operacao(linhas):
    """Linhas iguais em tudo menos o CFOP: candidatas a um perfil de operação agrupado (não se fundem)."""
    grupos = collections.defaultdict(list)
    for linha in linhas:
        assinatura = tuple(sorted((col, repr(p.valor)) for col, p in linha["celulas"].items()
                                  if col not in ("E", "F", "G", "AT")))
        grupos[(linha["tributo"], assinatura)].append(linha)
    saida = []
    for (tributo, _), ls in grupos.items():
        if len(ls) > 1:
            saida.append({"tributo": tributo, "cfops": sorted({l["cfop"] for l in ls}, key=_inteiro),
                          "linhas": [l["id"] for l in ls]})
    return sorted(saida, key=lambda s: (ORDEM_TRIBUTOS.index(s["tributo"]), s["linhas"]))


class Resultado:
    pass


def _ler_opcional(pasta, nome):
    caminho = os.path.join(pasta, nome)
    return comum.ler_json(caminho) if os.path.exists(caminho) else {}


def processar(pasta, modelo, params, sem_difal=False, itens=None):
    """Executa os dois passes e as verificações, sem gravar nada."""
    inventario = _ler_opcional(pasta, "inventario.json")
    resumo_lote = _ler_opcional(pasta, "resumo.json")
    cnpj = inventario.get("cnpj_filial") or resumo_lote.get("cnpj_filial")
    fonte = itens if itens is not None else ler_itens(pasta)
    acc = acumular(fonte, cnpj, sem_difal)
    datas = sorted(acc.datas)
    periodo = (datas[0], datas[-1]) if datas else None
    if not acc.itens:
        raise ErroGerador(USO, "itens.jsonl sem nenhum item em %s" % pasta)
    ctx = Contexto(modelo, params, cnpj, uf_da_filial(acc, cnpj), periodo, sem_difal)

    r = Resultado()
    r.acc, r.ctx, r.modelo, r.params = acc, ctx, modelo, params
    r.ncm, pend_ncm, avisos_ncm = montar_ncm(acc, ctx)
    r.jornada, pend_jornada, r.perfis = montar_jornada(acc, modelo, params, ctx)
    falhas = []
    try:
        verificar_sobreposicao(r.jornada)
        r.sobreposicao = []
    except ErroSobreposicao as erro:
        r.sobreposicao = erro.pares
        falhas.append("sobreposição: %d par(es)" % len(erro.pares))
    r.autoconferencia = autoconferir(pasta, r.jornada, pend_jornada, ctx, itens, r.ncm)
    faltas_ncm = r.autoconferencia.pop("ncm_sem_regra")
    r.autoconferencia["ncm_sem_regra"] = ncm_sem_regra_json(faltas_ncm)
    if not r.autoconferencia["ok"]:
        falhas.append("autoconferência falhou")
    r.celulas = verificar_celulas(r.jornada, r.ncm, ctx)
    falhas.extend(r.celulas[:50])
    falhas_ncm, avisos_alq = verificar_ncm(r.jornada, r.ncm)
    falhas.extend(falhas_ncm)
    r.falhas = falhas
    r.estado = registros_de_estado(r.jornada, r.ncm, modelo)
    r.pendencias = (pend_jornada + pend_ncm + pendencias_ncm_sem_regra(faltas_ncm) + pendencias_devolucao(r.jornada)
                    + pendencias_globais(acc) + pendencias_do_lote(acc) + pendencias_de_celulas(r.estado))
    r.resumo = _resumo(r, inventario, resumo_lote, avisos_ncm + avisos_alq, pend_jornada)
    return r


def _resumo(r, inventario, resumo_lote, avisos, pend_jornada):
    acc, ctx = r.acc, r.ctx
    datas = sorted(acc.datas)
    celulas = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    for reg in r.estado:
        celulas[reg["aba"]][reg["coluna"]][reg["estado"]] += 1
    linhas_por = collections.defaultdict(collections.Counter)
    for l in r.jornada:
        linhas_por["jornada_tributo"][l["tributo"]] += 1
        linhas_por["jornada_sentido"][SENTIDO.get(l["sentido"], l["sentido"])] += 1
    for l in r.ncm:
        linhas_por["ncm_tributo"][l["tributo"]] += 1
        linhas_por["ncm_sentido"][SENTIDO.get(l["sentido"], l["sentido"])] += 1
    avisos = list(avisos)
    for l in r.jornada:
        if l["produtos"] == "ALL":
            continue
        estranhos = [c for c in l["produtos"] if not c.isdigit() or len(c) == 8]
        if estranhos:
            avisos.append({"tipo": "CPROD_FORA_DO_PADRAO", "linha": l["id"], "produtos": estranhos[:20],
                           "mensagem": "cProd não numérico ou de 8 dígitos: a conferência não lê"})
        if l["celulas"]["AU"].estado == "P":
            avisos.append({"tipo": "AU_ACIMA_DO_LIMITE", "linha": l["id"], "produtos": len(l["produtos"])})
    avisos.extend({"tipo": "PARAMETRO", "mensagem": m} for m in r.params.get("avisos", []))
    if not acc.proprios:
        avisos.append({"tipo": "SEM_ITEM_PROPRIO", "mensagem": "lote sem item próprio: a Jornada fica vazia"})
    especificas = [p for p in r.pendencias if p["tipo"] != "CAMPO_FISCAL" and p["escopo"] != "celula"]
    xmls_chave = sorted({ref for p in especificas for ref in p.get("exemplos") or []})
    return {
        "versao_gerador": VERSAO,
        "modelo_sha256": r.modelo.sha256,
        "escopo": {
            "cnpj_filial": ctx.cnpj_filial, "uf_filial": ctx.uf_filial,
            "codigo_filial": ctx.filiais.get(ctx.cnpj_filial or ""),
            "periodo": {"inicio": datas[0], "fim": datas[-1]} if datas else None,
            "meses": sorted({d[:7] for d in datas}),
            "xmls": (resumo_lote.get("arquivos") or {}).get("xml"),
            "itens": acc.itens,
            "por_grupo": {g: {"documentos": len(acc.documentos[g]), "itens": n}
                          for g, n in sorted(acc.por_grupo.items(), key=lambda x: str(x[0]))},
            "sem_difal": ctx.sem_difal,
        },
        "parametros": sorted(r.params.get("chaves", [])),
        "criterios_de_separacao": CRITERIOS,
        "contagens": {
            "linhas": {"jornada": len(r.jornada), "regras_ncm": len(r.ncm)},
            "jornada_por_tributo": {t: linhas_por["jornada_tributo"][t] for t in ORDEM_TRIBUTOS
                                    if linhas_por["jornada_tributo"][t]},
            "jornada_por_sentido": dict(sorted(linhas_por["jornada_sentido"].items())),
            "ncm_por_tributo": {t: linhas_por["ncm_tributo"][t] for t in ORDEM_TRIBUTOS_NCM
                                if linhas_por["ncm_tributo"][t]},
            "ncm_por_sentido": dict(sorted(linhas_por["ncm_sentido"].items())),
            "ncm_com_validar": sum(1 for l in r.ncm if l["celulas"]["D"].alerta),
            "celulas": {aba: {col: dict(sorted(e.items())) for col, e in sorted(
                cols.items(), key=lambda x: planilha.coluna_para_numero(x[0]))} for aba, cols in sorted(celulas.items())},
            "celulas_por_estado": dict(sorted(collections.Counter(reg["estado"] for reg in r.estado).items())),
            "pendencias_por_tipo": dict(sorted(collections.Counter(p["tipo"] for p in r.pendencias).items())),
        },
        "verificacoes": {
            "ok": not r.falhas,
            "falhas": r.falhas,
            "sobreposicao": [list(p) for p in r.sobreposicao],
            "autoconferencia": r.autoconferencia,
            "celulas": r.celulas,
        },
        "avisos": avisos,
        "perfis_inseparaveis": [
            {k: p[k] for k in ("id", "operacao", "produtos", "por_tratamento", "separadores", "itens", "documentos",
                               "exemplos")} for p in pend_jornada],
        "sugestao_perfil_operacao": sugestoes_perfil_operacao(r.jornada),
        "xmls_chave": xmls_chave,
    }


def gravar_saidas(r, pasta):
    """Grava os arquivos paralelos (tudo menos o .xlsx)."""
    os.makedirs(pasta, exist_ok=True)
    comum.gravar_json(os.path.join(pasta, "linhas.json"), [_linha_json(l) for l in r.jornada + r.ncm])
    comum.gravar_jsonl(os.path.join(pasta, "estado.jsonl"), r.estado)
    gravar_pendencias(os.path.join(pasta, "pendencias.tsv"), r.pendencias)
    comum.gravar_json(os.path.join(pasta, "perfis.json"), r.perfis)
    comum.gravar_json(os.path.join(pasta, "candidatos_terceiros.json"), candidatos_terceiros(r.acc))
    comum.gravar_json(os.path.join(pasta, "resumo.json"), r.resumo)


# ----------------------------------------------------------------- .xlsx

def valores_xlsx(linhas):
    saida = []
    for linha in linhas:
        valores = {}
        for col, p in linha["celulas"].items():
            if p.tipo in ("texto", "número", "fórmula"):
                valores[col] = p.valor
        saida.append(valores)
    return saida


def validar_cliente(cliente):
    """Recusa (código 2) o cliente cujo nome de aba o Excel não aceita; a regra é a de xlsx.nome_da_aba."""
    if cliente is None:
        return
    try:
        _xlsx().nome_da_aba(cliente)
    except ValueError as erro:
        raise ErroGerador(USO, "nome de cliente inválido para a aba: %s" % erro)


def nome_do_arquivo(cliente):
    return "%s - Mapeamento Configurador de Tributos.xlsx" % (cliente or "(Cliente)")


def gravar_xlsx(modelo, destino, jornada, ncm, params):
    """Grava a planilha por motor/xlsx.py e confere a releitura. Devolve a lista de divergências."""
    modulo = _xlsx()
    try:
        modulo.gravar_modelo(modelo.caminho, destino, valores_xlsx(jornada), valores_xlsx(ncm),
                             nome_cliente=params.get("cliente"), autor=AUTOR)
        modulo.validar_pacote(destino)
    except (modulo.ErroModelo, ValueError) as erro:
        return ["gravação: %s" % erro]
    return conferir_releitura(destino, jornada, ncm)


def conferir_releitura(destino, jornada, ncm):
    saidas = planilha.montar_saidas(destino)
    divergencias = []
    for papel, linhas in (("jornada", jornada), ("regras_ncm", ncm)):
        lidos = {reg["linha"]: reg["colunas"] for reg in saidas[papel + ".json"].get("registros", [])}
        for linha in linhas:
            colunas = lidos.get(linha["linha_planilha"], {})
            for col in (COLUNAS_JORNADA if papel == "jornada" else COLUNAS_NCM):
                p = linha["celulas"].get(col)
                lido = colunas.get(col, {})
                if not _mesmo_valor(p, lido):
                    divergencias.append("%s %s%d: esperado %r, lido %r" % (
                        papel, col, linha["linha_planilha"], None if p is None else p.valor, lido.get("valor")))
                    if len(divergencias) >= 50:
                        return divergencias
    return divergencias


def _mesmo_valor(p, lido):
    valor = lido.get("valor")
    if p is None or p.valor is None:
        return valor in (None, "") and "formula" not in lido
    if p.tipo == "fórmula":
        if not lido.get("formula"):
            return False
        if isinstance(p.valor, str):
            return (valor or "") == p.valor
        return lido.get("tipo") == "numero" and comum.dec(lido.get("bruto")) == comum.dec(p.valor)
    if p.tipo == "texto":
        return lido.get("tipo") == "texto" and valor == p.valor
    return lido.get("tipo") == "numero" and comum.dec(lido.get("bruto")) == comum.dec(p.valor)


# -------------------------------------------------------------- principal

def _dentro(caminho, pasta):
    caminho, pasta = os.path.realpath(caminho), os.path.realpath(pasta)
    return caminho == pasta or caminho.startswith(pasta + os.sep)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Gera a planilha de mapeamento a partir do lote extraído.")
    parser.add_argument("pasta_execucao")
    parser.add_argument("--modelo", default=MODELO_PADRAO)
    parser.add_argument("--parametros", help="padrão: <pasta_execucao>/parametros.json, se existir")
    parser.add_argument("--saida", help="padrão: <pasta_execucao>/geracao")
    parser.add_argument("--substituir", action="store_true", help="substitui a pasta de saída existente")
    parser.add_argument("--sem-difal", action="store_true", help="não gera DIFAL nem FCPCMP (FCP do diferencial)")
    args = parser.parse_args(argv)
    try:
        return executar(args)
    except ErroGerador as erro:
        print("Erro: %s" % erro, file=sys.stderr)
        return erro.codigo


def _geracao_anterior(pasta):
    """A pasta é uma saída deste gerador: só os arquivos conhecidos e resumo.json com versao_gerador gerar/…"""
    if os.path.islink(pasta) or not os.path.isdir(pasta):
        return False
    nomes = os.listdir(pasta)
    planilhas = [n for n in nomes if n.endswith(SUFIXO_XLSX)]
    if len(planilhas) > 1 or set(nomes) - set(ARQUIVOS_DA_SAIDA) - set(planilhas):
        return False
    if any(not os.path.isfile(os.path.join(pasta, n)) or os.path.islink(os.path.join(pasta, n)) for n in nomes):
        return False
    try:
        resumo = comum.ler_json(os.path.join(pasta, "resumo.json"))
    except (OSError, ValueError):
        return False
    return isinstance(resumo, dict) and str(resumo.get("versao_gerador") or "").startswith("gerar/")


def validar_uso(pasta, saida, modelo_caminho, caminho_params, substituir):
    """Recusas de uso (código 2) antes de ler o lote: nada de apagar o que não é uma geração anterior."""
    itens = os.path.join(pasta, "itens.jsonl")
    if not os.path.isfile(itens):
        raise ErroGerador(USO, "itens.jsonl não encontrado (ou não é arquivo) em %s" % pasta)
    if not os.path.isfile(modelo_caminho):
        raise ErroGerador(USO, "modelo não encontrado: %s" % modelo_caminho)
    if _dentro(saida, modelo_caminho) or _dentro(saida, PASTA_DOCS) or _dentro(modelo_caminho, saida):
        raise ErroGerador(USO, "a saída não pode ser o modelo nem ficar dentro de docs/")
    if _dentro(pasta, saida) or (caminho_params and _dentro(caminho_params, saida)):
        raise ErroGerador(USO, "a saída não pode ser a pasta de execução nem conter a execução ou os parâmetros")
    if os.path.lexists(saida):
        if not substituir:
            raise ErroGerador(USO, "a pasta de saída já existe (use --substituir): %s" % saida)
        if not _geracao_anterior(saida):
            raise ErroGerador(USO, "a saída existe e não é uma geração anterior deste gerador (só os arquivos "
                              "gerados e resumo.json com versao_gerador gerar/…); não será apagada: %s" % saida)
    pai = os.path.dirname(saida)
    if os.path.lexists(pai) and not os.path.isdir(pai):
        raise ErroGerador(USO, "o caminho que receberia a saída não é uma pasta: %s" % pai)


def executar(args):
    pasta = args.pasta_execucao
    saida = os.path.abspath(args.saida or os.path.join(pasta, "geracao"))
    modelo_caminho = os.path.abspath(args.modelo)
    caminho_params = args.parametros
    if caminho_params is None and os.path.exists(os.path.join(pasta, "parametros.json")):
        caminho_params = os.path.join(pasta, "parametros.json")
    validar_uso(pasta, saida, modelo_caminho, caminho_params, args.substituir)
    params = ler_parametros(caminho_params)
    validar_cliente(params.get("cliente"))

    sha_antes = sha256_arquivo(modelo_caminho)
    modelo = carregar_modelo(modelo_caminho)
    r = processar(pasta, modelo, params, args.sem_difal)

    os.makedirs(os.path.dirname(saida), exist_ok=True)
    temporaria = tempfile.mkdtemp(prefix="." + os.path.basename(saida) + ".", suffix=".tmp",
                                  dir=os.path.dirname(saida))
    try:
        os.chmod(temporaria, 0o777 & ~_umask())
        codigo = OK
        if r.falhas:
            codigo = VERIFICACAO
        else:
            destino = os.path.join(temporaria, nome_do_arquivo(params.get("cliente")))
            divergencias = gravar_xlsx(modelo, destino, r.jornada, r.ncm, params)
            if divergencias:
                r.falhas.extend(divergencias)
                r.resumo["verificacoes"]["ok"] = False
                r.resumo["verificacoes"]["falhas"] = r.falhas
                if os.path.exists(destino):
                    os.remove(destino)
                codigo = VERIFICACAO
        gravar_saidas(r, temporaria)
        if sha256_arquivo(modelo_caminho) != sha_antes:
            raise ErroGerador(MODELO_ALTERADO, "o modelo mudou durante a geração")
        if os.path.lexists(saida):
            if not _geracao_anterior(saida):
                raise ErroGerador(USO, "a saída mudou durante a geração e não é mais uma geração anterior: %s" % saida)
            shutil.rmtree(saida)
        os.replace(temporaria, saida)
    finally:
        if os.path.isdir(temporaria):
            shutil.rmtree(temporaria)

    c = r.resumo["contagens"]
    print("Jornada: %d linhas %s" % (c["linhas"]["jornada"], c["jornada_por_sentido"]))
    print("Regras por NCM: %d linhas %s" % (c["linhas"]["regras_ncm"], c["ncm_por_tributo"]))
    print("Pendências: %s" % c["pendencias_por_tipo"])
    if codigo != OK:
        print("Verificação falhou; o .xlsx não foi gravado. Ver resumo.json:", file=sys.stderr)
        for falha in r.falhas[:20]:
            print("  " + falha, file=sys.stderr)
    else:
        print("Gravado em %s" % saida)
    return codigo


def _umask():
    atual = os.umask(0)
    os.umask(atual)
    return atual


if __name__ == "__main__":
    sys.exit(main())

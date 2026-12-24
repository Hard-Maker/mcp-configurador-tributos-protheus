"""Registros do ERP nos cenários de testes: consultas SQL filtradas e leitura dos CSVs exportados.

Usado pelo cenarios.py (subcomandos consultas e registros); não roda sozinho. As consultas partem de
skills/cenarios-de-teste/referencia/consultas-erp.sql. O motor não acessa o ERP: escreve o SQL, e quem
exporta é o analista. A escolha da TES é sugestão: os candidatos e o critério ficam no arquivo de saída.

Só biblioteca padrão. Nenhum dado de cliente neste arquivo.
"""

import csv
import io
import os
import re

import comum

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQL_PADRAO = os.path.join(RAIZ, "skills", "cenarios-de-teste", "referencia", "consultas-erp.sql")
CFOP_PADRAO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dados", "cfop.json")

PESSOA_FISICA = "pessoa física"
ESTRANGEIRO = "estrangeiro"
TIPOS = ("N", "D", "B", "entrada")
CAMPOS_REFERENCIA = ("tipo", "filial_cnpj", "documento", "uf", "produto", "ncm", "origem", "cfop", "natureza",
                     "cst", "indIEDest")
TITULO_BLOCO = "Registros no ERP:"
LIMITE_CSV = 200 * 1024 * 1024
LIMITE_CANDIDATOS = 10

_CNPJ = re.compile(r"[0-9A-Z]{12}[0-9]{2}")
_CPF_NO_TEXTO = re.compile(r"(?<!\d)\d{3}\.?\d{3}\.?\d{3}-?\d{2}(?!\d)")
_MARCADOR = re.compile(r"<[A-Z_]+>")
_TABELA = re.compile(r"\b([A-Z][A-Z0-9]{2})010\b")
_TITULO_CONSULTA = re.compile(r"^-- (Q\d\d)_(\w+)", re.M)
_ARQUIVO_CSV = re.compile(r"^(Q\d\d)_.*\.csv$", re.I)
_CST_ESPERADO = re.compile(r"^\s*(ICMS|IPI|PIS|COFINS)\s+CST\s+(\d{2,3})\b", re.M | re.I)

# Tributos citados no começo de cada linha do resultado esperado, com os códigos da lista de tributos da planilha.
# O cliente pode ter outro código no cadastro: a falta de regra sai com esse aviso. [inferência]
TRIBUTOS_ESPERADOS = (
    ("ICMS-ST", r"ICMS[- ]?ST", ("ICMSST",)), ("ICMS", r"ICMS", ("ICMS", "ICMS SIMP.NAC")), ("IPI", r"IPI", ("IPI",)),
    ("PIS", r"PIS", ("PIS",)), ("COFINS", r"COFINS", ("COF", "COFINS")), ("DIFAL", r"DIFAL", ("DIFAL",)),
    ("FCP", r"FCPCMP|FECPIC|FCPST|FECP|FCP", ("FCPCMP", "FECPIC", "FCPST")), ("CBS", r"CBS", ("CBSFED",)),
    ("IBS", r"IBS", ("IBSEST", "IBSMUN")), ("II", r"II", ("II",)),
)
_UM_TRIBUTO = "(?:%s)" % "|".join(padrao for _, padrao, _ in TRIBUTOS_ESPERADOS)
_TRIBUTOS_DA_LINHA = re.compile(r"^\W*(%s\b(?:\s*(?:/|,|\be\b)\s*%s\b)*)(.*)$" % (_UM_TRIBUTO, _UM_TRIBUTO), re.M | re.I)
_SEM_REGRA_ESPERADA = re.compile(r"NAO SE APLICA|NAO INCIDE|NAO DEVE APARECER|NAO APARECE|SEM REGRA")

# O que cada consulta preenche, para dizer o que falta quando o CSV não veio.
PREENCHE = {
    "Q00": "código da empresa e da filial", "Q01": "cliente", "Q02": "cliente pessoa física",
    "Q03": "cliente dos cenários preventivos", "Q04": "fornecedor", "Q05": "produto (descrição, NCM, origem, armazém)",
    "Q06": "tabela de preço", "Q07": "TES de saída", "Q08": "TES já usada (sem ela, a TES sai só dos atributos)",
    "Q09": "descrição da condição de pagamento", "Q10": "NF de origem dos pedidos tipo D", "Q12": "TES de entrada",
    "Q13": "NF de origem das devoluções de venda e transferências",
    "Q14": "entrada de referência, TES usada na entrada e fornecedor do exterior",
    "Q17": "status, vigência e falta de regra", "Q18": "ligação das regras com o CFOP do cenário",
}
OPCIONAIS = ("Q11", "Q15", "Q16")       # a Q16 é lida pelo conferir-ncm

# Colunas que a leitura usa em cada CSV. A consulta pode trazer outras.
COLUNAS = {
    "Q00": "M0_CODIGO M0_CODFIL M0_FILIAL M0_CGC",
    "Q01": "A1_FILIAL A1_COD A1_LOJA A1_NOME A1_CGC A1_EST A1_MUN A1_PESSOA A1_CONTRIB A1_GRPTRIB A1_TABELA A1_COND A1_MSBLQL",
    "Q02": "A1_FILIAL A1_COD A1_LOJA A1_EST A1_MUN A1_CONTRIB A1_TABELA A1_COND",
    "Q03": "A1_FILIAL A1_COD A1_LOJA A1_NOME A1_EST A1_MUN A1_CONTRIB A1_TABELA A1_COND",
    "Q04": "A2_FILIAL A2_COD A2_LOJA A2_NOME A2_CGC A2_EST A2_MUN A2_TIPO A2_GRPTRIB A2_MSBLQL",
    "Q05": "B1_FILIAL B1_COD B1_DESC B1_LOCPAD B1_POSIPI B1_ORIGEM B1_GRTRIB B1_IPI B1_TS B1_MSBLQL",
    "Q06": "DA0_FILIAL DA0_CODTAB DA0_DATDE DA0_DATATE DA1_CODPRO DA1_PRCVEN DA1_ATIVO",
    "Q07": "F4_FILIAL F4_CODIGO F4_TEXTO F4_CF F4_ICM F4_IPI F4_DUPLIC F4_ESTOQUE F4_SITTRIB F4_MSBLQL",
    "Q08": "ORIGEM FILIAL TES CFOP ITENS",
    "Q09": "E4_FILIAL E4_CODIGO E4_DESCRI E4_MSBLQL",
    "Q10": "D1_FILIAL D1_DOC D1_SERIE D1_ITEM D1_DTDIGIT D1_FORNECE D1_LOJA A2_CGC D1_COD D1_QUANT D1_QTDEDEV D1_VUNIT",
    "Q13": "D2_FILIAL D2_DOC D2_SERIE D2_ITEM D2_EMISSAO D2_CLIENTE D2_LOJA A1_CGC D2_COD D2_QUANT D2_QTDEDEV D2_PRCVEN D2_TES D2_CF",
    "Q14": "D1_FILIAL D1_DOC D1_SERIE D1_ITEM D1_DTDIGIT D1_FORNECE D1_LOJA A2_NOME A2_EST A2_CGC D1_COD D1_QUANT D1_VUNIT D1_TES D1_CF",
    "Q15": "B1_COD B1_DESC B1_POSIPI B1_ORIGEM B1_MSBLQL",
    "Q16": "CIU_FILIAL CIU_TRIB CIU_NCM CIU_UFORI CIU_UFDEST CIU_ORIGEM CIU_ALIQTR CIU_VIGINI CIU_VIGFIM",
    "Q17": "F2B_FILIAL F2B_REGRA F2B_TRIB F2B_STATUS F2B_VIGINI F2B_VIGFIM F2B_PERFOP F2B_PERFPR F2B_PEROD F2B_PERFPA",
    "Q18": "F23_FILIAL F23_CODIGO F23_CFOP",
}
COLUNAS["Q12"] = COLUNAS["Q07"]
COLUNAS = {codigo: texto.split() for codigo, texto in COLUNAS.items()}


class ErroEntrada(Exception):
    """Entrada inválida: uso, arquivo ou cenarios.json."""


# ---------------------------------------------------------------------------
# Campo referencia de cada cenário
# ---------------------------------------------------------------------------

def _cnpj(texto):
    limpo = re.sub(r"[.\-/\s]", "", str(texto or "")).upper()
    return limpo if _CNPJ.fullmatch(limpo) else None


def conferir_referencia(bruta, onde):
    """Confere o objeto referencia de um cenário e devolve uma cópia normalizada."""
    if not isinstance(bruta, dict):
        raise ErroEntrada("%s: 'referencia' precisa ser um objeto" % onde)
    estranhos = sorted(set(bruta) - set(CAMPOS_REFERENCIA))
    if estranhos:
        raise ErroEntrada("%s: campo desconhecido em 'referencia': %s" % (onde, ", ".join(estranhos)))
    ref = {}
    for campo in CAMPOS_REFERENCIA:
        valor = bruta.get(campo)
        if campo == "cst" or valor is None:
            continue
        if not isinstance(valor, str):
            raise ErroEntrada("%s: 'referencia.%s' precisa ser texto" % (onde, campo))
        if valor.strip():
            ref[campo] = valor.strip()
    if ref.get("tipo") not in TIPOS:
        raise ErroEntrada("%s: 'referencia.tipo' precisa ser %s" % (onde, ", ".join(TIPOS)))
    for campo in ("filial_cnpj", "cfop"):
        if campo not in ref:
            raise ErroEntrada("%s: falta 'referencia.%s'" % (onde, campo))
    ref["filial_cnpj"] = _cnpj(ref["filial_cnpj"])
    if ref["filial_cnpj"] is None:
        raise ErroEntrada("%s: 'referencia.filial_cnpj' precisa ser um CNPJ de 14 posições" % onde)
    if ref.get("documento") and ref["documento"] not in (PESSOA_FISICA, ESTRANGEIRO):
        if re.fullmatch(r"\d{11}", re.sub(r"[.\-\s]", "", ref["documento"])):
            raise ErroEntrada("%s: 'referencia.documento' não aceita CPF; use \"%s\"" % (onde, PESSOA_FISICA))
        ref["documento"] = _cnpj(ref["documento"])
        if ref["documento"] is None:
            raise ErroEntrada("%s: 'referencia.documento' precisa ser um CNPJ, \"%s\" ou \"%s\"; sem NF, deixe de fora"
                              % (onde, PESSOA_FISICA, ESTRANGEIRO))
    for campo, padrao in (("uf", r"[A-Z]{2}"), ("ncm", r"\d{2}|\d{8}"), ("origem", r"[0-8]"), ("cfop", r"[1-7]\d{3}"),
                          ("indIEDest", r"[129]")):
        if campo in ref and not re.fullmatch(padrao, ref[campo]):
            raise ErroEntrada("%s: 'referencia.%s' inválido: %s" % (onde, campo, ref[campo]))
    cst = bruta.get("cst") or {}
    if not isinstance(cst, dict) or not all(isinstance(v, str) and re.fullmatch(r"\d{2,3}", v) for v in cst.values()):
        raise ErroEntrada("%s: 'referencia.cst' precisa ser um objeto de tributo e CST, como {\"ICMS\": \"00\"}" % onde)
    ref["cst"] = dict(cst)
    return ref


def conferir_data(texto):
    """AAAAMMDD de uma data AAAA-MM-DD, ou None."""
    if texto is None:
        return None
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])", texto):
        raise ErroEntrada("--data precisa ser AAAA-MM-DD: %s" % texto)
    return texto.replace("-", "")


def vigente(inicio, fim, data):
    """Data vazia não limita. As datas vêm como AAAAMMDD ou AAAA-MM-DD."""
    inicio, fim = (re.sub(r"\D", "", v or "")[:8] for v in (inicio, fim))
    return (not inicio or inicio <= data) and (not fim or data <= fim)


def tributos_esperados(resultado):
    """Os tributos que abrem as linhas do resultado esperado, na ordem, sem os que o texto diz que não se aplicam."""
    achados = []
    for grupo, resto in _TRIBUTOS_DA_LINHA.findall(resultado):
        if _SEM_REGRA_ESPERADA.search(comum.chave_texto(resto)):
            continue
        for citado in re.findall(_UM_TRIBUTO, grupo, re.I):
            nome = next(n for n, padrao, _ in TRIBUTOS_ESPERADOS if re.fullmatch(padrao, citado, re.I))
            if nome not in achados:
                achados.append(nome)
    return achados


def _perfil(ref, cfops):
    """Do que o cenário precisa no ERP, pelo tipo do pedido, pelo CFOP e pelo participante."""
    descricao = comum.chave_texto(cfops.get(ref["cfop"], ""))
    entrada = ref["tipo"] == "entrada"
    documento = ref.get("documento")
    mesma_raiz = bool(documento) and documento[:8] == ref["filial_cnpj"][:8]
    devolucao = entrada and "DEVOLUCAO" in descricao
    transferencia = ref["tipo"] in ("N", "entrada") and not devolucao and (
        mesma_raiz or (descricao.startswith("TRANSFERENCIA") and not re.search("CREDITO|SALDO", descricao)))
    return {
        "entrada": entrada,
        "pedido": not entrada,
        "devolucao": devolucao,                 # devolução de venda: o participante é o cliente
        "transferencia": transferencia,
        "participante": "cliente" if ref["tipo"] == "N" or devolucao else "fornecedor",
        "preventivo": not documento,
        "tem_cnpj": bool(documento) and documento not in (PESSOA_FISICA, ESTRANGEIRO),
    }


def _com_referencia(projeto):
    cfops = comum.ler_json(CFOP_PADRAO)
    return [(c, c["referencia"], _perfil(c["referencia"], cfops)) for c in projeto["cenarios"] if c.get("referencia")]


# ---------------------------------------------------------------------------
# consultas
# ---------------------------------------------------------------------------

def _valor_sql(valor):
    if re.search(r"['\";\x00-\x1f]", valor):
        raise ErroEntrada("valor com aspas, ponto e vírgula ou controle não entra no SQL: %r" % valor)
    return "'%s'" % valor


def _lista_sql(valores):
    return ", ".join(_valor_sql(v) for v in sorted(valores))


def _pares_sql(pares, coluna_a, coluna_b):
    return "\n     OR ".join("(%s = %s AND %s = %s)" % (coluna_a, _valor_sql(a), coluna_b, _valor_sql(b))
                             for a, b in sorted(pares))


def planejar(projeto, alternativas=(), ncms=()):
    """({consulta: {marcador: texto}}, {consulta: motivo}) das consultas que entram e das omitidas."""
    itens = _com_referencia(projeto)
    if not itens:
        raise ErroEntrada("nenhum cenário com o campo 'referencia': sem ele não há CNPJ nem produto para filtrar "
                          "(formato em cenarios-json.md)")
    filiais = {ref["filial_cnpj"] for _, ref, _ in itens}
    pedidos = [(ref, p) for _, ref, p in itens if p["pedido"]]
    clientes, fornecedores, ufs_pf, ufs_preventivas = set(), set(), set(), set()
    produtos, produtos_pedido, produtos_entrada = set(), set(), set()
    pares_compra, pares_saida = set(), set()
    transferencia = any(p["transferencia"] for _, _, p in itens)
    for _, ref, p in itens:
        documento, produto = ref.get("documento"), ref.get("produto")
        if p["tem_cnpj"]:
            (clientes if p["participante"] == "cliente" else fornecedores).add(documento)
        if p["participante"] == "cliente" and ref.get("uf"):
            if documento == PESSOA_FISICA:
                ufs_pf.add(ref["uf"])
            elif p["preventivo"]:
                ufs_preventivas.add(ref["uf"])
        if not produto:
            continue
        produtos.add(produto)
        if p["pedido"]:
            produtos_pedido.add(produto)
        if ref["tipo"] == "D" and p["tem_cnpj"]:
            pares_compra.add((documento, produto))
        if p["tem_cnpj"] and (p["devolucao"] or (p["transferencia"] and p["pedido"])):
            pares_saida.add((documento, produto))
        if p["transferencia"] and p["entrada"]:
            pares_saida.add((ref["filial_cnpj"], produto))
        if p["transferencia"] or (p["participante"] == "fornecedor" and (p["entrada"] or documento == ESTRANGEIRO)):
            produtos_entrada.add(produto)
    ncms = set(ncms) | {ref["ncm"] for _, ref, _ in itens if "ncm" in ref}
    pares_ncm = set()
    for codigo in alternativas:
        achados = {(ref["ncm"], ref["origem"]) for _, ref, _ in itens
                   if ref.get("produto") == codigo and "ncm" in ref and "origem" in ref}
        if not achados:
            raise ErroEntrada("--alternativas: nenhum cenário com o produto %s, NCM e origem em 'referencia'" % codigo)
        pares_ncm |= achados

    entram, omitidas = {}, {}

    def incluir(codigo, condicao, motivo, **marcadores):
        if condicao:
            entram[codigo] = {"<%s>" % nome: texto for nome, texto in marcadores.items()}
        else:
            omitidas[codigo] = motivo

    incluir("Q00", True, "")
    incluir("Q01", clientes, "nenhum cenário com cliente por CNPJ", CNPJS_CLIENTES=_lista_sql(clientes | filiais))
    incluir("Q02", ufs_pf, "nenhum cenário com pessoa física e UF", UFS_PF=_lista_sql(ufs_pf))
    incluir("Q03", ufs_preventivas, "nenhum cenário preventivo (sem documento) com a UF do cliente",
            UFS_CONTRIBUINTES=_lista_sql(ufs_preventivas))
    incluir("Q04", fornecedores or transferencia, "nenhum pedido D ou B, entrada de fornecedor nem transferência",
            CNPJS_FORNECEDORES=_lista_sql(fornecedores | filiais))
    incluir("Q05", produtos, "nenhum cenário com produto", PRODUTOS=_lista_sql(produtos))
    incluir("Q06", produtos_pedido, "nenhum pedido de venda com produto", PRODUTOS=_lista_sql(produtos_pedido))
    incluir("Q07", True, "")
    incluir("Q08", True, "")
    incluir("Q09", pedidos, "nenhum pedido de venda")
    incluir("Q10", pares_compra, "nenhum pedido tipo D com CNPJ e produto",
            PARES_NF_ORIGEM=_pares_sql(pares_compra, "A2.A2_CGC", "D1.D1_COD"))
    incluir("Q11", True, "")
    incluir("Q12", any(p["entrada"] for _, _, p in itens), "nenhum cenário de entrada")
    incluir("Q13", pares_saida, "nenhuma devolução de venda nem transferência com CNPJ e produto",
            PARES_NF_SAIDA=_pares_sql(pares_saida, "A1.A1_CGC", "D2.D2_COD"))
    incluir("Q14", produtos_entrada, "nenhuma entrada de fornecedor, importação nem transferência com produto",
            PRODUTOS=_lista_sql(produtos_entrada))
    incluir("Q15", pares_ncm, "só entra quando pedirem outro produto (--alternativas)",
            PARES_NCM_ORIGEM=_pares_sql(pares_ncm, "B1_POSIPI", "B1_ORIGEM"))
    incluir("Q16", ncms, "nenhuma NCM nos cenários", NCMS=_lista_sql(ncms))
    incluir("Q17", True, "")
    incluir("Q18", True, "")
    return entram, omitidas


def ler_modelo_sql(caminho=SQL_PADRAO):
    """{código: (nome, texto do bloco)} na ordem do arquivo. O que vem antes da Q00 é o cabeçalho do modelo."""
    with open(caminho, encoding="utf-8") as arq:
        texto = arq.read()
    achados = list(_TITULO_CONSULTA.finditer(texto))
    blocos = {}
    for i, achado in enumerate(achados):
        fim = achados[i + 1].start() if i + 1 < len(achados) else len(texto)
        blocos[achado.group(1)] = (achado.group(2), texto[achado.start():fim].strip())
    return blocos


def montar_sql(projeto, sufixo="010", pasta_csv=None, alternativas=(), ncms=()):
    """Texto do .sql e o resumo do que entrou e do que ficou de fora."""
    if not re.fullmatch(r"[0-9A-Z]{3}", sufixo):
        raise ErroEntrada("--sufixo precisa ter 3 letras ou números, como 010 (empresa 01): %s" % sufixo)
    entram, omitidas = planejar(projeto, alternativas, ncms)
    blocos = ler_modelo_sql()
    if set(blocos) != set(entram) | set(omitidas):
        raise ErroEntrada("o modelo de consultas não tem as consultas esperadas: %s" % SQL_PADRAO)
    linha = lambda texto: re.sub(r"\s+", " ", str(texto)).strip()
    destino = linha(pasta_csv) if pasta_csv else "uma pasta fora do git, dentro da pasta de trabalho"
    regua = "-- " + "=" * 74
    saida = [
        regua,
        "-- Consultas do ERP para os cenários de testes: %s" % linha(projeto["projeto"]),
        "-- Só leitura (SELECT). Escritas para SQL Server.",
        "--",
        "-- COMO USAR",
        "-- 1. Rode no ambiente DESTE cliente. Comece pela Q00: ela diz o código da empresa e da filial de",
        "--    cada CNPJ. Filial que não aparece nela pode estar em outra base.",
        "-- 2. As tabelas estão com o sufixo %s. A empresa 01 usa 010, a 02 usa 020. Se a Q00 mostrar outro" % sufixo,
        "--    código, gere de novo com --sufixo.",
        "-- 3. Exporte cada resultado para um CSV separado por ponto e vírgula, com cabeçalho, com o nome que",
        "--    está acima da consulta (Q01_clientes.csv). Não abra e salve no Excel: ele corta os zeros à esquerda.",
        "-- 4. Grave os CSVs em: %s" % destino,
        "--    Mais de uma empresa: rode uma vez para cada uma e separe os CSVs em subpastas com o sufixo",
        "--    (010, 020).",
        regua,
    ]
    for codigo, (nome, bloco) in blocos.items():
        if codigo in omitidas:
            saida += ["", "-- %s_%s: fora deste arquivo (%s)." % (codigo, nome, omitidas[codigo])]
            continue
        valores = entram[codigo]
        # O sufixo entra antes dos valores: um código de produto não pode ser confundido com nome de tabela.
        bloco = _TABELA.sub(lambda m: m.group(1) + sufixo, bloco)
        corpo = []
        for trecho in bloco.split("\n"):
            comentario = trecho.lstrip().startswith("--")
            corpo.append(trecho if comentario else _MARCADOR.sub(lambda m: _marcador(valores, m.group(0), codigo), trecho))
        saida += ["", "\n".join(corpo)]
    nomes = {codigo: "%s_%s" % (codigo, nome) for codigo, (nome, _) in blocos.items()}
    return "\n".join(saida) + "\n", {
        "entram": [nomes[q] for q in blocos if q in entram],
        "omitidas": [(nomes[q], omitidas[q]) for q in blocos if q in omitidas],
        "sem_referencia": _sem_referencia(projeto),
    }


def _marcador(valores, marcador, codigo):
    if marcador not in valores:
        raise ErroEntrada("marcador %s sem valor na consulta %s" % (marcador, codigo))
    return valores[marcador]


def _sem_referencia(projeto):
    """Cenários com chave de NF-e e sem o campo referencia: ficam fora das consultas."""
    return [c["id"] for c in projeto["cenarios"] if c["chave"] and not c.get("referencia")]


# ---------------------------------------------------------------------------
# registros: leitura dos CSVs
# ---------------------------------------------------------------------------

def _ler_csv(caminho, codigo):
    if os.path.getsize(caminho) > LIMITE_CSV:
        raise ErroEntrada("CSV grande demais: %s" % caminho)
    with open(caminho, "rb") as arq:
        bruto = arq.read()
    try:
        texto = bruto.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = bruto.decode("cp1252", "replace")
    primeira = texto.split("\n", 1)[0]
    separador = max(";\t,", key=primeira.count) if ";" not in primeira else ";"
    linhas = list(csv.reader(io.StringIO(texto, newline=""), delimiter=separador))
    cabecalho = [c.strip().strip('"').upper() for c in linhas[0]] if linhas else []
    faltam = [c for c in COLUNAS[codigo] if c not in cabecalho]
    if faltam:
        raise ErroEntrada("%s: faltam as colunas %s. O CSV precisa do cabeçalho e do separador ponto e vírgula"
                          % (os.path.basename(caminho), ", ".join(faltam)))
    registros = []
    for linha in linhas[1:]:
        if not any(v.strip() for v in linha):
            continue
        if len(linha) != len(cabecalho):
            raise ErroEntrada("%s: linha com %d colunas, o cabeçalho tem %d (separador dentro de um texto sem aspas?)"
                              % (os.path.basename(caminho), len(linha), len(cabecalho)))
        registros.append({c: "" if v.strip().upper() == "NULL" else v.strip() for c, v in zip(cabecalho, linha)})
    return registros


def _csvs_da_pasta(pasta):
    achados = {}
    for nome in sorted(os.listdir(pasta)):
        achado = _ARQUIVO_CSV.match(nome)
        if not achado or not os.path.isfile(os.path.join(pasta, nome)):
            continue
        codigo = achado.group(1).upper()
        if codigo not in COLUNAS:
            continue
        if codigo in achados:
            raise ErroEntrada("dois arquivos para a %s em %s: deixe só um" % (codigo, pasta))
        achados[codigo] = _ler_csv(os.path.join(pasta, nome), codigo)
    return achados


class _Exportacao:
    """CSVs da pasta. Com mais de uma empresa, uma subpasta por sufixo de tabela (010, 020)."""

    def __init__(self, pasta):
        if not os.path.isdir(pasta):
            raise ErroEntrada("pasta dos CSVs não encontrada: %s" % pasta)
        self.raiz = _csvs_da_pasta(pasta)
        self.por_sufixo = {}
        for nome in sorted(os.listdir(pasta)):
            caminho = os.path.join(pasta, nome)
            if re.fullmatch(r"[0-9A-Z]{3}", nome) and os.path.isdir(caminho):
                csvs = _csvs_da_pasta(caminho)
                if csvs:
                    self.por_sufixo[nome] = csvs
        if not self.raiz and not self.por_sufixo:
            raise ErroEntrada("nenhum CSV com nome Qnn_*.csv em %s" % pasta)
        fontes = [self.raiz] + list(self.por_sufixo.values())
        self.tem_filiais = any("Q00" in f for f in fontes)
        self.filiais = {}
        for fonte in fontes:
            for r in fonte.get("Q00", []):
                cnpj = _cnpj(r["M0_CGC"])
                if cnpj:
                    self.filiais.setdefault(cnpj, r)

    def da_empresa(self, codigo):
        """{consulta: registros} da empresa: a subpasta do sufixo dela ou, sem subpastas, a pasta informada."""
        if not self.por_sufixo:
            return self.raiz
        return self.por_sufixo.get("%s0" % codigo, {}) if codigo else {}


# ---------------------------------------------------------------------------
# registros: textos e números
# ---------------------------------------------------------------------------

def _numero(texto):
    texto = str(texto or "").strip()
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    return comum.dec(texto)


def _reais(valor):
    casas = max(2, -valor.normalize().as_tuple().exponent)
    texto = "{:,.{}f}".format(valor, casas)
    return "R$ " + texto.replace(",", "_").replace(".", ",").replace("_", ".")


def _data(texto):
    achado = re.fullmatch(r"(\d{4})-?(\d{2})-?(\d{2})(?:[ T].*)?", texto or "")
    return "%s/%s/%s" % (achado.group(3), achado.group(2), achado.group(1)) if achado else (texto or "sem data")


def _nome(texto):
    """Razão social sem CPF: o nome empresarial de MEI costuma trazer o CPF do titular."""
    return re.sub(r"\s+", " ", _CPF_NO_TEXTO.sub("", texto or "")).strip(" -")


def _sim(valor):
    return {"S": "sim", "N": "não", "": "não informado"}.get(valor.upper(), valor)


def _bloqueado(registro, campo):
    return registro is not None and registro.get(campo) == "1"


def _na_filial(valor, filial):
    """O campo xx_FILIAL vale para a filial: vazio (tabela compartilhada) ou o começo do código dela."""
    return filial is None or not valor or filial.startswith(valor)


def _cadastro(r, prefixo):
    return "%s/%s" % (r[prefixo + "_COD"], r[prefixo + "_LOJA"])


def _local(municipio, uf):
    return ", ".join(p for p in (municipio, uf) if p)


def _saldo(r, quantidade, devolvida):
    return (_numero(r[quantidade]) or 0) - (_numero(r[devolvida]) or 0)


# ---------------------------------------------------------------------------
# registros: escolha de cada item
# ---------------------------------------------------------------------------

class _Cenario:
    """Monta o bloco de um cenário. linhas, bloqueio e atencao vão para a planilha; escolhas e nao_conferido, só para o JSON."""

    def __init__(self, cenario, ref, perfil, exportacao, data=None):
        self.c, self.ref, self.p, self.exp, self.data = cenario, ref, perfil, exportacao, data
        self.linhas, self.bloqueio, self.atencao, self.nao_conferido, self.escolhas = [], [], [], [], {}
        self.tributos = tributos_esperados(cenario["resultado_esperado"])
        self.difal = "DIFAL" in self.tributos or "FCP" in self.tributos
        self.filial = self.empresa = None
        self.cliente = self.produto = self.tes = self.origem = None
        self.csvs = {}

    def q(self, codigo):
        return self.csvs.get(codigo, [])

    def veio(self, codigo):
        return codigo in self.csvs

    def montar(self):
        self._filial()
        self.csvs = self.exp.da_empresa(self.empresa)
        if not self.csvs:
            self.atencao.append("Nenhum CSV da empresa %s: rode as consultas com o sufixo dela."
                                % (self.empresa or "desta filial (a Q00 não trouxe o código)"))
            self.nao_conferido.append("cadastros e regras")
            return self
        # Entre os lançamentos do produto, só os da filial do cenário (Q13 e Q14), do mais novo para o mais antigo.
        self.origem = self._nf_de_origem()
        if self.p["participante"] == "cliente":
            self._cliente()
        else:
            self._fornecedor()
        self._produto()
        self._tes()
        if self.p["pedido"]:
            self._preco()
            self._condicao()
        self._linha_de_origem()
        self._cst_da_nota()
        self._regras()
        return self

    # ---- filial

    def _filial(self):
        r = self.exp.filiais.get(self.ref["filial_cnpj"])
        if r:
            self.empresa, self.filial = r["M0_CODIGO"], r["M0_CODFIL"]
            self.linhas.append("Empresa/filial: %s/%s %s" % (self.empresa, self.filial, r["M0_FILIAL"]))
            self.escolhas["filial"] = {"empresa": self.empresa, "filial": self.filial, "nome": r["M0_FILIAL"]}
        elif self.exp.tem_filiais:
            self.atencao.append("O CNPJ da filial não está na Q00 deste ambiente: ela pode estar em outra base.")

    # ---- participante

    def _ultimo(self, consulta, campo_documento, documento, campo_produto, campo_filial, campo_data):
        achados = [r for r in self.q(consulta)
                   if r[campo_produto] == self.ref.get("produto") and _na_filial(r[campo_filial], self.filial)
                   and (campo_documento is None or _cnpj(r[campo_documento]) == documento)]
        return sorted(achados, key=lambda r: r[campo_data], reverse=True)

    def _escolher_cadastro(self, registros, prefixo, codigo_da_nota):
        """Um cadastro entre os do mesmo CNPJ: liberado, o da última NF, o comercial, o mais completo."""
        def ordem(r):
            financeiro = re.search(r"FINANC|BRINDE", comum.chave_texto(r[prefixo + "_NOME"]))
            completos = sum(1 for c in ("_TABELA", "_COND", "_GRPTRIB") if r.get(prefixo + c))
            return (_bloqueado(r, prefixo + "_MSBLQL"), self._contribuinte_errado(r), _cadastro(r, prefixo) != codigo_da_nota, bool(financeiro),
                    -completos, _cadastro(r, prefixo))
        return sorted(registros, key=ordem)

    def _contribuinte_errado(self, r):
        """Só para DIFAL e FCP: 0 com A1_CONTRIB coerente com a NF, 1 com outro valor, 2 vazio."""
        if not self.difal or "A1_CONTRIB" not in r:
            return 0
        if not r["A1_CONTRIB"]:
            return 2
        coerente = {"1": "1", "9": "2"}.get(self.ref.get("indIEDest"))
        return int(coerente is not None and r["A1_CONTRIB"] != coerente)

    def _sem_cadastro(self, papel, consulta):
        """O CNPJ não está no cadastro. Na transferência, sem a filial cadastrada não há documento."""
        if self.p["transferencia"] and self.veio(consulta):
            self.bloqueio.append("Filial da transferência sem cadastro de %s: não dá para incluir o documento (%s)." % (papel, consulta))
        else:
            self.atencao.append("%s: o CNPJ da NF de referência não veio na %s." % (papel.capitalize(), consulta))

    def _cliente(self):
        documento, uf = self.ref.get("documento"), self.ref.get("uf")
        if documento == PESSOA_FISICA or self.p["preventivo"]:
            consulta = "Q02" if documento == PESSOA_FISICA else "Q03"
            achados = [r for r in self.q(consulta) if r["A1_EST"] == uf and _na_filial(r["A1_FILIAL"], self.filial)]
            if not achados:
                self.atencao.append("Cliente: nenhum cadastro da UF %s na %s." % (uf or "(não informada)", consulta))
                return
            achados.sort(key=self._contribuinte_errado)
            self.cliente, outros = achados[0], achados[1:3]
            nome = PESSOA_FISICA if consulta == "Q02" else _nome(self.cliente["A1_NOME"])
            if outros:
                self.atencao.append("Outros clientes com o mesmo perfil: %s." % ", ".join(_cadastro(r, "A1") for r in outros))
        elif documento == ESTRANGEIRO:
            self.atencao.append("Cliente do exterior: escolher no cadastro, as consultas buscam por CNPJ.")
            return
        else:
            achados = [r for r in self.q("Q01") if _cnpj(r["A1_CGC"]) == documento and _na_filial(r["A1_FILIAL"], self.filial)]
            if not achados:
                self._sem_cadastro("cliente", "Q01")
                return
            notas = self._ultimo("Q13", "A1_CGC", documento, "D2_COD", "D2_FILIAL", "D2_EMISSAO")
            da_nota = self.origem or (notas[0] if notas else None)
            codigo = "%s/%s" % (da_nota["D2_CLIENTE"], da_nota["D2_LOJA"]) if da_nota and "D2_CLIENTE" in da_nota else None
            achados = self._escolher_cadastro(achados, "A1", codigo)
            self.cliente = achados[0]
            nome = PESSOA_FISICA if self.cliente["A1_PESSOA"] == "F" else _nome(self.cliente["A1_NOME"])
            if achados[1:]:
                self.atencao.append("O mesmo CNPJ também está em: %s." % ", ".join(
                    _cadastro(r, "A1") + (" (bloqueado)" if _bloqueado(r, "A1_MSBLQL") else "") for r in achados[1:]))
        r = self.cliente
        contribuinte = {"1": "contribuinte", "2": "não contribuinte"}.get(r["A1_CONTRIB"], "contribuinte não informado")
        self.linhas.append("Cliente: %s %s (%s), %s" % (_cadastro(r, "A1"), nome, _local(r["A1_MUN"], r["A1_EST"]), contribuinte))
        self.escolhas["cliente"] = _cadastro(r, "A1")
        if _bloqueado(r, "A1_MSBLQL"):
            self.bloqueio.append("Cliente bloqueado (A1_MSBLQL = 1), sem outro cadastro liberado com o mesmo CNPJ na exportação.")
        if not r["A1_CONTRIB"] and self.difal:
            self.bloqueio.append("Cliente sem A1_CONTRIB: DIFAL e FCP podem não aparecer. Preencher no cadastro ou usar outro cliente.")
        elif not r["A1_CONTRIB"]:
            self.atencao.append("Cliente sem A1_CONTRIB: o Configurador decide pelo cadastro. Conferir antes do pedido.")
        elif (self.ref.get("indIEDest"), r["A1_CONTRIB"]) in (("1", "2"), ("9", "1")):
            self.atencao.append("Contribuinte do cadastro (A1_CONTRIB = %s) diferente da NF de referência (indIEDest = %s)."
                                % (r["A1_CONTRIB"], self.ref["indIEDest"]))

    def _fornecedor(self):
        documento = self.ref.get("documento")
        if documento == ESTRANGEIRO:
            entradas = [r for r in self._ultimo("Q14", None, None, "D1_COD", "D1_FILIAL", "D1_DTDIGIT") if r["A2_EST"] == "EX"]
            if not entradas:
                self.atencao.append("Fornecedor do exterior: nenhuma entrada deste produto na filial na Q14.")
                return
            r = entradas[0]
            codigo, nome, local = "%s/%s" % (r["D1_FORNECE"], r["D1_LOJA"]), _nome(r["A2_NOME"]), "EX"
        elif not documento:
            self.atencao.append("Fornecedor: cenário sem documento em 'referencia'; escolher pelo perfil.")
            return
        else:
            achados = [r for r in self.q("Q04") if _cnpj(r["A2_CGC"]) == documento and _na_filial(r["A2_FILIAL"], self.filial)]
            if not achados:
                self._sem_cadastro("fornecedor", "Q04")
                return
            notas = [self.origem] if self.origem and "D1_FORNECE" in self.origem else \
                self._ultimo("Q14", "A2_CGC", documento, "D1_COD", "D1_FILIAL", "D1_DTDIGIT")
            da_nota = "%s/%s" % (notas[0]["D1_FORNECE"], notas[0]["D1_LOJA"]) if notas else None
            achados = self._escolher_cadastro(achados, "A2", da_nota)
            r = achados[0]
            codigo, local = _cadastro(r, "A2"), _local(r["A2_MUN"], r["A2_EST"])
            nome = PESSOA_FISICA if r["A2_TIPO"] == "F" else _nome(r["A2_NOME"])
            if _bloqueado(r, "A2_MSBLQL"):
                self.bloqueio.append("Fornecedor bloqueado (A2_MSBLQL = 1), sem outro cadastro liberado com o mesmo CNPJ na exportação.")
            if achados[1:]:
                self.atencao.append("O mesmo CNPJ também está em: %s." % ", ".join(
                    _cadastro(o, "A2") + (" (bloqueado)" if _bloqueado(o, "A2_MSBLQL") else "") for o in achados[1:]))
        self.linhas.append("Fornecedor: %s %s (%s)" % (codigo, nome, local))
        self.escolhas["fornecedor"] = codigo

    # ---- produto

    def _produto(self):
        codigo = self.ref.get("produto")
        if not codigo:
            self.atencao.append("Produto: cenário sem produto em 'referencia'; escolher pelo perfil.")
            return
        achados = [r for r in self.q("Q05") if r["B1_COD"] == codigo and _na_filial(r["B1_FILIAL"], self.filial)]
        if not achados:
            self.atencao.append("Produto %s não veio na Q05." % codigo)
            return
        r = self.produto = achados[0]
        detalhes = ["NCM %s" % (r["B1_POSIPI"] or "não informado"), "origem %s" % (r["B1_ORIGEM"] or "não informada")]
        if r["B1_GRTRIB"]:
            detalhes.append("grupo tributário %s" % r["B1_GRTRIB"])
        if _numero(r["B1_IPI"]):
            detalhes.append("IPI %s" % comum.num(_numero(r["B1_IPI"])))
        if r["B1_LOCPAD"]:
            detalhes.append("armazém %s" % r["B1_LOCPAD"])
        self.linhas.append("Produto: %s %s (%s)" % (codigo, r["B1_DESC"], ", ".join(detalhes)))
        self.escolhas["produto"] = codigo
        for campo, coluna, rotulo in (("ncm", "B1_POSIPI", "NCM"), ("origem", "B1_ORIGEM", "Origem")):
            if campo in self.ref and self.ref[campo] != r[coluna]:
                self.atencao.append("%s do cadastro (%s) diferente do XML (%s)." % (rotulo, r[coluna] or "vazio", self.ref[campo]))
        if _bloqueado(r, "B1_MSBLQL"):
            outros = [o for o in self.q("Q15") + self.q("Q05") if o["B1_COD"] != codigo and o["B1_MSBLQL"] != "1"
                      and (o["B1_POSIPI"], o["B1_ORIGEM"]) == (r["B1_POSIPI"], r["B1_ORIGEM"])]
            codigos = sorted({o["B1_COD"] for o in outros})[:3]
            self.bloqueio.append("Produto bloqueado (B1_MSBLQL = 1): desbloquear para o teste ou usar outro de mesmo NCM e origem%s."
                                % (", como %s" % ", ".join(codigos) if codigos else " (a Q15 procura)"))
        importacao = self.p["entrada"] and not self.p["devolucao"] and (
            self.ref["cfop"][0] == "3" or self.ref.get("documento") == ESTRANGEIRO)
        if r["B1_ORIGEM"] == "0" and (importacao or any(
                e["D1_COD"] == codigo and e["A2_EST"] == "EX" for e in self.q("Q14"))):
            self.atencao.append("Produto de origem 0 (nacional) comprado do exterior: conferir a origem no cadastro.")

    # ---- TES

    def _cst_esperado(self, tributo):
        """O CST que a regra prevê (texto do resultado esperado) ou, sem ele, o da NF de referência."""
        for nome, cst in _CST_ESPERADO.findall(self.c["resultado_esperado"]):
            if nome.upper() == tributo:
                return cst
        return self.ref["cst"].get(tributo)

    def _tes_usadas(self):
        """[(código, de onde veio)] das TES já usadas nesta operação, da mais indicada para a menos."""
        usadas = []
        if self.p["entrada"]:
            documento = self.ref.get("documento") if self.p["tem_cnpj"] else None
            entradas = [] if self.p["devolucao"] else self._ultimo("Q14", "A2_CGC" if documento else None, documento, "D1_COD", "D1_FILIAL", "D1_DTDIGIT")
            return [(r["D1_TES"], "usada na entrada %s de %s (Q14)" % (r["D1_DOC"], _data(r["D1_DTDIGIT"]))) for r in entradas]
        for r in self._ultimo("Q13", "A1_CGC", self.ref.get("documento"), "D2_COD", "D2_FILIAL", "D2_EMISSAO"):
            if r["D2_CF"] == self.ref["cfop"]:
                usadas.append((r["D2_TES"], "usada na NF %s de %s (Q13)" % (r["D2_DOC"], _data(r["D2_EMISSAO"]))))
        somas = {}
        for r in self.q("Q08"):
            if r["CFOP"] == self.ref["cfop"] and _na_filial(r["FILIAL"], self.filial):
                somas[r["TES"]] = somas.get(r["TES"], 0) + (_numero(r["ITENS"]) or 0)
        for codigo, itens in sorted(somas.items(), key=lambda kv: (-kv[1], kv[0])):
            usadas.append((codigo, "usada em %s itens com o CFOP %s na filial (Q08)" % (comum.num(itens), self.ref["cfop"])))
        return usadas

    def _cfop_serve(self, cadastrado, usadas, codigo):
        """A TES guarda o CFOP interno (5xxx ou 1xxx) e o documento troca o primeiro dígito pela UF."""
        cfop = self.ref["cfop"]
        if self.p["entrada"] and cfop[0] in "567" and not (self.p["devolucao"] or self.p["transferencia"]):
            return codigo in usadas            # CFOP do fornecedor: o de entrada não está no XML
        # 6107 e 6108 não têm par 5xxx: a TES da venda fica com 5101 ou 5102 [inferência].
        final = {"6107": "101", "6108": "102"}.get(cfop, cfop[1:])
        return cadastrado[1:] == final

    def _tes(self):
        consulta = "Q12" if self.p["entrada"] else "Q07"
        if not self.veio(consulta):
            return
        esperado = self._cst_esperado("ICMS")
        if esperado and len(esperado) == 3:
            esperado = None                    # CSOSN: a consulta não traz F4_CSOSN
        usadas = {}
        for codigo, origem in self._tes_usadas():
            usadas.setdefault(codigo, origem)
        ordem_de_uso = list(usadas)
        candidatas = [r for r in self.q(consulta) if _na_filial(r["F4_FILIAL"], self.filial)
                      and self._cfop_serve(r["F4_CF"], usadas, r["F4_CODIGO"])]
        if not candidatas:
            self.atencao.append("TES: nenhuma com o CFOP %s na %s." % (self.ref["cfop"], consulta))
            return
        bate = lambda r: esperado is None or r["F4_SITTRIB"][-2:] == esperado
        padrao = self.produto["B1_TS"] if self.produto and self.p["pedido"] else None
        natureza = [t for t in re.findall(r"[A-Z]{4,}", comum.chave_texto(self.ref.get("natureza")))]

        def semelhanca(r):
            palavras = re.findall(r"[A-Z]{3,}", comum.chave_texto(r["F4_TEXTO"]))
            return sum(1 for t in natureza if any(t.startswith(p) or p.startswith(t) for p in palavras))

        def ordem(r):
            codigo = r["F4_CODIGO"]
            if bate(r) and codigo in usadas:
                grupo = (0, ordem_de_uso.index(codigo))
            elif bate(r) and codigo == padrao:
                grupo = (1, 0)
            else:
                grupo = (2 if bate(r) else 3, -semelhanca(r))
            uso = ordem_de_uso.index(codigo) if codigo in usadas else len(usadas)
            return (_bloqueado(r, "F4_MSBLQL"),) + grupo + (uso, codigo)

        candidatas.sort(key=ordem)
        r = self.tes = candidatas[0]
        codigo = r["F4_CODIGO"]
        if bate(r) and codigo in usadas:
            criterio, sugestao = usadas[codigo], ""
        elif bate(r) and codigo == padrao:
            criterio, sugestao = "TES de saída padrão do produto (B1_TS)", "" if self.veio("Q08") else "; TES sugerida, confirmar"
        else:
            criterio, sugestao = "atributos e natureza da operação", "; TES sugerida, confirmar"
        troca = ""
        if self.ref["cfop"] != r["F4_CF"] and self.ref["cfop"][0] in ("567" if self.p["pedido"] else "123"):
            troca = "; o documento troca o CFOP para %s pela UF" % self.ref["cfop"]
        self.linhas.append("TES: %s %s (CFOP %s no cadastro, ICMS %s, IPI %s, CST %s, duplicata %s, estoque %s)%s%s" % (
            codigo, r["F4_TEXTO"], r["F4_CF"], _sim(r["F4_ICM"]), _sim(r["F4_IPI"]), r["F4_SITTRIB"] or "não informado",
            _sim(r["F4_DUPLIC"]), _sim(r["F4_ESTOQUE"]), troca, sugestao))
        if not bate(r):
            self.atencao.append("CST da TES (%s) diferente do esperado (%s): o CST esperado deve vir do Configurador."
                                % (r["F4_SITTRIB"] or "vazio", esperado))
        if _bloqueado(r, "F4_MSBLQL"):
            self.bloqueio.append("TES bloqueada (F4_MSBLQL = 1), sem outra liberada com o mesmo CFOP.")
        self.escolhas["tes"] = {
            "escolhida": codigo, "criterio": criterio, "cst_esperado": esperado, "total_candidatas": len(candidatas),
            "candidatas": [{"codigo": o["F4_CODIGO"], "texto": o["F4_TEXTO"], "cfop": o["F4_CF"], "cst": o["F4_SITTRIB"],
                            "icms": o["F4_ICM"], "ipi": o["F4_IPI"], "duplicata": o["F4_DUPLIC"], "estoque": o["F4_ESTOQUE"],
                            "bloqueada": _bloqueado(o, "F4_MSBLQL"), "uso": usadas.get(o["F4_CODIGO"])}
                           for o in candidatas[:LIMITE_CANDIDATOS]]}

    # ---- preço, condição e NF de origem

    def _preco(self):
        if not self.veio("Q06") or not self.ref.get("produto"):
            return
        precos = [r for r in self.q("Q06") if r["DA1_CODPRO"] == self.ref["produto"] and r["DA1_ATIVO"] != "2"
                  and _na_filial(r["DA0_FILIAL"], self.filial)]
        do_cliente = (self.cliente or {}).get("A1_TABELA")
        precos.sort(key=lambda r: r["DA0_CODTAB"])
        precos.sort(key=lambda r: r["DA0_DATDE"], reverse=True)
        precos.sort(key=lambda r: not do_cliente or r["DA0_CODTAB"] != do_cliente)
        if not precos:
            self.linhas.append("Tabela de preço: sem preço para o produto; digitar o preço unitário no item")
            return
        r = precos[0]
        valor = _numero(r["DA1_PRCVEN"])
        if not valor:
            self.linhas.append("Tabela de preço: %s, com preço zero; digitar o preço unitário no item" % r["DA0_CODTAB"])
        else:
            validade = " (válida até %s)" % _data(r["DA0_DATATE"]) if r["DA0_DATATE"] else ""
            self.linhas.append("Tabela de preço: %s, %s%s" % (r["DA0_CODTAB"], _reais(valor), validade))
        self.escolhas["tabela_de_preco"] = r["DA0_CODTAB"]

    def _condicao(self):
        if self.tes is not None and self.tes["F4_DUPLIC"] == "N":
            self.linhas.append("Condição de pagamento: a TES não gera duplicata; qualquer condição serve")
            return
        codigo = (self.cliente or {}).get("A1_COND")
        if not codigo:
            self.linhas.append("Condição de pagamento: escolher uma do cadastro; não muda o cálculo dos tributos")
            return
        achados = [r for r in self.q("Q09") if r["E4_CODIGO"] == codigo and _na_filial(r["E4_FILIAL"], self.filial)]
        descricao = " (%s)" % achados[0]["E4_DESCRI"] if achados else ""
        self.linhas.append("Condição de pagamento: %s%s; não muda o cálculo dos tributos" % (codigo, descricao))
        self.escolhas["condicao"] = codigo
        if achados and _bloqueado(achados[0], "E4_MSBLQL"):
            self.atencao.append("Condição de pagamento %s bloqueada (E4_MSBLQL = 1)." % codigo)

    def _nf_de_origem(self):
        """A NF de origem com saldo mais recente: compra no pedido D; venda na devolução; saída na transferência."""
        produto = self.ref.get("produto")
        if self.ref["tipo"] == "D":
            achados = [r for r in self._ultimo("Q10", "A2_CGC", self.ref.get("documento"), "D1_COD", "D1_FILIAL", "D1_DTDIGIT")
                       if _saldo(r, "D1_QUANT", "D1_QTDEDEV") > 0]
        elif self.p["devolucao"]:
            achados = [r for r in self._ultimo("Q13", "A1_CGC", self.ref.get("documento"), "D2_COD", "D2_FILIAL", "D2_EMISSAO")
                       if _saldo(r, "D2_QUANT", "D2_QTDEDEV") > 0]
        elif self.p["transferencia"] and self.p["entrada"]:
            emissora = self.exp.filiais.get(self.ref.get("documento"), {}).get("M0_CODFIL")
            achados = sorted((r for r in self.q("Q13") if r["D2_COD"] == produto and _na_filial(r["D2_FILIAL"], emissora)
                              and _cnpj(r["A1_CGC"]) == self.ref["filial_cnpj"]), key=lambda r: r["D2_EMISSAO"], reverse=True)
        else:
            achados = []
        return achados[0] if achados else None

    def _linha_de_origem(self):
        r = self.origem
        if r is not None:
            if "D1_DOC" in r:
                partes = (r["D1_DOC"], r["D1_SERIE"], r["D1_ITEM"], r["D1_DTDIGIT"], r["D1_QUANT"], r["D1_QTDEDEV"], r["D1_VUNIT"], r["D1_FILIAL"])
            else:
                partes = (r["D2_DOC"], r["D2_SERIE"], r["D2_ITEM"], r["D2_EMISSAO"], r["D2_QUANT"], r["D2_QTDEDEV"], r["D2_PRCVEN"], r["D2_FILIAL"])
            doc, serie, item, data, quantidade, devolvida, valor, filial = partes
            saldo = (_numero(quantidade) or 0) - (_numero(devolvida) or 0)
            self.linhas.append("NF de origem: %s/%s item %s de %s, filial %s (quantidade %s, saldo %s%s)" % (
                doc, serie, item, _data(data), filial, comum.num(_numero(quantidade)), comum.num(saldo),
                ", valor unitário %s" % _reais(_numero(valor)) if _numero(valor) else ""))
            self.escolhas["nf_de_origem"] = "%s/%s" % (doc, serie)
        elif self.ref["tipo"] == "D" and self.veio("Q10"):
            self.atencao.append("NF de origem: nenhuma entrada deste fornecedor e produto com saldo na filial na Q10.")
        elif self.p["devolucao"]:
            if self.ref.get("documento") == PESSOA_FISICA:
                self.atencao.append("NF de origem: escolher no ERP a NF de venda da pessoa física (as consultas não levam CPF).")
            elif self.veio("Q13"):
                self.atencao.append("NF de origem: nenhuma NF de venda deste cliente e produto com saldo na filial na Q13.")
        if self.p["entrada"] and not self.p["devolucao"] and self.veio("Q14"):
            documento = self.ref.get("documento")
            entradas = self._ultimo("Q14", "A2_CGC" if self.p["tem_cnpj"] else None, documento, "D1_COD", "D1_FILIAL", "D1_DTDIGIT")
            if documento == ESTRANGEIRO:
                entradas = [e for e in entradas if e["A2_EST"] == "EX"]
            if not entradas:
                self.atencao.append("Entrada de referência: nenhuma deste fornecedor e produto na filial na Q14.")
                return
            e = entradas[0]
            self.linhas.append("Entrada de referência: %s/%s item %s de %s (TES %s, CFOP %s)" % (
                e["D1_DOC"], e["D1_SERIE"], e["D1_ITEM"], _data(e["D1_DTDIGIT"]), e["D1_TES"], e["D1_CF"]))
            self.escolhas["entrada_de_referencia"] = "%s/%s" % (e["D1_DOC"], e["D1_SERIE"])

    def _cst_da_nota(self):
        for tributo, da_nota in sorted(self.ref["cst"].items()):
            previsto = self._cst_esperado(tributo)
            if previsto != da_nota:
                self.atencao.append("CST de %s da NF de referência (%s) diferente do previsto na regra (%s)." % (tributo, da_nota, previsto))

    # ---- regras do Configurador

    def _regras(self):
        """Há regra aprovada e vigente de cada tributo esperado para o CFOP? Os outros três perfis não são abertos aqui."""
        cfop = self.ref["cfop"]
        if cfop[0] == "3":
            self.atencao.append("Importação: conferir antes do teste se há regra dos tributos aduaneiros (II, IPI, PIS, COFINS e ICMS da importação).")
        if not (self.veio("Q17") and self.veio("Q18")):
            self.nao_conferido.append("regras do Configurador (faltam a Q17 ou a Q18)")
            return
        if self.p["entrada"] and cfop[0] in "567":
            self.nao_conferido.append("regras do Configurador (o CFOP de entrada não está no XML)")
            return
        if not self.tributos:
            self.nao_conferido.append("regras do Configurador (o resultado esperado não abre as linhas com o nome do tributo)")
            return
        if self.data is None:
            self.nao_conferido.append("vigência das regras (rode com --data)")
        perfis = {r["F23_CODIGO"] for r in self.q("Q18") if r["F23_CFOP"] == cfop and _na_filial(r["F23_FILIAL"], self.filial)}
        codigos = {nome: valores for nome, _, valores in TRIBUTOS_ESPERADOS}
        lista = lambda regras: ", ".join(sorted(r["F2B_REGRA"] for r in regras))
        self.escolhas["regras"] = {}
        for nome in self.tributos:
            do_tributo = [r for r in self.q("Q17") if r["F2B_TRIB"].upper() in codigos[nome] and _na_filial(r["F2B_FILIAL"], self.filial)]
            achadas = [r for r in do_tributo if r["F2B_PERFOP"] in perfis]
            self.escolhas["regras"][nome] = [
                {"regra": r["F2B_REGRA"], "em_teste": r["F2B_STATUS"] == "1", "vigencia": [r["F2B_VIGINI"], r["F2B_VIGFIM"]]}
                for r in achadas[:LIMITE_CANDIDATOS]]
            if not achadas:
                self.bloqueio.append("Falta a regra de %s para o CFOP %s%s." % (
                    nome, cfop, "" if do_tributo else " (nenhuma regra com o código %s: conferir se o cadastro usa outro)" % " ou ".join(codigos[nome])))
                continue
            vigentes = achadas if self.data is None else [r for r in achadas if vigente(r["F2B_VIGINI"], r["F2B_VIGFIM"], self.data)]
            if not vigentes:
                self.bloqueio.append("Regra de %s fora da vigência em %s: %s." % (nome, _data(self.data), lista(achadas)))
                continue
            aprovadas = [r for r in vigentes if r["F2B_STATUS"] != "1"]
            if not aprovadas:
                self.bloqueio.append("Regra de %s em teste (%s): só calcula no Simulador; no pedido o tributo vem da TES." % (nome, lista(vigentes)))
                continue
            iguais = {}
            for r in aprovadas:
                iguais.setdefault((r["F2B_TRIB"], r["F2B_PERFPR"], r["F2B_PEROD"], r["F2B_PERFPA"]), []).append(r)
            for repetidas in iguais.values():
                if len(repetidas) > 1:
                    self.atencao.append("%s pode sair em duas linhas: as regras %s valem para o mesmo CFOP e os mesmos perfis."
                                        % (nome, lista(repetidas)))

    def bloco(self):
        linhas = [TITULO_BLOCO] + ["- " + l for l in self.linhas]
        if self.bloqueio:
            linhas += ["Bloqueado, resolver antes de testar:"] + ["- " + b for b in self.bloqueio]
        if self.atencao:
            linhas += ["Atenção:"] + ["- " + a for a in self.atencao]
        return "\n".join(linhas)


def preencher(dados, projeto, pasta_csv, data=None):
    """Acrescenta o bloco de registros ao como_incluir de cada cenário. dados é o cenarios.json como veio.

    projeto é o mesmo arquivo já conferido. Devolve (dados novos, resumo). Os ids em branco continuam em branco,
    para o acrescentar poder numerar a partir do maior ID da planilha.
    """
    exportacao = _Exportacao(pasta_csv)
    perfis = {c["id"]: (ref, p) for c, ref, p in _com_referencia(projeto)}
    if not perfis:
        raise ErroEntrada("nenhum cenário com o campo 'referencia': sem ele não há como achar os registros")
    planejadas, _ = planejar(projeto)
    novos, resumo = [], {"cenarios": [], "sem_referencia": _sem_referencia(projeto), "ja_tinham": [], "avisos": []}
    empresas = {exportacao.filiais[ref["filial_cnpj"]]["M0_CODIGO"] for ref, _ in perfis.values()
                if ref["filial_cnpj"] in exportacao.filiais}
    misturadas = len(empresas) > 1 and not exportacao.por_sufixo
    for bruto, c in zip(dados["cenarios"], projeto["cenarios"]):
        novo = dict(bruto)
        novos.append(novo)
        if c["id"] not in perfis:
            continue
        if TITULO_BLOCO in c["como_incluir"]:
            resumo["ja_tinham"].append(c["id"])
            continue
        ref, perfil = perfis[c["id"]]
        montado = _Cenario(c, ref, perfil, exportacao, data).montar()
        if misturadas:
            montado.atencao.append("Exportação sem separação por empresa: conferir se estes códigos são das tabelas da empresa %s."
                                   % (montado.empresa or "do cenário"))
        novo["como_incluir"] = c["como_incluir"].rstrip() + "\n\n" + montado.bloco()
        novo["bloqueio"] = list(montado.bloqueio)
        novo["registros_erp"] = dict(montado.escolhas, atencao=list(montado.atencao), nao_conferido=list(montado.nao_conferido))
        resumo["cenarios"].append({"id": c["id"], "tes": montado.escolhas.get("tes"), "atencao": montado.atencao,
                                   "bloqueio": montado.bloqueio, "nao_conferido": montado.nao_conferido})
    fontes = exportacao.por_sufixo or {"": exportacao.raiz}
    blocos = ler_modelo_sql()
    resumo["faltam"] = []
    for sufixo, csvs in fontes.items():
        for codigo in planejadas:
            veio = exportacao.tem_filiais if codigo == "Q00" else codigo in csvs
            if codigo not in OPCIONAIS and not veio:
                nome = "%s_%s.csv" % (codigo, blocos[codigo][0])
                resumo["faltam"].append(("%s/%s" % (sufixo, nome) if sufixo else nome, PREENCHE[codigo]))
    if any("Q08" not in csvs for csvs in fontes.values()):
        resumo["avisos"].append("Sem a Q08, a TES saiu dos atributos do cadastro, não do uso: confirme cada uma.")
    if misturadas:
        resumo["avisos"].append("Os cenários são das empresas %s e os CSVs estão numa pasta só: os registros podem ser das tabelas "
                                "de outra empresa. Separe em subpastas pelo sufixo (010, 020) e rode de novo."
                                % ", ".join(sorted(empresas)))
    return dict(dados, cenarios=novos), resumo


# ---------------------------------------------------------------------------
# conferir-ncm: a regra por NCM cadastrada contra a aba Regras por NCM
# ---------------------------------------------------------------------------

CURINGAS = ("", "*", "**")


def _ncm(texto):
    limpo = re.sub(r"\D", "", texto or "")
    return limpo.zfill(8) if limpo else ""


def comparar_ncm(linhas, caminho_csv, data, filial=None):
    """Compara as linhas da aba (tributo, ncm, uf_origem, uf_destino, origem, aliquota, linha) com a Q16.

    Registro do cadastro com ** nas UFs ou * na origem cobre todas. Vale a vigência na data. Entrada e saída não
    se distinguem no cadastro, então linhas iguais dos dois sentidos são uma chave só.
    """
    registros = _ler_csv(caminho_csv, "Q16")
    filiais = sorted({r["CIU_FILIAL"] for r in registros if r["CIU_FILIAL"]})
    if len(filiais) > 1 and not filial:
        raise ErroEntrada("a Q16 traz mais de uma filial (%s): informe qual com --filial" % ", ".join(filiais))
    cadastro = [dict(tributo=r["CIU_TRIB"].upper(), ncm=_ncm(r["CIU_NCM"]), uf_origem=r["CIU_UFORI"], uf_destino=r["CIU_UFDEST"],
                     origem=r["CIU_ORIGEM"], aliquota=_numero(r["CIU_ALIQTR"]), inicio=r["CIU_VIGINI"], fim=r["CIU_VIGFIM"], usado=False)
                for r in registros if _na_filial(r["CIU_FILIAL"], filial)]
    vigentes = [r for r in cadastro if vigente(r["inicio"], r["fim"], data)]
    chaves, sem_aliquota = {}, []
    for l in linhas:
        chave = (l["tributo"].upper(), _ncm(l["ncm"]), l["uf_origem"].upper(), l["uf_destino"].upper(), l["origem"])
        if l["aliquota"] is None:
            sem_aliquota.append(l["linha"])
            continue
        chaves.setdefault(chave, []).append(l)
    por_ncm = {}
    for r in vigentes:
        por_ncm.setdefault((r["tributo"], r["ncm"]), []).append(r)
    ncms = {r["ncm"] for r in cadastro}
    texto = lambda valores: sorted({comum.num(v) for v in valores if v is not None}, key=lambda v: comum.dec(v))
    saida = {"iguais": 0, "falta": [], "diferente": [], "sobra": [], "conflito_na_planilha": [], "conflito_no_cadastro": []}
    casa = lambda valor, alvo: valor in CURINGAS or alvo in CURINGAS or valor == alvo
    for chave, repetidas in sorted(chaves.items()):
        achados = [r for r in por_ncm.get(chave[:2], []) if casa(r["uf_origem"], chave[2])
                   and casa(r["uf_destino"], chave[3]) and casa(r["origem"], chave[4])]
        for r in achados:
            r["usado"] = True
        planilha, erp = texto(l["aliquota"] for l in repetidas), texto(r["aliquota"] for r in achados)
        item = dict(zip(("tributo", "ncm", "uf_origem", "uf_destino", "origem"), chave),
                    linhas=[l["linha"] for l in repetidas], na_planilha=planilha, no_cadastro=erp)
        if len(planilha) > 1:
            saida["conflito_na_planilha"].append(item)
        if not achados:
            saida["falta"].append(dict(item, ncm_sem_registro=chave[1] not in ncms))
        elif len(erp) > 1:
            saida["conflito_no_cadastro"].append(item)
        elif len(planilha) == 1 and planilha != erp:
            saida["diferente"].append(item)
        elif len(planilha) == 1:
            saida["iguais"] += 1
    for r in vigentes:
        if not r["usado"]:
            saida["sobra"].append({k: comum.num(v) if k == "aliquota" and v is not None else v for k, v in r.items() if k != "usado"})
    saida["sobra"].sort(key=lambda r: tuple(str(r[k]) for k in ("tributo", "ncm", "uf_origem", "uf_destino", "origem", "aliquota")))
    na_planilha = {c[0] for c in chaves}
    return dict(saida, data=data, filial=filial, linhas_sem_aliquota=sem_aliquota, fora_da_vigencia=len(cadastro) - len(vigentes),
                tributos_sem_cadastro=sorted(na_planilha - {r["tributo"] for r in cadastro}))

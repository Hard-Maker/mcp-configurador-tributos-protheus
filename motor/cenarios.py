#!/usr/bin/env python3
"""Planilha de cenários de testes do Configurador de Tributos.

Uso:
    python3 -I motor/cenarios.py regras <planilha-de-mapeamento.xlsx> <saida.json>
    python3 -I motor/cenarios.py referencias <pasta-de-execucao> <saida.json> [--cfop N]
    python3 -I motor/cenarios.py gerar <cenarios.json> <saida.xlsx> [--modelo <modelo.xlsx>] [--substituir]
    python3 -I motor/cenarios.py xmls <cenarios.json> <lote.zip-ou-pasta> <pasta-destino>

regras       lista as linhas da Jornada Unificada de uma planilha de mapeamento, com a marca "vermelha"
             (preenchimento ou fonte em tom de vermelho: regra já validada pelo cliente, fora dos testes).
referencias  resume o itens.jsonl de uma execução do extrair.py por CFOP, percurso, contribuinte, origem e NCM,
             com a NF-e mais recente de cada grupo, para escolher a NF de referência de cada cenário.
             CPF não sai: o destinatário pessoa física aparece só como "pessoa física".
gerar        grava a planilha a partir de cenarios.json e do modelo em docs/: abas Orientação, Painel de Gestão
             (fórmulas montadas para as empresas, responsáveis e pessoas do projeto) e Cenários de testes.
xmls         copia do lote os XMLs das NF de referência para uma pasta, um arquivo por chave, com indice.csv.

Só biblioteca padrão. O motor não escolhe cenário nem resultado esperado: quem monta cenarios.json é o
analista (com a skill); aqui só se lê, confere e grava. Nenhum dado de cliente neste arquivo.

Saída: 0 ok; 2 uso ou entrada inválida; 4 a planilha gravada não passou na conferência (nada fica gravado).
"""

import argparse
import csv
import io
import json
import math
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import comum  # noqa: E402
import planilha  # noqa: E402
import xlsx  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELO_PADRAO = os.path.join(RAIZ, "docs", "(Projeto) - Cenarios de testes.xlsx")

PARTE_PAINEL = "xl/worksheets/sheet1.xml"
PARTE_ORIENTACAO = "xl/worksheets/sheet2.xml"
PARTE_CENARIOS = "xl/worksheets/sheet3.xml"
ABAS = ("Painel de Gestão", "Orientação", "Cenários de testes")
ABA_CENARIOS = "'Cenários de testes'!"
PRIMEIRA_LINHA = 5
ULTIMA_LINHA = 400
COLUNAS = "ABCDEFGHIJKLMNOP"
STATUS = ("Não iniciado", "Em andamento", "Aguardando Fiscal", "Aprovado", "Reprovado", "Cancelado")
STATUS_INICIAL = STATUS[0]
LIMITE_LISTA = 255          # caracteres da lista de uma validação de dados no Excel
LIMITE_XML = 50 * 1024 * 1024
ALTURA_LINHA = 12.75        # pontos por linha de texto em Arial 10
ALTURA_MAXIMA = 409.0

CODIGO_USO = 2
CODIGO_GRAVACAO = 4

TOKEN = re.compile(r"\{[A-Z_]+\}")
CHAVE_NFE = re.compile(r"^\d{44}$")
ID_CENARIO = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{0,19}$")


class ErroEntrada(Exception):
    """Entrada inválida: uso, arquivo ou cenarios.json."""


# ---------------------------------------------------------------------------
# regras: linhas da Jornada Unificada com a marca de "vermelha"
# ---------------------------------------------------------------------------

def _rgb(cor):
    """(r, g, b) de um elemento de cor do styles.xml; None se não for rgb nem índice conhecido."""
    if cor is None:
        return None
    valor = cor.get("rgb")
    if valor and re.fullmatch(r"[0-9A-Fa-f]{6,8}", valor):
        valor = valor[-6:]
        return tuple(int(valor[i:i + 2], 16) for i in (0, 2, 4))
    indice = cor.get("indexed")
    if indice in ("2", "10"):         # vermelho da paleta padrão
        return (255, 0, 0)
    return None


def _avermelhado(rgb, fundo):
    if rgb is None:
        return False
    r, g, b = rgb
    if fundo:                         # tons claros e fortes de vermelho: FFD1D1, FFBDBD, FF0000...
        return r >= 0xE0 and g <= 0xDC and b <= 0xDC and r - g >= 0x20 and abs(g - b) <= 0x30
    return r >= 0xC0 and g <= 0x50 and b <= 0x50


def estilos_vermelhos(caminho):
    """Índices de cellXfs (atributo s) com preenchimento ou fonte em tom de vermelho."""
    with zipfile.ZipFile(caminho) as pacote:
        if "xl/styles.xml" not in pacote.namelist():
            return set()
        raiz = xlsx._ler_xml_seguro(pacote.read("xl/styles.xml"), "xl/styles.xml")
    prefixo = raiz.tag[:raiz.tag.index("}") + 1] if raiz.tag.startswith("{") else ""

    def achar(elemento, caminho):
        return elemento.findall("/".join(prefixo + parte for parte in caminho.replace("m:", "").split("/")))

    fundos = []
    for fill in achar(raiz, "m:fills/m:fill"):
        padrao = achar(fill, "m:patternFill")
        cor = None
        if padrao and padrao[0].get("patternType") not in (None, "none"):
            fg = achar(padrao[0], "m:fgColor")
            cor = _rgb(fg[0]) if fg else None
        fundos.append(_avermelhado(cor, True))
    fontes = []
    for font in achar(raiz, "m:fonts/m:font"):
        cor = achar(font, "m:color")
        fontes.append(_avermelhado(_rgb(cor[0]) if cor else None, False))
    vermelhos = set()
    for indice, xf in enumerate(achar(raiz, "m:cellXfs/m:xf")):
        fill_id, font_id = int(xf.get("fillId", "0")), int(xf.get("fontId", "0"))
        if (fill_id < len(fundos) and fundos[fill_id]) or (font_id < len(fontes) and fontes[font_id]):
            vermelhos.add(indice)
    return vermelhos


def _texto_celula(celula):
    if not celula or celula.get("valor") in (None, ""):
        return None
    valor = celula["valor"]
    if celula.get("tipo") == "numero":
        if "%" in (celula.get("formato") or ""):
            return comum.num(comum.dec(valor) * 100) + "%"
        return comum.num(valor)
    return str(valor).strip() or None


def ler_regras(caminho):
    pasta = planilha.ler_pasta(caminho)
    achadas = planilha.classificar_abas(pasta)
    aba = achadas.get("jornada")
    if aba is None:
        raise ErroEntrada("a planilha não tem a aba da Jornada Unificada (cabeçalho com FILIAL, REGRA, CFOP, TRIBUTO e ALIQUOTA): %s" % caminho)
    estrutura = planilha.montar_estrutura(aba)
    vermelhos = estilos_vermelhos(caminho)
    letras = [c["letra"] for c in estrutura["colunas"]]
    linhas = []
    for registro in planilha.montar_registros(aba, estrutura):
        if registro["vazia"]:
            continue
        estilos = aba["estilos"].get(registro["linha"], {})
        marcadas = sorted(l for l in letras if estilos.get(l) in vermelhos)
        campos = {}
        for letra in letras:
            col = registro["colunas"][letra]
            texto = _texto_celula(col)
            if texto is not None:
                campos[col["cabecalho"]] = texto
        linhas.append({"linha": registro["linha"], "vermelha": bool(marcadas),
                       "colunas_vermelhas": len(marcadas), "campos": campos})
    return {"arquivo": os.path.basename(str(caminho)), "aba": aba["nome"],
            "total": len(linhas), "vermelhas": sum(1 for l in linhas if l["vermelha"]),
            "fora_do_vermelho": sum(1 for l in linhas if not l["vermelha"]), "linhas": linhas}


# ---------------------------------------------------------------------------
# referencias: grupos do lote extraído, com a NF-e mais recente
# ---------------------------------------------------------------------------

def _tributo(item, nome, *tags):
    t = item.get(nome) or {}
    return {tag: t[tag] for tag in tags if tag in t}


def _destinatario(item):
    dest = item.get("dest") or {}
    if "CNPJ" in dest:
        doc = dest["CNPJ"]
    elif "CPF" in dest:
        doc = "pessoa física"
    elif "idEstrangeiro" in dest:
        doc = "estrangeiro"
    else:
        doc = "sem destinatário"
    return {"documento": doc, "UF": dest.get("UF"), "indIEDest": dest.get("indIEDest")}


def resumir_referencias(pasta_execucao, cfop=None):
    grupos = {}
    for item in comum.ler_itens(pasta_execucao):
        if cfop and item.get("CFOP") != cfop:
            continue
        orig = (item.get("ICMS") or {}).get("orig")
        dest = _destinatario(item)
        chave = (item.get("grupo"), item.get("CFOP"), item.get("uf_origem"), item.get("uf_destino"),
                 dest["indIEDest"], orig, item.get("NCM"))
        g = grupos.get(chave)
        if g is None:
            g = grupos[chave] = {"grupo": chave[0], "CFOP": chave[1], "uf_origem": chave[2], "uf_destino": chave[3],
                                 "indIEDest": chave[4], "orig": chave[5], "NCM": chave[6],
                                 "_docs": set(), "itens": 0, "primeira_data": None, "ultima_data": None}
        g["_docs"].add(item.get("chave"))
        g["itens"] += 1
        data = item.get("data") or ""
        if g["primeira_data"] is None or data < g["primeira_data"]:
            g["primeira_data"] = data
        if g["ultima_data"] is None or data >= g["ultima_data"]:
            g["ultima_data"] = data
            g["exemplo"] = {
                "chave": item.get("chave"), "ref": item.get("ref"), "data": data, "finNFe": item.get("finNFe"),
                "natOp": item.get("natOp"), "destinatario": dest, "cProd": item.get("cProd"),
                "xProd": item.get("xProd"),
                "ICMS": _tributo(item, "ICMS", "grupo", "CST", "CSOSN", "pICMS", "pRedBC", "pICMSST", "pMVAST"),
                "IPI": _tributo(item, "IPI", "grupo", "CST", "pIPI"),
                "PIS": _tributo(item, "PIS", "grupo", "CST", "pPIS"),
                "COFINS": _tributo(item, "COFINS", "grupo", "CST", "pCOFINS"),
                "DIFAL": "ICMSUFDest" in item,
            }
    saida = []
    for g in grupos.values():
        g["documentos"] = len(g.pop("_docs"))
        saida.append(g)
    saida.sort(key=lambda g: (str(g["grupo"]), str(g["CFOP"]), -g["documentos"], str(g["uf_destino"]),
                              str(g["indIEDest"]), str(g["orig"]), str(g["NCM"])))
    return {"pasta": os.path.basename(os.path.normpath(str(pasta_execucao))), "grupos": len(saida),
            "filtro_cfop": cfop, "referencias": saida}


# ---------------------------------------------------------------------------
# gerar: conferência de cenarios.json
# ---------------------------------------------------------------------------

def _lista_de_nomes(dados, campo, obrigatoria=True):
    valor = dados.get(campo)
    if not obrigatoria and (valor is None or valor == []):
        return []
    if not isinstance(valor, list) or not valor or not all(isinstance(v, str) and v.strip() for v in valor):
        raise ErroEntrada("cenarios.json: '%s' precisa ser uma lista de textos, não vazia" % campo)
    nomes = [v.strip() for v in valor]
    for nome in nomes:
        if any(sinal in nome for sinal in ',"'):
            raise ErroEntrada("cenarios.json: '%s' tem nome com vírgula ou aspas: %s" % (campo, nome))
    if len(set(nomes)) != len(nomes):
        raise ErroEntrada("cenarios.json: '%s' tem nome repetido" % campo)
    if len(",".join(nomes)) > LIMITE_LISTA:
        raise ErroEntrada("cenarios.json: a lista '%s' passa de %d caracteres (limite do Excel)" % (campo, LIMITE_LISTA))
    return nomes


def _texto(dados, campo, obrigatorio=True, onde="cenarios.json"):
    valor = dados.get(campo)
    if valor is None or (isinstance(valor, str) and not valor.strip()):
        if obrigatorio:
            raise ErroEntrada("%s: falta '%s'" % (onde, campo))
        return ""
    if not isinstance(valor, str):
        raise ErroEntrada("%s: '%s' precisa ser texto" % (onde, campo))
    if xlsx.unidades_utf16(valor) > xlsx.LIMITE_CELULA:
        raise ErroEntrada("%s: '%s' passa de %d caracteres" % (onde, campo, xlsx.LIMITE_CELULA))
    return valor.strip()


def conferir_cenarios(dados):
    if not isinstance(dados, dict):
        raise ErroEntrada("cenarios.json precisa ser um objeto")
    projeto = {
        "projeto": _texto(dados, "projeto"),
        "consultoria": _texto(dados, "consultoria"),
        "responsavel_cliente": _texto(dados, "responsavel_cliente"),
        "empresas": _lista_de_nomes(dados, "empresas"),
        "filiais": _lista_de_nomes(dados, "filiais"),
        "pessoas": _lista_de_nomes(dados, "pessoas", obrigatoria=False),
        "pasta_xmls": _texto(dados, "pasta_xmls", obrigatorio=False) or "xmls-dos-cenarios",
        "fora_do_escopo": _texto(dados, "fora_do_escopo", obrigatorio=False),
    }
    responsaveis = [projeto["consultoria"], projeto["responsavel_cliente"]]
    if responsaveis[0] == responsaveis[1]:
        raise ErroEntrada("cenarios.json: 'consultoria' e 'responsavel_cliente' precisam ser diferentes")
    _lista_de_nomes({"responsaveis": responsaveis}, "responsaveis")
    lista = dados.get("cenarios")
    if not isinstance(lista, list) or not lista:
        raise ErroEntrada("cenarios.json: 'cenarios' precisa ser uma lista não vazia")
    capacidade = ULTIMA_LINHA - PRIMEIRA_LINHA + 1
    if len(lista) > capacidade:
        raise ErroEntrada("cenarios.json: %d cenários; o modelo comporta %d" % (len(lista), capacidade))
    cenarios, ids = [], set()
    for numero, bruto in enumerate(lista, 1):
        onde = "cenário %d" % numero
        if not isinstance(bruto, dict):
            raise ErroEntrada("%s: precisa ser um objeto" % onde)
        ident = _texto(bruto, "id", obrigatorio=False, onde=onde) or "CT-%03d" % numero
        if not ID_CENARIO.match(ident) or ident in ids:
            raise ErroEntrada("%s: id inválido ou repetido: %s" % (onde, ident))
        ids.add(ident)
        c = {
            "id": ident,
            "empresa": _texto(bruto, "empresa", onde=onde),
            "filial": _texto(bruto, "filial", onde=onde),
            "cenario": _texto(bruto, "cenario", onde=onde),
            "como_incluir": _texto(bruto, "como_incluir", onde=onde),
            "resultado_esperado": _texto(bruto, "resultado_esperado", onde=onde),
            "chave": _texto(bruto, "chave", obrigatorio=False, onde=onde),
            "responsavel": _texto(bruto, "responsavel", onde=onde),
            "observacoes": _texto(bruto, "observacoes", obrigatorio=False, onde=onde),
        }
        if c["empresa"] not in projeto["empresas"]:
            raise ErroEntrada("%s: empresa fora da lista 'empresas': %s" % (onde, c["empresa"]))
        if c["responsavel"] not in responsaveis:
            raise ErroEntrada("%s: responsável deve ser %s ou %s" % (onde, responsaveis[0], responsaveis[1]))
        if c["chave"] and not CHAVE_NFE.match(c["chave"]):
            raise ErroEntrada("%s: chave da NF-e precisa ter 44 dígitos: %s" % (onde, c["chave"]))
        cenarios.append(c)
    projeto["cenarios"] = cenarios
    return projeto


# ---------------------------------------------------------------------------
# gerar: gravação
# ---------------------------------------------------------------------------

_SHEET_DATA = re.compile(r"<sheetData>(.*)</sheetData>|<sheetData\s*/>", re.S)
_LINHA = re.compile(r'<row\b[^>]*\br="(\d+)"[^>]*?(?:/>|>.*?</row>)', re.S)
_CELULA_S = re.compile(r'<c\b[^>]*\br="([A-Z]+)(\d+)"[^>]*?\bs="(\d+)"')


def _estilos_por_celula(xml):
    return {(col, int(lin)): int(s) for col, lin, s in _CELULA_S.findall(xml)}


def _larguras(xml):
    larguras = {}
    for col in re.findall(r"<col\b[^>]*/>", xml):
        ini, fim = re.search(r'\bmin="(\d+)"', col), re.search(r'\bmax="(\d+)"', col)
        larg = re.search(r'\bwidth="([\d.]+)"', col)
        if ini and fim and larg:
            for n in range(int(ini.group(1)), int(fim.group(1)) + 1):
                larguras[n] = float(larg.group(1))
    return larguras


def _altura(valores, larguras):
    """Altura estimada da linha: o texto quebra na largura da coluna (o Excel não ajusta sozinho ao abrir)."""
    linhas = 1
    for numero, texto in valores.items():
        if not texto:
            continue
        por_linha = max(1, int(larguras.get(numero, 10.0) * 1.15))
        total = sum(max(1, math.ceil(len(p) / por_linha)) for p in str(texto).split("\n"))
        linhas = max(linhas, total)
    return min(ALTURA_MAXIMA, round(linhas * ALTURA_LINHA + 4, 2))


def _trocar_linhas(xml, novas, a_partir_de):
    """Mantém as linhas anteriores a a_partir_de e põe as novas no lugar das demais."""
    achado = _SHEET_DATA.search(xml)
    if not achado:
        raise xlsx.ErroModelo("aba sem sheetData")
    antigas = [m.group(0) for m in _LINHA.finditer(achado.group(1) or "") if int(m.group(1)) < a_partir_de]
    return xml[:achado.start()] + "<sheetData>" + "".join(antigas) + "".join(novas) + "</sheetData>" + xml[achado.end():]


def _escapar_lista(nomes):
    return xlsx.escapar('"%s"' % ",".join(nomes))


def _trocar_tokens(xml, valores, na_formula=False):
    for token, valor in valores.items():
        texto = valor.replace('"', '""') if na_formula else valor
        xml = xml.replace(token, xlsx.escapar(texto))
    return xml


def _tokens(projeto):
    fora = projeto["fora_do_escopo"]
    return {
        "{PROJETO}": projeto["projeto"],
        "{CONSULTORIA}": projeto["consultoria"],
        "{CLIENTE}": projeto["responsavel_cliente"],
        "{FILIAIS}": ", ".join(projeto["filiais"][:-1]) + (" ou " if len(projeto["filiais"]) > 1 else "") + projeto["filiais"][-1],
        "{PASTA_XMLS}": projeto["pasta_xmls"],
        "{FORA_DO_ESCOPO}": (" " + fora) if fora else "",
    }


def _aba_cenarios(xml, projeto):
    listas = {
        "{LISTA_CLIENTES}": projeto["empresas"],
        "{LISTA_RESPONSAVEIS}": [projeto["consultoria"], projeto["responsavel_cliente"]],
        "{LISTA_PESSOAS}": projeto["pessoas"] or [projeto["consultoria"]],
    }
    for token, nomes in listas.items():
        alvo = '"%s"' % token
        if alvo not in xml:
            raise xlsx.ErroModelo("modelo sem a lista %s na aba Cenários de testes" % token)
        xml = xml.replace(alvo, _escapar_lista(nomes))
    xml = xml.replace('"{CLIENTE}"', xlsx.escapar('"%s"' % projeto["responsavel_cliente"].replace('"', '""')))
    xml = _trocar_tokens(xml, _tokens(projeto))
    estilos = _estilos_por_celula(xml)
    larguras = _larguras(xml)
    novas = []
    for indice in range(ULTIMA_LINHA - PRIMEIRA_LINHA + 1):
        linha = PRIMEIRA_LINHA + indice
        c = projeto["cenarios"][indice] if indice < len(projeto["cenarios"]) else None
        if c is None:
            valores = {}
        else:
            valores = {"A": c["id"], "B": c["empresa"], "C": c["filial"], "D": c["cenario"], "E": c["como_incluir"],
                       "F": c["resultado_esperado"], "G": c["chave"], "H": c["responsavel"], "L": STATUS_INICIAL,
                       "N": c["observacoes"]}
        celulas = []
        for col in COLUNAS:
            s = estilos.get((col, linha), estilos.get((col, PRIMEIRA_LINHA)))
            valor = valores.get(col)
            if valor:
                celulas.append(xlsx.celula_texto("%s%d" % (col, linha), s or 0, valor))
            elif s is not None:
                celulas.append(xlsx.celula_vazia("%s%d" % (col, linha), s))
        altura = ""
        if c is not None:
            altura = ' ht="%s" customHeight="1"' % comum.num(_altura(
                {planilha.coluna_para_numero(k): v for k, v in valores.items()}, larguras))
        novas.append('<row r="%d" spans="1:16"%s>%s</row>' % (linha, altura, "".join(celulas)))
    return _trocar_linhas(xml, novas, PRIMEIRA_LINHA)


def _formula(ref, s, formula):
    return '<c r="%s" s="%d"><f>%s</f></c>' % (ref, s, xlsx._escapar_formula(formula))


def _aba_painel(xml, projeto):
    e = _estilos_por_celula(xml)
    st = lambda ref: e.get((re.match(r"[A-Z]+", ref).group(0), int(re.search(r"\d+", ref).group(0))), 0)
    s_titulo, s_nota, s_secao, s_rotulo = st("A1"), st("A2"), st("A4"), st("A5")
    s_numero, s_pct, s_cab = st("B5"), st("B7"), st("B15")
    s_linha, s_cont, s_total, s_pct_linha = st("A16"), st("B16"), st("H16"), st("I16")
    faixa = lambda col: "%s$%s$%d:$%s$%d" % (ABA_CENARIOS, col, PRIMEIRA_LINHA, col, ULTIMA_LINHA)
    ids, status = faixa("A"), faixa("L")
    linhas = {}

    def texto(ref, s, valor):
        lin = int(re.search(r"\d+", ref).group(0))
        linhas.setdefault(lin, []).append(xlsx.celula_texto(ref, s, valor))

    def formula(ref, s, f):
        lin = int(re.search(r"\d+", ref).group(0))
        linhas.setdefault(lin, []).append(_formula(ref, s, f))

    texto("A1", s_titulo, "Painel de Gestão dos testes")
    texto("A2", s_nota, "Atualiza sozinho a partir da aba Cenários de testes. Não digite nesta aba.")
    texto("A4", s_secao, "Visão geral")
    canc = 'COUNTIF(%s,"Cancelado")' % status
    kpis = [
        ("Total de cenários", 'COUNTIF(%s,"CT-*")' % ids, s_numero),
        ("Aprovados", 'COUNTIF(%s,"Aprovado")' % status, s_numero),
        ("% concluído (aprovados sobre o total, sem cancelados)", "IF(B5-%s=0,0,B6/(B5-%s))" % (canc, canc), s_pct),
        ("Reprovados", 'COUNTIF(%s,"Reprovado")' % status, s_numero),
        ("Aguardando Fiscal", 'COUNTIF(%s,"Aguardando Fiscal")' % status, s_numero),
        ("Sem pessoa definida (Quem?)", 'COUNTIFS(%s,"CT-*",%s,"")' % (ids, faixa("I")), s_numero),
        ("Sem data prevista", 'COUNTIFS(%s,"CT-*",%s,"")' % (ids, faixa("J")), s_numero),
        ("Atrasados (data prevista vencida, não aprovado nem cancelado)",
         'COUNTIFS(%s,"<"&TODAY(),%s,"<>Aprovado",%s,"<>Cancelado")' % (faixa("J"), status, status), s_numero),
    ]
    for n, (rotulo, f, s) in enumerate(kpis, 5):
        texto("A%d" % n, s_rotulo, rotulo)
        formula("B%d" % n, s, f)

    atual = [14]

    def secao(titulo, coluna, nomes):
        lin = atual[0]
        texto("A%d" % lin, s_secao, titulo)
        cab = lin + 1
        for i, nome in enumerate(STATUS + ("Total", "% concluído")):
            texto("%s%d" % ("BCDEFGHI"[i], cab), s_cab, nome)
        for k, nome in enumerate(nomes):
            r = cab + 1 + k
            texto("A%d" % r, s_linha, nome)
            for col in "BCDEFG":
                formula("%s%d" % (col, r), s_cont,
                        "COUNTIFS(%s,$A%d,%s,%s$%d)" % (faixa(coluna), r, status, col, cab))
            formula("H%d" % r, s_total, "SUM(B%d:G%d)" % (r, r))
            formula("I%d" % r, s_pct_linha, "IF(H%d-G%d=0,0,E%d/(H%d-G%d))" % (r, r, r, r, r))
        atual[0] = cab + len(nomes) + 2

    secao("Por cliente", "B", projeto["empresas"])
    secao("Por responsável", "H", [projeto["consultoria"], projeto["responsavel_cliente"]])
    if projeto["pessoas"]:
        secao("Por pessoa (Quem?)", "I", projeto["pessoas"])
    ultima = max(linhas)
    novas = []
    for lin in sorted(linhas):
        celulas = sorted(linhas[lin], key=lambda c: planilha.coluna_para_numero(re.search(r'r="([A-Z]+)', c).group(1)))
        novas.append('<row r="%d">%s</row>' % (lin, "".join(celulas)))
    xml = _trocar_linhas(xml, novas, 1)
    return re.sub(r'<dimension ref="[^"]*"\s*/>', '<dimension ref="A1:I%d"/>' % ultima, xml, count=1)


def _sem_calcchain(partes):
    """Remove a cadeia de cálculo (o Excel refaz) e liga o recálculo ao abrir."""
    nomes = [info.filename for info, _ in partes]
    saida = []
    for info, dados in partes:
        if info.filename == xlsx.PARTE_CALCCHAIN:
            continue
        if info.filename == xlsx.PARTE_TIPOS and xlsx.PARTE_CALCCHAIN in nomes:
            dados = re.sub(rb'<Override[^>]*PartName="/xl/calcChain\.xml"[^>]*/>', b"", dados)
        if info.filename == xlsx.PARTE_RELS_WORKBOOK:
            dados = re.sub(rb'<Relationship[^>]*Target="[^"]*calcChain\.xml"[^>]*/>', b"", dados)
        if info.filename == xlsx.PARTE_WORKBOOK:
            texto = dados.decode("utf-8")
            if "<calcPr" in texto:
                texto = re.sub(r"<calcPr\b([^>]*?)\s*/>",
                               lambda m: "<calcPr%s fullCalcOnLoad=\"1\"/>" % re.sub(r'\s*fullCalcOnLoad="[^"]*"', "", m.group(1)),
                               texto, count=1)
            else:
                texto = texto.replace("</workbook>", '<calcPr fullCalcOnLoad="1"/></workbook>')
            dados = texto.encode("utf-8")
        saida.append((info, dados))
    return saida


def montar_pacote(modelo_bruto, projeto):
    partes = xlsx.ler_pacote(modelo_bruto)
    nomes = {info.filename for info, _ in partes}
    for parte in (PARTE_PAINEL, PARTE_ORIENTACAO, PARTE_CENARIOS, xlsx.PARTE_WORKBOOK):
        if parte not in nomes:
            raise xlsx.ErroModelo("modelo sem a parte %s" % parte)
    workbook = dict((i.filename, d) for i, d in partes)[xlsx.PARTE_WORKBOOK].decode("utf-8")
    for aba in ABAS:
        if 'name="%s"' % xlsx.escapar(aba) not in workbook:
            raise xlsx.ErroModelo("modelo sem a aba %s" % aba)
    tokens = _tokens(projeto)
    saida = []
    for info, dados in partes:
        if info.filename == PARTE_CENARIOS:
            dados = _aba_cenarios(dados.decode("utf-8"), projeto).encode("utf-8")
        elif info.filename == PARTE_PAINEL:
            dados = _aba_painel(dados.decode("utf-8"), projeto).encode("utf-8")
        elif info.filename == PARTE_ORIENTACAO or info.filename == "xl/sharedStrings.xml":
            dados = _trocar_tokens(dados.decode("utf-8"), tokens).encode("utf-8")
        saida.append((info, dados))
    return _sem_calcchain(saida)


def conferir_planilha(caminho, projeto):
    """Relê o arquivo gravado: pacote íntegro, sem marcador sobrando, cenários nas linhas certas e fórmulas no Painel."""
    try:
        xlsx.validar_pacote(caminho)
    except xlsx.ErroModelo as erro:
        raise xlsx.ErroGravacao(str(erro)) from None
    with zipfile.ZipFile(caminho) as pacote:
        for nome in pacote.namelist():
            if nome.startswith("xl/worksheets/") or nome == "xl/sharedStrings.xml":
                sobra = TOKEN.search(pacote.read(nome).decode("utf-8"))
                if sobra:
                    raise xlsx.ErroGravacao("marcador %s sobrou em %s" % (sobra.group(0), nome))
    pasta = planilha.ler_pasta(caminho)
    abas = {a["nome"]: a for a in pasta["abas"]}
    if sorted(abas) != sorted(ABAS):
        raise xlsx.ErroGravacao("abas diferentes do esperado: %s" % ", ".join(sorted(abas)))
    linhas = abas["Cenários de testes"]["linhas"]
    for indice, c in enumerate(projeto["cenarios"]):
        lin = PRIMEIRA_LINHA + indice
        for col, campo in (("A", "id"), ("B", "empresa"), ("E", "como_incluir"), ("H", "responsavel")):
            lido = (linhas.get(lin, {}).get(col) or {}).get("valor")
            if lido != c[campo]:
                raise xlsx.ErroGravacao("célula %s%d não confere com o cenário %s" % (col, lin, c["id"]))
    proxima = linhas.get(PRIMEIRA_LINHA + len(projeto["cenarios"]), {}).get("A")
    if proxima and proxima.get("valor"):
        raise xlsx.ErroGravacao("sobrou conteúdo depois do último cenário")
    formulas = sum(1 for cel in (c for l in abas["Painel de Gestão"]["linhas"].values() for c in l.values())
                   if cel.get("formula"))
    esperadas = 8 + 8 * (len(projeto["empresas"]) + 2 + len(projeto["pessoas"]))
    if formulas != esperadas:
        raise xlsx.ErroGravacao("Painel com %d fórmulas; esperadas %d" % (formulas, esperadas))


def gerar(caminho_json, saida, modelo=None, substituir=False):
    modelo = modelo or MODELO_PADRAO
    if not os.path.isfile(modelo):
        raise ErroEntrada("modelo não encontrado: %s" % modelo)
    if os.path.exists(saida) and not substituir:
        raise ErroEntrada("a planilha de saída já existe (use --substituir): %s" % saida)
    if not str(saida).lower().endswith(".xlsx"):
        raise ErroEntrada("a saída precisa terminar em .xlsx: %s" % saida)
    try:
        dados = comum.ler_json(caminho_json)
    except (OSError, ValueError) as erro:
        raise ErroEntrada("não consegui ler %s: %s" % (caminho_json, erro)) from None
    projeto = conferir_cenarios(dados)
    with open(modelo, "rb") as arq:
        bruto = arq.read()
    partes = montar_pacote(bruto, projeto)
    os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
    xlsx.gravar_pacote(partes, saida, conferir=lambda tmp: conferir_planilha(tmp, projeto))
    por_resp = {}
    for c in projeto["cenarios"]:
        por_resp[c["responsavel"]] = por_resp.get(c["responsavel"], 0) + 1
    return {"saida": saida, "cenarios": len(projeto["cenarios"]), "por_responsavel": por_resp,
            "sem_nf_de_referencia": [c["id"] for c in projeto["cenarios"] if not c["chave"]]}


# ---------------------------------------------------------------------------
# xmls: cópia dos XMLs das NF de referência
# ---------------------------------------------------------------------------

class _Lote:
    """Os .xml de um lote, ZIP ou pasta, abertos só para leitura e com limite de tamanho por arquivo."""

    def __init__(self, lote):
        self.pacote, self.pasta = None, None
        if os.path.isdir(lote):
            self.pasta = lote
            self.nomes = []
            for base, _pastas, arquivos in sorted(os.walk(lote)):
                for nome in sorted(arquivos):
                    caminho = os.path.join(base, nome)
                    if nome.lower().endswith(".xml") and os.path.getsize(caminho) <= LIMITE_XML:
                        self.nomes.append(os.path.relpath(caminho, lote).replace(os.sep, "/"))
            return
        try:
            self.pacote = zipfile.ZipFile(lote)
        except (OSError, zipfile.BadZipFile) as erro:
            raise ErroEntrada("lote ilegível: %s" % erro) from None
        self.nomes = [i.filename for i in self.pacote.infolist()
                      if not i.is_dir() and i.filename.lower().endswith(".xml") and i.file_size <= LIMITE_XML]

    def ler(self, nome):
        if self.pacote is not None:
            return self.pacote.read(nome)
        with open(os.path.join(self.pasta, *nome.split("/")), "rb") as arq:
            return arq.read()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        if self.pacote is not None:
            self.pacote.close()


def copiar_xmls(caminho_json, lote, destino):
    projeto = conferir_cenarios(comum.ler_json(caminho_json))
    por_chave = {}
    for c in projeto["cenarios"]:
        if c["chave"]:
            por_chave.setdefault(c["chave"], []).append(c["id"])
    if not por_chave:
        raise ErroEntrada("nenhum cenário com chave de NF-e")
    if not os.path.exists(lote):
        raise ErroEntrada("lote não encontrado: %s" % lote)
    os.makedirs(destino, exist_ok=True)
    achados = {}
    with _Lote(lote) as fonte:
        for nome in fonte.nomes:                     # 1ª passada: chave no nome do arquivo
            for chave in por_chave:
                if chave not in achados and chave in nome:
                    achados[chave] = (nome, fonte.ler(nome))
        faltam = [k for k in por_chave if k not in achados]
        for nome in (fonte.nomes if faltam else []):  # 2ª passada: chave no conteúdo (Id da infNFe ou chNFe)
            dados = fonte.ler(nome)
            for chave in list(faltam):
                if ("NFe" + chave).encode() in dados or ("<chNFe>%s</chNFe>" % chave).encode() in dados:
                    achados[chave] = (nome, dados)
                    faltam.remove(chave)
            if not faltam:
                break
    linhas = []
    for chave, ids in sorted(por_chave.items(), key=lambda kv: kv[1][0]):
        if chave in achados:
            nome, dados = achados[chave]
            with open(os.path.join(destino, chave + ".xml"), "wb") as arq:
                arq.write(dados)
            linhas.append([", ".join(ids), chave, chave + ".xml", nome])
        else:
            linhas.append([", ".join(ids), chave, "", "não encontrado no lote"])
    buffer = io.StringIO()
    escritor = csv.writer(buffer, delimiter=";", lineterminator="\n")
    escritor.writerow(["cenarios", "chave", "arquivo", "arquivo_no_lote"])
    escritor.writerows(linhas)
    with open(os.path.join(destino, "indice.csv"), "w", encoding="utf-8-sig", newline="") as arq:
        arq.write(buffer.getvalue())
    return {"destino": destino, "copiados": len(achados), "nao_encontrados": [k for k in por_chave if k not in achados]}


# ---------------------------------------------------------------------------
# Linha de comando
# ---------------------------------------------------------------------------

def main(argv=None):
    parser = argparse.ArgumentParser(description="Planilha de cenários de testes do Configurador de Tributos.")
    sub = parser.add_subparsers(dest="comando", required=True)
    p = sub.add_parser("regras", help="linhas da Jornada Unificada com a marca de vermelha")
    p.add_argument("planilha")
    p.add_argument("saida")
    p = sub.add_parser("referencias", help="grupos do lote extraído com a NF-e mais recente")
    p.add_argument("execucao")
    p.add_argument("saida")
    p.add_argument("--cfop")
    p = sub.add_parser("gerar", help="grava a planilha de cenários a partir de cenarios.json")
    p.add_argument("cenarios")
    p.add_argument("saida")
    p.add_argument("--modelo")
    p.add_argument("--substituir", action="store_true")
    p = sub.add_parser("xmls", help="copia os XMLs das NF de referência")
    p.add_argument("cenarios")
    p.add_argument("lote")
    p.add_argument("destino")
    args = parser.parse_args(argv)
    try:
        if args.comando == "regras":
            resultado = ler_regras(args.planilha)
            comum.gravar_json(args.saida, resultado)
            print("%s: %d linhas na %s, %d em vermelho (fora dos testes), %d para testar. Gravado em %s"
                  % (resultado["arquivo"], resultado["total"], resultado["aba"], resultado["vermelhas"],
                     resultado["fora_do_vermelho"], args.saida))
        elif args.comando == "referencias":
            if not os.path.isfile(os.path.join(args.execucao, "itens.jsonl")):
                raise ErroEntrada("pasta sem itens.jsonl (rode o extrair.py antes): %s" % args.execucao)
            resultado = resumir_referencias(args.execucao, args.cfop)
            comum.gravar_json(args.saida, resultado)
            print("%d grupos de CFOP, percurso, contribuinte, origem e NCM. Gravado em %s" % (resultado["grupos"], args.saida))
        elif args.comando == "gerar":
            resultado = gerar(args.cenarios, args.saida, args.modelo, args.substituir)
            print("Planilha gravada: %s" % resultado["saida"])
            print("Cenários: %d (%s)" % (resultado["cenarios"], ", ".join(
                "%s %d" % kv for kv in sorted(resultado["por_responsavel"].items()))))
            if resultado["sem_nf_de_referencia"]:
                print("Sem NF de referência: %s" % ", ".join(resultado["sem_nf_de_referencia"]))
        else:
            resultado = copiar_xmls(args.cenarios, args.lote, args.destino)
            print("XMLs copiados: %d para %s (com indice.csv)" % (resultado["copiados"], resultado["destino"]))
            if resultado["nao_encontrados"]:
                print("Não encontrados no lote: %s" % ", ".join(resultado["nao_encontrados"]))
    except ErroEntrada as erro:
        print("Erro: %s" % erro, file=sys.stderr)
        return CODIGO_USO
    except xlsx.ErroGravacao as erro:
        print("Erro: a planilha gravada não passou na conferência, nada foi gravado: %s" % erro, file=sys.stderr)
        return CODIGO_GRAVACAO
    except xlsx.ErroModelo as erro:
        print("Erro no modelo: %s" % erro, file=sys.stderr)
        return CODIGO_USO
    return 0


if __name__ == "__main__":
    sys.exit(main())

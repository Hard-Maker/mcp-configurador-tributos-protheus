#!/usr/bin/env python3
"""Planilha de cenários de testes do Configurador de Tributos.

Uso:
    python3 -I motor/cenarios.py premissas --mapeamento <planilha.xlsx> ... --execucao <pasta-de-execucao> ...
    python3 -I motor/cenarios.py regras <planilha-de-mapeamento.xlsx> <saida.json>
    python3 -I motor/cenarios.py referencias <pasta-de-execucao> <saida.json> [--cfop N]
    python3 -I motor/cenarios.py gerar <cenarios.json> <saida.xlsx> [--modelo <modelo.xlsx>] [--substituir]
    python3 -I motor/cenarios.py xmls <cenarios.json> <lote.zip-ou-pasta> <pasta-destino>
    python3 -I motor/cenarios.py consultas <cenarios.json> <saida.sql> [--sufixo 010] [--pasta-csv <pasta>]
                                           [--alternativas <produto>]... [--mapeamento <planilha.xlsx>]...
    python3 -I motor/cenarios.py registros <cenarios.json> <pasta-dos-csv> <saida.json> [--data AAAA-MM-DD]
    python3 -I motor/cenarios.py conferir-ncm <Q16.csv> <planilha-de-mapeamento.xlsx> <saida.json> --data AAAA-MM-DD
                                              [--filial 01]
    python3 -I motor/cenarios.py acrescentar <atual.xlsx> <cenarios.json> <nova.xlsx>
    python3 -I motor/cenarios.py acrescentar <atual.xlsx> <valores.json> <nova.xlsx> --coluna E [--trocar-texto]

premissas    diz se dá para gerar os cenários: planilhas de mapeamento legíveis e com linha para testar, e pastas de
             execução com itens. Não grava nada; sai com código 3 quando falta alguma.
regras       lista as linhas da Jornada Unificada de uma planilha de mapeamento, com a marca "vermelha"
             (preenchimento ou fonte em tom de vermelho: regra já validada pelo cliente, fora dos testes).
referencias  resume o itens.jsonl de uma execução do extrair.py por CFOP, percurso, contribuinte, origem e NCM,
             com a NF-e mais recente de cada grupo, para escolher a NF de referência de cada cenário.
             CPF não sai: o destinatário pessoa física aparece só como "pessoa física". Marca o CST que mudou no
             tempo para o mesmo participante, produto e CFOP (cst_superados).
gerar        grava a planilha a partir de cenarios.json e do modelo em docs/: abas Orientação, Painel de Gestão
             (fórmulas montadas para as empresas, responsáveis e pessoas do projeto) e Cenários de testes.
xmls         copia do lote os XMLs das NF de referência para uma pasta, um arquivo por chave, com indice.csv.
consultas    grava as consultas SQL do ERP já filtradas pelo campo referencia dos cenários. Não acessa o ERP.
registros    lê os CSVs exportados e acrescenta ao "como incluir" de cada cenário o bloco "Registros no ERP". Marca
             como bloqueado o cenário com cadastro bloqueado, tributo sem regra, ou regra em teste ou fora da vigência.
conferir-ncm compara a regra por NCM cadastrada (CSV da Q16) com a aba Regras por NCM: falta, sobra e alíquota diferente.
acrescentar  põe cenários novos no fim de uma planilha que o time já usa ou, com --coluna, texto numa coluna dela.
             Grava sempre em arquivo novo e confere que nada do que existia mudou.

Só biblioteca padrão. O motor não escolhe cenário nem resultado esperado: quem monta cenarios.json é o
analista (com a skill); aqui só se lê, confere e grava. Nenhum dado de cliente neste arquivo.

Saída: 0 ok; 2 uso ou entrada inválida; 3 premissa não atendida; 4 a planilha gravada não passou na conferência (nada fica gravado).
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

import cenarios_erp  # noqa: E402
import comum  # noqa: E402
import planilha  # noqa: E402
import xlsx  # noqa: E402
from cenarios_erp import ErroEntrada  # noqa: E402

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
CODIGO_PREMISSA = 3
CODIGO_GRAVACAO = 4

TOKEN = re.compile(r"\{[A-Z_]+\}")
CHAVE_NFE = re.compile(r"^\d{44}$")
ID_CENARIO = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{0,19}$")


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


def verificar_premissas(planilhas, execucoes):
    """[(situação, texto)] do que a geração precisa. situação: ok, aviso ou falta."""
    achados, para_testar, lidas = [], 0, 0
    for caminho in planilhas:
        nome = os.path.basename(str(caminho))
        try:
            regras = ler_regras(caminho)
        except (ErroEntrada, xlsx.ErroModelo, OSError, KeyError, ValueError, zipfile.BadZipFile, ET.ParseError) as erro:
            achados.append(("falta", "%s: não é uma planilha de mapeamento legível (%s)" % (nome, erro)))
            continue
        if not regras["total"]:
            achados.append(("falta", "%s: a Jornada Unificada está em branco" % nome))
            continue
        lidas += 1
        para_testar += regras["fora_do_vermelho"]
        achados.append(("ok", "%s: %d linhas, %d em vermelho (já validadas), %d para testar"
                        % (nome, regras["total"], regras["vermelhas"], regras["fora_do_vermelho"])))
        if not regras["vermelhas"]:
            achados.append(("aviso", "%s: nenhuma linha em vermelho. Se o cliente ainda não validou nada, todas viram cenário" % nome))
    if not planilhas:
        achados.append(("falta", "planilha de mapeamento preenchida: nenhuma informada"))
    elif lidas and not para_testar:
        achados.append(("falta", "nenhuma linha para testar: todas as regras estão em vermelho"))
    for pasta in execucoes:
        nome = os.path.basename(os.path.normpath(str(pasta)))
        if not os.path.isfile(os.path.join(pasta, "itens.jsonl")):
            achados.append(("falta", "%s: sem itens.jsonl; rode o filtrar.py e o extrair.py com os XMLs da filial" % nome))
            continue
        try:
            total = sum(1 for _ in comum.ler_itens(pasta))
        except ValueError as erro:
            achados.append(("falta", "%s: itens.jsonl ilegível (%s)" % (nome, erro)))
            continue
        achados.append(("ok" if total else "falta", "%s: %d itens de NF-e extraídos" % (nome, total)))
    if not execucoes:
        achados.append(("falta", "XMLs: nenhuma pasta de execução informada; rode o filtrar.py e o extrair.py, um por filial"))
    return achados


# ---------------------------------------------------------------------------
# referencias: grupos do lote extraído, com a NF-e mais recente
# ---------------------------------------------------------------------------

def _tributo(item, nome, *tags):
    t = item.get(nome) or {}
    return {tag: t[tag] for tag in tags if tag in t}


def _parte(item, papel, ausente):
    dest = item.get(papel) or {}
    if "CNPJ" in dest:
        doc = dest["CNPJ"]
    elif "CPF" in dest:
        doc = "pessoa física"
    elif "idEstrangeiro" in dest:
        doc = "estrangeiro"
    else:
        doc = ausente
    return {"documento": doc, "UF": dest.get("UF")}


def _destinatario(item):
    return dict(_parte(item, "dest", "sem destinatário"), indIEDest=(item.get("dest") or {}).get("indIEDest"))


def _somar_cst(historico, item):
    """Datas de cada CST por tributo, para o mesmo participante, produto e CFOP. O documento fica só na memória."""
    dest, emit = item.get("dest") or {}, item.get("emit") or {}
    documento = tuple(p.get("CNPJ") or p.get("CPF") or p.get("idEstrangeiro") for p in (emit, dest))
    data = item.get("data") or ""
    for tributo in ("ICMS", "IPI", "PIS", "COFINS"):
        cst = (item.get(tributo) or {}).get("CST") or (item.get(tributo) or {}).get("CSOSN")
        if not cst:
            continue
        v = historico.setdefault((documento, item.get("cProd"), tributo), {}).get(cst)
        if v is None:
            v = historico[(documento, item.get("cProd"), tributo)][cst] = {"primeira_data": data, "ultima_data": data, "itens": 0}
        v["itens"] += 1
        v["primeira_data"] = min(v["primeira_data"], data)
        if data >= v["ultima_data"]:
            v["ultima_data"], v["chave"] = data, item.get("chave")


def _cst_superados(historico):
    """Os CSTs que deixaram de ser o mais recente. convivem: os dois períodos se cruzam, então não houve troca limpa."""
    superados = []
    for (_, produto, tributo), csts in historico.items():
        ultima = max(v["ultima_data"] for v in csts.values())
        atuais = sorted(cst for cst, v in csts.items() if v["ultima_data"] == ultima)
        for cst, v in csts.items():
            if cst not in atuais:
                atual = csts[atuais[0]]
                superados.append(dict(v, tributo=tributo, cst=cst, cProd=produto, superado_por=atuais,
                                      atual_desde=atual["primeira_data"], convivem=v["ultima_data"] >= atual["primeira_data"],
                                      chave_atual=atual["chave"]))
    superados.sort(key=lambda s: (s["tributo"], str(s["cProd"]), s["cst"], str(s["chave"])))
    return superados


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
                                 "_docs": set(), "_cst": {}, "itens": 0, "primeira_data": None, "ultima_data": None}
        g["_docs"].add(item.get("chave"))
        g["itens"] += 1
        _somar_cst(g["_cst"], item)
        data = item.get("data") or ""
        if g["primeira_data"] is None or data < g["primeira_data"]:
            g["primeira_data"] = data
        if g["ultima_data"] is None or data >= g["ultima_data"]:
            g["ultima_data"] = data
            g["exemplo"] = {
                "chave": item.get("chave"), "ref": item.get("ref"), "data": data, "finNFe": item.get("finNFe"),
                "natOp": item.get("natOp"), "destinatario": dest,
                "emitente": _parte(item, "emit", "sem emitente"), "cProd": item.get("cProd"),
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
        g["cst_superados"] = _cst_superados(g.pop("_cst"))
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


def conferir_cenarios(dados, prefixo="CT-", maior=0):
    """Confere o cenarios.json. Os ids em branco são numerados pela posição, depois do maior número já usado."""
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
        ident = _texto(bruto, "id", obrigatorio=False, onde=onde) or "%s%03d" % (prefixo, maior + numero)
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
        c["referencia"] = None
        if bruto.get("referencia") is not None:
            c["referencia"] = cenarios_erp.conferir_referencia(bruto["referencia"], onde)
        c["bloqueio"] = bruto.get("bloqueio") or []
        if not isinstance(c["bloqueio"], list) or not all(isinstance(b, str) and b.strip() for b in c["bloqueio"]):
            raise ErroEntrada("%s: 'bloqueio' precisa ser uma lista de textos" % onde)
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


def _valores_da_linha(c):
    return {"A": c["id"], "B": c["empresa"], "C": c["filial"], "D": c["cenario"], "E": c["como_incluir"],
            "F": c["resultado_esperado"], "G": c["chave"], "H": c["responsavel"], "L": STATUS_INICIAL,
            "N": c["observacoes"]}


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
        valores = _valores_da_linha(c) if c is not None else {}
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


def _ligar_recalculo(texto):
    """workbook.xml com fullCalcOnLoad: o Excel recalcula o Painel ao abrir."""
    if "<calcPr" in texto:
        return re.sub(r"<calcPr\b([^>]*?)\s*/>",
                      lambda m: "<calcPr%s fullCalcOnLoad=\"1\"/>" % re.sub(r'\s*fullCalcOnLoad="[^"]*"', "", m.group(1)),
                      texto, count=1)
    for anterior in ("</definedNames>", "</externalReferences>", "</functionGroups>", "</sheets>"):   # ordem do esquema
        if anterior in texto:
            return texto.replace(anterior, anterior + '<calcPr fullCalcOnLoad="1"/>', 1)
    raise xlsx.ErroModelo("workbook.xml sem a lista de abas")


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
            dados = _ligar_recalculo(dados.decode("utf-8")).encode("utf-8")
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
    projeto = conferir_cenarios(_ler_dados(caminho_json))
    with open(modelo, "rb") as arq:
        bruto = arq.read()
    partes = montar_pacote(bruto, projeto)
    os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
    xlsx.gravar_pacote(partes, saida, conferir=lambda tmp: conferir_planilha(tmp, projeto))
    por_resp = {}
    for c in projeto["cenarios"]:
        por_resp[c["responsavel"]] = por_resp.get(c["responsavel"], 0) + 1
    return {"saida": saida, "cenarios": len(projeto["cenarios"]), "por_responsavel": por_resp,
            "sem_nf_de_referencia": [c["id"] for c in projeto["cenarios"] if not c["chave"]],
            "bloqueados": [c["id"] for c in projeto["cenarios"] if c["bloqueio"]]}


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
    projeto = conferir_cenarios(_ler_dados(caminho_json))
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
# consultas e registros: o trabalho está em cenarios_erp.py
# ---------------------------------------------------------------------------

def _ler_dados(caminho):
    try:
        return comum.ler_json(caminho)
    except (OSError, ValueError) as erro:
        raise ErroEntrada("não consegui ler %s: %s" % (caminho, erro)) from None


def ler_regras_ncm(caminho):
    """Linhas da aba Regras por NCM: chave, alíquota em pontos percentuais e número da linha."""
    pasta = planilha.ler_pasta(caminho)
    aba = planilha.classificar_abas(pasta).get("regras_ncm")
    if aba is None:
        raise ErroEntrada("a planilha não tem a aba Regras por NCM (cabeçalho com NCM, TRIBUTO e ALIQUOTA): %s" % caminho)
    linhas = []
    for bruto in planilha.montar_registros(aba, planilha.montar_estrutura(aba)):
        r = comum.Registro(bruto)
        if not r.vazia and r.texto("N.C.M") and r.texto("TRIBUTO"):
            linhas.append({"linha": r.linha, "tributo": r.texto("TRIBUTO"), "ncm": r.texto("N.C.M"), "aliquota": r.numero("ALIQUOTA"),
                           "uf_origem": r.texto("UF_ORIGEM"), "uf_destino": r.texto("UF_DESTINO"), "origem": r.texto("ORIG_PROD")})
    return linhas


def conferir_ncm(caminho_csv, caminho_planilha, saida, data, filial=None):
    linhas = ler_regras_ncm(caminho_planilha)
    if not linhas:
        raise ErroEntrada("a aba Regras por NCM está em branco: %s" % caminho_planilha)
    try:
        resultado = cenarios_erp.comparar_ncm(linhas, caminho_csv, cenarios_erp.conferir_data(data), filial)
    except OSError as erro:
        raise ErroEntrada("não consegui ler %s: %s" % (caminho_csv, erro)) from None
    comum.gravar_json(saida, resultado)
    return resultado


def gravar_consultas(caminho_json, saida, sufixo="010", pasta_csv=None, alternativas=(), planilhas=()):
    ncms = {cenarios_erp._ncm(l["ncm"]) for caminho in planilhas for l in ler_regras_ncm(caminho)}
    texto, resumo = cenarios_erp.montar_sql(conferir_cenarios(_ler_dados(caminho_json)), sufixo, pasta_csv, alternativas, ncms)
    os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
    with open(saida, "w", encoding="utf-8", newline="\n") as arq:
        arq.write(texto)
    return resumo


def gravar_registros(caminho_json, pasta_csv, saida, data=None):
    if os.path.exists(saida) and os.path.samefile(saida, caminho_json):
        raise ErroEntrada("a saída não pode ser o próprio cenarios.json: %s" % saida)
    dados = _ler_dados(caminho_json)
    novos, resumo = cenarios_erp.preencher(dados, conferir_cenarios(dados), pasta_csv, cenarios_erp.conferir_data(data))
    conferir_cenarios(novos)                         # o texto com o bloco ainda cabe na célula
    comum.gravar_json(saida, novos)
    return resumo


# ---------------------------------------------------------------------------
# acrescentar: linhas novas, ou uma coluna, numa planilha que o time já usa
# ---------------------------------------------------------------------------

LINHA_CABECALHO = PRIMEIRA_LINHA - 1
CABECALHOS = ("ID", "Cliente", "Filial", "Cenário", "Como incluir o pedido de venda (ou como testar)",
              "Resultado esperado (Planilha Financeira do pedido)", "NF-e de referência (chave)", "Responsável",
              "Quem?", "Data prevista", "Data execução", "Status", "Nº do pedido / documento", "Observações",
              "Evidência do Teste")
# Colunas que o --coluna aceita. Ficam de fora o ID, as datas e a evidência. Nas de lista, o valor precisa estar nela.
COLUNAS_DE_LISTA = "BHIL"
COLUNAS_ACEITAS = "BCDEFGHILMN"
CAMPO_DA_COLUNA = {"D": "cenario", "E": "como_incluir", "F": "resultado_esperado", "G": "chave", "N": "observacoes"}
LIMITE_ENVIO = 10 * 1024 * 1024      # envio por referência de arquivo no conector do SharePoint [observado]
_ID_NUMERADO = re.compile(r"^(.*?)(\d+)$")


def _vazia(celula):
    return not celula or ("formula" not in celula and celula.get("valor") in (None, ""))


class _PlanilhaEmUso:
    """A planilha do time, aberta só para leitura, com a aba de cenários dividida em linhas de XML."""

    def __init__(self, caminho):
        try:
            with open(caminho, "rb") as arq:
                self.partes = xlsx.ler_pacote(arq.read())
            self.pasta = planilha.ler_pasta(caminho)
        except (OSError, KeyError, ValueError, zipfile.BadZipFile, ET.ParseError) as erro:
            raise ErroEntrada("não consegui ler a planilha %s: %s" % (caminho, erro)) from None
        abas = {a["nome"]: a for a in self.pasta["abas"]}
        for nome in ABAS:
            if nome not in abas:
                raise ErroEntrada("a planilha não tem a aba %s" % nome)
        self.painel, self.orientacao, self.aba = (abas[nome] for nome in ABAS)
        cabecalho = self.aba["linhas"].get(LINHA_CABECALHO, {})
        for letra, esperado in zip(COLUNAS, CABECALHOS):
            lido = (cabecalho.get(letra) or {}).get("valor")
            if planilha.chave(lido) != planilha.chave(esperado):
                raise ErroEntrada("coluna %s da linha %d é \"%s\"; esperada \"%s\". A planilha precisa ter as %d colunas do modelo"
                                  % (letra, LINHA_CABECALHO, lido or "", esperado, len(CABECALHOS)))
        self.parte = self.aba["caminho"]
        self.xml = dict((i.filename, d) for i, d in self.partes)[self.parte].decode("utf-8")
        if self.xml.count("<sheetData>") != 1 or self.xml.count("</sheetData>") != 1:
            raise ErroEntrada("a aba de cenários não tem o formato que o motor conhece (sheetData)")
        self.inicio = self.xml.index("<sheetData>") + len("<sheetData>")
        self.fim = self.xml.index("</sheetData>")
        self.linhas = {}
        for trecho in xlsx._separar(xlsx._LINHA, self.xml[self.inicio:self.fim], "sheetData"):
            self.linhas[int(xlsx._r_da_tag(trecho))] = trecho
        self.ids = {}
        for numero in sorted(self.aba["linhas"]):
            valor = (self.aba["linhas"][numero].get("A") or {}).get("valor")
            ident = str(valor).strip() if valor is not None else ""
            if numero < PRIMEIRA_LINHA or not ident:
                continue
            if ident in self.ids:
                raise ErroEntrada("ID repetido na planilha: %s (linhas %d e %d)" % (ident, self.ids[ident], numero))
            self.ids[ident] = numero

    def numero_do_id(self):
        """(prefixo do último ID, maior número existente)."""
        achados = [(int(m.group(2)), m.group(1)) for m in map(_ID_NUMERADO.match, self.ids) if m]
        maior, prefixo = max(achados) if achados else (0, "CT-")
        return prefixo, maior

    def lista(self, coluna, linha):
        """Nomes da lista suspensa da célula. None quando não há lista, ou quando ela não dá para ler."""
        alvo = planilha.coluna_para_numero(coluna)
        for validacao in self.aba["validacoes"]:
            if validacao["tipo"] != "list":
                continue
            for intervalo in validacao["intervalo"].split():
                limites = planilha.limites_intervalo(intervalo)
                if limites and limites[0] <= alvo <= limites[2] and limites[1] <= linha <= limites[3]:
                    return self._nomes(validacao.get("formula1", ""))
        return None

    def _nomes(self, formula):
        formula = formula.strip()
        if len(formula) >= 2 and formula[0] == formula[-1] == '"':
            return [n.strip() for n in formula[1:-1].split(",")]
        aba, _, intervalo = formula.rpartition("!")
        nome = aba.strip("'").replace("''", "'")
        limites = planilha.limites_intervalo(intervalo)
        alvo = self.aba if not aba else next((a for a in self.pasta["abas"] if a["nome"] == nome), None)
        if not limites or alvo is None:
            return None
        return [str(c["valor"]).strip() for n, linha in sorted(alvo["linhas"].items()) if limites[1] <= n <= limites[3]
                for letra, c in linha.items() if limites[0] <= planilha.coluna_para_numero(letra) <= limites[2] and not _vazia(c)]

    def nomes_do_painel(self, titulo):
        """Rótulos da coluna A na seção do Painel, do título até a próxima seção."""
        nomes, dentro = [], False
        for _, linha in sorted(self.painel["linhas"].items()):
            valor = str((linha.get("A") or {}).get("valor") or "").strip()
            if valor.startswith("Por "):
                dentro = valor == titulo
            elif dentro and valor:
                nomes.append(valor)
        return nomes

    def linhas_com_figura(self):
        """Linhas cobertas por imagem ou forma solta sobre a aba."""
        cobertas = set()
        partes = {i.filename: d for i, d in self.partes}
        with zipfile.ZipFile(io.BytesIO(self._bruto())) as pacote:
            relacoes = planilha._ler_relacoes(pacote, self.parte).values()
        for tipo, destino, _ in relacoes:
            if tipo != "drawing" or destino not in partes:
                continue
            for ancora in xlsx._ler_xml_seguro(partes[destino], destino):
                linhas = [int(e.text) + 1 for e in ancora.iter() if planilha._local(e.tag) == "row" and (e.text or "").strip().isdigit()]
                if linhas:
                    cobertas.update(range(min(linhas), max(linhas) + 1))
        return cobertas

    def _bruto(self):
        """Pacote mínimo, só com as relações da aba, para o leitor de relações do planilha.py."""
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as pacote:
            for info, dados in self.partes:
                if info.filename.endswith(".rels"):
                    pacote.writestr(info.filename, dados)
        return buffer.getvalue()

    def montar(self, trocadas):
        """Partes do pacote com as linhas trocadas ou novas e o recálculo ligado; o resto, byte a byte."""
        linhas = {**self.linhas, **trocadas}
        xml = self.xml[:self.inicio] + "".join(linhas[n] for n in sorted(linhas)) + self.xml[self.fim:]
        saida = []
        for info, dados in self.partes:
            if info.filename == self.parte:
                dados = xml.encode("utf-8")
            elif info.filename == xlsx.PARTE_WORKBOOK:
                dados = _ligar_recalculo(dados.decode("utf-8")).encode("utf-8")
            saida.append((info, dados))
        return saida

    def conferir(self, caminho, trocadas, esperado):
        """Relê o arquivo gravado. esperado é {(coluna, linha): texto} das células que o motor escreveu."""
        try:
            xlsx.validar_pacote(caminho)
        except xlsx.ErroModelo as erro:
            raise xlsx.ErroGravacao(str(erro)) from None
        antes = {i.filename: d for i, d in self.partes}
        with zipfile.ZipFile(caminho) as pacote:
            depois = {n: pacote.read(n) for n in pacote.namelist()}
        if set(antes) != set(depois):
            raise xlsx.ErroGravacao("a lista de partes do arquivo mudou")
        mudaram = sorted(n for n in antes if antes[n] != depois[n])
        if set(mudaram) - {self.parte, xlsx.PARTE_WORKBOOK}:
            raise xlsx.ErroGravacao("mudou parte que não podia: %s" % ", ".join(mudaram))
        xml = depois[self.parte].decode("utf-8")
        inicio, fim = xml.index("<sheetData>") + len("<sheetData>"), xml.index("</sheetData>")
        gravadas = {int(xlsx._r_da_tag(t)): t for t in xlsx._separar(xlsx._LINHA, xml[inicio:fim], "sheetData")}
        if xml[:inicio] != self.xml[:self.inicio] or xml[fim:] != self.xml[self.fim:]:
            raise xlsx.ErroGravacao("a aba de cenários mudou fora das linhas")
        for numero in set(self.linhas) | set(gravadas):
            if numero not in trocadas and self.linhas.get(numero) != gravadas.get(numero):
                raise xlsx.ErroGravacao("a linha %d mudou sem ser pedida" % numero)
        nova = next(a for a in planilha.ler_pasta(caminho)["abas"] if a["caminho"] == self.parte)
        for numero in trocadas:
            lidas, velhas = nova["linhas"].get(numero, {}), self.aba["linhas"].get(numero, {})
            for letra in set(lidas) | set(velhas) | {c for c, n in esperado if n == numero}:
                if (letra, numero) in esperado:
                    if (lidas.get(letra) or {}).get("valor") != esperado[letra, numero]:
                        raise xlsx.ErroGravacao("célula %s%d não confere com o texto pedido" % (letra, numero))
                elif lidas.get(letra) != velhas.get(letra):
                    raise xlsx.ErroGravacao("célula %s%d mudou sem ser pedida" % (letra, numero))


def _conferir_destino(atual, saida):
    if not str(saida).lower().endswith(".xlsx"):
        raise ErroEntrada("a saída precisa terminar em .xlsx: %s" % saida)
    if os.path.exists(saida):
        raise ErroEntrada("a saída já existe; grave num arquivo novo, a planilha do time não é sobrescrita: %s" % saida)
    if not os.path.isfile(atual):
        raise ErroEntrada("planilha não encontrada: %s" % atual)


def _gravar_em_uso(uso, trocadas, esperado, saida):
    os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
    xlsx.gravar_pacote(uso.montar(trocadas), saida, conferir=lambda tmp: uso.conferir(tmp, trocadas, esperado))
    avisos = []
    if os.path.getsize(saida) > LIMITE_ENVIO:
        avisos.append("O arquivo passa de 10 MB: o conector do SharePoint pode recusar; nesse caso o envio é manual.")
    return avisos


def _conferir_lugar(uso, projeto, destino):
    """O que precisa existir na planilha antes de acrescentar: listas, linhas do Painel e espaço livre."""
    faltas = []
    if destino[-1] > ULTIMA_LINHA:
        faltas.append("as linhas novas iriam até a %d; o Painel e as listas param na %d" % (destino[-1], ULTIMA_LINHA))
    for campo, coluna, rotulo, secao in (("empresa", "B", "Cliente", "Por cliente"),
                                         ("responsavel", "H", "Responsável", "Por responsável")):
        nomes = sorted({c[campo] for c in projeto["cenarios"]})
        no_painel = uso.nomes_do_painel(secao)
        for nome in nomes:
            for linha in destino:
                lista = uso.lista(coluna, linha)
                if lista is not None and nome not in lista:
                    faltas.append("%s não está na lista suspensa da coluna %s" % (nome, rotulo))
                    break
            if nome not in no_painel:
                faltas.append("%s não tem linha na seção \"%s\" do Painel de Gestão" % (nome, secao))
    if faltas:
        raise ErroEntrada("nada foi gravado. Falta na planilha: %s. Mudar o que já existe precisa do OK do time" % "; ".join(faltas))
    figuras = uso.linhas_com_figura()
    mescladas = [planilha.limites_intervalo(m) for m in uso.aba["mesclas"]]
    for linha in destino:
        ocupadas = sorted(l for l, c in uso.aba["linhas"].get(linha, {}).items() if not _vazia(c))
        if ocupadas:
            raise ErroEntrada("a célula %s%d já tem conteúdo, logo depois do último cenário. Nada foi gravado" % (ocupadas[0], linha))
        if linha in figuras or any(m and m[1] <= linha <= m[3] for m in mescladas):
            raise ErroEntrada("a linha %d tem imagem ou célula mesclada. Nada foi gravado" % linha)


def acrescentar_linhas(atual, caminho_json, saida):
    _conferir_destino(atual, saida)
    uso = _PlanilhaEmUso(atual)
    prefixo, maior = uso.numero_do_id()
    projeto = conferir_cenarios(_ler_dados(caminho_json), prefixo, maior)
    anterior = maior
    for c in projeto["cenarios"]:
        achado = _ID_NUMERADO.match(c["id"])
        if c["id"] in uso.ids:
            raise ErroEntrada("o ID %s já existe na planilha (linha %d)" % (c["id"], uso.ids[c["id"]]))
        if not achado or int(achado.group(2)) <= anterior:
            raise ErroEntrada("o ID %s não continua a numeração: o maior até ali é %s%03d. Deixe o id em branco para o motor numerar"
                              % (c["id"], prefixo, anterior))
        anterior = int(achado.group(2))
    ultima = max(uso.ids.values(), default=PRIMEIRA_LINHA - 1)
    destino = [ultima + 1 + i for i in range(len(projeto["cenarios"]))]
    _conferir_lugar(uso, projeto, destino)
    estilos = uso.aba["estilos"].get(ultima if uso.ids else PRIMEIRA_LINHA, {})
    larguras = _larguras(uso.xml)
    trocadas, esperado = {}, {}
    for linha, c in zip(destino, projeto["cenarios"]):
        valores = _valores_da_linha(c)
        celulas = {}
        for col in COLUNAS:
            ref, s = "%s%d" % (col, linha), estilos.get(col)
            if valores.get(col):
                celulas[planilha.coluna_para_numero(col)] = xlsx.celula_texto(ref, s or 0, valores[col])
                esperado[col, linha] = valores[col]
            elif s is not None:
                celulas[planilha.coluna_para_numero(col)] = xlsx.celula_vazia(ref, s)
        for celula in _celulas_da_linha(uso.linhas.get(linha, "")):     # colunas depois da P, só com estilo
            numero = xlsx._numero_da_coluna(xlsx._r_da_tag(celula))[0]
            if numero > len(COLUNAS):
                celulas[numero] = celula
        altura = _altura({planilha.coluna_para_numero(k): v for k, v in valores.items()}, larguras)
        trocadas[linha] = '<row r="%d" ht="%s" customHeight="1">%s</row>' % (
            linha, comum.num(altura), "".join(celulas[n] for n in sorted(celulas)))
    avisos = _gravar_em_uso(uso, trocadas, esperado, saida)
    if re.search(r"<autoFilter\b[^>]*[^/]>\s*<(?:filterColumn|sortState)", uso.xml):
        avisos.append("A aba tem filtro ativo: as linhas novas estão visíveis, mas reaplicar o filtro pode escondê-las.")
    textos = " ".join(str(c.get("valor") or "") for aba, ate in ((uso.aba, LINHA_CABECALHO - 1), (uso.orientacao, ULTIMA_LINHA))
                      for n, linha in aba["linhas"].items() if n <= ate for c in linha.values())
    for empresa in sorted({c["empresa"] for c in projeto["cenarios"]}):
        if empresa not in textos:
            avisos.append("O título e a Orientação não citam %s. O motor não mexe neles: pergunte ao time." % empresa)
    for coluna, rotulo in (("B", "Cliente"), ("H", "Responsável")):
        if uso.lista(coluna, destino[0]) is None:
            avisos.append("A coluna %s não tem lista suspensa legível: o nome não foi conferido nela." % rotulo)
    return {"saida": saida, "linhas": destino, "ids": [c["id"] for c in projeto["cenarios"]], "avisos": avisos}


def _celulas_da_linha(trecho):
    if not trecho or trecho.endswith("/>") and "</row>" not in trecho:
        return []
    return xlsx._separar(xlsx._CELULA, trecho[trecho.index(">") + 1:-len("</row>")], "linha")


def _valores_da_coluna(dados, coluna):
    """{ID: texto} do valores.json ou, com um cenarios.json, do campo que vai para a coluna."""
    if isinstance(dados, dict) and isinstance(dados.get("cenarios"), list):
        if coluna not in CAMPO_DA_COLUNA:
            raise ErroEntrada("de um cenarios.json só saem as colunas %s; para a %s, use {\"ID\": \"texto\"}"
                              % (", ".join(sorted(CAMPO_DA_COLUNA)), coluna))
        campo = CAMPO_DA_COLUNA[coluna]
        return {c["id"]: c[campo] for c in conferir_cenarios(dados)["cenarios"] if c[campo]}
    if not isinstance(dados, dict) or not dados:
        raise ErroEntrada("valores.json precisa ser um objeto {\"ID\": \"texto\"}, não vazio")
    return {ident.strip(): _texto({"valor": valor}, "valor", onde=ident) for ident, valor in dados.items()}


def acrescentar_coluna(atual, caminho_json, saida, coluna, trocar_texto=False):
    coluna = coluna.upper()
    if len(coluna) != 1 or coluna not in COLUNAS_ACEITAS:
        raise ErroEntrada("--coluna aceita %s (o ID, as datas e a evidência são do time)" % ", ".join(COLUNAS_ACEITAS))
    _conferir_destino(atual, saida)
    valores = _valores_da_coluna(_ler_dados(caminho_json), coluna)
    uso = _PlanilhaEmUso(atual)
    alvo = planilha.coluna_para_numero(coluna)
    igual = lambda t: re.sub(r"\s+", " ", str(t)).strip()
    trocadas, esperado, conflitos, iguais = {}, {}, [], 0
    for ident, texto in valores.items():
        if ident not in uso.ids:
            continue
        linha = uso.ids[ident]
        celula = uso.aba["linhas"].get(linha, {}).get(coluna)
        if celula and ("formula" in celula or celula.get("tipo") == "erro"):
            raise ErroEntrada("a célula %s%d (%s) tem fórmula ou imagem. Nada foi gravado" % (coluna, linha, ident))
        if coluna in COLUNAS_DE_LISTA:
            lista = uso.lista(coluna, linha)
            if lista is not None and texto not in lista:
                raise ErroEntrada("%s: \"%s\" não está na lista suspensa da coluna %s. Nada foi gravado" % (ident, texto, coluna))
        if not _vazia(celula):
            if igual(celula["valor"]) == igual(texto):
                iguais += 1
                continue
            if not igual(texto).startswith(igual(celula["valor"])) and not trocar_texto:
                conflitos.append(ident)
                continue
        trocadas[linha] = _trocar_celula(uso, linha, coluna, alvo, texto)
        esperado[coluna, linha] = texto
    if conflitos:
        raise ErroEntrada("nada foi gravado. A coluna %s destes IDs tem um texto que o novo não mantém: %s. O texto novo precisa "
                          "começar pelo que está lá; para trocar de propósito, com o OK do time, use --trocar-texto"
                          % (coluna, ", ".join(conflitos)))
    fora = [i for i in valores if i not in uso.ids]
    if not trocadas:
        raise ErroEntrada("nada a gravar na coluna %s: %d iguais ao que já está lá, %d IDs não encontrados%s"
                          % (coluna, iguais, len(fora), " (%s)" % ", ".join(fora) if fora else ""))
    avisos = _gravar_em_uso(uso, trocadas, esperado, saida)
    avisos.append("A altura das linhas não mudou: ajuste no Excel se algum texto ficar cortado.")
    return {"saida": saida, "celulas": len(trocadas), "iguais": iguais, "nao_encontrados": fora, "avisos": avisos}


def _trocar_celula(uso, linha, coluna, alvo, texto):
    """A linha com uma célula de texto no lugar da que havia na coluna; a tag da linha e as outras células não mudam."""
    trecho = uso.linhas[linha]
    abertura = trecho[:trecho.index(">") + 1]
    s = uso.aba["estilos"].get(linha, {}).get(coluna, uso.aba["estilos"].get(PRIMEIRA_LINHA, {}).get(coluna, 0))
    nova = xlsx.celula_texto("%s%d" % (coluna, linha), s, texto)
    celulas = [(xlsx._numero_da_coluna(xlsx._r_da_tag(c))[0], c) for c in _celulas_da_linha(trecho)]
    celulas = sorted([par for par in celulas if par[0] != alvo] + [(alvo, nova)], key=lambda par: par[0])
    return abertura + "".join(c for _, c in celulas) + "</row>"


# ---------------------------------------------------------------------------
# Linha de comando
# ---------------------------------------------------------------------------

def _imprimir_avisos(avisos):
    for aviso in avisos:
        print("Aviso: %s" % aviso)


def _imprimir_consultas(resumo, saida):
    print("Consultas gravadas em %s: %s" % (saida, ", ".join(resumo["entram"])))
    for nome, motivo in resumo["omitidas"]:
        print("Fora: %s (%s)" % (nome, motivo))
    if resumo["sem_referencia"]:
        print("Aviso: com chave de NF-e e sem o campo referencia, fora das consultas: %s" % ", ".join(resumo["sem_referencia"]))


def _imprimir_registros(resumo, saida):
    print("Registros acrescentados a %d cenários. Gravado em %s" % (len(resumo["cenarios"]), saida))
    for c in resumo["cenarios"]:
        tes = "TES %s, %s" % (c["tes"]["escolhida"], c["tes"]["criterio"]) if c["tes"] else "sem TES"
        print("%s: %s; %s; %d em Atenção" % (c["id"], "BLOQUEADO" if c["bloqueio"] else "sem bloqueio", tes, len(c["atencao"])))
        for motivo in c["bloqueio"]:
            print("  Bloqueio: %s" % motivo)
    por_ponto = {}
    for c in resumo["cenarios"]:
        for ponto in c["nao_conferido"]:
            por_ponto.setdefault(ponto, []).append(c["id"])
    for ponto, ids in por_ponto.items():
        print("Não conferido: %s: %s" % (ponto, ", ".join(ids)))
    print("Bloqueados: %d de %d. O pré-voo não abre os perfis de UF, participante, produto e tipo de operação das regras."
          % (sum(1 for c in resumo["cenarios"] if c["bloqueio"]), len(resumo["cenarios"])))
    for nome, falta in resumo["faltam"]:
        print("Não veio: %s. Fica sem preencher: %s" % (nome, falta))
    if resumo["ja_tinham"]:
        print("Já tinham o bloco de registros, não mexi: %s" % ", ".join(resumo["ja_tinham"]))
    if resumo["sem_referencia"]:
        print("Aviso: com chave de NF-e e sem o campo referencia, sem registros: %s" % ", ".join(resumo["sem_referencia"]))
    _imprimir_avisos(resumo["avisos"])


def _imprimir_ncm(r, saida):
    print("Regra por NCM: %d chaves iguais, %d faltam no cadastro, %d com alíquota diferente, %d sobram. Gravado em %s"
          % (r["iguais"], len(r["falta"]), len(r["diferente"]), len(r["sobra"]), saida))
    sem_registro = sorted({f["ncm"] for f in r["falta"] if f["ncm_sem_registro"]})
    avisos = []
    if sem_registro:
        avisos.append("%d NCMs sem nenhum registro no CSV: ou faltam no cadastro, ou a Q16 não as pediu (gere com --mapeamento)" % len(sem_registro))
    if r["tributos_sem_cadastro"]:
        avisos.append("tributos da planilha sem registro no CSV: %s. O cadastro pode usar outro código" % ", ".join(r["tributos_sem_cadastro"]))
    for campo, texto in (("conflito_na_planilha", "chaves com mais de uma alíquota na planilha: a regra por NCM aceita uma só"),
                         ("conflito_no_cadastro", "chaves cobertas por mais de uma alíquota vigente no cadastro")):
        if r[campo]:
            avisos.append("%d %s" % (len(r[campo]), texto))
    if r["linhas_sem_aliquota"]:
        avisos.append("%d linhas da aba sem alíquota, não comparadas" % len(r["linhas_sem_aliquota"]))
    _imprimir_avisos(avisos)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Planilha de cenários de testes do Configurador de Tributos.")
    sub = parser.add_subparsers(dest="comando", required=True)
    p = sub.add_parser("premissas", help="confere se dá para gerar os cenários, sem gravar nada")
    p.add_argument("--mapeamento", action="append", default=[], metavar="PLANILHA")
    p.add_argument("--execucao", action="append", default=[], metavar="PASTA")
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
    p = sub.add_parser("consultas", help="consultas SQL do ERP filtradas pelos cenários")
    p.add_argument("cenarios")
    p.add_argument("saida")
    p.add_argument("--sufixo", default="010", help="sufixo das tabelas da empresa: 010 para a 01")
    p.add_argument("--pasta-csv", help="pasta em que os CSVs serão gravados, citada no cabeçalho")
    p.add_argument("--alternativas", action="append", default=[], metavar="PRODUTO",
                   help="inclui a Q15, com produtos de mesmo NCM e origem deste; pode repetir")
    p.add_argument("--mapeamento", action="append", default=[], metavar="PLANILHA",
                   help="põe na Q16 as NCMs da aba Regras por NCM desta planilha; pode repetir")
    p = sub.add_parser("registros", help="acrescenta os registros do ERP a partir dos CSVs exportados")
    p.add_argument("cenarios")
    p.add_argument("pasta_csv")
    p.add_argument("saida")
    p.add_argument("--data", help="AAAA-MM-DD da emissão dos testes, para conferir a vigência das regras")
    p = sub.add_parser("conferir-ncm", help="compara a regra por NCM cadastrada com a aba Regras por NCM")
    p.add_argument("csv")
    p.add_argument("planilha")
    p.add_argument("saida")
    p.add_argument("--data", required=True, help="AAAA-MM-DD da emissão dos testes")
    p.add_argument("--filial", help="código da filial, quando a tabela não é compartilhada")
    p = sub.add_parser("acrescentar", help="cenários novos, ou uma coluna, numa planilha em uso")
    p.add_argument("atual")
    p.add_argument("dados")
    p.add_argument("saida")
    p.add_argument("--coluna")
    p.add_argument("--trocar-texto", action="store_true", help="com --coluna, aceita trocar texto que já existe")
    args = parser.parse_args(argv)
    try:
        if args.comando == "premissas":
            achados = verificar_premissas(args.mapeamento, args.execucao)
            for situacao, texto in achados:
                print("%s: %s" % ({"ok": "OK", "aviso": "Aviso", "falta": "FALTA"}[situacao], texto))
            faltas = sum(1 for situacao, _ in achados if situacao == "falta")
            print("Premissas atendidas: pode gerar." if not faltas else "Não dá para gerar ainda: %d premissas não atendidas." % faltas)
            return CODIGO_PREMISSA if faltas else 0
        elif args.comando == "regras":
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
            mudaram = sum(1 for g in resultado["referencias"] if g["cst_superados"])
            if mudaram:
                print("Aviso: %d grupos com CST que mudou no tempo para o mesmo participante e produto (cst_superados): use o mais "
                      "recente e leve o anterior como ponto a validar" % mudaram)
        elif args.comando == "gerar":
            resultado = gerar(args.cenarios, args.saida, args.modelo, args.substituir)
            print("Planilha gravada: %s" % resultado["saida"])
            print("Cenários: %d (%s)" % (resultado["cenarios"], ", ".join(
                "%s %d" % kv for kv in sorted(resultado["por_responsavel"].items()))))
            if resultado["sem_nf_de_referencia"]:
                print("Sem NF de referência: %s" % ", ".join(resultado["sem_nf_de_referencia"]))
            if resultado["bloqueados"]:
                print("Bloqueados até resolver o que está no como incluir: %s" % ", ".join(resultado["bloqueados"]))
        elif args.comando == "consultas":
            _imprimir_consultas(gravar_consultas(args.cenarios, args.saida, args.sufixo, args.pasta_csv, args.alternativas,
                                                   args.mapeamento), args.saida)
        elif args.comando == "registros":
            _imprimir_registros(gravar_registros(args.cenarios, args.pasta_csv, args.saida, args.data), args.saida)
        elif args.comando == "conferir-ncm":
            _imprimir_ncm(conferir_ncm(args.csv, args.planilha, args.saida, args.data, args.filial), args.saida)
        elif args.comando == "acrescentar":
            if args.trocar_texto and not args.coluna:
                raise ErroEntrada("--trocar-texto só vale com --coluna")
            if args.coluna:
                resultado = acrescentar_coluna(args.atual, args.dados, args.saida, args.coluna, args.trocar_texto)
                print("Coluna %s: %d células preenchidas, %d já iguais. Gravado em %s"
                      % (args.coluna.upper(), resultado["celulas"], resultado["iguais"], resultado["saida"]))
                if resultado["nao_encontrados"]:
                    print("IDs não encontrados na planilha: %s" % ", ".join(resultado["nao_encontrados"]))
            else:
                resultado = acrescentar_linhas(args.atual, args.dados, args.saida)
                print("Cenários acrescentados: %d (%s a %s, linhas %d a %d). Gravado em %s"
                      % (len(resultado["ids"]), resultado["ids"][0], resultado["ids"][-1], resultado["linhas"][0],
                         resultado["linhas"][-1], resultado["saida"]))
            _imprimir_avisos(resultado["avisos"])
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

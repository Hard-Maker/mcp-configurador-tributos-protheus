#!/usr/bin/env python3
"""Gravação da planilha "Mapeamento Configurador de Tributos" a partir do modelo.

Cirurgia de texto sobre o pacote .xlsx do modelo, só com zipfile e re:
reescreve as linhas de dados da Jornada Unificada e de Regras por NCM e
ajusta o que depende do número de linhas (tabelas, validações, dimensão).
As demais partes são copiadas byte a byte. Não há lógica fiscal aqui: quem
chama decide o valor de cada célula.

O modelo é aberto só para leitura. Nenhum dado de cliente neste arquivo.
"""

import hashlib
import io
import os
import posixpath
import re
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import comum  # noqa: E402
import planilha  # noqa: E402


class ErroModelo(Exception):
    """O modelo (ou o pacote gravado) não tem a estrutura esperada."""


class ErroGravacao(ErroModelo):
    """O arquivo gravado não passou na conferência depois da gravação."""


# ---------------------------------------------------------------------------
# Estrutura do modelo
# ---------------------------------------------------------------------------

PARTE_TIPOS = "[Content_Types].xml"
PARTE_WORKBOOK = "xl/workbook.xml"
PARTE_RELS_WORKBOOK = "xl/_rels/workbook.xml.rels"
PARTE_CALCCHAIN = "xl/calcChain.xml"
PARTE_JORNADA = "xl/worksheets/sheet1.xml"
PARTE_NCM = "xl/worksheets/sheet2.xml"
TABELA_JORNADA = "xl/tables/table1.xml"
TABELA_NCM = "xl/tables/table2.xml"
TABELA_ISS = "xl/tables/table3.xml"
PARTE_CORE = "docProps/core.xml"
PARTE_APP = "docProps/app.xml"

LINHA_JORNADA = 6
LINHA_NCM = 5
ULTIMA_LINHA_EXCEL = 1048576

NOME_TABELA_JORNADA = "Tabela146711"
NOME_ABA_MODELO = "(Cliente) - Jornada Unificada"
SUFIXO_ABA = " - Jornada Unificada"
LIMITE_NOME_ABA = 31
PROIBIDOS_NOME_ABA = "[]:*?/\\"
LIMITE_CELULA = 32767       # caracteres por célula no Excel, contados em unidades UTF-16


def _estilos(texto):
    """'B:31 J-N:43' -> {'B': 31, 'J': 43, ..., 'N': 43}."""
    estilos = {}
    for trecho in texto.split():
        colunas, estilo = trecho.split(":")
        inicio, _, fim = colunas.partition("-")
        for numero in range(planilha.coluna_para_numero(inicio),
                            planilha.coluna_para_numero(fim or inicio) + 1):
            estilos[planilha.numero_para_coluna(numero)] = int(estilo)
    return estilos


# Estilos da linha 6 da Jornada (B..AU) e da linha 5 de Regras por NCM (A..L).
ESTILOS_JORNADA = _estilos(
    "B:31 C:39 D:32 E:30 F:34 G:46 H:34 I:46 J-N:43 O-P:46 Q-R:45 S-T:46 U-V:45 W:46 "
    "X:45 Y-AA:46 AB:45 AC:47 AD-AE:45 AF-AH:34 AI:43 AJ:34 AK:38 AL-AM:44 AN:46 AO:34 "
    "AP-AR:34 AS:38 AT:39 AU:48"
)
ESTILOS_NCM = _estilos("A:27 B:28 C:36 D:37 E:28 F-G:35 H-L:27")
COLUNAS_JORNADA = list(ESTILOS_JORNADA)
COLUNAS_NCM = list(ESTILOS_NCM)

# Validações de lista que cobrem só a primeira linha de dados.
VALIDACOES_JORNADA = ("AO", "AE", "AS", "AQ", "AJ", "AH", "AG", "AF", "AP", "AD", "AB",
                      "X", "V", "U", "R", "Q", "P", "O", "AR", "E", "H", "D")
VALIDACOES_NCM = ("A", "B", "E")
VALIDACAO_AE_LIVRE = "AE1:AE5 AE{}:AE1048576"

FORMULA_AO = NOME_TABELA_JORNADA + "[[#This Row],[* Livro (Incidência)]]"
COLUNAS_FORMULA = ("AN", "AO")


def formula_an(n):
    """Fórmula da coluna AN na linha n (a calculatedColumnFormula com as referências da linha)."""
    return (f'_xlfn.IFNA(VLOOKUP(CONCATENATE(AM{n},H{n}),csts!C:D,2,0),'
            f'_xlfn.IFNA(VLOOKUP(CONCATENATE(AM{n},H{n}," SIMPLES"),csts!C:D,2,0),""))')


def formula_ao(n):
    """Fórmula da coluna AO: referência estruturada, igual em todas as linhas."""
    return FORMULA_AO


FORMULAS = {"AN": formula_an, "AO": formula_ao}

# Trechos que precisam existir exatamente uma vez para a gravação valer.
ASSINATURA = (
    (TABELA_JORNADA, f'name="{NOME_TABELA_JORNADA}" displayName="{NOME_TABELA_JORNADA}" ref="B5:AU6"'),
    (TABELA_NCM, 'name="Tabela412" displayName="Tabela412" ref="A4:L5"'),
    (TABELA_ISS, 'displayName="Tabela2313" ref="A3:E4"'),
    (PARTE_JORNADA, '<dimension ref="B3:AU425"/>'),
    (PARTE_JORNADA, f'sqref="{VALIDACAO_AE_LIVRE.format(7)}"'),
    (PARTE_JORNADA, '<selection activeCell="B6" sqref="B6:AI6"/>'),
    (PARTE_JORNADA, "<sheetData>"),
    (PARTE_JORNADA, "</sheetData>"),
    (PARTE_JORNADA, "<dataValidations "),
    (PARTE_NCM, '<dimension ref="A1:M603"/>'),
    (PARTE_NCM, '<selection activeCell="G5" sqref="G5:I5"/>'),
    (PARTE_NCM, "<sheetData>"),
    (PARTE_NCM, "</sheetData>"),
    (PARTE_NCM, "<dataValidations "),
    (PARTE_WORKBOOK, '<calcPr calcId="191029"/>'),
    (PARTE_WORKBOOK, f'<sheet name="{NOME_ABA_MODELO}" sheetId="53" r:id="rId1"/>'),
    (PARTE_WORKBOOK, '<sheet name="Regras por NCM" sheetId="54" r:id="rId2"/>'),
    (PARTE_RELS_WORKBOOK, 'Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                          'relationships/worksheet" Target="worksheets/sheet1.xml"'),
    (PARTE_RELS_WORKBOOK, 'Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                          'relationships/worksheet" Target="worksheets/sheet2.xml"'),
    ("xl/worksheets/_rels/sheet1.xml.rels", 'Target="../tables/table1.xml"'),
    ("xl/worksheets/_rels/sheet2.xml.rels", 'Target="../tables/table2.xml"'),
    (PARTE_TIPOS, '<Override PartName="/xl/calcChain.xml"'),
    (PARTE_CORE, "<dc:creator>"),
    (PARTE_CORE, "<cp:lastModifiedBy>"),
    (PARTE_APP, f'<TitlesOfParts><vt:vector size="5" baseType="lpstr"><vt:lpstr>{NOME_ABA_MODELO}</vt:lpstr>'),
) + tuple((PARTE_JORNADA, f'sqref="{c}{LINHA_JORNADA}"') for c in VALIDACOES_JORNADA) \
  + tuple((PARTE_NCM, f'sqref="{c}{LINHA_NCM}"') for c in VALIDACOES_NCM)


# ---------------------------------------------------------------------------
# Texto e números
# ---------------------------------------------------------------------------

_CONTROLES = "\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff"
_CONTROLE = re.compile(f"[{_CONTROLES}]")
# Sublinhado que abre _xHHHH_ no texto já com os controles escapados (um controle vira "_x…_").
_ESCAPE_OOXML = re.compile(f"_(?=x[0-9A-Fa-f]{{4}}(?:_|[{_CONTROLES}]))")
_XHHHH = re.compile(r"_x[0-9A-Fa-f]{4}_")


def escapar(texto):
    """Texto pronto para <t> ou <v>: _xHHHH_ literal, controles, entidades e CR.

    O passo 1 escapa cada sublinhado que abre um _xHHHH_, sem consumir o
    padrão: em "_x0041_x0042_" os dois começos são protegidos.
    """
    texto = _ESCAPE_OOXML.sub("_x005F_", str(texto))
    texto = _CONTROLE.sub(lambda m: "_x%04X_" % ord(m.group()), texto)
    texto = texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return texto.replace("\r", "&#13;")


def _escapar_formula(formula):
    return formula.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _escapar_atributo(texto):
    return escapar(texto).replace('"', "&quot;")


def lexema(d):
    """Número como gravado em <v>: 0.0165, 0, 81.4634 (via comum.num)."""
    if isinstance(d, bool) or not isinstance(d, (int, Decimal)):
        raise TypeError(f"Número precisa ser Decimal ou int, não {type(d).__name__}")
    d = Decimal(d)
    if not d.is_finite():
        raise ValueError(f"Número inválido para a planilha: {d}")
    texto = comum.num(d)
    return "0" if texto == "-0" else texto


# ---------------------------------------------------------------------------
# Células
# ---------------------------------------------------------------------------

def unidades_utf16(texto):
    """Tamanho do texto como o Excel conta: unidades UTF-16 (fora do BMP vale 2)."""
    return len(str(texto).encode("utf-16-le")) // 2


def _limitar(ref, txt):
    if unidades_utf16(txt) > LIMITE_CELULA:
        raise ValueError(f"Texto de {ref} passa de {LIMITE_CELULA} caracteres (limite do Excel).")


def celula_texto(ref, s, txt):
    _limitar(ref, txt)
    return f'<c r="{ref}" s="{s}" t="inlineStr"><is><t xml:space="preserve">{escapar(txt)}</t></is></c>'


def celula_numero(ref, s, d):
    return f'<c r="{ref}" s="{s}"><v>{lexema(d)}</v></c>'


def celula_vazia(ref, s):
    return f'<c r="{ref}" s="{s}"/>'


def celula_formula(ref, s, f, cache):
    """Fórmula com o resultado em cache: texto vira t="str"; número fica sem t."""
    formula = f"<f>{_escapar_formula(f)}</f>"
    if cache is None or isinstance(cache, str):
        _limitar(ref, cache or "")
        valor = escapar(cache or "")
        v = f"<v>{valor}</v>" if valor else "<v/>"
        return f'<c r="{ref}" s="{s}" t="str">{formula}{v}</c>'
    return f'<c r="{ref}" s="{s}">{formula}<v>{lexema(cache)}</v></c>'


def celula(ref, s, valor):
    """Célula conforme o tipo do valor: str, Decimal/int ou None (vazio)."""
    if valor is None or valor == "":
        return celula_vazia(ref, s)
    if isinstance(valor, str):
        return celula_texto(ref, s, valor)
    return celula_numero(ref, s, valor)


def cache_an(csts, am, h):
    """Resultado de AN como o Excel calcula: PROCV exato e sem caixa de AM&H, depois AM&H&" SIMPLES".

    csts é o conteúdo de csts.json (planilha.montar_saidas). Vale a primeira
    ocorrência na coluna C; o resultado é a coluna D, ou "" se nada casar.
    """
    tabela = []
    for registro in csts.get("registros", []):
        colunas = registro.get("colunas", {})
        chave = (colunas.get("C") or {}).get("valor")
        if chave is not None:
            tabela.append((str(chave).upper(), colunas.get("D") or {}))
    base = f"{am or ''}{h or ''}"
    for alvo in (base, base + " SIMPLES"):
        for chave, descricao in tabela:
            if chave == alvo.upper():
                if descricao.get("tipo") == "numero":
                    return comum.dec(descricao.get("bruto"))
                valor = descricao.get("valor")
                return Decimal(0) if valor is None else str(valor)
    return ""


def cache_ao(ag):
    """Resultado de AO: o texto de AG, ou 0 numérico se AG estiver vazio."""
    return Decimal(0) if ag is None or ag == "" else ag


# ---------------------------------------------------------------------------
# Cirurgia de texto
# ---------------------------------------------------------------------------

_LINHA = re.compile(r"<row\b[^>]*?(?:/>|>.*?</row>)", re.S)
_CELULA = re.compile(r"<c\b[^>]*?(?:/>|>.*?</c>)", re.S)
_ATRIB_R = re.compile(r'\sr="([^"]*)"')
_REF = re.compile(r"^([A-Z]{1,3})(\d+)$")


def _r_da_tag(trecho):
    abertura = trecho[:trecho.index(">") + 1]
    achado = _ATRIB_R.search(abertura)
    if not achado:
        raise ErroModelo(f"Elemento sem atributo r: {abertura[:80]}")
    return achado.group(1)


def _separar(padrao, texto, o_que):
    """Divide o texto em elementos e exige que eles cubram o texto inteiro."""
    pedacos = padrao.findall(texto)
    if "".join(pedacos) != texto:
        raise ErroModelo(f"Conteúdo inesperado entre os elementos de {o_que}.")
    return pedacos


def _numero_da_coluna(ref):
    achado = _REF.match(ref)
    if not achado:
        raise ErroModelo(f"Referência de célula inesperada: {ref}")
    return planilha.coluna_para_numero(achado.group(1)), int(achado.group(2))


def trocar_sheet_data(xml, linhas_novas, col_min, col_max):
    """Reescreve as linhas de linhas_novas dentro de <sheetData>; as outras ficam byte a byte.

    linhas_novas: {número da linha: [xml das células]}. Das células que já
    existem na linha, ficam só as de colunas fora de col_min..col_max.
    """
    if xml.count("<sheetData>") != 1 or xml.count("</sheetData>") != 1:
        raise ErroModelo("sheetData ausente ou repetido.")
    inicio = xml.index("<sheetData>") + len("<sheetData>")
    fim = xml.index("</sheetData>")
    existentes = {}
    for trecho in _separar(_LINHA, xml[inicio:fim], "sheetData"):
        numero = int(_r_da_tag(trecho))
        if numero in existentes:
            raise ErroModelo(f"Linha {numero} repetida no modelo.")
        existentes[numero] = trecho

    saida = []
    for numero in sorted(set(existentes) | set(linhas_novas)):
        if numero not in linhas_novas:
            saida.append(existentes[numero])
            continue
        celulas = []
        for c in linhas_novas[numero]:
            coluna, linha = _numero_da_coluna(_r_da_tag(c))
            if linha != numero:
                raise ValueError(f"Célula {_r_da_tag(c)} fora da linha {numero}.")
            celulas.append((coluna, c))
        antiga = existentes.get(numero, "")
        if antiga and not antiga.endswith("/>"):
            miolo = antiga[antiga.index(">") + 1:-len("</row>")]
            for c in _separar(_CELULA, miolo, f"linha {numero}"):
                coluna, _ = _numero_da_coluna(_r_da_tag(c))
                if not col_min <= coluna <= col_max:
                    celulas.append((coluna, c))
        celulas.sort(key=lambda par: par[0])
        colunas = [par[0] for par in celulas]
        if len(set(colunas)) != len(colunas):
            raise ValueError(f"Coluna repetida na linha {numero}.")
        saida.append(f'<row r="{numero}">' + "".join(c for _, c in celulas) + "</row>")
    return xml[:inicio] + "".join(saida) + xml[fim:]


def ajustar_atributo(xml, padrao_exato, novo):
    """Troca um trecho exato que precisa aparecer exatamente uma vez."""
    vezes = xml.count(padrao_exato)
    if vezes != 1:
        raise ErroModelo(f"Esperava 1 ocorrência de {padrao_exato!r}, achei {vezes}.")
    return xml.replace(padrao_exato, novo)


def ajustar_validacoes(xml, trocas):
    """Troca sqref="antigo" por sqref="novo", só dentro de <dataValidations>."""
    achado = re.search(r"<dataValidations\b[^>]*>.*?</dataValidations>", xml, re.S)
    if not achado:
        raise ErroModelo("Aba sem <dataValidations>.")
    bloco = achado.group(0)
    for antigo, novo in trocas.items():
        bloco = ajustar_atributo(bloco, f'sqref="{antigo}"', f'sqref="{novo}"')
    return xml[:achado.start()] + bloco + xml[achado.end():]


def _remover_elemento(xml, padrao, o_que):
    achados = re.findall(padrao, xml)
    if len(achados) != 1:
        raise ErroModelo(f"Esperava 1 {o_que}, achei {len(achados)}.")
    return xml.replace(achados[0], "")


def _trocar_conteudo(xml, tag, novo):
    """Troca o texto de <tag>…</tag>, que precisa existir uma vez."""
    padrao = re.compile(f"<{tag}>[^<]*</{tag}>")
    if len(padrao.findall(xml)) != 1:
        raise ErroModelo(f"Esperava 1 elemento {tag}.")
    return padrao.sub(lambda _: f"<{tag}>{escapar(novo)}</{tag}>", xml)


# ---------------------------------------------------------------------------
# Pacote
# ---------------------------------------------------------------------------

def ler_pacote(bruto):
    """Lista de (ZipInfo, bytes) na ordem do modelo."""
    with zipfile.ZipFile(io.BytesIO(bruto)) as pacote:
        itens = [(info, pacote.read(info.filename)) for info in pacote.infolist()]
    nomes = [info.filename for info, _ in itens]
    if len(set(nomes)) != len(nomes):
        raise ErroModelo("Pacote com partes repetidas.")
    return itens


def gravar_pacote(itens_zip, destino, conferir=None):
    """Grava o zip com os ZipInfo do modelo, [Content_Types].xml primeiro, de forma atômica.

    conferir(caminho_temporario), se informado, roda antes do os.replace.
    """
    itens = sorted(itens_zip, key=lambda par: par[0].filename != PARTE_TIPOS)
    pasta = os.path.dirname(os.path.abspath(destino))
    descritor, temporario = tempfile.mkstemp(
        prefix="." + os.path.basename(destino) + ".", suffix=".tmp", dir=pasta)
    try:
        with os.fdopen(descritor, "wb") as arquivo:
            with zipfile.ZipFile(arquivo, "w", zipfile.ZIP_DEFLATED) as pacote:
                for origem, dados in itens:
                    info = zipfile.ZipInfo(origem.filename, date_time=origem.date_time)
                    info.external_attr = origem.external_attr
                    info.create_system = origem.create_system
                    info.compress_type = zipfile.ZIP_DEFLATED
                    pacote.writestr(info, dados)
        os.chmod(temporario, 0o666 & ~_umask())
        if conferir is not None:
            conferir(temporario)
        os.replace(temporario, destino)
    except BaseException:
        if os.path.exists(temporario):
            os.remove(temporario)
        raise


def _umask():
    """Máscara do processo: o mkstemp cria o arquivo com 0600 e o destino deve seguir a umask."""
    atual = os.umask(0)
    os.umask(atual)
    return atual


def _ler_xml_seguro(dados, nome):
    if b"<!DOCTYPE" in dados or b"<!ENTITY" in dados:
        raise ErroModelo(f"{nome}: DTD ou entidade recusada.")
    try:
        return ET.fromstring(dados)
    except ET.ParseError as erro:
        raise ErroModelo(f"{nome}: XML malformado ({erro}).") from None


def _alvo_relacao(caminho_rels, alvo):
    if alvo.startswith("/"):
        return alvo.lstrip("/")
    base = posixpath.dirname(posixpath.dirname(caminho_rels))
    return posixpath.normpath(posixpath.join(base, alvo))


def validar_pacote(caminho):
    """Confere zip, XML bem formado, relações e ordem das linhas e células de cada aba."""
    try:
        pacote = zipfile.ZipFile(caminho)
    except (OSError, zipfile.BadZipFile) as erro:
        raise ErroModelo(f"Pacote ilegível: {erro}") from None
    with pacote:
        if pacote.testzip() is not None:
            raise ErroModelo("testzip acusou parte corrompida.")
        nomes = pacote.namelist()
        if len(set(nomes)) != len(nomes):
            raise ErroModelo("Pacote com partes repetidas.")
        if not nomes or nomes[0] != PARTE_TIPOS:
            raise ErroModelo("[Content_Types].xml não é a primeira parte.")
        if any(n.endswith("/") for n in nomes):
            raise ErroModelo("Pacote com entrada de diretório.")
        existentes = set(nomes)
        raizes = {}
        for nome in nomes:
            if nome.endswith((".xml", ".rels")):
                raizes[nome] = _ler_xml_seguro(pacote.read(nome), nome)

    for elemento in raizes[PARTE_TIPOS]:
        parte = elemento.get("PartName")
        if parte and parte.lstrip("/") not in existentes:
            raise ErroModelo(f"[Content_Types].xml cita parte ausente: {parte}")
    for nome, raiz in raizes.items():
        if not nome.endswith(".rels"):
            continue
        for rel in raiz:
            if rel.get("TargetMode") == "External":
                continue
            alvo = _alvo_relacao(nome, rel.get("Target", ""))
            if alvo not in existentes:
                raise ErroModelo(f"{nome}: relação para parte ausente ({alvo}).")

    for nome, raiz in raizes.items():
        if not (nome.startswith("xl/worksheets/") and nome.endswith(".xml")):
            continue
        dados = next((f for f in raiz if f.tag.endswith("}sheetData")), None)
        anterior = 0
        for row in (dados if dados is not None else []):
            numero = int(row.get("r", "0")) if row.get("r", "").isdigit() else 0
            if numero <= anterior:
                raise ErroModelo(f"{nome}: linha {numero} fora de ordem ou repetida.")
            anterior = numero
            coluna_anterior = 0
            for c in row:
                coluna, linha = _numero_da_coluna(c.get("r", ""))
                if linha != numero or coluna <= coluna_anterior:
                    raise ErroModelo(f"{nome}: célula {c.get('r')} repetida ou fora de ordem.")
                coluna_anterior = coluna


# ---------------------------------------------------------------------------
# Modelo
# ---------------------------------------------------------------------------

def _estilos_da_linha(xml, numero):
    achado = re.search(rf'<row r="{numero}"[ >].*?</row>', xml, re.S)
    if not achado:
        raise ErroModelo(f"Linha {numero} ausente no modelo.")
    estilos, formulas = {}, {}
    for c in _CELULA.findall(achado.group(0)):
        coluna = _REF.match(_r_da_tag(c)).group(1)
        s = re.search(r'\ss="(\d+)"', c[:c.index(">") + 1])
        estilos[coluna] = int(s.group(1)) if s else 0
        f = re.search(r"<f>(.*?)</f>", c, re.S)
        if f:
            formulas[coluna] = f.group(1)
    return estilos, formulas


def assinatura_do_modelo(bruto):
    """Levanta ErroModelo se o modelo não tiver a estrutura que esta gravação conhece."""
    try:
        partes = {info.filename: dados for info, dados in ler_pacote(bruto)}
    except zipfile.BadZipFile as erro:
        raise ErroModelo(f"Modelo ilegível: {erro}") from None
    textos = {}
    for parte, trecho in ASSINATURA:
        if parte not in partes:
            raise ErroModelo(f"Modelo sem a parte {parte}.")
        if parte not in textos:
            try:
                textos[parte] = partes[parte].decode("utf-8")
            except UnicodeDecodeError:
                raise ErroModelo(f"Parte {parte} não está em UTF-8.") from None
        texto = textos[parte]
        vezes = texto.count(trecho)
        if vezes != 1:
            raise ErroModelo(f"Assinatura do modelo divergente em {parte}: {trecho!r} ({vezes} vezes).")
    if PARTE_CALCCHAIN not in partes:
        raise ErroModelo("Modelo sem xl/calcChain.xml.")
    if len(re.findall(r'<Relationship [^>]*Type="[^"]*/calcChain"[^>]*/>', textos[PARTE_RELS_WORKBOOK])) != 1:
        raise ErroModelo("Modelo sem a relação da calcChain.")

    estilos, formulas = _estilos_da_linha(textos[PARTE_JORNADA], LINHA_JORNADA)
    if estilos != ESTILOS_JORNADA:
        raise ErroModelo("Estilos da linha 6 da Jornada divergem do esperado.")
    if formulas != {"AN": _escapar_formula(formula_an(LINHA_JORNADA)), "AO": _escapar_formula(FORMULA_AO)}:
        raise ErroModelo("Fórmulas de AN6/AO6 divergem do esperado.")
    estilos, formulas = _estilos_da_linha(textos[PARTE_NCM], LINHA_NCM)
    if estilos != dict(ESTILOS_NCM, M=5) or formulas:
        raise ErroModelo("Estilos da linha 5 de Regras por NCM divergem do esperado.")


def nome_da_aba(nome_cliente):
    """Nome da aba da Jornada para o cliente; ValueError se o Excel não aceitar."""
    nome = f"{nome_cliente}{SUFIXO_ABA}"
    if not str(nome_cliente or "").strip():
        raise ValueError("Nome do cliente vazio.")
    if len(nome) > LIMITE_NOME_ABA:
        raise ValueError(f"Nome da aba com {len(nome)} caracteres (máximo {LIMITE_NOME_ABA}): {nome!r}")
    if any(c in PROIBIDOS_NOME_ABA for c in nome) or _CONTROLE.search(nome) or "\r" in nome \
            or "\n" in nome or "\t" in nome or nome.startswith("'"):
        raise ValueError(f"Nome da aba com caractere não aceito pelo Excel: {nome!r}")
    if _XHHHH.search(nome):
        raise ValueError(f"Nome da aba com sequência _xHHHH_, que o Excel lê como caractere: {nome!r}")
    return nome


# ---------------------------------------------------------------------------
# Gravação
# ---------------------------------------------------------------------------

def ultima_linha(primeira, registros):
    return primeira + max(len(registros), 1) - 1


def _celulas_da_linha(numero, registro, estilos, formulas):
    desconhecidas = set(registro) - set(estilos)
    if desconhecidas:
        raise ValueError(f"Colunas fora do modelo na linha {numero}: {sorted(desconhecidas)}")
    celulas = []
    for coluna, s in estilos.items():
        ref = f"{coluna}{numero}"
        if coluna in formulas:
            celulas.append(celula_formula(ref, s, formulas[coluna](numero), registro.get(coluna)))
        else:
            celulas.append(celula(ref, s, registro.get(coluna)))
    return celulas


def _gravar_jornada(partes, jornada):
    if not jornada:
        return
    xml = partes[PARTE_JORNADA].decode("utf-8")
    u = ultima_linha(LINHA_JORNADA, jornada)
    if u >= ULTIMA_LINHA_EXCEL:
        raise ValueError("Linhas demais para a Jornada.")
    linhas = {LINHA_JORNADA + i: _celulas_da_linha(LINHA_JORNADA + i, registro, ESTILOS_JORNADA, FORMULAS)
              for i, registro in enumerate(jornada)}
    xml = trocar_sheet_data(xml, linhas, planilha.coluna_para_numero("B"), planilha.coluna_para_numero("AU"))
    if u > LINHA_JORNADA:
        xml = ajustar_atributo(xml, '<dimension ref="B3:AU425"/>', f'<dimension ref="B3:AU{max(425, u)}"/>')
        trocas = {f"{c}{LINHA_JORNADA}": f"{c}{LINHA_JORNADA}:{c}{u}" for c in VALIDACOES_JORNADA}
        trocas[VALIDACAO_AE_LIVRE.format(LINHA_JORNADA + 1)] = VALIDACAO_AE_LIVRE.format(u + 1)
        xml = ajustar_validacoes(xml, trocas)
        tabela = partes[TABELA_JORNADA].decode("utf-8")
        tabela = ajustar_atributo(tabela, ' ref="B5:AU6"', f' ref="B5:AU{u}"')
        partes[TABELA_JORNADA] = tabela.encode("utf-8")
    partes[PARTE_JORNADA] = xml.encode("utf-8")


def _gravar_ncm(partes, ncm):
    if not ncm:
        return
    xml = partes[PARTE_NCM].decode("utf-8")
    v = ultima_linha(LINHA_NCM, ncm)
    if v >= ULTIMA_LINHA_EXCEL:
        raise ValueError("Linhas demais para Regras por NCM.")
    linhas = {LINHA_NCM + i: _celulas_da_linha(LINHA_NCM + i, registro, ESTILOS_NCM, {})
              for i, registro in enumerate(ncm)}
    xml = trocar_sheet_data(xml, linhas, planilha.coluna_para_numero("A"), planilha.coluna_para_numero("L"))
    if v > LINHA_NCM:
        xml = ajustar_atributo(xml, '<dimension ref="A1:M603"/>', f'<dimension ref="A1:M{max(603, v)}"/>')
        xml = ajustar_validacoes(xml, {f"{c}{LINHA_NCM}": f"{c}{LINHA_NCM}:{c}{v}" for c in VALIDACOES_NCM})
        tabela = partes[TABELA_NCM].decode("utf-8")
        tabela = ajustar_atributo(tabela, ' ref="A4:L5"', f' ref="A4:L{v}"')
        partes[TABELA_NCM] = tabela.encode("utf-8")
    partes[PARTE_NCM] = xml.encode("utf-8")


def _gravar_pasta(partes, nome_aba, autor):
    wb = partes[PARTE_WORKBOOK].decode("utf-8")
    wb = ajustar_atributo(wb, '<calcPr calcId="191029"/>', '<calcPr calcId="191029" fullCalcOnLoad="1"/>')
    app = partes[PARTE_APP].decode("utf-8")
    if nome_aba is not None:
        wb = ajustar_atributo(wb, f'name="{_escapar_atributo(NOME_ABA_MODELO)}"',
                              f'name="{_escapar_atributo(nome_aba)}"')
        app = ajustar_atributo(app, f'<TitlesOfParts><vt:vector size="5" baseType="lpstr"><vt:lpstr>'
                                    f'{escapar(NOME_ABA_MODELO)}</vt:lpstr>',
                               f'<TitlesOfParts><vt:vector size="5" baseType="lpstr"><vt:lpstr>'
                               f'{escapar(nome_aba)}</vt:lpstr>')
    partes[PARTE_WORKBOOK] = wb.encode("utf-8")
    partes[PARTE_APP] = app.encode("utf-8")

    del partes[PARTE_CALCCHAIN]
    rels = partes[PARTE_RELS_WORKBOOK].decode("utf-8")
    rels = _remover_elemento(rels, r'<Relationship [^>]*Type="[^"]*/calcChain"[^>]*/>', "relação da calcChain")
    partes[PARTE_RELS_WORKBOOK] = rels.encode("utf-8")
    tipos = partes[PARTE_TIPOS].decode("utf-8")
    tipos = _remover_elemento(tipos, r'<Override PartName="/xl/calcChain\.xml"[^>]*/>', "Override da calcChain")
    partes[PARTE_TIPOS] = tipos.encode("utf-8")

    core = partes[PARTE_CORE].decode("utf-8")
    core = _trocar_conteudo(core, "dc:creator", autor)
    core = _trocar_conteudo(core, "cp:lastModifiedBy", autor)
    partes[PARTE_CORE] = core.encode("utf-8")


def _sha256(caminho):
    with open(caminho, "rb") as arquivo:
        return hashlib.sha256(arquivo.read()).hexdigest()


def gravar_modelo(caminho_modelo, destino, jornada, ncm, nome_cliente=None, autor="motor/gerar.py"):
    """Grava em destino uma cópia do modelo com as linhas da Jornada (6, 7, …) e de Regras por NCM (5, 6, …).

    Cada linha é um dict {coluna: valor}: str vira texto, Decimal ou int vira
    número, None (ou ausente) fica vazio. Em AN e AO o valor é o resultado
    em cache da fórmula, que é sempre gravada. Levanta ErroModelo se o
    modelo não for o esperado, ValueError para nome de aba ou dados inválidos
    e ErroGravacao se o arquivo gravado não passar na conferência.
    """
    jornada, ncm = list(jornada or []), list(ncm or [])
    with open(caminho_modelo, "rb") as arquivo:
        bruto = arquivo.read()
    antes = hashlib.sha256(bruto).hexdigest()
    if os.path.exists(destino) and os.path.samefile(destino, caminho_modelo):
        raise ValueError("O destino é o próprio modelo.")
    assinatura_do_modelo(bruto)
    nome_aba = nome_da_aba(nome_cliente) if nome_cliente is not None else None

    itens = ler_pacote(bruto)
    partes = {info.filename: dados for info, dados in itens}
    _gravar_jornada(partes, jornada)
    _gravar_ncm(partes, ncm)
    _gravar_pasta(partes, nome_aba, autor)
    novos = [(info, partes[info.filename]) for info, _ in itens if info.filename in partes]

    layout_modelo = _layout(caminho_modelo)[0]

    def conferir(caminho):
        conferir_gravacao(caminho, layout_modelo, jornada, ncm, nome_aba)

    gravar_pacote(novos, destino, conferir)
    if _sha256(caminho_modelo) != antes:
        raise ErroModelo("O modelo mudou durante a gravação.")


# ---------------------------------------------------------------------------
# Conferência depois de gravar
# ---------------------------------------------------------------------------

_CHAVES_DE_DADOS = {
    "dimensao", "primeira_linha_com_valor", "ultima_linha_com_valor", "formulas_por_coluna",
    "total_formulas", "ultima_linha_dados", "total_registros", "linhas_vazias", "celulas_avulsas",
}
_CHAVES_DE_COLUNA = {"formulas", "preenchidas", "tipos", "mistura_formula_e_valor", "listas"}


def _layout(caminho):
    pasta = planilha.ler_pasta(caminho)
    achadas = planilha.classificar_abas(pasta)
    return planilha.montar_layout(pasta, achadas), achadas


def _diferencas(a, b, caminho=()):
    if isinstance(a, dict) and isinstance(b, dict):
        for chave in sorted(set(a) | set(b)):
            if chave not in a or chave not in b:
                yield caminho + (chave,)
            else:
                yield from _diferencas(a[chave], b[chave], caminho + (chave,))
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            yield from _diferencas(x, y, caminho + (i,))
    elif a != b or type(a) is not type(b):
        yield caminho


def _diferenca_permitida(caminho, abas_de_dados, renomeada):
    if caminho == ("arquivo",):
        return True
    if renomeada and caminho == ("papeis", "jornada"):
        return True
    if len(caminho) < 3 or caminho[0] != "abas" or caminho[1] not in abas_de_dados:
        return False
    resto = caminho[2:]
    if renomeada and resto == ("nome",) and abas_de_dados[caminho[1]] == "jornada":
        return True
    if len(resto) == 1 or (resto[0] in ("formulas_por_coluna", "celulas_avulsas")):
        return resto[0] in _CHAVES_DE_DADOS
    if resto[0] == "tabelas" and len(resto) == 3:
        return resto[2] == "intervalo"
    if resto[0] == "validacoes" and len(resto) >= 3:
        return resto[2] in ("intervalo", "celulas_por_coluna")
    if resto[0] == "colunas" and len(resto) >= 3:
        return resto[2] in _CHAVES_DE_COLUNA
    return False


def diferencas_de_layout(layout_modelo, layout_gravado, renomeada=False):
    """Caminhos em que o layout.json do arquivo gravado difere do modelo fora do permitido.

    Permitido (especificação, §8 passo 11): refs das tabelas, sqref das
    validações, contagem de fórmulas, dimensão e linhas de dados, nas abas
    Jornada e Regras por NCM; e o nome da aba, se ela foi renomeada.
    """
    abas = {i: aba.get("papel") for i, aba in enumerate(layout_modelo.get("abas", []))
            if aba.get("papel") in ("jornada", "regras_ncm")}
    return [".".join(map(str, c)) for c in _diferencas(layout_modelo, layout_gravado)
            if not _diferenca_permitida(c, abas, renomeada)]


def _confere_celula(lida, esperado, formula=None):
    """Mensagem de divergência entre a célula relida e o valor pretendido, ou None."""
    lida = lida or {}
    if formula is not None:
        if lida.get("formula") != formula:
            return f"fórmula {lida.get('formula')!r}"
        if esperado is None or isinstance(esperado, str):
            ok = lida.get("tipo") == "texto" and lida.get("valor") == (esperado or "")
        else:
            ok = lida.get("tipo") == "numero" and lida.get("bruto") == lexema(esperado)
    elif esperado is None or esperado == "":
        ok = lida.get("valor") is None and "formula" not in lida
    elif isinstance(esperado, str):
        ok = lida.get("tipo") == "texto" and lida.get("valor") == esperado
    else:
        ok = lida.get("tipo") == "numero" and lida.get("bruto") == lexema(esperado)
    return None if ok else f"lido {lida.get('tipo')} {lida.get('valor')!r}"


def conferir_gravacao(caminho, layout_modelo, jornada, ncm, nome_aba=None):
    """§8 passo 11: pacote válido, layout só com as diferenças permitidas e células relidas iguais."""
    validar_pacote(caminho)
    layout, achadas = _layout(caminho)
    sobras = diferencas_de_layout(layout_modelo, layout, renomeada=nome_aba is not None)
    if sobras:
        raise ErroGravacao("Layout gravado difere do modelo em: " + ", ".join(sobras[:10]))
    if nome_aba is not None and achadas.get("jornada", {}).get("nome") != nome_aba:
        raise ErroGravacao("A aba da Jornada não foi renomeada.")
    for papel, primeira, registros, formulas in (
            ("jornada", LINHA_JORNADA, jornada, FORMULAS), ("regras_ncm", LINHA_NCM, ncm, {})):
        if not registros:
            continue
        aba = achadas.get(papel)
        if aba is None:
            raise ErroGravacao(f"Aba {papel} não encontrada no arquivo gravado.")
        estilos = ESTILOS_JORNADA if papel == "jornada" else ESTILOS_NCM
        for i, registro in enumerate(registros):
            numero = primeira + i
            lidas = aba["linhas"].get(numero, {})
            for coluna in estilos:
                formula = formulas[coluna](numero) if coluna in formulas else None
                erro = _confere_celula(lidas.get(coluna), registro.get(coluna), formula)
                if erro:
                    raise ErroGravacao(f"{aba['nome']}!{coluna}{numero}: {erro}")

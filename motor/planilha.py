#!/usr/bin/env python3
"""Leitor da planilha "Mapeamento Configurador de Tributos" (.xlsx).

Uso:
    python3 -I motor/planilha.py <arquivo.xlsx> <pasta-saida>

Gera na pasta de saída: layout.json, jornada.json, regras_ncm.json,
listas.json, csts.json e iss.json.

Só usa a biblioteca padrão (zipfile e xml.etree). O arquivo de entrada é
aberto apenas para leitura. As abas e a linha de cabeçalho são localizadas
pelo conteúdo, de modo que o mesmo leitor serve para o modelo em branco e
para uma planilha preenchida.
"""

import json
import os
import posixpath
import re
import sys
import unicodedata
import zipfile
import xml.etree.ElementTree as ET

VERSAO_LEITOR = 1

# Linhas examinadas à procura do cabeçalho de cada aba.
LIMITE_BUSCA_CABECALHO = 40

# Tamanho máximo, descompactado, de uma parte XML do pacote.
LIMITE_PARTE = 256 * 1024 * 1024

# Cabeçalhos que identificam cada aba, já reduzidos por chave(). A aba recebe
# o papel cuja assinatura aparece inteira numa mesma linha.
ASSINATURAS = (
    ("jornada", ("FILIAL", "REGRA", "CFOP", "TRIBUTO", "ALIQUOTA")),
    ("regras_ncm", ("NCM", "TRIBUTO", "ALIQUOTA")),
    ("iss", ("CODIGODESERVICO", "CODIGOMUNICIPIO")),
    ("csts", ("CJ1CST", "CJ1CODCAB", "CJ1DESCR")),
)

# Reserva: se a assinatura não for achada, o papel é dado pelo nome da aba.
NOMES_DE_ABA = (
    ("jornada", "JORNADA"),
    ("regras_ncm", "NCM"),
    ("iss", "ISS"),
    ("csts", "CSTS"),
    ("listas", "LISTAS"),
)

PAPEIS = ("jornada", "regras_ncm", "iss", "listas", "csts")

_ESCAPE_OOXML = re.compile(r"_x([0-9A-Fa-f]{4})_")
_REF_CELULA = re.compile(r"^\$?([A-Za-z]{1,3})\$?(\d+)$")
_NUM_INTEIRO = re.compile(r"^-?\d+$")
_MAX_COLUNA = 16384
_MAX_LINHA = 1048576

# Formatos numéricos embutidos do Excel (os demais vêm em styles.xml).
_FORMATOS_PADRAO = {
    0: "General", 1: "0", 2: "0.00", 3: "#,##0", 4: "#,##0.00", 9: "0%",
    10: "0.00%", 11: "0.00E+00", 12: "# ?/?", 13: "# ??/??", 14: "mm-dd-yy",
    15: "d-mmm-yy", 16: "d-mmm", 17: "mmm-yy", 18: "h:mm AM/PM",
    19: "h:mm:ss AM/PM", 20: "h:mm", 21: "h:mm:ss", 22: "m/d/yy h:mm",
    37: "#,##0 ;(#,##0)", 38: "#,##0 ;[Red](#,##0)", 39: "#,##0.00;(#,##0.00)",
    40: "#,##0.00;[Red](#,##0.00)", 45: "mm:ss", 46: "[h]:mm:ss",
    47: "mmss.0", 48: "##0.0E+0", 49: "@",
}


# ---------------------------------------------------------------------------
# Endereços
# ---------------------------------------------------------------------------

def coluna_para_numero(letras):
    """'A' -> 1, 'AU' -> 47."""
    numero = 0
    for letra in letras.upper():
        numero = numero * 26 + (ord(letra) - 64)
    return numero


def numero_para_coluna(numero):
    """1 -> 'A', 47 -> 'AU'."""
    letras = ""
    while numero > 0:
        numero, resto = divmod(numero - 1, 26)
        letras = chr(65 + resto) + letras
    return letras


def separar_ref(ref):
    """'$AU$425' -> ('AU', 425). Devolve None se não for endereço de célula."""
    achado = _REF_CELULA.match(ref.strip())
    if not achado:
        return None
    return achado.group(1).upper(), int(achado.group(2))


def limites_intervalo(intervalo):
    """'B5:AU425' -> (2, 5, 47, 425). Aceita célula única e '$'."""
    partes = intervalo.replace("$", "").split(":")
    inicio = separar_ref(partes[0])
    fim = separar_ref(partes[-1])
    if not inicio or not fim:
        return None
    c1, c2 = sorted((coluna_para_numero(inicio[0]), coluna_para_numero(fim[0])))
    l1, l2 = sorted((inicio[1], fim[1]))
    return c1, l1, c2, l2


def normalizar(texto):
    """Maiúsculas, sem acento, sem asterisco e com espaços simples."""
    if texto is None:
        return ""
    sem_acento = "".join(
        c for c in unicodedata.normalize("NFKD", str(texto))
        if not unicodedata.combining(c)
    )
    return " ".join(sem_acento.replace("*", " ").upper().split())


def chave(texto):
    """Só letras e dígitos, sem acento e em maiúsculas: compara cabeçalhos."""
    return re.sub(r"[^A-Z0-9]", "", normalizar(texto))


# ---------------------------------------------------------------------------
# XML
# ---------------------------------------------------------------------------

def _local(tag):
    """Nome da tag sem o namespace."""
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def _filhos(elemento, nome):
    return [f for f in elemento if _local(f.tag) == nome]


def _filho(elemento, nome):
    for f in elemento:
        if _local(f.tag) == nome:
            return f
    return None


def _descendentes(elemento, nome):
    return [e for e in elemento.iter() if _local(e.tag) == nome]


def _atributo(elemento, nome):
    """Lê um atributo ignorando o namespace (r:id, xr:uid...)."""
    for chave, valor in elemento.attrib.items():
        if _local(chave) == nome:
            return valor
    return None


def _desescapar(texto):
    """Converte as sequências _xHHHH_ do OOXML no caractere correspondente."""
    if not texto or "_x" not in texto:
        return texto or ""
    return _ESCAPE_OOXML.sub(lambda m: chr(int(m.group(1), 16)), texto)


def _texto_rico(elemento):
    """Texto de um <si> ou <is>: soma <t> direto e os trechos formatados <r><t>.

    Guias fonéticas (<rPh>) ficam de fora.
    """
    partes = []
    for filho in elemento:
        nome = _local(filho.tag)
        if nome == "t":
            partes.append(filho.text or "")
        elif nome == "r":
            for neto in filho:
                if _local(neto.tag) == "t":
                    partes.append(neto.text or "")
    return _desescapar("".join(partes))


def _ler_xml(pacote, caminho):
    """Lê uma parte XML do pacote, recusando DTD e partes grandes demais.

    Nenhuma parte legítima de um .xlsx declara DOCTYPE ou entidades; recusar
    as duas evita expansão de entidades sem depender de biblioteca externa.
    """
    if pacote.getinfo(caminho).file_size > LIMITE_PARTE:
        raise ValueError(f"Parte grande demais para ler com segurança: {caminho}")
    dados = pacote.read(caminho)
    sem_nulos = dados.replace(b"\x00", b"")
    if b"<!DOCTYPE" in sem_nulos or b"<!ENTITY" in sem_nulos:
        raise ValueError(f"Parte XML com DTD ou entidade recusada: {caminho}")
    return ET.fromstring(dados)


def _ler_relacoes(pacote, caminho_parte):
    """Relações de uma parte do pacote: {id: (tipo, destino, externo)}."""
    pasta, nome = posixpath.split(caminho_parte)
    caminho = posixpath.join(pasta, "_rels", nome + ".rels")
    if caminho not in pacote.namelist():
        return {}
    relacoes = {}
    for rel in _ler_xml(pacote, caminho):
        destino = rel.get("Target", "")
        externo = rel.get("TargetMode") == "External"
        if not externo:
            if destino.startswith("/"):
                destino = destino.lstrip("/")
            else:
                destino = posixpath.normpath(posixpath.join(pasta, destino))
        tipo = rel.get("Type", "").rsplit("/", 1)[-1]
        relacoes[rel.get("Id")] = (tipo, destino, externo)
    return relacoes


# ---------------------------------------------------------------------------
# Fórmulas compartilhadas
# ---------------------------------------------------------------------------

_TOKEN_REF = re.compile(
    r"(?<![A-Za-z0-9_.\]])(\$?)([A-Z]{1,3})(\$?)(\d{1,7})(?![A-Za-z0-9_(.])"
)
_TOKEN_COLUNAS = re.compile(
    r"(?<![A-Za-z0-9_.$\]])(\$?)([A-Z]{1,3}):(\$?)([A-Z]{1,3})(?![A-Za-z0-9_(.$])"
)


def _deslocar_trecho(trecho, dlin, dcol):
    def troca_colunas(m):
        saida = []
        for fixo, col in ((m.group(1), m.group(2)), (m.group(3), m.group(4))):
            numero = coluna_para_numero(col)
            if not fixo and 1 <= numero + dcol <= _MAX_COLUNA:
                col = numero_para_coluna(numero + dcol)
            saida.append(fixo + col)
        return ":".join(saida)

    def troca_ref(m):
        fixo_col, col, fixo_lin, lin = m.groups()
        numero, linha = coluna_para_numero(col), int(lin)
        if numero > _MAX_COLUNA or not 1 <= linha <= _MAX_LINHA:
            return m.group(0)
        if not fixo_col and 1 <= numero + dcol <= _MAX_COLUNA:
            col = numero_para_coluna(numero + dcol)
        if not fixo_lin and 1 <= linha + dlin <= _MAX_LINHA:
            lin = str(linha + dlin)
        return f"{fixo_col}{col}{fixo_lin}{lin}"

    if dcol:
        trecho = _TOKEN_COLUNAS.sub(troca_colunas, trecho)
    return _TOKEN_REF.sub(troca_ref, trecho)


def deslocar_formula(formula, dlin, dcol):
    """Reescreve as referências relativas de uma fórmula compartilhada.

    Textos entre aspas, nomes de aba entre apóstrofos e referências
    estruturadas entre colchetes não são tocados.
    """
    if not formula or (dlin == 0 and dcol == 0):
        return formula
    saida, trecho, i, n = [], [], 0, len(formula)
    while i < n:
        c = formula[i]
        if c in "\"'":
            j = i + 1
            while j < n:
                if formula[j] == c:
                    if j + 1 < n and formula[j + 1] == c:
                        j += 2
                        continue
                    break
                j += 1
            protegido = formula[i:j + 1]
        elif c == "[":
            nivel, j = 0, i
            while j < n:
                if formula[j] == "[":
                    nivel += 1
                elif formula[j] == "]":
                    nivel -= 1
                    if nivel == 0:
                        break
                j += 1
            protegido = formula[i:j + 1]
        else:
            trecho.append(c)
            i += 1
            continue
        saida.append(_deslocar_trecho("".join(trecho), dlin, dcol))
        saida.append(protegido)
        trecho = []
        i += len(protegido)
    saida.append(_deslocar_trecho("".join(trecho), dlin, dcol))
    return "".join(saida)


# ---------------------------------------------------------------------------
# Leitura do pacote
# ---------------------------------------------------------------------------

def _converter_numero(bruto):
    """Converte o texto numérico do arquivo sem perder inteiros grandes."""
    texto = bruto.strip()
    if _NUM_INTEIRO.match(texto):
        return int(texto)
    try:
        return float(texto)
    except ValueError:
        return None


def _ler_textos_compartilhados(pacote, caminho):
    if not caminho or caminho not in pacote.namelist():
        return []
    return [_texto_rico(si) for si in _filhos(_ler_xml(pacote, caminho), "si")]


def _ler_estilos(pacote, caminho):
    """Estilos de célula na ordem do atributo s: formato numérico e bloqueio."""
    if not caminho or caminho not in pacote.namelist():
        return []
    raiz = _ler_xml(pacote, caminho)
    formatos = dict(_FORMATOS_PADRAO)
    proprios = _filho(raiz, "numFmts")
    for fmt in (_filhos(proprios, "numFmt") if proprios is not None else []):
        formatos[int(fmt.get("numFmtId"))] = fmt.get("formatCode", "")
    estilos = []
    xfs = _filho(raiz, "cellXfs")
    for xf in (_filhos(xfs, "xf") if xfs is not None else []):
        protecao = _filho(xf, "protection")
        codigo = int(xf.get("numFmtId", "0"))
        estilos.append({
            "formato": formatos.get(codigo, f"numFmtId {codigo}"),
            "bloqueada": not (protecao is not None and protecao.get("locked") in ("0", "false")),
        })
    return estilos


def _ler_celula(c, textos, compartilhadas, letra, linha, estilos):
    """Converte um elemento <c> no dicionário da célula (ou None se vazia)."""
    tipo_xml = c.get("t", "n")
    v = _filho(c, "v")
    f = _filho(c, "f")
    # <v/> existe mas está vazio: é o resultado "" de uma fórmula de texto.
    bruto = (v.text or "") if v is not None else None
    celula = {}

    if tipo_xml == "s":
        if bruto:
            indice = int(bruto)
            celula["tipo"] = "texto"
            celula["valor"] = textos[indice] if 0 <= indice < len(textos) else ""
            celula["origem_texto"] = "compartilhado"
    elif tipo_xml == "inlineStr":
        embutido = _filho(c, "is")
        if embutido is not None:
            celula["tipo"] = "texto"
            celula["valor"] = _texto_rico(embutido)
            celula["origem_texto"] = "embutido"
    elif tipo_xml == "str":
        if bruto is not None:
            celula["tipo"] = "texto"
            celula["valor"] = _desescapar(bruto)
    elif tipo_xml == "b":
        if bruto:
            celula["tipo"] = "booleano"
            celula["valor"] = bruto.strip() == "1"
            celula["bruto"] = bruto
    elif tipo_xml == "e":
        if bruto:
            celula["tipo"] = "erro"
            celula["valor"] = bruto
    elif tipo_xml == "d":
        if bruto:
            celula["tipo"] = "data"
            celula["valor"] = bruto
    else:
        if bruto is not None and bruto.strip() != "":
            celula["tipo"] = "numero"
            celula["bruto"] = bruto
            celula["valor"] = _converter_numero(bruto)

    if f is not None:
        texto = f.text or ""
        tipo_formula = f.get("t")
        if tipo_formula == "shared":
            grupo = f.get("si")
            if texto:
                compartilhadas[grupo] = (texto, letra, linha)
            elif grupo in compartilhadas:
                mestre, letra_m, linha_m = compartilhadas[grupo]
                texto = deslocar_formula(
                    mestre,
                    linha - linha_m,
                    coluna_para_numero(letra) - coluna_para_numero(letra_m),
                )
                celula["formula_herdada"] = f"{letra_m}{linha_m}"
        celula["formula"] = texto
        if tipo_formula:
            celula["formula_tipo"] = tipo_formula
        if f.get("ref"):
            celula["formula_intervalo"] = f.get("ref")
        celula.setdefault("tipo", "vazio")
        celula.setdefault("valor", None)

    if not celula:
        return None
    # O formato importa para interpretar números (0,18 com "0.00%" é 18%).
    indice = int(c.get("s", "0"))
    if celula["tipo"] == "numero" and indice < len(estilos):
        if estilos[indice]["formato"] != "General":
            celula["formato"] = estilos[indice]["formato"]
    return celula


def _ler_validacoes(raiz):
    """Validações de dados da aba, inclusive as gravadas em extLst (x14)."""
    validacoes = []
    for dv in _descendentes(raiz, "dataValidation"):
        intervalo = dv.get("sqref")
        formulas = {}
        for filho in dv:
            nome = _local(filho.tag)
            if nome in ("formula1", "formula2"):
                interno = _filho(filho, "f")
                formulas[nome] = (interno.text if interno is not None else filho.text) or ""
            elif nome == "sqref":
                intervalo = filho.text
        item = {
            "intervalo": intervalo or "",
            "tipo": dv.get("type", "nenhum"),
            "permite_vazio": dv.get("allowBlank") in ("1", "true"),
            "mostra_erro": dv.get("showErrorMessage") in ("1", "true"),
        }
        for chave, atributo in (
            ("operador", "operator"),
            ("estilo_erro", "errorStyle"),
            ("titulo_erro", "errorTitle"),
            ("mensagem_erro", "error"),
            ("titulo_entrada", "promptTitle"),
            ("mensagem_entrada", "prompt"),
        ):
            if dv.get(atributo) is not None:
                item[chave] = dv.get(atributo)
        item.update(formulas)
        validacoes.append(item)
    return validacoes


def _ler_tabela(pacote, caminho):
    raiz = _ler_xml(pacote, caminho)
    colunas, calculadas = [], {}
    grupo = _filho(raiz, "tableColumns")
    for coluna in (_filhos(grupo, "tableColumn") if grupo is not None else []):
        nome = _desescapar(coluna.get("name", ""))
        colunas.append(nome)
        formula = _filho(coluna, "calculatedColumnFormula")
        if formula is not None and formula.text:
            calculadas[nome] = formula.text
    return {
        "nome": raiz.get("displayName") or raiz.get("name"),
        "nome_interno": raiz.get("name"),
        "intervalo": raiz.get("ref"),
        "linhas_cabecalho": int(raiz.get("headerRowCount", "1")),
        "linhas_total": int(raiz.get("totalsRowCount", "0")),
        "colunas": colunas,
        "colunas_calculadas": calculadas,
    }


def _ler_aba(pacote, caminho, textos, estilos):
    raiz = _ler_xml(pacote, caminho)
    relacoes = _ler_relacoes(pacote, caminho)
    aba = {
        "caminho": caminho,
        "dimensao": None,
        "linhas": {},
        "mesclas": [],
        "validacoes": [],
        "protecao": None,
        "tabelas": [],
        "hiperlinks": [],
        "estilos": {},
        "celulas_desbloqueadas": [],
    }

    dimensao = _filho(raiz, "dimension")
    if dimensao is not None:
        aba["dimensao"] = dimensao.get("ref")

    compartilhadas = {}
    dados = _filho(raiz, "sheetData")
    numero_linha = 0
    for row in (_filhos(dados, "row") if dados is not None else []):
        numero_linha = int(row.get("r")) if row.get("r") else numero_linha + 1
        numero_coluna = 0
        for c in _filhos(row, "c"):
            ref = separar_ref(c.get("r", ""))
            numero_coluna = coluna_para_numero(ref[0]) if ref else numero_coluna + 1
            letra = numero_para_coluna(numero_coluna)
            # O estilo é guardado mesmo sem valor: o modelo em branco só tem isso.
            if c.get("s"):
                indice = int(c.get("s"))
                aba["estilos"].setdefault(numero_linha, {})[letra] = indice
                if indice < len(estilos) and not estilos[indice]["bloqueada"]:
                    aba["celulas_desbloqueadas"].append(f"{letra}{numero_linha}")
            celula = _ler_celula(c, textos, compartilhadas, letra, numero_linha, estilos)
            if celula is not None:
                aba["linhas"].setdefault(numero_linha, {})[letra] = celula

    mesclas = _filho(raiz, "mergeCells")
    if mesclas is not None:
        aba["mesclas"] = [m.get("ref") for m in _filhos(mesclas, "mergeCell")]

    aba["validacoes"] = _ler_validacoes(raiz)

    protecao = _filho(raiz, "sheetProtection")
    if protecao is not None:
        aba["protecao"] = {_local(k): v for k, v in protecao.attrib.items()}

    links = _filho(raiz, "hyperlinks")
    for link in (_filhos(links, "hyperlink") if links is not None else []):
        item = {"intervalo": link.get("ref")}
        rel = relacoes.get(_atributo(link, "id"))
        if rel:
            item["destino"] = rel[1]
        if link.get("location"):
            item["local"] = link.get("location")
        if link.get("display"):
            item["texto"] = link.get("display")
        aba["hiperlinks"].append(item)

    partes = _filho(raiz, "tableParts")
    for parte in (_filhos(partes, "tablePart") if partes is not None else []):
        rel = relacoes.get(_atributo(parte, "id"))
        if rel and rel[1] in pacote.namelist():
            aba["tabelas"].append(_ler_tabela(pacote, rel[1]))
    aba["tabelas"].sort(key=lambda t: _ordem_intervalo(t["intervalo"]))
    return aba


def _ordem_intervalo(intervalo):
    limites = limites_intervalo(intervalo or "A1")
    return (limites[0], limites[1]) if limites else (0, 0)


def ler_pasta(caminho):
    """Lê o .xlsx inteiro e devolve um dicionário com abas, células e metadados."""
    with zipfile.ZipFile(caminho) as pacote:
        nomes = pacote.namelist()
        caminho_wb = "xl/workbook.xml"
        for tipo, destino, _ in _ler_relacoes(pacote, "").values():
            if tipo == "officeDocument":
                caminho_wb = destino
        if caminho_wb not in nomes:
            raise ValueError("Arquivo sem xl/workbook.xml: não é uma pasta do Excel.")

        relacoes = _ler_relacoes(pacote, caminho_wb)
        por_tipo = {tipo: destino for tipo, destino, _ in relacoes.values()}
        textos = _ler_textos_compartilhados(pacote, por_tipo.get("sharedStrings"))
        estilos = _ler_estilos(pacote, por_tipo.get("styles"))

        raiz = _ler_xml(pacote, caminho_wb)
        pasta = {
            "arquivo": os.path.basename(str(caminho)),
            "abas": [],
            "nomes_definidos": [],
            "protecao_pasta": None,
            "textos_compartilhados": len(textos),
            "estilos": estilos,
        }

        protecao = _filho(raiz, "workbookProtection")
        if protecao is not None:
            pasta["protecao_pasta"] = {_local(k): v for k, v in protecao.attrib.items()}

        folhas = _filho(raiz, "sheets")
        folhas = _filhos(folhas, "sheet") if folhas is not None else []
        for indice, folha in enumerate(folhas, 1):
            rel = relacoes.get(_atributo(folha, "id"))
            if not rel or rel[1] not in nomes:
                continue
            aba = _ler_aba(pacote, rel[1], textos, estilos)
            aba["nome"] = folha.get("name")
            aba["indice"] = indice
            aba["estado"] = folha.get("state", "visible")
            pasta["abas"].append(aba)

        definidos = _filho(raiz, "definedNames")
        for nome in (_filhos(definidos, "definedName") if definidos is not None else []):
            referencia = nome.text or ""
            item = {
                "nome": nome.get("name"),
                "referencia": referencia,
                "quebrado": "#REF!" in referencia,
                "oculto": nome.get("hidden") in ("1", "true"),
                "escopo": None,
            }
            if nome.get("localSheetId") is not None:
                posicao = int(nome.get("localSheetId"))
                if 0 <= posicao < len(folhas):
                    item["escopo"] = folhas[posicao].get("name")
            pasta["nomes_definidos"].append(item)
        pasta["nomes_definidos"].sort(key=lambda n: (n["nome"] or "", n["escopo"] or ""))
    return pasta


# ---------------------------------------------------------------------------
# Localização das abas, do cabeçalho e da área de dados
# ---------------------------------------------------------------------------

def _em_branco(celula):
    """Verdadeiro se a célula não tem valor ou só tem espaços."""
    if celula is None or celula.get("valor") is None:
        return True
    return isinstance(celula["valor"], str) and celula["valor"].strip() == ""


def _tem_constante(celula):
    """Valor digitado (não calculado) e não vazio."""
    return "formula" not in celula and not _em_branco(celula)


def _linha_com_assinatura(aba, assinatura):
    for numero in sorted(aba["linhas"]):
        if numero > LIMITE_BUSCA_CABECALHO:
            break
        chaves = {
            chave(c["valor"]) for c in aba["linhas"][numero].values()
            if c["tipo"] == "texto"
        }
        if all(item in chaves for item in assinatura):
            return numero
    return None


def _linha_mais_preenchida(aba):
    """Reserva para o cabeçalho: a linha com mais textos no início da aba."""
    melhor, maior = None, 1
    for numero in sorted(aba["linhas"]):
        if numero > LIMITE_BUSCA_CABECALHO:
            break
        textos = sum(
            1 for c in aba["linhas"][numero].values()
            if c["tipo"] == "texto" and _tem_constante(c)
        )
        if textos > maior:
            melhor, maior = numero, textos
    return melhor


def classificar_abas(pasta):
    """Dá a cada aba o seu papel e localiza a linha de cabeçalho.

    Devolve {papel: aba}. Abas não reconhecidas ficam com papel None.
    """
    for aba in pasta["abas"]:
        aba["papel"] = None
        aba["linha_cabecalho"] = None
        aba["papel_por"] = None
    achadas = {}

    for papel, assinatura in ASSINATURAS:
        for aba in pasta["abas"]:
            if aba["papel"] is None:
                linha = _linha_com_assinatura(aba, assinatura)
                if linha is not None:
                    aba.update(papel=papel, linha_cabecalho=linha, papel_por="conteudo")
                    achadas[papel] = aba
                    break

    # Listas: a aba ainda sem papel que reúne mais tabelas de apoio.
    livres = [a for a in pasta["abas"] if a["papel"] is None and len(a["tabelas"]) >= 2]
    if livres:
        aba = max(livres, key=lambda a: len(a["tabelas"]))
        aba.update(papel="listas", linha_cabecalho=None, papel_por="conteudo")
        achadas["listas"] = aba

    for papel, trecho in NOMES_DE_ABA:
        if papel in achadas:
            continue
        for aba in pasta["abas"]:
            if aba["papel"] is None and trecho in normalizar(aba["nome"]):
                linha = None if papel == "listas" else _linha_mais_preenchida(aba)
                aba.update(papel=papel, linha_cabecalho=linha, papel_por="nome")
                achadas[papel] = aba
                break
    return achadas


def _valor_mesclado(aba, numero_coluna, linha):
    """Valor da célula; se ela estiver numa mescla, o do canto superior esquerdo."""
    celula = aba["linhas"].get(linha, {}).get(numero_para_coluna(numero_coluna))
    if not _em_branco(celula):
        return celula["valor"]
    for mescla in aba["mesclas"]:
        limites = limites_intervalo(mescla)
        if limites and limites[0] <= numero_coluna <= limites[2] and limites[1] <= linha <= limites[3]:
            canto = aba["linhas"].get(limites[1], {}).get(numero_para_coluna(limites[0]))
            return None if _em_branco(canto) else canto["valor"]
    return None


def montar_estrutura(aba):
    """Colunas, linhas de grupo e área de dados de uma aba com cabeçalho.

    Quando uma tabela do Excel começa na linha de cabeçalho, é ela que define
    as colunas e a última linha de dados. Sem tabela, vale o conteúdo.
    """
    cabecalho = aba.get("linha_cabecalho")
    if cabecalho is None:
        return None
    linha = aba["linhas"].get(cabecalho, {})
    ocupadas = [coluna_para_numero(l) for l, c in linha.items() if not _em_branco(c)]
    if not ocupadas:
        return None
    primeira_col, ultima_col = min(ocupadas), max(ocupadas)

    tabela, ultima_linha = None, None
    for candidata in aba["tabelas"]:
        limites = limites_intervalo(candidata["intervalo"] or "")
        if limites and limites[1] == cabecalho and limites[0] <= ultima_col and limites[2] >= primeira_col:
            tabela = candidata
            primeira_col, ultima_col = limites[0], limites[2]
            ultima_linha = limites[3] - candidata["linhas_total"]
            break
    if ultima_linha is None:
        ultima_linha = cabecalho
        for numero, celulas in aba["linhas"].items():
            if numero > ultima_linha and any(
                primeira_col <= coluna_para_numero(l) <= ultima_col for l in celulas
            ):
                ultima_linha = numero

    # Linhas de grupo: as linhas com texto imediatamente acima do cabeçalho.
    linhas_grupo = []
    numero = cabecalho - 1
    while numero >= 1 and any(
        primeira_col <= coluna_para_numero(l) <= ultima_col and not _em_branco(c)
        for l, c in aba["linhas"].get(numero, {}).items()
    ):
        linhas_grupo.insert(0, numero)
        numero -= 1

    colunas = []
    for numero_coluna in range(primeira_col, ultima_col + 1):
        letra = numero_para_coluna(numero_coluna)
        celula = linha.get(letra)
        grupos = []
        for linha_grupo in linhas_grupo:
            valor = _valor_mesclado(aba, numero_coluna, linha_grupo)
            if valor is not None:
                grupos.append(str(valor))
        colunas.append({
            "letra": letra,
            "cabecalho": "" if _em_branco(celula) else str(celula["valor"]),
            "grupo": grupos[-1] if grupos else None,
            "grupos": grupos,
        })
    return {
        "linha_cabecalho": cabecalho,
        "linhas_grupo": linhas_grupo,
        "primeira_linha_dados": cabecalho + 1,
        "ultima_linha_dados": ultima_linha,
        "colunas": colunas,
        "tabela": tabela["nome"] if tabela else None,
    }


# ---------------------------------------------------------------------------
# Registros
# ---------------------------------------------------------------------------

def _celula_saida(celula, cabecalho):
    item = {"cabecalho": cabecalho, "valor": None}
    if celula:
        item["valor"] = celula["valor"]
        item["tipo"] = celula["tipo"]
        for campo in ("bruto", "formato", "formula", "formula_herdada"):
            if campo in celula:
                item[campo] = celula[campo]
    return item


def montar_registros(aba, estrutura):
    """Um registro por linha da área de dados, até a última linha preenchida.

    Linha preenchida é a que tem ao menos um valor digitado; fórmula sozinha
    não conta. Linhas sem valor no meio dos dados saem com "vazia": true.
    """
    letras = [c["letra"] for c in estrutura["colunas"]]
    cabecalhos = {c["letra"]: c["cabecalho"] for c in estrutura["colunas"]}
    preenchidas = [
        numero
        for numero in range(estrutura["primeira_linha_dados"], estrutura["ultima_linha_dados"] + 1)
        if any(_tem_constante(c) for l, c in aba["linhas"].get(numero, {}).items() if l in cabecalhos)
    ]
    registros = []
    if preenchidas:
        marcadas = set(preenchidas)
        for numero in range(estrutura["primeira_linha_dados"], preenchidas[-1] + 1):
            celulas = aba["linhas"].get(numero, {})
            registros.append({
                "linha": numero,
                "vazia": numero not in marcadas,
                "colunas": {l: _celula_saida(celulas.get(l), cabecalhos[l]) for l in letras},
            })
    return registros


def _saida_registros(aba, papel):
    """Conteúdo de jornada.json, regras_ncm.json, csts.json e iss.json."""
    if aba is None:
        return {"papel": papel, "encontrada": False, "registros": [], "total_registros": 0}
    estrutura = montar_estrutura(aba)
    if estrutura is None:
        return {"papel": papel, "encontrada": False, "aba": aba["nome"],
                "registros": [], "total_registros": 0}
    registros = montar_registros(aba, estrutura)
    return {
        "papel": papel,
        "encontrada": True,
        "aba": aba["nome"],
        "linha_cabecalho": estrutura["linha_cabecalho"],
        "linhas_grupo": estrutura["linhas_grupo"],
        "primeira_linha_dados": estrutura["primeira_linha_dados"],
        "ultima_linha_dados": estrutura["ultima_linha_dados"],
        "tabela": estrutura["tabela"],
        "colunas": estrutura["colunas"],
        "total_registros": sum(1 for r in registros if not r["vazia"]),
        "linhas_vazias": [r["linha"] for r in registros if r["vazia"]],
        "registros": registros,
    }


# ---------------------------------------------------------------------------
# Listas de domínio e validações
# ---------------------------------------------------------------------------

def _dados_tabela(aba, tabela):
    """Colunas e linhas preenchidas de uma tabela do Excel."""
    limites = limites_intervalo(tabela["intervalo"] or "")
    if not limites:
        return None
    c1, l1, c2, l2 = limites
    primeira = l1 + tabela["linhas_cabecalho"]
    ultima = l2 - tabela["linhas_total"]
    colunas = []
    for posicao, numero_coluna in enumerate(range(c1, c2 + 1)):
        nome = tabela["colunas"][posicao] if posicao < len(tabela["colunas"]) else ""
        colunas.append({"letra": numero_para_coluna(numero_coluna), "cabecalho": nome})
    linhas, em_branco = [], []
    for numero in range(primeira, ultima + 1):
        celulas = aba["linhas"].get(numero, {})
        if all(_em_branco(celulas.get(c["letra"])) for c in colunas):
            em_branco.append(numero)
            continue
        linhas.append({
            "linha": numero,
            "colunas": {c["letra"]: _celula_saida(celulas.get(c["letra"]), c["cabecalho"]) for c in colunas},
        })
    return {
        "nome": tabela["nome"],
        "aba": aba["nome"],
        "intervalo": tabela["intervalo"],
        "colunas": colunas,
        "linhas": linhas,
        "linhas_em_branco": em_branco,
        "valores": [l["colunas"][colunas[0]["letra"]]["valor"] for l in linhas] if colunas else [],
    }


def _indice_tabelas(pasta):
    return {t["nome"]: (aba, t) for aba in pasta["abas"] for t in aba["tabelas"] if t["nome"]}


def _valores_intervalo(aba, limites):
    c1, l1, c2, l2 = limites
    ultima = max(aba["linhas"]) if aba["linhas"] else 0
    valores = []
    for numero in range(l1, min(l2, ultima) + 1):
        for numero_coluna in range(c1, c2 + 1):
            celula = aba["linhas"].get(numero, {}).get(numero_para_coluna(numero_coluna))
            if not _em_branco(celula):
                valores.append(celula["valor"])
    return valores


_REF_ESTRUTURADA = re.compile(r"^([A-Za-z_\\][\w.\\]*)\[(.*)\]$", re.S)
_REF_INTERVALO = re.compile(
    r"^(?:(?:'((?:[^']|'')+)'|([^'!]+))!)?(\$?[A-Za-z]{1,3}\$?\d+(?::\$?[A-Za-z]{1,3}\$?\d+)?)$"
)
_INDIRETO = re.compile(r'^(?:_xlfn\.)?INDIRECT\(\s*"((?:[^"]|"")*)"\s*\)$', re.I)


def resolver_origem(pasta, aba, formula, _nivel=0):
    """Descobre de onde vem a lista de uma validação de dados."""
    texto = (formula or "").strip()
    if texto.startswith("="):
        texto = texto[1:].strip()
    if not texto:
        return {"tipo": "nenhuma"}
    if texto.startswith('"') and texto.endswith('"') and len(texto) >= 2:
        valores = [v.strip() for v in texto[1:-1].replace('""', '"').split(",")]
        return {"tipo": "literal", "valores": valores, "quantidade": len(valores)}

    indireto = _INDIRETO.match(texto)
    if indireto and _nivel < 3:
        origem = resolver_origem(pasta, aba, indireto.group(1).replace('""', '"'), _nivel + 1)
        origem["indireta"] = True
        return origem

    estruturada = _REF_ESTRUTURADA.match(texto)
    if estruturada:
        nome, coluna = estruturada.group(1), estruturada.group(2)
        # "Tabela[[#Data],[Coluna]]" vira só o nome da coluna.
        if "[" in coluna:
            partes = [p for p in re.findall(r"\[([^\[\]]*)\]", coluna) if not p.startswith("#")]
            coluna = partes[-1] if partes else ""
        origem = {"tipo": "tabela", "tabela": nome, "coluna": coluna, "encontrada": False}
        achada = _indice_tabelas(pasta).get(nome)
        if achada:
            aba_tabela, tabela = achada
            dados = _dados_tabela(aba_tabela, tabela)
            for item in (dados["colunas"] if dados else []):
                if item["cabecalho"] == coluna:
                    valores = [
                        l["colunas"][item["letra"]]["valor"] for l in dados["linhas"]
                        if l["colunas"][item["letra"]]["valor"] not in (None, "")
                    ]
                    origem.update(
                        encontrada=True, aba=aba_tabela["nome"],
                        intervalo=tabela["intervalo"], quantidade=len(valores),
                    )
        return origem

    intervalo = _REF_INTERVALO.match(texto)
    if intervalo:
        nome_aba = (intervalo.group(1) or intervalo.group(2) or aba["nome"]).replace("''", "'")
        origem = {"tipo": "intervalo", "aba": nome_aba,
                  "intervalo": intervalo.group(3).replace("$", ""), "encontrada": False}
        for candidata in pasta["abas"]:
            if candidata["nome"] == nome_aba:
                valores = _valores_intervalo(candidata, limites_intervalo(intervalo.group(3)))
                origem.update(encontrada=True, valores=valores, quantidade=len(valores))
        return origem

    for nome in pasta["nomes_definidos"]:
        if nome["nome"] == texto:
            if nome["quebrado"] or _nivel >= 3:
                return {"tipo": "nome", "nome": texto, "referencia": nome["referencia"],
                        "quebrado": nome["quebrado"], "encontrada": False}
            origem = resolver_origem(pasta, aba, nome["referencia"], _nivel + 1)
            origem["nome"] = texto
            return origem
    return {"tipo": "formula"}


def _celulas_por_coluna(intervalos, primeira_linha, ultima_linha):
    """Conta, por coluna, as células de um sqref dentro da área de dados."""
    contagem = {}
    for trecho in (intervalos or "").split():
        limites = limites_intervalo(trecho)
        if not limites:
            continue
        c1, l1, c2, l2 = limites
        linhas = min(l2, ultima_linha) - max(l1, primeira_linha) + 1
        if linhas <= 0:
            continue
        for numero_coluna in range(c1, c2 + 1):
            letra = numero_para_coluna(numero_coluna)
            contagem[letra] = contagem.get(letra, 0) + linhas
    return contagem


def _saida_validacoes(pasta, aba, estrutura):
    primeira = estrutura["primeira_linha_dados"] if estrutura else 1
    ultima = max(estrutura["ultima_linha_dados"], primeira) if estrutura else _MAX_LINHA
    saida = []
    for validacao in aba["validacoes"]:
        item = dict(validacao)
        item["celulas_por_coluna"] = _celulas_por_coluna(validacao["intervalo"], primeira, ultima)
        if validacao["tipo"] == "list":
            item["origem"] = resolver_origem(pasta, aba, validacao.get("formula1"))
        saida.append(item)
    saida.sort(key=lambda v: (_ordem_intervalo(v["intervalo"].split()[0] if v["intervalo"] else "A1"),
                              v["intervalo"], v.get("formula1", "")))
    return saida


def _nome_da_origem(origem):
    if not origem:
        return None
    if origem["tipo"] == "tabela":
        return origem["tabela"]
    if origem["tipo"] == "nome" or origem.get("nome"):
        return origem.get("nome")
    if origem["tipo"] == "intervalo":
        return f"{origem['aba']}!{origem['intervalo']}"
    if origem["tipo"] == "literal":
        return "literal"
    return None


# ---------------------------------------------------------------------------
# Saídas
# ---------------------------------------------------------------------------

def _estatisticas_colunas(pasta, aba, estrutura, validacoes):
    """Acrescenta a cada coluna as contagens da área de dados."""
    colunas = []
    estilos_linha = aba["estilos"].get(estrutura["primeira_linha_dados"], {})
    for coluna in estrutura["colunas"]:
        letra = coluna["letra"]
        indice = estilos_linha.get(letra)
        formato = None
        if indice is not None and indice < len(pasta["estilos"]):
            formato = pasta["estilos"][indice]["formato"]
        formulas, constantes, tipos = 0, 0, {}
        for numero in range(estrutura["primeira_linha_dados"], estrutura["ultima_linha_dados"] + 1):
            celula = aba["linhas"].get(numero, {}).get(letra)
            if celula is None:
                continue
            if "formula" in celula:
                formulas += 1
            elif not _em_branco(celula):
                constantes += 1
                tipos[celula["tipo"]] = tipos.get(celula["tipo"], 0) + 1
        listas = {}
        for validacao in validacoes:
            nome = _nome_da_origem(validacao.get("origem"))
            celulas = validacao["celulas_por_coluna"].get(letra, 0)
            if nome and celulas:
                listas[nome] = listas.get(nome, 0) + celulas
        item = dict(coluna)
        item.update({
            "formato": formato,
            "formulas": formulas,
            "preenchidas": constantes,
            "tipos": tipos,
            "mistura_formula_e_valor": bool(formulas and constantes),
            "lista": max(sorted(listas), key=lambda n: listas[n]) if listas else None,
            "listas": listas,
        })
        colunas.append(item)
    return colunas


def _celulas_avulsas(aba, estrutura, tabelas_da_aba):
    """Células com valor fora do cabeçalho, dos grupos, dos dados e das tabelas."""
    areas = []
    if estrutura:
        c1 = coluna_para_numero(estrutura["colunas"][0]["letra"])
        c2 = coluna_para_numero(estrutura["colunas"][-1]["letra"])
        topo = min(estrutura["linhas_grupo"] + [estrutura["linha_cabecalho"]])
        areas.append((c1, topo, c2, max(estrutura["ultima_linha_dados"], estrutura["linha_cabecalho"])))
    for tabela in tabelas_da_aba:
        limites = limites_intervalo(tabela["intervalo"] or "")
        if limites:
            areas.append(limites)
    avulsas = []
    for numero in sorted(aba["linhas"]):
        for letra, celula in aba["linhas"][numero].items():
            if _em_branco(celula) and "formula" not in celula:
                continue
            coluna = coluna_para_numero(letra)
            if not any(a[0] <= coluna <= a[2] and a[1] <= numero <= a[3] for a in areas):
                avulsas.append({"celula": f"{letra}{numero}", "valor": celula["valor"],
                                "tem_formula": "formula" in celula})
    avulsas.sort(key=lambda a: _ordem_intervalo(a["celula"])[::-1])
    return avulsas


def montar_layout(pasta, achadas):
    abas = []
    for aba in pasta["abas"]:
        estrutura = montar_estrutura(aba)
        validacoes = _saida_validacoes(pasta, aba, estrutura)
        formulas = {}
        linhas_com_valor = []
        for numero, celulas in aba["linhas"].items():
            for letra, celula in celulas.items():
                if "formula" in celula:
                    formulas[letra] = formulas.get(letra, 0) + 1
            if any(not _em_branco(c) or "formula" in c for c in celulas.values()):
                linhas_com_valor.append(numero)
        item = {
            "nome": aba["nome"],
            "indice": aba["indice"],
            "estado": aba["estado"],
            "papel": aba["papel"],
            "papel_por": aba["papel_por"],
            "dimensao": aba["dimensao"],
            "primeira_linha_com_valor": min(linhas_com_valor) if linhas_com_valor else None,
            "ultima_linha_com_valor": max(linhas_com_valor) if linhas_com_valor else None,
            "formulas_por_coluna": formulas,
            "total_formulas": sum(formulas.values()),
            "mesclas": sorted(aba["mesclas"], key=_ordem_intervalo),
            "validacoes": validacoes,
            "protecao": aba["protecao"],
            "celulas_desbloqueadas": len(aba["celulas_desbloqueadas"]),
            "hiperlinks": aba["hiperlinks"],
            "tabelas": [
                {"nome": t["nome"], "intervalo": t["intervalo"], "colunas": t["colunas"],
                 "colunas_calculadas": t["colunas_calculadas"]}
                for t in aba["tabelas"]
            ],
            "celulas_avulsas": _celulas_avulsas(aba, estrutura, aba["tabelas"]),
        }
        if estrutura:
            registros = montar_registros(aba, estrutura)
            item.update({
                "linha_cabecalho": estrutura["linha_cabecalho"],
                "linhas_grupo": estrutura["linhas_grupo"],
                "primeira_linha_dados": estrutura["primeira_linha_dados"],
                "ultima_linha_dados": estrutura["ultima_linha_dados"],
                "tabela_de_dados": estrutura["tabela"],
                "colunas": _estatisticas_colunas(pasta, aba, estrutura, validacoes),
                "total_colunas": len(estrutura["colunas"]),
                "total_registros": sum(1 for r in registros if not r["vazia"]),
                "linhas_vazias": [r["linha"] for r in registros if r["vazia"]],
            })
        abas.append(item)

    tabelas_listas = []
    aba_listas = achadas.get("listas")
    for tabela in (aba_listas["tabelas"] if aba_listas else []):
        dados = _dados_tabela(aba_listas, tabela)
        if dados:
            tabelas_listas.append({
                "nome": dados["nome"],
                "intervalo": dados["intervalo"],
                "colunas": dados["colunas"],
                "quantidade": len(dados["linhas"]),
            })
    return {
        "leitor": VERSAO_LEITOR,
        "arquivo": pasta["arquivo"],
        "abas": abas,
        "papeis": {papel: (achadas[papel]["nome"] if papel in achadas else None) for papel in PAPEIS},
        "nomes_definidos": pasta["nomes_definidos"],
        "protecao_pasta": pasta["protecao_pasta"],
        "tabelas_listas": tabelas_listas,
        "total_tabelas_listas": len(tabelas_listas),
    }


def montar_listas(achadas):
    aba = achadas.get("listas")
    if aba is None:
        return {"papel": "listas", "encontrada": False, "tabelas": [], "total_tabelas": 0}
    tabelas = [d for d in (_dados_tabela(aba, t) for t in aba["tabelas"]) if d]
    return {
        "papel": "listas",
        "encontrada": True,
        "aba": aba["nome"],
        "tabelas": tabelas,
        "total_tabelas": len(tabelas),
        "celulas_avulsas": _celulas_avulsas(aba, None, aba["tabelas"]),
    }


def montar_saidas(caminho):
    """Lê a planilha e devolve {nome do arquivo de saída: conteúdo}."""
    pasta = ler_pasta(caminho)
    achadas = classificar_abas(pasta)
    return {
        "layout.json": montar_layout(pasta, achadas),
        "jornada.json": _saida_registros(achadas.get("jornada"), "jornada"),
        "regras_ncm.json": _saida_registros(achadas.get("regras_ncm"), "regras_ncm"),
        "listas.json": montar_listas(achadas),
        "csts.json": _saida_registros(achadas.get("csts"), "csts"),
        "iss.json": _saida_registros(achadas.get("iss"), "iss"),
    }


def serializar(conteudo):
    """JSON determinístico: chaves ordenadas, UTF-8 legível e fim de linha \\n."""
    return json.dumps(conteudo, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def gravar_saidas(saidas, pasta_saida):
    os.makedirs(pasta_saida, exist_ok=True)
    for nome in sorted(saidas):
        destino = os.path.join(pasta_saida, nome)
        with open(destino, "w", encoding="utf-8", newline="\n") as arquivo:
            arquivo.write(serializar(saidas[nome]))


def resumo(saidas):
    """Linhas de resumo para a tela, sem valores da planilha."""
    layout = saidas["layout.json"]
    linhas = [f"Abas: {len(layout['abas'])}"]
    for aba in layout["abas"]:
        partes = [f"  [{aba['papel'] or 'sem papel'}] {aba['nome']} ({aba['dimensao']})"]
        if "linha_cabecalho" in aba:
            partes.append(
                f"cabeçalho na linha {aba['linha_cabecalho']}, {aba['total_colunas']} colunas "
                f"({aba['colunas'][0]['letra']} a {aba['colunas'][-1]['letra']}), "
                f"{aba['total_registros']} registros"
            )
            if aba["linhas_vazias"]:
                partes.append("linhas vazias: " + ", ".join(map(str, aba["linhas_vazias"])))
        if aba["total_formulas"]:
            partes.append(f"fórmulas: {aba['total_formulas']}")
        if aba["celulas_avulsas"]:
            partes.append(f"células com valor fora da área de dados: {len(aba['celulas_avulsas'])}")
        linhas.append("; ".join(partes))
    linhas.append(f"Tabelas da aba de listas: {layout['total_tabelas_listas']}")
    for nome in layout["nomes_definidos"]:
        estado = " (quebrado)" if nome["quebrado"] else ""
        linhas.append(f"Nome definido: {nome['nome']} -> {nome['referencia']}{estado}")
    return linhas


def main(argumentos=None):
    argumentos = sys.argv[1:] if argumentos is None else argumentos
    if len(argumentos) != 2:
        print("Uso: python3 -I motor/planilha.py <arquivo.xlsx> <pasta-saida>", file=sys.stderr)
        return 2
    caminho, pasta_saida = argumentos
    try:
        saidas = montar_saidas(caminho)
    except (OSError, zipfile.BadZipFile, ET.ParseError, ValueError, KeyError) as erro:
        print(f"Erro ao ler {caminho}: {erro}", file=sys.stderr)
        return 1
    gravar_saidas(saidas, pasta_saida)
    for linha in resumo(saidas):
        print(linha)
    for papel, nome in saidas["layout.json"]["papeis"].items():
        if nome is None:
            print(f"Aviso: aba com papel '{papel}' não encontrada.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

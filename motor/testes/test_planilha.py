#!/usr/bin/env python3
"""Testes do leitor da planilha de mapeamento (motor/planilha.py).

Como rodar, a partir da raiz do repositório:

    python3 -I motor/testes/test_planilha.py

Os testes montam um .xlsx sintético mínimo com zipfile. Todos os dados são
fictícios; nenhuma planilha de cliente é lida.
"""

import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from xml.sax.saxutils import escape

# Com -I o diretório do script não entra em sys.path: carrega pelo caminho,
# sem deixar __pycache__ na pasta do motor.
sys.dont_write_bytecode = True
_CAMINHO = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "planilha.py")
_spec = importlib.util.spec_from_file_location("planilha", _CAMINHO)
planilha = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(planilha)

NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_PKG = "http://schemas.openxmlformats.org/package/2006/relationships"

ARQUIVOS_DE_SAIDA = ["csts.json", "iss.json", "jornada.json", "layout.json",
                     "listas.json", "regras_ncm.json"]


# ---------------------------------------------------------------------------
# Montagem do .xlsx sintético
# ---------------------------------------------------------------------------

class Textos:
    """Tabela de textos compartilhados: devolve o índice de cada texto."""

    def __init__(self):
        self.itens = []

    def __call__(self, texto):
        return self.cru(f'<t xml:space="preserve">{escape(texto)}</t>')

    def cru(self, xml):
        if xml not in self.itens:
            self.itens.append(xml)
        return self.itens.index(xml)

    def xml(self):
        corpo = "".join(f"<si>{item}</si>" for item in self.itens)
        return f'<sst xmlns="{NS}" count="{len(self.itens)}" uniqueCount="{len(self.itens)}">{corpo}</sst>'


def cs(ref, indice, estilo=None):
    """Célula com texto compartilhado."""
    s = f' s="{estilo}"' if estilo is not None else ""
    return f'<c r="{ref}"{s} t="s"><v>{indice}</v></c>'


def cn(ref, bruto, estilo=None):
    """Célula numérica: o texto vai para o arquivo exatamente como informado."""
    s = f' s="{estilo}"' if estilo is not None else ""
    return f'<c r="{ref}"{s}><v>{bruto}</v></c>'


def ci(ref, texto):
    """Célula com texto embutido (inlineStr)."""
    return f'<c r="{ref}" t="inlineStr"><is><t>{escape(texto)}</t></is></c>'


def cf(ref, formula, cache, atributos=""):
    """Célula de fórmula com resultado de texto em cache."""
    corpo = f"<f{atributos}>{escape(formula)}</f>" if formula else f"<f{atributos}/>"
    return f'<c r="{ref}" t="str">{corpo}<v>{escape(cache)}</v></c>'


def aba_xml(linhas, extras=""):
    corpo = "".join(
        f'<row r="{numero}">{"".join(celulas)}</row>' for numero, celulas in sorted(linhas.items())
    )
    return (f'<worksheet xmlns="{NS}" xmlns:r="{NS_R}"><sheetData>{corpo}</sheetData>'
            f"{extras}</worksheet>")


def tabela_xml(identificador, nome, intervalo, colunas):
    corpo = "".join(
        f'<tableColumn id="{i}" name="{escape(c)}"/>' for i, c in enumerate(colunas, 1)
    )
    return (f'<table xmlns="{NS}" id="{identificador}" name="{nome}" displayName="{nome}" '
            f'ref="{intervalo}"><tableColumns count="{len(colunas)}">{corpo}</tableColumns></table>')


def relacoes_xml(itens):
    corpo = "".join(
        f'<Relationship Id="{i}" Type="{NS_R}/{tipo}" Target="{destino}"/>'
        for i, tipo, destino in itens
    )
    return f'<Relationships xmlns="{NS_PKG}">{corpo}</Relationships>'


ESTILOS = (
    f'<styleSheet xmlns="{NS}">'
    '<numFmts count="1"><numFmt numFmtId="164" formatCode="00000000"/></numFmts>'
    '<cellXfs count="5">'
    '<xf numFmtId="0"/>'                                           # 0: Geral
    '<xf numFmtId="10"/>'                                          # 1: 0.00%
    '<xf numFmtId="49"/>'                                          # 2: texto
    '<xf numFmtId="0"><protection locked="0"/></xf>'               # 3: desbloqueada
    '<xf numFmtId="164"/>'                                         # 4: 00000000
    "</cellXfs></styleSheet>"
)


def montar_xlsx(caminho, cabecalho=5, nome_jornada="ACME - Jornada Unificada",
                jornada_primeiro=True, dtd=False):
    """Grava um .xlsx fictício com as cinco abas do modelo, em versão reduzida.

    cabecalho é a linha do cabeçalho da Jornada (precisa ser 3 ou mais).
    """
    tx = Textos()
    g1, g2, c = cabecalho - 2, cabecalho - 1, cabecalho
    d1, d2, d3, d4 = c + 1, c + 2, c + 3, c + 4

    rico = tx.cru('<r><rPr><b/></rPr><t xml:space="preserve">Regra </t></r><r><t>Criada</t></r>')
    jornada = {
        g1: [cs(f"B{g1}", tx("DEFINIÇÃO DA REGRA")), cs(f"H{g1}", tx("REGRAS DE CÁLCULO"))],
        g2: [cs(f"H{g2}", tx("ALÍQUOTA"))],
        c: [cs(f"B{c}", tx("FILIAL")), cs(f"C{c}", tx("REGRA")), cs(f"D{c}", tx("STATUS")),
            cs(f"E{c}", tx("E/S")), cs(f"F{c}", tx("CFOP")), cs(f"G{c}", tx("TRIBUTO")),
            cs(f"H{c}", tx("ALIQUOTA")), cs(f"I{c}", tx("Descr CST"))],
        d1: [cs(f"B{d1}", tx("0101"), 2), ci(f"C{d1}", "R001"), cs(f"D{d1}", rico),
             cs(f"E{d1}", tx("SAÍDA")), cn(f"F{d1}", "5102"), cs(f"G{d1}", tx("ICMS")),
             cn(f"H{d1}", "0.18", 1),
             cf(f"I{d1}", f"VLOOKUP(G{d1},csts!C:D,2,0)", "Tributada")],
        d2: [cs(f"B{d2}", tx("0101"), 2), cs(f"E{d2}", tx("ENTRADA")), cn(f"F{d2}", "1102"),
             cs(f"G{d2}", tx("IPI")), cs(f"H{d2}", tx("ZERO")),
             cs(f"I{d2}", tx("Texto fixo"))],
        # Linha sem valor digitado: só a fórmula da coluna calculada e um estilo.
        d3: [f'<c r="B{d3}" s="3"/>', cf(f"I{d3}", f"VLOOKUP(G{d3},csts!C:D,2,0)", "")],
        d4: [cs(f"B{d4}", tx("0102"), 2), cs(f"E{d4}", tx("SAÍDA")), cn(f"F{d4}", "6102"),
             cs(f"G{d4}", tx("ICMS")), cs(f"H{d4}", tx("REGRA NCM")),
             cf(f"I{d4}", f"VLOOKUP(G{d4},csts!C:D,2,0)", "Tributada")],
        d4 + 3: [cs(f"I{d4 + 3}", tx("."))],
    }
    extras_jornada = (
        '<sheetProtection sheet="1" objects="1" scenarios="1"/>'
        f'<mergeCells count="3"><mergeCell ref="B{g1}:G{g1}"/><mergeCell ref="H{g1}:I{g1}"/>'
        f'<mergeCell ref="H{g2}:I{g2}"/></mergeCells>'
        '<dataValidations count="4">'
        f'<dataValidation type="list" allowBlank="1" showErrorMessage="1" sqref="D{d1}:D{d4}">'
        '<formula1>INDIRECT("tbListaStatus[STATUS]")</formula1></dataValidation>'
        f'<dataValidation type="list" sqref="E{d1}:E{d4}">'
        '<formula1>"ENTRADA,SAÍDA"</formula1></dataValidation>'
        f'<dataValidation type="list" sqref="G{d1}:G{d4}">'
        "<formula1>Listas!$C$2:$C$3</formula1></dataValidation>"
        f'<dataValidation type="list" sqref="H{d1}">'
        "<formula1>lstQuebrada</formula1></dataValidation>"
        "</dataValidations>"
        '<tableParts count="1"><tablePart r:id="rId1"/></tableParts>'
    )

    ncm = {
        4: [cs("A4", tx("TIPO_MOV")), cs("B4", tx("N.C.M")), cs("C4", tx("TRIBUTO")),
            cs("D4", tx("ALIQUOTA"))],
        5: [cs("A5", tx("SAÍDA")), cs("B5", tx("00123456"), 4), cs("C5", tx("ICMS")), cn("D5", "18")],
        6: [cs("A6", tx("ENTRADA")), cs("B6", tx("11112222")), cs("C6", tx("ICMS")), cn("D6", "12")],
        8: [cs("A8", tx("SAÍDA")), cs("B8", tx("33334444")), cs("C8", tx("IPI")), cn("D8", "3.25")],
    }

    listas = {
        1: [cs("A1", tx("STATUS")), cs("C1", tx("TRIBUTO"))],
        2: [cs("A2", tx("Regra Criada")), cs("C2", tx("ICMS"))],
        3: [cs("A3", tx("Regra Aprovada")), cs("C3", tx("IPI"))],
    }

    csts = {
        1: [cs("A1", tx("CJ1_CST")), cs("B1", tx("CJ1_CODCAB")), cs("D1", tx("CJ1_DESCR"))],
        2: [cs("A2", tx("00"), 2), cs("B2", tx("ICMS")),
            cf("C2", "CONCATENATE(A2,B2)", "00ICMS", ' t="shared" ref="C2:C3" si="0"'),
            cs("D2", tx("Tributada"))],
        3: [cs("A3", tx("10"), 2), cs("B3", tx("ICMS")),
            cf("C3", "", "10ICMS", ' t="shared" si="0"'), cs("D3", tx("Com substituição"))],
    }

    iss = {
        1: [cs("A1", tx("Cadastro de Alíquotas por Código de Serviços"))],
        3: [cs("A3", tx("Código de Serviço")), cs("B3", tx("Estado")),
            cs("C3", tx("Código Município")), cs("D3", tx("Alíquota Específica")),
            cs("E3", tx("Observação"))],
        4: [cs("A4", tx("010101"), 2), cs("B4", tx("ZZ")), cs("C4", tx("0000001"), 2),
            cs("D4", tx("2,00%")), '<c r="E4" t="b"><v>1</v></c>'],
    }

    abas = [
        (nome_jornada, aba_xml(jornada, extras_jornada)),
        ("Regras por NCM", aba_xml(ncm)),
        ("ISS - Alíquota por Município", aba_xml(iss)),
        ("Listas", aba_xml(listas, '<tableParts count="2"><tablePart r:id="rId1"/>'
                                    '<tablePart r:id="rId2"/></tableParts>')),
        ("csts", aba_xml(csts)),
    ]
    # Os arquivos internos ficam fixos; só a ordem de exibição das abas muda.
    arquivos = {nome: f"sheet{i}.xml" for i, (nome, _) in enumerate(abas, 1)}
    ordem = abas if jornada_primeiro else abas[1:] + abas[:1]

    folhas = "".join(
        f'<sheet name="{escape(nome)}" sheetId="{i}" r:id="rId{i}"/>'
        for i, (nome, _) in enumerate(ordem, 1)
    )
    doctype = '<!DOCTYPE workbook [<!ENTITY x "y">]>' if dtd else ""
    workbook = (
        f'<?xml version="1.0" encoding="UTF-8"?>{doctype}'
        f'<workbook xmlns="{NS}" xmlns:r="{NS_R}"><sheets>{folhas}</sheets>'
        '<definedNames><definedName name="lstQuebrada">#REF!</definedName>'
        "<definedName name=\"lstTributo\">Listas!$C$2:$C$3</definedName></definedNames>"
        "</workbook>"
    )
    rel_wb = [(f"rId{i}", "worksheet", f"worksheets/{arquivos[nome]}")
              for i, (nome, _) in enumerate(ordem, 1)]
    rel_wb += [("rId90", "sharedStrings", "sharedStrings.xml"), ("rId91", "styles", "styles.xml")]

    with zipfile.ZipFile(caminho, "w", zipfile.ZIP_DEFLATED) as pacote:
        pacote.writestr("[Content_Types].xml",
                        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
        pacote.writestr("_rels/.rels", relacoes_xml([("rId1", "officeDocument", "xl/workbook.xml")]))
        pacote.writestr("xl/workbook.xml", workbook)
        pacote.writestr("xl/_rels/workbook.xml.rels", relacoes_xml(rel_wb))
        pacote.writestr("xl/styles.xml", ESTILOS)
        for nome, xml in abas:
            pacote.writestr(f"xl/worksheets/{arquivos[nome]}", xml)
        pacote.writestr(f"xl/worksheets/_rels/{arquivos[nome_jornada]}.rels",
                        relacoes_xml([("rId1", "table", "../tables/table1.xml")]))
        pacote.writestr(f"xl/worksheets/_rels/{arquivos['Listas']}.rels",
                        relacoes_xml([("rId1", "table", "../tables/table2.xml"),
                                      ("rId2", "table", "../tables/table3.xml")]))
        pacote.writestr("xl/tables/table1.xml", tabela_xml(
            1, "TabelaJornada", f"B{c}:I{d4}",
            ["FILIAL", "REGRA", "STATUS", "E/S", "CFOP", "TRIBUTO", "ALIQUOTA", "Descr CST"]))
        pacote.writestr("xl/tables/table2.xml", tabela_xml(2, "tbListaStatus", "A1:A3", ["STATUS"]))
        pacote.writestr("xl/tables/table3.xml", tabela_xml(3, "tbListaTributo", "C1:C3", ["TRIBUTO"]))
        # Gravado por último para já conter todos os textos usados acima.
        pacote.writestr("xl/sharedStrings.xml", tx.xml())


# ---------------------------------------------------------------------------
# Testes
# ---------------------------------------------------------------------------

class BaseComPlanilha(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.pasta_tmp = cls._tmp.name
        cls.caminho = os.path.join(cls.pasta_tmp, "modelo-ficticio.xlsx")
        montar_xlsx(cls.caminho)
        cls.saidas = planilha.montar_saidas(cls.caminho)
        cls.layout = cls.saidas["layout.json"]
        cls.jornada = cls.saidas["jornada.json"]

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def aba(self, papel):
        return next(a for a in self.layout["abas"] if a["papel"] == papel)

    def registro(self, saida, linha):
        return next(r for r in self.saidas[saida]["registros"] if r["linha"] == linha)


class TestLocalizacao(BaseComPlanilha):
    def test_papeis_das_cinco_abas(self):
        self.assertEqual(self.layout["papeis"], {
            "jornada": "ACME - Jornada Unificada",
            "regras_ncm": "Regras por NCM",
            "iss": "ISS - Alíquota por Município",
            "listas": "Listas",
            "csts": "csts",
        })
        self.assertTrue(all(a["papel_por"] == "conteudo" for a in self.layout["abas"]))

    def test_cabecalho_e_grupos_da_jornada(self):
        self.assertEqual(self.jornada["linha_cabecalho"], 5)
        self.assertEqual(self.jornada["linhas_grupo"], [3, 4])
        self.assertEqual([c["letra"] for c in self.jornada["colunas"]], list("BCDEFGHI"))
        por_letra = {c["letra"]: c for c in self.jornada["colunas"]}
        self.assertEqual(por_letra["F"]["cabecalho"], "CFOP")
        self.assertEqual(por_letra["F"]["grupo"], "DEFINIÇÃO DA REGRA")
        self.assertEqual(por_letra["I"]["grupos"], ["REGRAS DE CÁLCULO", "ALÍQUOTA"])
        self.assertEqual(por_letra["I"]["grupo"], "ALÍQUOTA")

    def test_cabecalho_de_regras_por_ncm_sem_tabela(self):
        ncm = self.saidas["regras_ncm.json"]
        self.assertEqual(ncm["linha_cabecalho"], 4)
        self.assertIsNone(ncm["tabela"])
        self.assertEqual([c["cabecalho"] for c in ncm["colunas"]],
                         ["TIPO_MOV", "N.C.M", "TRIBUTO", "ALIQUOTA"])

    def test_cabecalho_em_outra_linha_e_aba_renomeada(self):
        caminho = os.path.join(self.pasta_tmp, "deslocado.xlsx")
        montar_xlsx(caminho, cabecalho=9, nome_jornada="Plan1", jornada_primeiro=False)
        saidas = planilha.montar_saidas(caminho)
        self.assertEqual(saidas["layout.json"]["papeis"]["jornada"], "Plan1")
        self.assertEqual(saidas["jornada.json"]["linha_cabecalho"], 9)
        self.assertEqual(saidas["jornada.json"]["linhas_grupo"], [7, 8])
        self.assertEqual(saidas["jornada.json"]["total_registros"], 3)
        self.assertEqual(saidas["jornada.json"]["linhas_vazias"], [12])
        self.assertEqual(saidas["layout.json"]["abas"][0]["nome"], "Regras por NCM")

    def test_mesclas_e_celula_fora_da_tabela(self):
        aba = self.aba("jornada")
        self.assertEqual(aba["mesclas"], ["B3:G3", "H3:I3", "H4:I4"])
        self.assertEqual(aba["celulas_avulsas"],
                         [{"celula": "I12", "tem_formula": False, "valor": "."}])


class TestValores(BaseComPlanilha):
    def test_texto_compartilhado_formatado_e_embutido(self):
        colunas = self.registro("jornada.json", 6)["colunas"]
        self.assertEqual(colunas["D"]["valor"], "Regra Criada")   # dois trechos formatados
        self.assertEqual(colunas["C"]["valor"], "R001")           # inlineStr
        self.assertEqual(colunas["C"]["cabecalho"], "REGRA")
        pasta = planilha.ler_pasta(self.caminho)
        linha = pasta["abas"][0]["linhas"][6]
        self.assertEqual(linha["D"]["origem_texto"], "compartilhado")
        self.assertEqual(linha["C"]["origem_texto"], "embutido")

    def test_codigo_com_zero_a_esquerda_fica_texto(self):
        self.assertEqual(self.registro("jornada.json", 6)["colunas"]["B"],
                         {"cabecalho": "FILIAL", "tipo": "texto", "valor": "0101"})
        self.assertEqual(self.registro("regras_ncm.json", 5)["colunas"]["B"]["valor"], "00123456")
        self.assertEqual(self.registro("csts.json", 2)["colunas"]["A"]["valor"], "00")
        self.assertEqual(self.registro("iss.json", 4)["colunas"]["C"]["valor"], "0000001")

    def test_numero_guarda_bruto_e_convertido(self):
        colunas = self.registro("jornada.json", 6)["colunas"]
        self.assertEqual(colunas["F"], {"cabecalho": "CFOP", "tipo": "numero",
                                        "valor": 5102, "bruto": "5102"})
        self.assertIsInstance(colunas["F"]["valor"], int)
        self.assertEqual(colunas["H"]["bruto"], "0.18")
        self.assertEqual(colunas["H"]["valor"], 0.18)
        self.assertEqual(colunas["H"]["formato"], "0.00%")
        self.assertEqual(self.registro("regras_ncm.json", 8)["colunas"]["D"]["valor"], 3.25)

    def test_booleano(self):
        celula = self.registro("iss.json", 4)["colunas"]["E"]
        self.assertEqual((celula["tipo"], celula["valor"]), ("booleano", True))

    def test_formula_com_valor_em_cache(self):
        celula = self.registro("jornada.json", 6)["colunas"]["I"]
        self.assertEqual(celula["formula"], "VLOOKUP(G6,csts!C:D,2,0)")
        self.assertEqual(celula["valor"], "Tributada")
        self.assertNotIn("formula", self.registro("jornada.json", 7)["colunas"]["I"])

    def test_formula_compartilhada_e_reescrita(self):
        mestre = self.registro("csts.json", 2)["colunas"]["C"]
        herdada = self.registro("csts.json", 3)["colunas"]["C"]
        self.assertEqual(mestre["formula"], "CONCATENATE(A2,B2)")
        self.assertEqual(herdada["formula"], "CONCATENATE(A3,B3)")
        self.assertEqual(herdada["formula_herdada"], "C2")
        self.assertEqual(herdada["valor"], "10ICMS")

    def test_contagem_de_formulas_e_mistura_na_coluna(self):
        aba = self.aba("jornada")
        self.assertEqual(aba["formulas_por_coluna"], {"I": 3})
        coluna = next(c for c in aba["colunas"] if c["letra"] == "I")
        self.assertEqual((coluna["formulas"], coluna["preenchidas"]), (3, 1))
        self.assertTrue(coluna["mistura_formula_e_valor"])
        self.assertEqual(self.aba("csts")["formulas_por_coluna"], {"C": 2})


class TestLinhas(BaseComPlanilha):
    def test_linha_vazia_no_meio(self):
        self.assertEqual(self.jornada["total_registros"], 3)
        self.assertEqual(self.jornada["linhas_vazias"], [8])
        self.assertEqual([r["linha"] for r in self.jornada["registros"]], [6, 7, 8, 9])
        vazia = self.registro("jornada.json", 8)
        self.assertTrue(vazia["vazia"])
        self.assertIsNone(vazia["colunas"]["B"]["valor"])
        self.assertIn("formula", vazia["colunas"]["I"])          # fórmula não preenche a linha

    def test_linha_ausente_no_arquivo_tambem_e_buraco(self):
        ncm = self.saidas["regras_ncm.json"]
        self.assertEqual(ncm["total_registros"], 3)
        self.assertEqual(ncm["linhas_vazias"], [7])
        self.assertEqual(ncm["ultima_linha_dados"], 8)

    def test_todas_as_colunas_aparecem_no_registro(self):
        registro = self.registro("jornada.json", 7)
        self.assertEqual(sorted(registro["colunas"]), list("BCDEFGHI"))
        self.assertEqual(registro["colunas"]["C"], {"cabecalho": "REGRA", "valor": None})


class TestMetadados(BaseComPlanilha):
    def test_nome_definido_quebrado(self):
        nomes = {n["nome"]: n for n in self.layout["nomes_definidos"]}
        self.assertTrue(nomes["lstQuebrada"]["quebrado"])
        self.assertEqual(nomes["lstQuebrada"]["referencia"], "#REF!")
        self.assertFalse(nomes["lstTributo"]["quebrado"])

    def test_validacao_com_origem_em_tabela(self):
        validacoes = {v["intervalo"]: v for v in self.aba("jornada")["validacoes"]}
        origem = validacoes["D6:D9"]["origem"]
        self.assertEqual(origem["tipo"], "tabela")
        self.assertEqual((origem["tabela"], origem["coluna"], origem["aba"]),
                         ("tbListaStatus", "STATUS", "Listas"))
        self.assertEqual(origem["quantidade"], 2)
        self.assertTrue(origem["indireta"])
        self.assertEqual(validacoes["D6:D9"]["celulas_por_coluna"], {"D": 4})

    def test_validacao_literal_intervalo_e_nome_quebrado(self):
        validacoes = {v["intervalo"]: v for v in self.aba("jornada")["validacoes"]}
        self.assertEqual(validacoes["E6:E9"]["origem"]["valores"], ["ENTRADA", "SAÍDA"])
        intervalo = validacoes["G6:G9"]["origem"]
        self.assertEqual((intervalo["tipo"], intervalo["aba"], intervalo["intervalo"]),
                         ("intervalo", "Listas", "C2:C3"))
        self.assertEqual(intervalo["valores"], ["ICMS", "IPI"])
        nome = validacoes["H6"]["origem"]
        self.assertEqual((nome["tipo"], nome["nome"], nome["quebrado"]),
                         ("nome", "lstQuebrada", True))

    def test_lista_por_coluna_no_layout(self):
        listas = {c["letra"]: c["lista"] for c in self.aba("jornada")["colunas"]}
        self.assertEqual(listas["D"], "tbListaStatus")
        self.assertEqual(listas["E"], "literal")
        self.assertEqual(listas["G"], "Listas!C2:C3")
        self.assertIsNone(listas["F"])

    def test_tabelas_da_aba_listas(self):
        listas = self.saidas["listas.json"]
        self.assertEqual(listas["total_tabelas"], 2)
        por_nome = {t["nome"]: t for t in listas["tabelas"]}
        self.assertEqual(por_nome["tbListaStatus"]["valores"], ["Regra Criada", "Regra Aprovada"])
        self.assertEqual(por_nome["tbListaTributo"]["intervalo"], "C1:C3")
        resumo = {t["nome"]: t["quantidade"] for t in self.layout["tabelas_listas"]}
        self.assertEqual(resumo, {"tbListaStatus": 2, "tbListaTributo": 2})

    def test_protecao_e_formato_da_primeira_linha(self):
        aba = self.aba("jornada")
        self.assertEqual(aba["protecao"]["sheet"], "1")
        self.assertEqual(aba["celulas_desbloqueadas"], 1)        # B8, vazia e desbloqueada
        self.assertIsNone(self.aba("csts")["protecao"])
        formatos = {c["letra"]: c["formato"] for c in aba["colunas"]}
        self.assertEqual((formatos["B"], formatos["H"]), ("@", "0.00%"))
        ncm = {c["letra"]: c["formato"] for c in self.aba("regras_ncm")["colunas"]}
        self.assertEqual(ncm["B"], "00000000")


class TestDeterminismoELinhaDeComando(BaseComPlanilha):
    def test_saida_deterministica(self):
        outra = planilha.montar_saidas(self.caminho)
        for nome in ARQUIVOS_DE_SAIDA:
            self.assertEqual(planilha.serializar(self.saidas[nome]),
                             planilha.serializar(outra[nome]), nome)

    def test_linha_de_comando_grava_os_seis_arquivos(self):
        pastas = [os.path.join(self.pasta_tmp, "saida1"), os.path.join(self.pasta_tmp, "saida2")]
        for pasta in pastas:
            with redirect_stdout(io.StringIO()) as tela:
                self.assertEqual(planilha.main([self.caminho, pasta]), 0)
            self.assertIn("3 registros", tela.getvalue())
        self.assertEqual(sorted(os.listdir(pastas[0])), ARQUIVOS_DE_SAIDA)
        for nome in ARQUIVOS_DE_SAIDA:
            with open(os.path.join(pastas[0], nome), "rb") as a, \
                    open(os.path.join(pastas[1], nome), "rb") as b:
                dados = a.read()
                self.assertEqual(dados, b.read(), nome)
            self.assertNotIn(b"\r", dados)
            self.assertTrue(dados.endswith(b"\n"))
            texto = dados.decode("utf-8")
            self.assertEqual(
                texto, json.dumps(json.loads(texto), ensure_ascii=False, sort_keys=True, indent=2) + "\n")
        with open(os.path.join(pastas[0], "jornada.json"), encoding="utf-8") as arquivo:
            self.assertIn("SAÍDA", arquivo.read())               # ensure_ascii=False

    def test_linha_de_comando_com_erro(self):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(planilha.main([]), 2)
            self.assertEqual(planilha.main([os.path.join(self.pasta_tmp, "nao-existe.xlsx"),
                                            self.pasta_tmp]), 1)

    def test_xml_com_dtd_e_recusado(self):
        caminho = os.path.join(self.pasta_tmp, "dtd.xlsx")
        montar_xlsx(caminho, dtd=True)
        with self.assertRaises(ValueError):
            planilha.ler_pasta(caminho)


class TestFuncoesDeApoio(unittest.TestCase):
    def test_enderecos(self):
        self.assertEqual(planilha.coluna_para_numero("AU"), 47)
        self.assertEqual(planilha.numero_para_coluna(47), "AU")
        self.assertEqual(planilha.numero_para_coluna(planilha.coluna_para_numero("XFD")), "XFD")
        self.assertEqual(planilha.separar_ref("$AU$425"), ("AU", 425))
        self.assertEqual(planilha.limites_intervalo("B5:AU425"), (2, 5, 47, 425))

    def test_chave_de_cabecalho(self):
        self.assertEqual(planilha.chave("N.C.M"), "NCM")
        self.assertEqual(planilha.chave(" * Alíquota "), "ALIQUOTA")
        self.assertEqual(planilha.chave("Código de Serviço"), "CODIGODESERVICO")

    def test_deslocar_formula(self):
        desloca = planilha.deslocar_formula
        self.assertEqual(desloca("A1+$B$2+C$3+$D4", 1, 1), "B2+$B$2+D$3+$D5")
        self.assertEqual(desloca('IF(A1="A1",\'A1\'!B2,Tab[[#This Row],[A1]])', 1, 0),
                         'IF(A2="A1",\'A1\'!B3,Tab[[#This Row],[A1]])')
        self.assertEqual(desloca("VLOOKUP(CONCATENATE(AM6,H6),csts!C:D,2,0)", 4, 0),
                         "VLOOKUP(CONCATENATE(AM10,H10),csts!C:D,2,0)")
        self.assertEqual(desloca("SUM(A:B)+LOG10(C1)", 0, 2), "SUM(C:D)+LOG10(E1)")


if __name__ == "__main__":
    unittest.main()

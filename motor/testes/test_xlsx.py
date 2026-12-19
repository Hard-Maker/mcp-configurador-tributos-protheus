#!/usr/bin/env python3
"""Testes da gravação da planilha (motor/xlsx.py).

Como rodar, a partir da raiz do repositório:

    python3 -I motor/testes/test_xlsx.py

Usam o modelo real de docs/ (sem dado de cliente), só para leitura, e gravam
em diretório temporário. Todos os valores de célula são fictícios.
"""

import hashlib
import io
import os
import re
import shutil
import sys
import tempfile
import unittest
import zipfile
from decimal import Decimal

MOTOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
sys.path.insert(0, MOTOR)

import planilha  # noqa: E402
import xlsx  # noqa: E402

MODELO = os.path.join(os.path.dirname(MOTOR), "docs", "(Cliente) - Mapeamento Configurador de Tributos.xlsx")

STATUS = "Aguardando Validação Fiscal"
PARTES_ALTERADAS = {
    "[Content_Types].xml", "xl/_rels/workbook.xml.rels", "xl/workbook.xml", "docProps/core.xml",
}


def sha256(caminho):
    with open(caminho, "rb") as arquivo:
        return hashlib.sha256(arquivo.read()).hexdigest()


def partes(caminho):
    with zipfile.ZipFile(caminho) as pacote:
        return {nome: pacote.read(nome) for nome in pacote.namelist()}


def texto(caminho, parte):
    return partes(caminho)[parte].decode("utf-8")


def linha_xml(xml, numero):
    achado = re.search(rf'<row r="{numero}"(?: [^>]*?)?(?:/>|>.*?</row>)', xml, re.S)
    return achado.group(0) if achado else None


def linha_jornada(i):
    """Linha fictícia da Jornada, com texto, número, vazio e as duas fórmulas."""
    return {
        "B": "0101", "D": STATUS, "E": "SAÍDA", "F": 5102 + i, "G": "Venda de mercadoria  ",
        "H": "ICMS", "I": "BC0001 | (MERCADORIA + FRETE + SEGURO + DESPESAS ) - ( DESCONTO )",
        "J": Decimal("33.33") / 100, "K": "ALQ001 - REGRA NCM", "N": "(Base * Alíquota)",
        "AG": "1-Tributado", "AH": "1-Sem Ação", "AI": None, "AL": "00",
        "AN": "", "AO": "1-Tributado", "AR": "000001 - ORIGEM SP | DESTINO SP",
        "AS": "ALL - Todos os participantes", "AT": str(5102 + i), "AU": "PRODUTOS: 101, 102, 103",
    }


def linha_ncm(i):
    return {"A": "SAÍDA", "B": STATUS, "C": "01012100", "E": "ICMS", "F": Decimal(18),
            "G": Decimal("81.4634") if i % 2 else None, "J": "SP", "K": "SP", "L": str(i % 3)}


class ComModelo(unittest.TestCase):
    """Base: confere que o modelo não muda em nenhum teste."""

    @classmethod
    def setUpClass(cls):
        cls.sha_modelo = sha256(MODELO)
        cls.pasta = tempfile.TemporaryDirectory()

    @classmethod
    def tearDownClass(cls):
        cls.pasta.cleanup()
        assert sha256(MODELO) == cls.sha_modelo, "o modelo mudou"

    def destino(self, nome):
        return os.path.join(self.pasta.name, nome)


# ---------------------------------------------------------------------------
# X1, X2: texto e números
# ---------------------------------------------------------------------------

class TestEscaparELexema(unittest.TestCase):

    def test_escapar_quatro_passos_em_ordem(self):
        self.assertEqual(xlsx.escapar("_x000D_"), "_x005F_x000D_")
        self.assertEqual(xlsx.escapar("a\x0bb\x00c\x1f"), "a_x000B_b_x0000_c_x001F_")
        self.assertEqual(xlsx.escapar("a & b < c > d"), "a &amp; b &lt; c &gt; d")
        self.assertEqual(xlsx.escapar("a\rb\nc\td"), "a&#13;b\nc\td")
        # o _x000B_ criado no passo 2 não é escapado de novo pelo passo 1
        self.assertEqual(xlsx.escapar("\x0b_x000b_"), "_x000B__x005F_x000b_")
        self.assertEqual(xlsx.escapar("  00  "), "  00  ")

    def test_escapar_sublinhado_compartilhado(self):
        # revisão: dois _xHHHH_ que dividem o sublinhado; e _xHHHH seguido de controle
        self.assertEqual(xlsx.escapar("_x0041_x0042_"), "_x005F_x0041_x005F_x0042_")
        self.assertEqual(xlsx.escapar("_x0041\x01"), "_x005F_x0041_x0001_")
        self.assertEqual(xlsx.escapar("a_b_x12_"), "a_b_x12_")

    def test_limite_de_caracteres_da_celula(self):
        self.assertIn("a" * 32767, xlsx.celula_texto("G6", 46, "a" * 32767))
        for texto in ("a" * 32768, "\U0001F600" * 16384):
            with self.subTest(tamanho=len(texto)), self.assertRaises(ValueError):
                xlsx.celula_texto("G6", 46, texto)
        self.assertEqual(xlsx.unidades_utf16("\U0001F600" * 16384), 32768)
        with self.assertRaises(ValueError):
            xlsx.celula_formula("AN6", 46, "F", "a" * 32768)

    def test_lexema(self):
        self.assertEqual(xlsx.lexema(Decimal("1.65") / 100), "0.0165")
        self.assertEqual(xlsx.lexema(Decimal("0")), "0")
        self.assertEqual(xlsx.lexema(Decimal("0.00")), "0")
        self.assertEqual(xlsx.lexema(Decimal("-0")), "0")
        self.assertEqual(xlsx.lexema(Decimal("81.4634")), "81.4634")
        self.assertEqual(xlsx.lexema(Decimal("18.0000")), "18")
        self.assertEqual(xlsx.lexema(5102), "5102")
        with self.assertRaises(TypeError):
            xlsx.lexema(0.18)
        with self.assertRaises(TypeError):
            xlsx.lexema(True)
        with self.assertRaises(ValueError):
            xlsx.lexema(Decimal("NaN"))

    def test_celulas(self):
        self.assertEqual(xlsx.celula_texto("B7", 31, " 00 "),
                         '<c r="B7" s="31" t="inlineStr"><is><t xml:space="preserve"> 00 </t></is></c>')
        self.assertEqual(xlsx.celula_numero("F7", 34, 5102), '<c r="F7" s="34"><v>5102</v></c>')
        self.assertEqual(xlsx.celula_vazia("C7", 39), '<c r="C7" s="39"/>')
        self.assertEqual(xlsx.celula("C7", 39, None), '<c r="C7" s="39"/>')
        self.assertEqual(xlsx.celula("C7", 39, ""), '<c r="C7" s="39"/>')
        self.assertEqual(xlsx.celula_formula("AO7", 34, "A<B&C", "x & y"),
                         '<c r="AO7" s="34" t="str"><f>A&lt;B&amp;C</f><v>x &amp; y</v></c>')
        self.assertEqual(xlsx.celula_formula("AN7", 46, "F", ""), '<c r="AN7" s="46" t="str"><f>F</f><v/></c>')
        self.assertEqual(xlsx.celula_formula("AN7", 46, "F", None), '<c r="AN7" s="46" t="str"><f>F</f><v/></c>')
        self.assertEqual(xlsx.celula_formula("AO7", 34, "F", Decimal(0)), '<c r="AO7" s="34"><f>F</f><v>0</v></c>')


# ---------------------------------------------------------------------------
# Peças da cirurgia de texto
# ---------------------------------------------------------------------------

FOLHA = ('<worksheet><dimension ref="A1:M3"/><sheetViews><sheetView><selection activeCell="A2" sqref="A2"/>'
         '</sheetView></sheetViews><sheetData>'
         '<row r="1" spans="1:13" ht="20"><c r="A1" s="9" t="s"><v>1</v></c><c r="M1" s="5"/></row>'
         '<row r="3" ht="143.25" customHeight="1"/>'
         '<row r="5" spans="1:13"><c r="M5" s="5"/></row>'
         '</sheetData><dataValidations count="2"><dataValidation type="list" sqref="A2"><formula1>x</formula1>'
         '</dataValidation><dataValidation sqref="B1 B3:B9"/></dataValidations></worksheet>')


class TestCirurgia(unittest.TestCase):

    def test_trocar_sheet_data(self):
        novas = {
            1: ['<c r="B1" s="2"/>', '<c r="A1" s="1"><v>7</v></c>'],
            2: ['<c r="A2" s="1"/>'],
            3: ['<c r="A3" s="1"/>'],
        }
        saida = xlsx.trocar_sheet_data(FOLHA, novas, 1, 12)
        self.assertIn('<row r="1"><c r="A1" s="1"><v>7</v></c><c r="B1" s="2"/><c r="M1" s="5"/></row>'
                      '<row r="2"><c r="A2" s="1"/></row><row r="3"><c r="A3" s="1"/></row>'
                      '<row r="5" spans="1:13"><c r="M5" s="5"/></row>', saida)
        self.assertTrue(saida.startswith(FOLHA[:FOLHA.index("<sheetData>")]))
        self.assertTrue(saida.endswith(FOLHA[FOLHA.index("</sheetData>"):]))
        # linha nova depois da última existente
        saida = xlsx.trocar_sheet_data(FOLHA, {9: ['<c r="A9" s="1"/>']}, 1, 12)
        self.assertIn('<c r="M5" s="5"/></row><row r="9"><c r="A9" s="1"/></row></sheetData>', saida)
        with self.assertRaises(ValueError):
            xlsx.trocar_sheet_data(FOLHA, {2: ['<c r="A3" s="1"/>']}, 1, 12)
        with self.assertRaises(ValueError):
            xlsx.trocar_sheet_data(FOLHA, {1: ['<c r="M1" s="1"/>']}, 1, 12)

    def test_trocar_sheet_data_recusa_lixo_entre_linhas(self):
        with self.assertRaises(xlsx.ErroModelo):
            xlsx.trocar_sheet_data(FOLHA.replace("</row><row r=\"3\"", "</row>x<row r=\"3\""), {}, 1, 12)

    def test_ajustar_atributo_exige_uma_ocorrencia(self):
        self.assertIn('<dimension ref="A1:M9"/>',
                      xlsx.ajustar_atributo(FOLHA, '<dimension ref="A1:M3"/>', '<dimension ref="A1:M9"/>'))
        with self.assertRaises(xlsx.ErroModelo):
            xlsx.ajustar_atributo(FOLHA, "nada", "x")
        with self.assertRaises(xlsx.ErroModelo):
            xlsx.ajustar_atributo(FOLHA, 'sqref="A2"', "x")

    def test_ajustar_validacoes_nao_toca_na_selecao(self):
        saida = xlsx.ajustar_validacoes(FOLHA, {"A2": "A2:A9", "B1 B3:B9": "B1 B10:B9"})
        self.assertIn('<selection activeCell="A2" sqref="A2"/>', saida)
        self.assertIn('<dataValidation type="list" sqref="A2:A9">', saida)
        self.assertIn('<dataValidation sqref="B1 B10:B9"/>', saida)
        with self.assertRaises(xlsx.ErroModelo):
            xlsx.ajustar_validacoes(FOLHA, {"C2": "C2:C9"})

    def test_gravar_pacote_ordem_zipinfo_e_falha_atomica(self):
        with tempfile.TemporaryDirectory() as pasta:
            infos = []
            for nome, data in (("b.xml", (2001, 2, 3, 4, 5, 6)), ("[Content_Types].xml", (1980, 1, 1, 0, 0, 0))):
                info = zipfile.ZipInfo(nome, date_time=data)
                info.external_attr = 0o140000000
                infos.append((info, b"<a/>"))
            destino = os.path.join(pasta, "saida.xlsx")
            xlsx.gravar_pacote(infos, destino)
            with zipfile.ZipFile(destino) as pacote:
                lidos = pacote.infolist()
            self.assertEqual([i.filename for i in lidos], ["[Content_Types].xml", "b.xml"])
            self.assertEqual(lidos[1].date_time, (2001, 2, 3, 4, 5, 6))
            self.assertEqual(lidos[1].external_attr, 0o140000000)
            self.assertTrue(all(i.compress_type == zipfile.ZIP_DEFLATED for i in lidos))

            def recusa(caminho):
                raise xlsx.ErroGravacao("teste")
            outro = os.path.join(pasta, "outro.xlsx")
            with self.assertRaises(xlsx.ErroGravacao):
                xlsx.gravar_pacote(infos, outro, recusa)
            self.assertEqual(os.listdir(pasta), ["saida.xlsx"])

    def test_validar_pacote_acusa_celula_repetida_e_linha_fora_de_ordem(self):
        originais = partes(MODELO)
        xml = originais["xl/worksheets/sheet1.xml"].decode("utf-8")
        casos = {
            "celula": xml.replace('<c r="C6" s="39" t="s">', '<c r="B6" s="39" t="s">'),
            "linha": xml.replace('<row r="8" ', '<row r="4" '),
        }
        with tempfile.TemporaryDirectory() as pasta:
            for caso, alterado in casos.items():
                caminho = os.path.join(pasta, caso + ".xlsx")
                with zipfile.ZipFile(caminho, "w", zipfile.ZIP_DEFLATED) as pacote:
                    for nome, dados in originais.items():
                        pacote.writestr(nome, alterado.encode("utf-8") if nome.endswith("sheet1.xml") else dados)
                with self.subTest(caso), self.assertRaises(xlsx.ErroModelo):
                    xlsx.validar_pacote(caminho)
        xlsx.validar_pacote(MODELO)

    def test_validar_pacote_acusa_relacao_ausente_e_dtd(self):
        originais = partes(MODELO)
        rels = "xl/_rels/workbook.xml.rels"
        wb = originais["xl/workbook.xml"].decode("utf-8")
        declaracao = wb[:wb.index("?>") + 2]
        casos = {
            "relacao": (rels, originais[rels].replace(b'Target="worksheets/sheet1.xml"',
                                                      b'Target="worksheets/sheet99.xml"')),
            "dtd": ("xl/workbook.xml", wb.replace(declaracao, declaracao + '<!DOCTYPE x [<!ENTITY e "f">]>', 1)
                    .encode("utf-8")),
        }
        with tempfile.TemporaryDirectory() as pasta:
            for caso, (parte, dados) in casos.items():
                self.assertNotEqual(dados, originais[parte])
                caminho = os.path.join(pasta, caso + ".xlsx")
                with zipfile.ZipFile(caminho, "w", zipfile.ZIP_DEFLATED) as pacote:
                    for nome, original in originais.items():
                        pacote.writestr(nome, dados if nome == parte else original)
                with self.subTest(caso), self.assertRaises(xlsx.ErroModelo):
                    xlsx.validar_pacote(caminho)


# ---------------------------------------------------------------------------
# Assinatura do modelo
# ---------------------------------------------------------------------------

class TestAssinatura(unittest.TestCase):

    def test_modelo_real_confere(self):
        with open(MODELO, "rb") as arquivo:
            xlsx.assinatura_do_modelo(arquivo.read())

    def test_modelo_alterado_e_recusado(self):
        originais = partes(MODELO)
        trocas = (
            ("xl/tables/table1.xml", 'ref="B5:AU6"', 'ref="B5:AU7"'),
            ("xl/tables/table2.xml", 'name="Tabela412"', 'name="Tabela999"'),
            ("xl/tables/table3.xml", 'displayName="Tabela2313" ref="A3:E4"', 'displayName="Tabela2313" ref="A3:E5"'),
            ("xl/worksheets/sheet1.xml", "AE7:AE1048576", "AE8:AE1048576"),
            ("xl/workbook.xml", '<calcPr calcId="191029"/>', '<calcPr calcId="191028"/>'),
            ("xl/worksheets/sheet1.xml", '<c r="B6" s="31"', '<c r="B6" s="30"'),
            ("xl/worksheets/sheet2.xml", '<c r="C5" s="36"/>', '<c r="C5" s="35"/>'),
        )
        for parte, antigo, novo in trocas:
            alterado = dict(originais)
            alterado[parte] = originais[parte].replace(antigo.encode(), novo.encode())
            self.assertNotEqual(alterado[parte], originais[parte])
            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer, "w") as pacote:
                for nome, dados in alterado.items():
                    pacote.writestr(nome, dados)
            with self.subTest(parte=parte, trecho=antigo), self.assertRaises(xlsx.ErroModelo):
                xlsx.assinatura_do_modelo(buffer.getvalue())
        with self.assertRaises(xlsx.ErroModelo):
            xlsx.assinatura_do_modelo(b"isto nao e um zip")


# ---------------------------------------------------------------------------
# X3 a X7: gravação sobre o modelo real
# ---------------------------------------------------------------------------

class TestGravacao(ComModelo):

    def test_x3_tamanhos(self):
        modelo = partes(MODELO)
        m1, m2 = (modelo[p].decode("utf-8") for p in ("xl/worksheets/sheet1.xml", "xl/worksheets/sheet2.xml"))
        for n in (0, 1, 9, 48, 93, 230, 500):
            for m in (0, 1, 700):
                with self.subTest(n=n, m=m):
                    destino = self.destino(f"x3_{n}_{m}.xlsx")
                    xlsx.gravar_modelo(MODELO, destino, [linha_jornada(i) for i in range(n)],
                                       [linha_ncm(i) for i in range(m)])
                    self.conferir_tamanho(destino, modelo, m1, m2, n, m)
        self.assertEqual(sha256(MODELO), self.sha_modelo)

    def conferir_tamanho(self, destino, modelo, m1, m2, n, m):
        u, v = 6 + max(n, 1) - 1, 5 + max(m, 1) - 1
        xlsx.validar_pacote(destino)
        with zipfile.ZipFile(destino) as pacote:
            self.assertIsNone(pacote.testzip())
            self.assertEqual(pacote.namelist()[0], "[Content_Types].xml")
        gravado = partes(destino)
        s1, s2 = (gravado[p].decode("utf-8") for p in ("xl/worksheets/sheet1.xml", "xl/worksheets/sheet2.xml"))

        # partes que mudam; o resto fica byte a byte
        esperadas = set(PARTES_ALTERADAS)
        if n:
            esperadas.add("xl/worksheets/sheet1.xml")
        if m:
            esperadas.add("xl/worksheets/sheet2.xml")
        if n > 1:
            esperadas.add("xl/tables/table1.xml")
        if m > 1:
            esperadas.add("xl/tables/table2.xml")
        self.assertEqual(set(modelo) - set(gravado), {"xl/calcChain.xml"})
        self.assertEqual(set(gravado) - set(modelo), set())
        self.assertEqual({p for p in gravado if gravado[p] != modelo[p]}, esperadas)

        # tabelas
        self.assertIn(f'displayName="Tabela146711" ref="B5:AU{u}"', gravado["xl/tables/table1.xml"].decode())
        self.assertIn(f'displayName="Tabela412" ref="A4:L{v}"', gravado["xl/tables/table2.xml"].decode())
        self.assertIn('<sortState ref="B6:AU153"', gravado["xl/tables/table1.xml"].decode())
        self.assertNotIn("<autoFilter", gravado["xl/tables/table1.xml"].decode())

        # validações, seleção e dimensão
        for coluna in xlsx.VALIDACOES_JORNADA:
            self.assertIn(f'sqref="{coluna}6:{coluna}{u}"' if u > 6 else f'sqref="{coluna}6"', s1)
        self.assertIn(f'sqref="AE1:AE5 AE{u + 1}:AE1048576"', s1)
        for coluna in xlsx.VALIDACOES_NCM:
            self.assertIn(f'sqref="{coluna}5:{coluna}{v}"' if v > 5 else f'sqref="{coluna}5"', s2)
        self.assertEqual(s1.count('xr:uid="{'), m1.count('xr:uid="{'))
        self.assertIn('<dataValidations xWindow="299" yWindow="454" count="23">', s1)
        self.assertIn('<selection activeCell="B6" sqref="B6:AI6"/>', s1)
        self.assertIn('<selection activeCell="G5" sqref="G5:I5"/>', s2)
        self.assertIn(f'<dimension ref="B3:AU{max(425, u)}"/>', s1)
        self.assertIn(f'<dimension ref="A1:M{max(603, v)}"/>', s2)

        # calcChain, recálculo e autoria
        self.assertNotIn("calcChain", gravado["xl/_rels/workbook.xml.rels"].decode())
        self.assertNotIn("calcChain", gravado["[Content_Types].xml"].decode())
        self.assertIn('<calcPr calcId="191029" fullCalcOnLoad="1"/>', gravado["xl/workbook.xml"].decode())
        self.assertIn('activeTab="3"', gravado["xl/workbook.xml"].decode())
        core = gravado["docProps/core.xml"].decode()
        self.assertIn("<dc:creator>motor/gerar.py</dc:creator>", core)
        self.assertIn("<cp:lastModifiedBy>motor/gerar.py</cp:lastModifiedBy>", core)
        self.assertIn("2025-07-02T13:15:47Z", core)

        # armadilhas das linhas antigas
        ponto = '<c r="AU14" s="3" t="s"><v>418</v></c>'
        self.assertEqual(ponto in s1, n < 9)
        self.assertEqual('<row r="98" ht="143.25" customHeight="1"/>' in s1, n < 93)
        for numero in range(46, 54):
            linha = linha_xml(s1, numero)
            if n >= 48:
                self.assertNotIn('s="40"', linha)
                self.assertNotRegex(linha, r' s="[34]"')
            elif n < 41:
                self.assertEqual(linha, linha_xml(m1, numero))

        # linhas: novas sem atributos herdados; as de fora ficam como no modelo
        if n == 0:
            self.assertEqual(s1, m1)
        for numero in range(6, u + 1 if n else 6):
            self.assertTrue(linha_xml(s1, numero).startswith(f'<row r="{numero}"><c r="B{numero}" s="31"'))
        numeros = [int(r) for r in re.findall(r'<row r="(\d+)"', m1) if int(r) > u]
        for numero in numeros:
            self.assertEqual(linha_xml(s1, numero), linha_xml(m1, numero))
        if m == 0:
            self.assertEqual(s2, m2)
        for numero in range(5, 604):
            self.assertIn(f'<c r="M{numero}" s="5"/></row>', linha_xml(s2, numero))
        if m:
            self.assertEqual(linha_xml(s2, 5)[:16], '<row r="5"><c r=')

    def test_x4_releitura_com_planilha(self):
        jornada = [linha_jornada(i) for i in range(12)]
        jornada[3]["G"] = " começa e termina com espaço "
        jornada[4]["G"] = "_x000D_ literal & <tag> \x0b\r\n fim"
        jornada[5]["J"] = Decimal(0)
        jornada[6]["AO"] = Decimal(0)
        jornada[6]["AG"] = None
        ncm = [linha_ncm(i) for i in range(3)]
        destino = self.destino("x4.xlsx")
        xlsx.gravar_modelo(MODELO, destino, jornada, ncm)
        lida = planilha.montar_saidas(destino)
        base = planilha.montar_saidas(MODELO)

        for nome, registros, primeira in (("jornada.json", jornada, 6), ("regras_ncm.json", ncm, 5)):
            saida = lida[nome]
            self.assertEqual(saida["total_registros"], len(registros))
            self.assertEqual(saida["linhas_vazias"], [])
            for i, registro in enumerate(registros):
                colunas = saida["registros"][i]["colunas"]
                self.assertEqual(saida["registros"][i]["linha"], primeira + i)
                for letra, celula in colunas.items():
                    esperado = registro.get(letra)
                    if letra in ("AN", "AO") and nome == "jornada.json":
                        n = primeira + i
                        self.assertEqual(celula["formula"], xlsx.FORMULAS[letra](n))
                        if isinstance(esperado, Decimal):
                            self.assertEqual((celula["tipo"], celula["bruto"]), ("numero", xlsx.lexema(esperado)))
                        else:
                            self.assertEqual((celula["tipo"], celula["valor"]), ("texto", esperado or ""))
                    elif esperado is None:
                        self.assertIsNone(celula["valor"], letra)
                        self.assertNotIn("tipo", celula)
                    elif isinstance(esperado, str):
                        self.assertEqual((celula["tipo"], celula["valor"]), ("texto", esperado), letra)
                    else:
                        self.assertEqual((celula["tipo"], celula["bruto"]), ("numero", xlsx.lexema(esperado)))

        for nome in ("listas.json", "csts.json", "iss.json"):
            self.assertEqual(lida[nome], base[nome], nome)

        permitidas = {"arquivo", "dimensao", "primeira_linha_com_valor", "ultima_linha_com_valor",
                      "formulas_por_coluna", "total_formulas", "ultima_linha_dados", "total_registros",
                      "linhas_vazias", "celulas_avulsas", "intervalo", "celulas_por_coluna", "formulas",
                      "preenchidas", "tipos", "mistura_formula_e_valor", "listas"}
        diferencas = list(diferencas_de(base["layout.json"], lida["layout.json"]))
        self.assertTrue(diferencas)
        for caminho in diferencas:
            chaves = [c for c in caminho if isinstance(c, str)]
            self.assertTrue(set(chaves) & permitidas, caminho)
            if caminho[0] == "abas":
                self.assertIn(base["layout.json"]["abas"][caminho[1]]["papel"], ("jornada", "regras_ncm"), caminho)
            if "intervalo" in chaves:
                self.assertIn(caminho[2], ("tabelas", "validacoes"), caminho)
        self.assertEqual(xlsx.diferencas_de_layout(base["layout.json"], lida["layout.json"]), [])

    def test_x1_ida_e_volta_de_texto(self):
        textos = ["00", "  espaços nas pontas  ", "a & b < c > d", "x\x0by", "linha\rcom\r\nCR",
                  "_x000D_", "_x005F_ e _xABCD_", "\t tab", "ação"]
        jornada = [dict(linha_jornada(i), G=t, AN=t) for i, t in enumerate(textos)]
        destino = self.destino("x1.xlsx")
        xlsx.gravar_modelo(MODELO, destino, jornada, [])
        registros = planilha.montar_saidas(destino)["jornada.json"]["registros"]
        self.assertEqual([r["colunas"]["G"]["valor"] for r in registros], textos)
        self.assertEqual([r["colunas"]["AN"]["valor"] for r in registros], textos)

    def test_x5_formulas_e_cache(self):
        csts = planilha.montar_saidas(MODELO)["csts.json"]
        self.assertEqual(xlsx.cache_an(csts, "00", "ICMS"), "Tributada Integralmente")
        self.assertEqual(xlsx.cache_an(csts, "00", "icms"), "Tributada Integralmente")
        self.assertEqual(xlsx.cache_an(csts, None, "ICMS"), "")
        self.assertEqual(xlsx.cache_an(csts, "ZZ", "ICMS"), "")
        self.assertEqual(xlsx.cache_ao("1-Tributado"), "1-Tributado")
        self.assertEqual(xlsx.cache_ao(None), Decimal(0))

        jornada = [linha_jornada(0), linha_jornada(1)]
        jornada[1].update(AM="00", H="ICMS", AG=None)
        jornada[1]["AN"] = xlsx.cache_an(csts, jornada[1]["AM"], jornada[1]["H"])
        jornada[1]["AO"] = xlsx.cache_ao(jornada[1]["AG"])
        destino = self.destino("x5.xlsx")
        xlsx.gravar_modelo(MODELO, destino, jornada, [])
        s1 = texto(destino, "xl/worksheets/sheet1.xml")
        self.assertIn('<c r="AN7" s="46" t="str"><f>_xlfn.IFNA(VLOOKUP(CONCATENATE(AM7,H7),csts!C:D,2,0),'
                      '_xlfn.IFNA(VLOOKUP(CONCATENATE(AM7,H7," SIMPLES"),csts!C:D,2,0),""))</f>'
                      '<v>Tributada Integralmente</v></c>', s1)
        self.assertIn('<c r="AO7" s="34"><f>Tabela146711[[#This Row],[* Livro (Incidência)]]</f><v>0</v></c>', s1)
        self.assertIn('<c r="AO6" s="34" t="str"><f>Tabela146711[[#This Row],[* Livro (Incidência)]]</f>'
                      '<v>1-Tributado</v></c>', s1)
        self.assertIn('<c r="AN6" s="46" t="str"><f>', s1)
        self.assertIn("CONCATENATE(AM6,H6)", s1)
        tabela = texto(destino, "xl/tables/table1.xml")
        self.assertIn("<calculatedColumnFormula>_xlfn.IFNA(VLOOKUP(CONCATENATE(AM6,H6)", tabela)

    def test_x6_deterministico(self):
        jornada = [linha_jornada(i) for i in range(30)]
        ncm = [linha_ncm(i) for i in range(20)]
        primeiro, segundo = self.destino("x6a.xlsx"), self.destino("x6b.xlsx")
        xlsx.gravar_modelo(MODELO, primeiro, jornada, ncm, nome_cliente="Teste")
        xlsx.gravar_modelo(MODELO, segundo, jornada, ncm, nome_cliente="Teste")
        with open(primeiro, "rb") as a, open(segundo, "rb") as b:
            self.assertEqual(a.read(), b.read())
        xlsx.gravar_modelo(MODELO, primeiro, jornada, ncm, nome_cliente="Teste")
        self.assertEqual(sha256(primeiro), sha256(segundo))
        self.assertEqual(sha256(MODELO), self.sha_modelo)

    def test_permissao_do_arquivo_segue_a_umask(self):
        destino = self.destino("permissao.xlsx")
        mascara = os.umask(0o022)
        try:
            xlsx.gravar_modelo(MODELO, destino, [linha_jornada(0)], [])
        finally:
            os.umask(mascara)
        self.assertEqual(os.stat(destino).st_mode & 0o777, 0o644)

    def test_x7_renomear_aba(self):
        destino = self.destino("x7.xlsx")
        xlsx.gravar_modelo(MODELO, destino, [linha_jornada(0)], [], nome_cliente="Cia A&B")
        wb = texto(destino, "xl/workbook.xml")
        self.assertIn('<sheet name="Cia A&amp;B - Jornada Unificada" sheetId="53" r:id="rId1"/>', wb)
        self.assertNotIn("(Cliente)", wb)
        app = texto(destino, "docProps/app.xml")
        self.assertIn("<TitlesOfParts><vt:vector size=\"5\" baseType=\"lpstr\">"
                      "<vt:lpstr>Cia A&amp;B - Jornada Unificada</vt:lpstr>", app)
        self.assertIn("<vt:lpstr>Worksheets</vt:lpstr>", app)
        lida = planilha.montar_saidas(destino)
        self.assertEqual(lida["layout.json"]["papeis"]["jornada"], "Cia A&B - Jornada Unificada")
        self.assertEqual(lida["jornada.json"]["total_registros"], 1)

        self.assertEqual(xlsx.nome_da_aba("A" * 11), "A" * 11 + " - Jornada Unificada")
        recusados = ("A" * 12, "Cia/Filial", "Cia:1", "Cia*", "Cia?", "[Cia]", "Cia\\X", "'Cia", "", "  ", "C\x0b",
                     "A_x0041_B")
        for nome in recusados:
            with self.subTest(nome=nome):
                with self.assertRaises(ValueError):
                    xlsx.nome_da_aba(nome)
                recusado = self.destino("recusado.xlsx")
                with self.assertRaises(ValueError):
                    xlsx.gravar_modelo(MODELO, recusado, [linha_jornada(0)], [], nome_cliente=nome)
                self.assertFalse(os.path.exists(recusado))
        self.assertEqual(len("A" * 12 + xlsx.SUFIXO_ABA), 32)

    def test_autor_configuravel_e_sem_nome_de_pessoa(self):
        destino = self.destino("autor.xlsx")
        xlsx.gravar_modelo(MODELO, destino, [], [], autor="outro autor")
        core = texto(destino, "docProps/core.xml")
        self.assertEqual(re.findall(r"<dc:creator>([^<]*)</dc:creator>", core), ["outro autor"])
        self.assertEqual(re.findall(r"<cp:lastModifiedBy>([^<]*)</cp:lastModifiedBy>", core), ["outro autor"])

    def test_recusa_dados_invalidos(self):
        destino = self.destino("invalido.xlsx")
        for jornada in ([{"ZZ": "x"}], [{"A": "x"}], [{"F": 0.18}], [{"F": True}]):
            with self.subTest(jornada=jornada), self.assertRaises((ValueError, TypeError)):
                xlsx.gravar_modelo(MODELO, destino, jornada, [])
        with self.assertRaises(ValueError):
            xlsx.gravar_modelo(MODELO, destino, [], [{"M": "x"}])
        self.assertFalse(os.path.exists(destino))
        self.assertEqual([f for f in os.listdir(self.pasta.name) if f.endswith(".tmp")], [])

    def test_ida_e_volta_de_sublinhado_compartilhado(self):
        textos = ["_x0041_x0042_", "_x0041\x01", "__x0041__", "_x0041_\x0b_x0042_"]
        destino = self.destino("sublinhado.xlsx")
        xlsx.gravar_modelo(MODELO, destino, [dict(linha_jornada(i), N=t, AN=t) for i, t in enumerate(textos)], [])
        registros = planilha.montar_saidas(destino)["jornada.json"]["registros"]
        self.assertEqual([r["colunas"]["N"]["valor"] for r in registros], textos)
        self.assertEqual([r["colunas"]["AN"]["valor"] for r in registros], textos)

    def test_recusa_texto_acima_do_limite_da_celula(self):
        destino = self.destino("longo.xlsx")
        casos = (([dict(linha_jornada(0), G="D" * 32768)], []), ([], [dict(linha_ncm(0), D="N" * 32768)]),
                 ([dict(linha_jornada(0), AU="PRODUTOS: " + "\U0001F600" * 16380)], []))
        for jornada, ncm in casos:
            with self.subTest(jornada=bool(jornada)), self.assertRaises(ValueError):
                xlsx.gravar_modelo(MODELO, destino, jornada, ncm)
        self.assertFalse(os.path.exists(destino))

    def test_conferencia_acusa_layout_alterado_no_arquivo_gravado(self):
        destino = self.destino("layout.xlsx")
        jornada = [linha_jornada(0), linha_jornada(1)]
        xlsx.gravar_modelo(MODELO, destino, jornada, [])
        layout = xlsx._layout(MODELO)[0]
        xlsx.conferir_gravacao(destino, layout, jornada, [])
        layout["abas"][0]["mesclas"] = []
        with self.assertRaises(xlsx.ErroGravacao):
            xlsx.conferir_gravacao(destino, layout, jornada, [])

    def test_modelo_alterado_durante_a_gravacao(self):
        copia = self.destino("modelo_mutavel.xlsx")
        shutil.copyfile(MODELO, copia)
        original = xlsx.gravar_pacote

        def gravar_e_alterar(*args, **kwargs):
            original(*args, **kwargs)
            with open(copia, "ab") as arquivo:
                arquivo.write(b"x")
        xlsx.gravar_pacote = gravar_e_alterar
        try:
            with self.assertRaises(xlsx.ErroModelo):
                xlsx.gravar_modelo(copia, self.destino("mutavel.xlsx"), [linha_jornada(0)], [])
        finally:
            xlsx.gravar_pacote = original

    def test_recusa_destino_igual_ao_modelo(self):
        copia = self.destino("copia_do_modelo.xlsx")
        shutil.copyfile(MODELO, copia)
        antes = sha256(copia)
        with self.assertRaises(ValueError):
            xlsx.gravar_modelo(copia, copia, [linha_jornada(0)], [])
        self.assertEqual(sha256(copia), antes)

    def test_conferencia_acusa_celula_gravada_errada(self):
        original = xlsx.celula_texto
        destino = self.destino("defeito.xlsx")
        try:
            xlsx.celula_texto = lambda ref, s, txt: original(ref, s, txt.strip() + "!")
            with self.assertRaises(xlsx.ErroGravacao):
                xlsx.gravar_modelo(MODELO, destino, [linha_jornada(0)], [])
        finally:
            xlsx.celula_texto = original
        self.assertFalse(os.path.exists(destino))
        self.assertEqual([f for f in os.listdir(self.pasta.name) if f.endswith(".tmp")], [])

    def test_conferencia_acusa_layout_fora_do_permitido(self):
        base = planilha.montar_saidas(MODELO)["layout.json"]
        alterado = planilha.montar_saidas(MODELO)["layout.json"]
        alterado["abas"][3]["dimensao"] = "A1:Z9"
        alterado["abas"][0]["mesclas"] = []
        alterado["abas"][0]["tabelas"][0]["nome"] = "Outra"
        self.assertEqual(sorted(xlsx.diferencas_de_layout(base, alterado)),
                         ["abas.0.mesclas", "abas.0.tabelas.0.nome", "abas.3.dimensao"])
        alterado = planilha.montar_saidas(MODELO)["layout.json"]
        alterado["abas"][0]["nome"] = "X - Jornada Unificada"
        self.assertEqual(xlsx.diferencas_de_layout(base, alterado), ["abas.0.nome"])
        self.assertEqual(xlsx.diferencas_de_layout(base, alterado, renomeada=True), [])


def diferencas_de(a, b, caminho=()):
    """Caminhos das folhas em que dois JSON diferem (implementação própria do teste)."""
    if isinstance(a, dict) and isinstance(b, dict):
        for chave in sorted(set(a) | set(b)):
            yield from diferencas_de(a.get(chave), b.get(chave), caminho + (chave,))
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            yield from diferencas_de(x, y, caminho + (i,))
    elif a != b:
        yield caminho


if __name__ == "__main__":
    unittest.main(verbosity=1)

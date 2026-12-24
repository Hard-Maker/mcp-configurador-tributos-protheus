#!/usr/bin/env python3
"""Testes da planilha de cenários de testes (motor/cenarios.py).

Como rodar, a partir da raiz do repositório:

    python3 -I motor/testes/test_cenarios.py

Usam o modelo de docs/ (sem dado de cliente), só para leitura, e gravam em diretório temporário.
Empresas, pessoas, chaves e textos são fictícios.
"""

import contextlib
import hashlib
import io
import json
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

import cenarios  # noqa: E402
import planilha  # noqa: E402

MODELO = cenarios.MODELO_PADRAO
CHAVE_A = "35" + "0" * 40 + "01"
CHAVE_B = "42" + "0" * 40 + "02"


def projeto(**troca):
    dados = {
        "projeto": "Alfa e Beta",
        "consultoria": "Consultoria X",
        "responsavel_cliente": "Alfa",
        "empresas": ["Alfa", "Beta"],
        "filiais": ["Alfa SP", "Beta SC"],
        "pessoas": ["Ana", "Bruno", "Carla"],
        "pasta_xmls": "xmls dos testes",
        "fora_do_escopo": "Inclui as regras de IBS/CBS.",
        "cenarios": [
            {"empresa": "Alfa", "filial": "Alfa SP (00.000.000/0001-91)", "cenario": "5102 - Venda interna",
             "como_incluir": "Tipo do pedido: N (normal)\nCliente: 00.000.000/0002-72 (SP, contribuinte)",
             "resultado_esperado": "ICMS CST 00: alíquota da regra por NCM", "chave": CHAVE_A,
             "responsavel": "Consultoria X"},
            {"empresa": "Beta", "filial": "Beta SC (00.000.000/0003-53)", "cenario": "Faturamento & transmissão <teste>",
             "como_incluir": "Faturar os pedidos aprovados.", "resultado_esperado": "NF autorizada.",
             "responsavel": "Alfa", "observacoes": "Depende do Fiscal."},
        ],
    }
    dados.update(troca)
    return dados


def sha256(caminho):
    with open(caminho, "rb") as arquivo:
        return hashlib.sha256(arquivo.read()).hexdigest()


class Base(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.mkdtemp(prefix="cenarios-")
        self.hash_modelo = sha256(MODELO)

    def tearDown(self):
        shutil.rmtree(self.pasta, ignore_errors=True)
        self.assertEqual(sha256(MODELO), self.hash_modelo, "o modelo não pode ser alterado")

    def json(self, dados, nome="cenarios.json"):
        caminho = os.path.join(self.pasta, nome)
        with open(caminho, "w", encoding="utf-8") as arq:
            json.dump(dados, arq, ensure_ascii=False)
        return caminho

    def rodar(self, *args):
        saida, erro = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
            codigo = cenarios.main(list(args))
        return codigo, saida.getvalue(), erro.getvalue()


class TestModelo(Base):
    def test_modelo_sem_dado_de_cliente_e_com_marcadores(self):
        with zipfile.ZipFile(MODELO) as pacote:
            textos = {n: pacote.read(n).decode("utf-8", "replace") for n in pacote.namelist() if n.endswith(".xml")}
            self.assertFalse([n for n in pacote.namelist() if n.startswith(("xl/media/", "xl/drawings/", "xl/richData/"))],
                             "o modelo não pode levar imagens")
        tudo = "\n".join(textos.values())
        for marcador in ("{PROJETO}", "{CONSULTORIA}", "{CLIENTE}", "{FILIAIS}", "{PASTA_XMLS}", "{FORA_DO_ESCOPO}",
                         "{LISTA_CLIENTES}", "{LISTA_RESPONSAVEIS}", "{LISTA_PESSOAS}"):
            self.assertIn(marcador, tudo)
        self.assertNotRegex(tudo, r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", "CNPJ no modelo")
        self.assertNotRegex(tudo, r"\d{44}", "chave de NF-e no modelo")
        self.assertNotIn("calcChain", tudo)


class TestGerar(Base):
    def test_grava_e_confere(self):
        saida = os.path.join(self.pasta, "saida", "Cenarios.xlsx")
        codigo, texto, erro = self.rodar("gerar", self.json(projeto()), saida)
        self.assertEqual(codigo, 0, erro)
        self.assertIn("Cenários: 2", texto)
        self.assertIn("Sem NF de referência: CT-002", texto)
        pasta = planilha.ler_pasta(saida)
        abas = {a["nome"]: a for a in pasta["abas"]}
        self.assertEqual(sorted(abas), sorted(cenarios.ABAS))
        linhas = abas["Cenários de testes"]["linhas"]
        valor = lambda ref: (linhas.get(int(ref[1:]), {}).get(ref[0]) or {}).get("valor")
        self.assertEqual(valor("A5"), "CT-001")
        self.assertEqual(valor("G5"), CHAVE_A)
        self.assertEqual(valor("L5"), "Não iniciado")
        self.assertEqual(valor("D6"), "Faturamento & transmissão <teste>")
        self.assertEqual(valor("N6"), "Depende do Fiscal.")
        self.assertIsNone(valor("A7"))
        self.assertIn("Alfa e Beta", valor("A1"))
        validacoes = {v["intervalo"]: v.get("formula1") for v in abas["Cenários de testes"]["validacoes"]}
        self.assertEqual(validacoes.get("B5:B400"), '"Alfa,Beta"')
        self.assertEqual(validacoes.get("H5:H400"), '"Consultoria X,Alfa"')
        self.assertEqual(validacoes.get("I5:I400"), '"Ana,Bruno,Carla"')
        painel = abas["Painel de Gestão"]["linhas"]
        rotulos = [c["A"]["valor"] for _, c in sorted(painel.items()) if "A" in c]
        for nome in ("Alfa", "Beta", "Consultoria X", "Ana", "Carla", "Por pessoa (Quem?)"):
            self.assertIn(nome, rotulos)
        formulas = [c["formula"] for l in painel.values() for c in l.values() if c.get("formula")]
        self.assertEqual(len(formulas), 8 + 8 * (2 + 2 + 3))
        self.assertTrue(all("$400" in f or "SUM(" in f or "IF(H" in f or "IF(B5" in f for f in formulas))
        orientacao = "\n".join(c["valor"] for l in abas["Orientação"]["linhas"].values() for c in l.values()
                               if isinstance(c.get("valor"), str))
        self.assertIn("Alfa SP ou Beta SC", orientacao)
        self.assertIn("xmls dos testes", orientacao)
        self.assertIn("Inclui as regras de IBS/CBS.", orientacao)
        with zipfile.ZipFile(saida) as pacote:
            self.assertNotIn("xl/calcChain.xml", pacote.namelist())
            self.assertIn('fullCalcOnLoad="1"', pacote.read("xl/workbook.xml").decode("utf-8"))

    def test_mesma_entrada_mesmos_bytes(self):
        entrada = self.json(projeto())
        a, b = os.path.join(self.pasta, "a.xlsx"), os.path.join(self.pasta, "b.xlsx")
        self.assertEqual(self.rodar("gerar", entrada, a)[0], 0)
        self.assertEqual(self.rodar("gerar", entrada, b)[0], 0)
        self.assertEqual(sha256(a), sha256(b))

    def test_sem_pessoas_nao_monta_a_secao(self):
        saida = os.path.join(self.pasta, "s.xlsx")
        self.assertEqual(self.rodar("gerar", self.json(projeto(pessoas=[])), saida)[0], 0)
        painel = {a["nome"]: a for a in planilha.ler_pasta(saida)["abas"]}["Painel de Gestão"]["linhas"]
        self.assertNotIn("Por pessoa (Quem?)", [c["A"]["valor"] for c in painel.values() if "A" in c])

    def test_nao_sobrescreve_sem_substituir(self):
        saida = os.path.join(self.pasta, "s.xlsx")
        entrada = self.json(projeto())
        self.assertEqual(self.rodar("gerar", entrada, saida)[0], 0)
        codigo, _, erro = self.rodar("gerar", entrada, saida)
        self.assertEqual(codigo, cenarios.CODIGO_USO)
        self.assertIn("--substituir", erro)
        self.assertEqual(self.rodar("gerar", entrada, saida, "--substituir")[0], 0)

    def test_entradas_invalidas(self):
        casos = {
            "responsável": projeto(cenarios=[dict(projeto()["cenarios"][0], responsavel="Outro")]),
            "empresa fora": projeto(cenarios=[dict(projeto()["cenarios"][0], empresa="Gama")]),
            "chave": projeto(cenarios=[dict(projeto()["cenarios"][0], chave="123")]),
            "id repetido": projeto(cenarios=[dict(projeto()["cenarios"][0], id="CT-9"),
                                             dict(projeto()["cenarios"][1], id="CT-9")]),
            "vírgula": projeto(pessoas=["Ana, Bia"]),
            "sem cenários": projeto(cenarios=[]),
            "mesmo responsável": projeto(responsavel_cliente="Consultoria X"),
            "falta campo": projeto(cenarios=[{k: v for k, v in projeto()["cenarios"][0].items() if k != "como_incluir"}]),
            "lista longa": projeto(pessoas=["Pessoa%03d" % n for n in range(40)]),
        }
        for nome, dados in casos.items():
            with self.subTest(caso=nome):
                saida = os.path.join(self.pasta, "x.xlsx")
                codigo, _, erro = self.rodar("gerar", self.json(dados), saida)
                self.assertEqual(codigo, cenarios.CODIGO_USO, erro)
                self.assertFalse(os.path.exists(saida))

    def test_capacidade_do_modelo(self):
        base = projeto()["cenarios"][1]
        muitos = [dict(base) for _ in range(cenarios.ULTIMA_LINHA - cenarios.PRIMEIRA_LINHA + 2)]
        codigo, _, erro = self.rodar("gerar", self.json(projeto(cenarios=muitos)), os.path.join(self.pasta, "x.xlsx"))
        self.assertEqual(codigo, cenarios.CODIGO_USO)
        self.assertIn("comporta", erro)


class TestXmls(Base):
    def test_copia_por_nome_e_por_conteudo(self):
        lote = os.path.join(self.pasta, "lote.zip")
        with zipfile.ZipFile(lote, "w") as pacote:
            pacote.writestr("saida/%s-nfe.xml" % CHAVE_A, "<nfeProc>A</nfeProc>")
            pacote.writestr("saida/nota-sem-chave-no-nome.xml", '<nfeProc><infNFe Id="NFe%s"/></nfeProc>' % CHAVE_B)
            pacote.writestr("../fora.xml", "<x/>")
        dados = projeto()
        dados["cenarios"][1]["chave"] = CHAVE_B
        dados["cenarios"].append(dict(dados["cenarios"][0], chave="11" + "9" * 42))
        destino = os.path.join(self.pasta, "xmls")
        codigo, texto, erro = self.rodar("xmls", self.json(dados), lote, destino)
        self.assertEqual(codigo, 0, erro)
        self.assertIn("XMLs copiados: 2", texto)
        self.assertIn("Não encontrados no lote", texto)
        self.assertEqual(sorted(os.listdir(destino)), sorted([CHAVE_A + ".xml", CHAVE_B + ".xml", "indice.csv"]))
        with open(os.path.join(destino, "indice.csv"), encoding="utf-8-sig") as arq:
            indice = arq.read()
        self.assertIn("CT-001", indice)
        self.assertIn("não encontrado no lote", indice)
        self.assertFalse(os.path.exists(os.path.join(self.pasta, "fora.xml")))


class TestReferencias(Base):
    def test_agrupa_e_esconde_cpf(self):
        execucao = os.path.join(self.pasta, "exec")
        os.makedirs(execucao)
        itens = [
            {"chave": CHAVE_A, "data": "2026-01-10", "grupo": "PROPRIA_SAIDA", "CFOP": "6949", "uf_origem": "SP",
             "uf_destino": "RS", "dest": {"CPF": "00000000191", "UF": "RS", "indIEDest": "9"}, "NCM": "95030099",
             "cProd": "P1", "ICMS": {"grupo": "ICMS40", "CST": "41", "orig": "1"}, "ref": "Z0001 / 1"},
            {"chave": CHAVE_B, "data": "2026-02-10", "grupo": "PROPRIA_SAIDA", "CFOP": "6949", "uf_origem": "SP",
             "uf_destino": "RS", "dest": {"CPF": "00000000272", "UF": "RS", "indIEDest": "9"}, "NCM": "95030099",
             "cProd": "P1", "ICMS": {"grupo": "ICMS40", "CST": "41", "orig": "1"}, "ref": "Z0002 / 1"},
        ]
        with open(os.path.join(execucao, "itens.jsonl"), "w", encoding="utf-8") as arq:
            arq.write("\n".join(json.dumps(i) for i in itens) + "\n")
        saida = os.path.join(self.pasta, "ref.json")
        codigo, _, erro = self.rodar("referencias", execucao, saida)
        self.assertEqual(codigo, 0, erro)
        with open(saida, encoding="utf-8") as arq:
            texto = arq.read()
        resultado = json.loads(texto)
        self.assertEqual(resultado["grupos"], 1)
        grupo = resultado["referencias"][0]
        self.assertEqual((grupo["documentos"], grupo["itens"]), (2, 2))
        self.assertEqual(grupo["exemplo"]["chave"], CHAVE_B)
        self.assertEqual(grupo["exemplo"]["destinatario"]["documento"], "pessoa física")
        self.assertEqual(grupo["exemplo"]["emitente"], {"documento": "sem emitente", "UF": None})
        self.assertNotIn("00000000191", texto)
        self.assertNotIn("00000000272", texto)

    def test_cst_superado(self):
        def nota(chave, data, cst, cliente="11111111000191", produto="P1"):
            return {"chave": chave, "data": data, "grupo": "PROPRIA_SAIDA", "CFOP": "6102", "uf_origem": "SP", "uf_destino": "RJ",
                    "dest": {"CNPJ": cliente, "UF": "RJ", "indIEDest": "1"}, "NCM": "95030099", "cProd": produto,
                    "ICMS": {"grupo": "ICMS", "CST": cst, "orig": "1"}}
        itens = [nota("A1", "2026-01-10", "20"), nota("A2", "2026-03-10", "00"), nota("A3", "2026-04-10", "00"),
                 nota("B1", "2026-01-10", "20", cliente="22222222000191"),                 # outro cliente: não é troca
                 nota("C1", "2026-02-01", "00", produto="P2"), nota("C2", "2026-03-01", "20", produto="P2"),
                 nota("C3", "2026-04-01", "00", produto="P2")]                             # os dois períodos se cruzam
        with open(os.path.join(self.pasta, "itens.jsonl"), "w", encoding="utf-8") as arq:
            arq.write("\n".join(json.dumps(i) for i in itens) + "\n")
        saida = os.path.join(self.pasta, "ref.json")
        codigo, texto, erro = self.rodar("referencias", self.pasta, saida)
        self.assertEqual(codigo, 0, erro)
        self.assertIn("CST que mudou no tempo", texto)
        with open(saida, encoding="utf-8") as arq:
            (grupo,) = json.load(arq)["referencias"]
        a, b = grupo["cst_superados"]
        self.assertEqual((a["cProd"], a["cst"], a["superado_por"], a["ultima_data"], a["atual_desde"], a["convivem"], a["chave_atual"]),
                         ("P1", "20", ["00"], "2026-01-10", "2026-03-10", False, "A3"))
        self.assertEqual((b["cProd"], b["cst"], b["convivem"]), ("P2", "20", True))

    def test_pasta_sem_itens(self):
        codigo, _, erro = self.rodar("referencias", self.pasta, os.path.join(self.pasta, "r.json"))
        self.assertEqual(codigo, cenarios.CODIGO_USO)
        self.assertIn("itens.jsonl", erro)


class TestRegras(Base):
    def test_tons_de_vermelho(self):
        for rgb in ("FFFFD1D1", "FFFFBDBD", "FFFFC1C1", "FFFFB3B3", "FFFF0000"):
            self.assertTrue(cenarios._avermelhado(cenarios._rgb(_Cor(rgb=rgb)), True), rgb)
        for rgb in ("FFFFFF00", "FFFFFFFF", "FFD9D9D9", "FFFFF2CC", "FF1F3864", "FFFCE4D6"):
            self.assertFalse(cenarios._avermelhado(cenarios._rgb(_Cor(rgb=rgb)), True), rgb)
        self.assertTrue(cenarios._avermelhado(cenarios._rgb(_Cor(rgb="FFC00000")), False))
        self.assertTrue(cenarios._avermelhado(cenarios._rgb(_Cor(indexed="10")), False))

    def test_estilos_vermelhos(self):
        estilos = ('<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                   '<fonts count="2"><font/><font><color rgb="FFFF0000"/></font></fonts>'
                   '<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
                   '<fill><patternFill patternType="solid"><fgColor rgb="FFFFD1D1"/></patternFill></fill></fills>'
                   '<cellXfs count="3"><xf fillId="0" fontId="0"/><xf fillId="2" fontId="0"/><xf fillId="0" fontId="1"/></cellXfs>'
                   '</styleSheet>')
        caminho = os.path.join(self.pasta, "estilos.xlsx")
        with zipfile.ZipFile(caminho, "w") as pacote:
            pacote.writestr("xl/styles.xml", estilos)
        self.assertEqual(cenarios.estilos_vermelhos(caminho), {1, 2})

    def test_planilha_sem_jornada(self):
        codigo, _, erro = self.rodar("regras", MODELO, os.path.join(self.pasta, "r.json"))
        self.assertEqual(codigo, cenarios.CODIGO_USO)
        self.assertIn("Jornada Unificada", erro)


FILIAL_A, FILIAL_B = "00000000000191", "00000000000353"
CLIENTE_A, FORNECEDOR_A = "11111111000191", "22222222000191"


def referencia(**troca):
    ref = {"tipo": "N", "filial_cnpj": FILIAL_A, "documento": CLIENTE_A, "uf": "RJ", "produto": "P1", "ncm": "95030099",
           "origem": "1", "cfop": "6102", "natureza": "VENDA DE MERCADORIA", "cst": {"ICMS": "00"}, "indIEDest": "1"}
    ref.update(troca)
    return {k: v for k, v in ref.items() if v is not None}


def cenario(ref=None, **troca):
    c = dict(projeto()["cenarios"][0], resultado_esperado="ICMS CST 00: 18%\nIPI CST 50: 6,5%")
    if ref is not None:
        c["referencia"] = ref
    c.update(troca)
    return c


CSVS = {
    "Q00_filiais": "M0_CODIGO;M0_CODFIL;M0_FILIAL;M0_NOMECOM;M0_CGC;M0_ESTENT\n01;00;MATRIZ;ALFA;%s;SP\n01;01;SUL;ALFA;%s;SC\n"
                   % (FILIAL_A, FILIAL_B),
    "Q01_clientes": "A1_FILIAL;A1_COD;A1_LOJA;A1_NOME;A1_CGC;A1_EST;A1_MUN;A1_PESSOA;A1_CONTRIB;A1_GRPTRIB;A1_TABELA;A1_COND;A1_MSBLQL\n"
                    ";000001;01;CLIENTE FINANCEIRO;{0};RJ;RIO;J;1;;001;001;2\n"
                    ";000002;01;CLIENTE COMERCIAL 123.456.789-09;{0};RJ;RIO;J;2;;001;001;2\n"
                    ";000003;01;CLIENTE ANTIGO;{0};RJ;RIO;J;1;;001;001;1\n".format(CLIENTE_A),
    "Q02_clientes_pf": "A1_FILIAL;A1_COD;A1_LOJA;A1_NOME;A1_EST;A1_MUN;A1_CONTRIB;A1_TABELA;A1_COND\n"
                       ";000009;01;FULANO DE TAL;RS;PORTO ALEGRE;2;;\n",
    "Q04_fornecedores": "A2_FILIAL;A2_COD;A2_LOJA;A2_NOME;A2_CGC;A2_EST;A2_MUN;A2_TIPO;A2_GRPTRIB;A2_MSBLQL\n"
                        ";F00001;01;FORNECEDOR UM;%s;MG;BH;J;;2\n" % FORNECEDOR_A,
    "Q05_produtos": "B1_FILIAL;B1_COD;B1_DESC;B1_LOCPAD;B1_POSIPI;B1_ORIGEM;B1_GRTRIB;B1_IPI;B1_TS;B1_MSBLQL\n"
                    ";P1;BRINQUEDO;01;95030099;1;007;6.5;501;2\n;P2;BONECA;01;95030099;1;;0;501;1\n;P3;NACIONAL;01;95030099;0;;0;;2\n",
    "Q06_precos": "DA0_FILIAL;DA0_CODTAB;DA0_DATDE;DA0_DATATE;DA1_CODPRO;DA1_PRCVEN;DA1_ATIVO\n"
                  ";001;20250101;;P1;1234,5;1\n;002;20260101;;P1;99;1\n;002;20260101;;P2;0;1\n",
    "Q07_tes_saida": "F4_FILIAL;F4_CODIGO;F4_TEXTO;F4_CF;F4_ICM;F4_IPI;F4_DUPLIC;F4_ESTOQUE;F4_SITTRIB;F4_MSBLQL\n"
                     ";501;VENDA;5102;S;S;S;S;00;2\n;502;VENDA ISENTA;5102;N;N;S;S;40;2\n;503;VENDA B;5102;S;S;S;S;00;2\n"
                     ";510;REM GARANTIA;5949;N;N;N;S;41;2\n;511;MERC NAO ENTREGUE;5949;N;N;N;S;41;2\n;520;DEV COMPRA;5202;S;S;N;S;00;2\n",
    "Q08_tes_usada": "ORIGEM;FILIAL;TES;CFOP;ITENS;ULTIMO_DOC\nNOTA;00;502;6102;900;1\nNOTA;00;503;6102;12;2\nNOTA;01;501;6102;800;3\n",
    "Q09_cond_pagamento": "E4_FILIAL;E4_CODIGO;E4_DESCRI;E4_COND;E4_MSBLQL\n;001;30 DDL;30;2\n",
    "Q10_nf_origem": "D1_FILIAL;D1_DOC;D1_SERIE;D1_ITEM;D1_DTDIGIT;D1_FORNECE;D1_LOJA;A2_CGC;D1_COD;D1_QUANT;D1_QTDEDEV;D1_VUNIT\n"
                     "00;000300;1;0001;20260301;F00001;01;{0};P1;10;10;5\n00;000200;1;0001;20260201;F00001;01;{0};P1;10;2;5\n"
                     "01;000400;1;0001;20260401;F00001;01;{0};P1;10;0;5\n".format(FORNECEDOR_A),
    "Q12_tes_entrada": "F4_FILIAL;F4_CODIGO;F4_TEXTO;F4_CF;F4_ICM;F4_IPI;F4_DUPLIC;F4_ESTOQUE;F4_SITTRIB;F4_MSBLQL\n"
                       ";001;COMPRA IMPORTADA;1102;S;S;S;S;00;2\n;010;DEV VENDA;1202;S;S;S;S;00;2\n",
    "Q13_nf_saida_origem": "D2_FILIAL;D2_DOC;D2_SERIE;D2_ITEM;D2_EMISSAO;D2_CLIENTE;D2_LOJA;A1_CGC;D2_COD;D2_QUANT;D2_QTDEDEV;D2_PRCVEN;D2_TES;D2_CF\n"
                           "00;000900;1;01;20260501;000001;01;%s;P1;3;1;7,5;503;6102\n" % CLIENTE_A,
    "Q14_entradas_por_produto": "D1_FILIAL;D1_DOC;D1_SERIE;D1_ITEM;D1_DTDIGIT;D1_FORNECE;D1_LOJA;A2_NOME;A2_EST;A2_CGC;D1_COD;D1_QUANT;D1_VUNIT;D1_TES;D1_CF\n"
                                "00;000700;1;0001;20260601;E00001;01;OVERSEAS LTD;EX;;P3;5;2;001;3102\n",
}


# Regras do Configurador (Q17 e Q18), à parte: só os testes do pré-voo as usam.
REGRAS = {
    "Q17_regras": "F2B_FILIAL;F2B_REGRA;F2B_DESC;F2B_TRIB;F2B_STATUS;F2B_VIGINI;F2B_VIGFIM;F2B_PERFOP;F2B_PERFPR;F2B_PEROD;F2B_PERFPA\n"
                  ";R01;ICMS;ICMS;2;20260101;;OP6102;PR1;UF1;PA1\n;R02;IPI;IPI;1;20260101;;OP6102;PR1;UF1;PA1\n"
                  ";R03;PIS;PIS;;20250101;20251231;OP6102;PR1;UF1;PA1\n;R04;ICMS B;ICMS;2;20260101;;OPMISTO;PR1;UF1;PA1\n"
                  ";R05;DIFAL;DIFAL;2;20260101;;OP5102;PR1;UF1;PA1\n",
    "Q18_cfop_do_perfil": "F23_FILIAL;F23_CODIGO;F23_CFOP\n;OP6102;6102\n;OPMISTO;6202\n;OPMISTO;6102\n;OP5102;5102\n",
}


class TestPremissas(Base):
    def test_falta_planilha_e_xml(self):
        codigo, texto, _ = self.rodar("premissas")
        self.assertEqual(codigo, cenarios.CODIGO_PREMISSA)
        self.assertEqual(texto.count("FALTA:"), 2)

    def test_modelo_em_branco_e_pasta_sem_itens(self):
        modelo = os.path.join(cenarios.RAIZ, "docs", "(Cliente) - Mapeamento Configurador de Tributos.xlsx")
        codigo, texto, _ = self.rodar("premissas", "--mapeamento", modelo, "--mapeamento", MODELO, "--execucao", self.pasta)
        self.assertEqual(codigo, cenarios.CODIGO_PREMISSA)
        self.assertIn("em branco", texto)
        self.assertIn("não é uma planilha de mapeamento", texto)
        self.assertIn("sem itens.jsonl", texto)

    def test_atendidas_e_tudo_em_vermelho(self):
        with open(os.path.join(self.pasta, "itens.jsonl"), "w", encoding="utf-8") as arq:
            arq.write('{"chave": "1"}\n')
        original = cenarios.ler_regras
        self.addCleanup(setattr, cenarios, "ler_regras", original)
        cenarios.ler_regras = lambda _: {"total": 3, "vermelhas": 0, "fora_do_vermelho": 3}
        codigo, texto, _ = self.rodar("premissas", "--mapeamento", "a.xlsx", "--execucao", self.pasta)
        self.assertEqual(codigo, 0)
        self.assertIn("nenhuma linha em vermelho", texto)
        self.assertIn("pode gerar", texto)
        cenarios.ler_regras = lambda _: {"total": 3, "vermelhas": 3, "fora_do_vermelho": 0}
        codigo, texto, _ = self.rodar("premissas", "--mapeamento", "a.xlsx", "--execucao", self.pasta)
        self.assertEqual(codigo, cenarios.CODIGO_PREMISSA)
        self.assertIn("todas as regras estão em vermelho", texto)


class TestCampoReferencia(Base):
    def test_invalidos(self):
        casos = {"CPF": referencia(documento="123.456.789-09"), "tipo": referencia(tipo="X"), "CNPJ curto": referencia(documento="123"),
                 "sem cfop": referencia(cfop=None), "campo estranho": referencia(cnpj="1"), "cst": referencia(cst={"ICMS": 0}),
                 "origem": referencia(origem="9"), "uf": referencia(uf="sp")}
        for nome, ref in casos.items():
            with self.subTest(caso=nome):
                saida = os.path.join(self.pasta, "x.sql")
                codigo, _, erro = self.rodar("consultas", self.json(projeto(cenarios=[cenario(ref)])), saida)
                self.assertEqual(codigo, cenarios.CODIGO_USO, erro)
                self.assertIn("cenário 1", erro)
                self.assertFalse(os.path.exists(saida))


class TestConferirNcm(Base):
    CABECALHO = "CIU_FILIAL;CIU_TRIB;CIU_NCM;CIU_UFORI;CIU_UFDEST;CIU_ORIGEM;CIU_ALIQTR;CIU_VIGINI;CIU_VIGFIM\n"

    def planilha(self, *linhas):
        """Planilha de mapeamento fictícia, gravada pelo próprio motor a partir do modelo em branco."""
        p = os.path.join(self.pasta, "mapeamento.xlsx")
        colunas = ("A", "C", "E", "F", "J", "K", "L")
        cenarios.xlsx.gravar_modelo(os.path.join(cenarios.RAIZ, "docs", "(Cliente) - Mapeamento Configurador de Tributos.xlsx"), p, [],
                                    [dict(zip(colunas, ("SAÍDA", ncm, tributo, Decimal(aliquota), uo, ud, orig)))
                                     for tributo, ncm, uo, ud, orig, aliquota in linhas])
        return p

    def comparar(self, csv, linhas, *opcoes):
        caminho, saida = os.path.join(self.pasta, "Q16_regra_ncm.csv"), os.path.join(self.pasta, "ncm.json")
        with open(caminho, "w", encoding="utf-8", newline="") as arq:
            arq.write(self.CABECALHO + csv)
        codigo, texto, erro = self.rodar("conferir-ncm", caminho, self.planilha(*linhas), saida, "--data", "2026-12-24", *opcoes)
        if codigo:
            return codigo, texto, erro
        with open(saida, encoding="utf-8") as arq:
            return codigo, texto, json.load(arq)

    def test_falta_sobra_e_diferente(self):
        linhas = [("ICMS", "95030099", "SP", "SP", "1", "18"), ("ICMS", "95030099", "SP", "RJ", "1", "4"),
                  ("ICMS", "95030010", "SP", "SP", "0", "18"), ("ICMS", "01012100", "SP", "SP", "0", "7"),
                  ("IPI", "95030099", "SP", "SP", "1", "6.5"), ("ICMS", "95030099", "SP", "MG", "1", "4"),
                  ("ICMS", "95030099", "SP", "MG", "1", "12")]
        csv = (";ICMS;95030099;SP;SP;1;18;20260101;\n;ICMS;95030099;SP;RJ;1;12,00;20260101;\n"
               ";ICMS;95030099;SP;RJ;1;4;20250101;20251231\n;ICMS;95030010;SP;RJ;0;12;20260101;\n"
               ";ICMS;95030099;SP;MG;1;4;;\n;IPI;95030099;**;**;*;6.5;20260101;\n")
        codigo, texto, r = self.comparar(csv, linhas)
        self.assertEqual(codigo, 0, r)
        self.assertEqual(r["iguais"], 2)                                   # o curinga do IPI cobre a linha
        self.assertEqual([(d["uf_destino"], d["na_planilha"], d["no_cadastro"]) for d in r["diferente"]], [("RJ", ["4"], ["12"])])
        self.assertEqual([(f["ncm"], f["ncm_sem_registro"]) for f in r["falta"]], [("01012100", True), ("95030010", False)])
        self.assertEqual([(s["ncm"], s["uf_destino"], s["aliquota"]) for s in r["sobra"]], [("95030010", "RJ", "12")])
        self.assertEqual([c["na_planilha"] for c in r["conflito_na_planilha"]], [["4", "12"]])
        self.assertEqual(r["fora_da_vigencia"], 1)
        self.assertIn("aceita uma só", texto)

    def test_filial_e_entradas_invalidas(self):
        linha = [("ICMS", "95030099", "SP", "SP", "1", "18")]
        csv = "00;ICMS;95030099;SP;SP;1;18;;\n01;ICMS;95030099;SP;SP;1;12;;\n"
        codigo, _, erro = self.comparar(csv, linha)
        self.assertEqual(codigo, cenarios.CODIGO_USO)
        self.assertIn("--filial", erro)
        self.assertEqual(self.comparar(csv, linha, "--filial", "01")[2]["diferente"][0]["no_cadastro"], ["12"])
        self.assertEqual(self.comparar(csv, linha, "--data", "24/12/2026")[0], cenarios.CODIGO_USO)

    def test_ncms_da_planilha_entram_na_q16(self):
        saida = os.path.join(self.pasta, "c.sql")
        codigo, _, erro = self.rodar("consultas", self.json(projeto(cenarios=[cenario(referencia())])), saida, "--mapeamento",
                                     self.planilha(("ICMS", "01012100", "SP", "SP", "0", "18")))
        self.assertEqual(codigo, 0, erro)
        with open(saida, encoding="utf-8") as arq:
            self.assertIn("CIU_NCM IN ('01012100', '95030099')", arq.read())


class TestConsultas(Base):
    def sql(self, lista, *opcoes):
        saida = os.path.join(self.pasta, "consultas-erp.sql")
        codigo, texto, erro = self.rodar("consultas", self.json(projeto(cenarios=lista)), saida, *opcoes)
        self.assertEqual(codigo, 0, erro)
        with open(saida, encoding="utf-8") as arq:
            return arq.read(), texto

    def consultas_de(self, sql):
        return set(re.findall(r"^-- (Q\d\d)_\w+(?! *:? *fora)(?!: fora)", sql, re.M)) - set(re.findall(r"^-- (Q\d\d)_\w+: fora", sql, re.M))

    def test_so_venda(self):
        sql, texto = self.sql([cenario(referencia())], "--sufixo", "020", "--pasta-csv", "C:/saida do erp")
        self.assertEqual(self.consultas_de(sql), {"Q00", "Q01", "Q05", "Q06", "Q07", "Q08", "Q09", "Q11", "Q16", "Q17", "Q18"})
        self.assertNotRegex(sql, r"<[A-Z_]+>")
        self.assertNotRegex(sql, r"\b[A-Z][A-Z0-9]{2}010\b")
        self.assertIn("FROM F23020", sql)
        self.assertIn("CIU_NCM IN ('95030099')", sql)
        self.assertIn("FROM SA1020", sql)
        self.assertIn("C:/saida do erp", sql)
        self.assertIn("'%s', '%s'" % (FILIAL_A, CLIENTE_A), sql)
        self.assertIn("Fora: Q10_nf_origem", texto)

    def test_cada_tipo_puxa_a_sua(self):
        casos = (
            (referencia(documento="pessoa física", uf="RS"), {"Q02"}, {"Q01"}),
            (referencia(documento=None, uf="PR"), {"Q03"}, {"Q01"}),
            (referencia(tipo="D", documento=FORNECEDOR_A, cfop="6202"), {"Q04", "Q10"}, {"Q01", "Q12", "Q13"}),
            (referencia(tipo="B", documento=FORNECEDOR_A, cfop="5915"), {"Q04", "Q06"}, {"Q10"}),
            (referencia(tipo="entrada", cfop="2202"), {"Q01", "Q12", "Q13"}, {"Q06", "Q09", "Q14"}),
            (referencia(documento=FILIAL_B, cfop="6152"), {"Q01", "Q04", "Q13", "Q14"}, {"Q12"}),
            (referencia(tipo="entrada", documento="estrangeiro", cfop="3102"), {"Q12", "Q14"}, {"Q04", "Q13"}),
        )
        for ref, entram, ficam_fora in casos:
            with self.subTest(ref=ref):
                achadas = self.consultas_de(self.sql([cenario(ref)])[0])
                self.assertLessEqual(entram, achadas)
                self.assertFalse(ficam_fora & achadas)

    def test_alternativas_e_produto_com_nome_de_tabela(self):
        sql, _ = self.sql([cenario(referencia(produto="SB1010"))], "--sufixo", "020", "--alternativas", "SB1010")
        self.assertIn("'SB1010'", sql)
        self.assertIn("(B1_POSIPI = '95030099' AND B1_ORIGEM = '1')", sql)

    def test_recusas(self):
        saida = os.path.join(self.pasta, "x.sql")
        for ref, opcoes in ((referencia(produto="A'; DROP"), ()), (referencia(produto='1/2"'), ()), (referencia(produto="A;B"), ()),
                            (referencia(), ("--sufixo", "01")), (referencia(), ("--alternativas", "OUTRO")), (None, ())):
            with self.subTest(ref=ref, opcoes=opcoes):
                codigo, _, erro = self.rodar("consultas", self.json(projeto(cenarios=[cenario(ref)])), saida, *opcoes)
                self.assertEqual(codigo, cenarios.CODIGO_USO, erro)
                self.assertFalse(os.path.exists(saida))


class TestRegistros(Base):
    def exportar(self, *fora, pasta="csv", codificacao="utf-8-sig", **troca):
        destino = os.path.join(self.pasta, pasta)
        os.makedirs(destino, exist_ok=True)
        for nome, texto in dict(CSVS, **troca).items():
            if nome[:3] not in fora:
                with open(os.path.join(destino, nome + ".csv"), "w", encoding=codificacao, newline="") as arq:
                    arq.write(texto)
        return destino

    def registrar(self, lista, pasta, *opcoes):
        saida = os.path.join(self.pasta, "cenarios-erp.json")
        codigo, texto, erro = self.rodar("registros", self.json(projeto(cenarios=lista)), pasta, saida, *opcoes)
        self.assertEqual(codigo, 0, erro)
        with open(saida, encoding="utf-8") as arq:
            bruto = arq.read()
        return json.loads(bruto)["cenarios"], texto, bruto

    def test_venda(self):
        (c,), _, bruto = self.registrar([cenario(referencia())], self.exportar())
        texto = c["como_incluir"]
        self.assertTrue(texto.startswith(cenario()["como_incluir"] + "\n\nRegistros no ERP:\n- Empresa/filial: 01/00 MATRIZ\n"))
        # O CNPJ tem três cadastros: vale o da última NF (Q13), e os outros vão para Atenção.
        self.assertIn("- Cliente: 000001/01 CLIENTE FINANCEIRO (RIO, RJ), contribuinte", texto)
        self.assertIn("000002/01, 000003/01 (bloqueado)", texto)
        self.assertIn("- Produto: P1 BRINQUEDO (NCM 95030099, origem 1, grupo tributário 007, IPI 6.5, armazém 01)", texto)
        self.assertIn("- TES: 503 VENDA B (CFOP 5102 no cadastro, ICMS sim, IPI sim, CST 00, duplicata sim, estoque sim)", texto)
        self.assertIn("troca o CFOP para 6102", texto)
        self.assertIn("- Tabela de preço: 001, R$ 1.234,50", texto)
        self.assertIn("- Condição de pagamento: 001 (30 DDL)", texto)
        self.assertNotIn("id", c, "id em branco continua em branco, para o acrescentar numerar")
        tes = c["registros_erp"]["tes"]
        self.assertIn("Q13", tes["criterio"])
        self.assertEqual({t["codigo"] for t in tes["candidatas"]}, {"501", "502", "503"})
        self.assertNotIn("123.456.789-09", bruto)

    def test_cadastro_comercial_sem_nota_e_contribuinte_diferente(self):
        (c,), _, _ = self.registrar([cenario(referencia())], self.exportar("Q13"))
        self.assertIn("- Cliente: 000002/01 CLIENTE COMERCIAL (RIO, RJ), não contribuinte", c["como_incluir"])
        self.assertIn("Contribuinte do cadastro", c["como_incluir"])
        # A TES mais usada (502) não bate com o CST esperado: vale a usada que bate.
        self.assertIn("TES: 503", c["como_incluir"])
        self.assertIn("12 itens", c["registros_erp"]["tes"]["criterio"])

    def test_sem_uso_vale_a_padrao_do_produto(self):
        (c,), texto, _ = self.registrar([cenario(referencia())], self.exportar("Q08", "Q13"))
        self.assertIn("TES: 501", c["como_incluir"])
        self.assertIn("B1_TS", c["registros_erp"]["tes"]["criterio"])
        self.assertIn("Não veio: Q08_tes_usada.csv", texto)
        self.assertIn("saiu dos atributos", texto)

    def test_tes_pela_natureza_e_cst_diferente(self):
        ref = referencia(cfop="6949", natureza="REMESSA EM GARANTIA", cst={"ICMS": "41"})
        nota = referencia(cfop="6949", natureza="MERCADORIA NAO ENTREGUE", cst={"ICMS": "00"})
        a, b = self.registrar([cenario(ref, resultado_esperado="ICMS CST 41: sem valor"),
                               cenario(nota, resultado_esperado="ICMS CST 90: sem valor")], self.exportar())[0]
        self.assertIn("TES: 510 REM GARANTIA", a["como_incluir"])
        self.assertIn("confirmar", a["como_incluir"])
        self.assertIn("a TES não gera duplicata", a["como_incluir"])
        self.assertIn("TES: 511", b["como_incluir"])
        self.assertIn("CST da TES (41) diferente do esperado (90)", b["como_incluir"])
        self.assertIn("CST de ICMS da NF de referência (00) diferente do previsto na regra (90)", b["como_incluir"])

    def test_bloqueado_com_alternativa_e_preco_zero(self):
        (c,), _, _ = self.registrar([cenario(referencia(produto="P2", ncm="95030010"))], self.exportar("Q13"))
        self.assertIn("Produto bloqueado (B1_MSBLQL = 1)", c["como_incluir"])
        self.assertIn("como P1", c["como_incluir"])
        self.assertIn("com preço zero; digitar o preço unitário no item", c["como_incluir"])
        self.assertIn("NCM do cadastro (95030099) diferente do XML (95030010)", c["como_incluir"])

    def test_pessoa_fisica_sem_nome(self):
        (c,), _, bruto = self.registrar([cenario(referencia(documento="pessoa física", uf="RS", indIEDest="9"))], self.exportar())
        self.assertIn("- Cliente: 000009/01 pessoa física (PORTO ALEGRE, RS), não contribuinte", c["como_incluir"])
        self.assertNotIn("FULANO", bruto)

    def test_devolucoes_e_importacao(self):
        compra, venda, importada = self.registrar([
            cenario(referencia(tipo="D", documento=FORNECEDOR_A, cfop="6202", natureza="DEVOLUCAO DE COMPRA")),
            cenario(referencia(tipo="entrada", cfop="2202", natureza="DEVOLUCAO DE VENDA")),
            cenario(referencia(tipo="entrada", documento="estrangeiro", produto="P3", origem="0", cfop="3102")),
        ], self.exportar())[0]
        # A mais nova não tem saldo e a outra é de outra filial.
        self.assertIn("- Fornecedor: F00001/01 FORNECEDOR UM (BH, MG)", compra["como_incluir"])
        self.assertIn("- NF de origem: 000200/1 item 0001 de 01/02/2026, filial 00 (quantidade 10, saldo 8", compra["como_incluir"])
        self.assertIn("- Cliente: 000001/01", venda["como_incluir"])
        self.assertIn("- NF de origem: 000900/1 item 01 de 01/05/2026, filial 00 (quantidade 3, saldo 2, valor unitário R$ 7,50)", venda["como_incluir"])
        self.assertIn("TES: 010 DEV VENDA", venda["como_incluir"])
        self.assertNotIn("Condição de pagamento", venda["como_incluir"])
        self.assertIn("- Fornecedor: E00001/01 OVERSEAS LTD (EX)", importada["como_incluir"])
        self.assertIn("TES: 001 COMPRA IMPORTADA", importada["como_incluir"])
        self.assertIn("troca o CFOP para 3102", importada["como_incluir"])
        self.assertIn("- Entrada de referência: 000700/1", importada["como_incluir"])
        self.assertIn("origem 0 (nacional) comprado do exterior", importada["como_incluir"])

    def test_filial_fora_da_q00_e_empresas_misturadas(self):
        (c,), _, _ = self.registrar([cenario(referencia(filial_cnpj="99999999000191"))], self.exportar())
        self.assertIn("pode estar em outra base", c["como_incluir"])
        q00 = CSVS["Q00_filiais"].replace("01;01;SUL", "02;01;SUL")
        lista = [cenario(referencia()), cenario(referencia(filial_cnpj=FILIAL_B))]
        novos, texto, _ = self.registrar(lista, self.exportar(pasta="juntas", Q00_filiais=q00))
        self.assertIn("Separe em subpastas", texto)
        self.assertIn("tabelas da empresa 02", novos[1]["como_incluir"])
        separadas = self.exportar(pasta=os.path.join("separadas", "010"), Q00_filiais=q00)
        self.exportar(pasta=os.path.join("separadas", "020"), Q05_produtos=CSVS["Q05_produtos"].replace("BRINQUEDO", "DA EMPRESA 02"))
        novos, texto, _ = self.registrar(lista, os.path.dirname(separadas))
        self.assertNotIn("Separe em subpastas", texto)
        self.assertIn("P1 BRINQUEDO", novos[0]["como_incluir"])
        self.assertIn("P1 DA EMPRESA 02", novos[1]["como_incluir"])

    def test_cp1252_e_repeticao(self):
        pasta = self.exportar(codificacao="cp1252", Q05_produtos=CSVS["Q05_produtos"].replace("BRINQUEDO", "PEÇA"))
        novos, _, bruto = self.registrar([cenario(referencia())], pasta)
        self.assertIn("P1 PEÇA", novos[0]["como_incluir"])
        self.assertEqual(self.registrar([cenario(referencia())], pasta)[2], bruto)
        de_novo, texto, _ = self.registrar(novos, pasta)
        self.assertEqual(de_novo[0]["como_incluir"], novos[0]["como_incluir"])
        self.assertIn("Já tinham o bloco", texto)

    def test_entradas_invalidas(self):
        entrada, saida = self.json(projeto(cenarios=[cenario(referencia())])), os.path.join(self.pasta, "s.json")
        vazia = os.path.join(self.pasta, "vazia")
        os.makedirs(vazia)
        sem_cabecalho = self.exportar(pasta="sem", Q05_produtos=";P1;BRINQUEDO\n")
        duplicada = self.exportar(pasta="dup")
        shutil.copy(os.path.join(duplicada, "Q00_filiais.csv"), os.path.join(duplicada, "Q00_filiais (2).csv"))
        for pasta, trecho in ((vazia, "nenhum CSV"), (os.path.join(self.pasta, "nao-existe"), "não encontrada"),
                              (sem_cabecalho, "faltam as colunas"), (duplicada, "dois arquivos")):
            with self.subTest(pasta=pasta):
                codigo, _, erro = self.rodar("registros", entrada, pasta, saida)
                self.assertEqual(codigo, cenarios.CODIGO_USO)
                self.assertIn(trecho, erro)
                self.assertFalse(os.path.exists(saida))

    def test_pre_voo_das_regras(self):
        esperado = "ICMS CST 00: 18%\nIPI CST 50: 6,5%\nPIS/COFINS CST 01: 1,65% e 7,6%\nDIFAL: não se aplica"
        pasta = self.exportar(**REGRAS)
        (c,), texto, _ = self.registrar([cenario(referencia(), resultado_esperado=esperado)], pasta, "--data", "2026-12-24")
        motivos = "\n".join(c["bloqueio"])
        self.assertIn("Regra de IPI em teste (R02)", motivos)
        self.assertIn("Regra de PIS fora da vigência em 24/12/2026: R03", motivos)
        self.assertIn("Falta a regra de COFINS para o CFOP 6102 (nenhuma regra com o código COF", motivos)
        self.assertNotIn("ICMS", motivos)
        self.assertNotIn("DIFAL", motivos)
        # Dois perfis de operação com o mesmo CFOP e os outros três iguais: duas linhas do mesmo tributo.
        self.assertIn("ICMS pode sair em duas linhas: as regras R01, R04", c["como_incluir"])
        self.assertIn("Bloqueado, resolver antes de testar:\n- ", c["como_incluir"])
        self.assertIn("CT-001: BLOQUEADO", texto)
        self.assertIn("Bloqueados: 1 de 1", texto)
        # Sem a data, a vigência não é conferida, e isso é dito.
        (c,), texto, _ = self.registrar([cenario(referencia(), resultado_esperado="ICMS CST 00: 18%\nPIS CST 01: 1,65%")], pasta)
        self.assertEqual(c["bloqueio"], [])
        self.assertIn("Não conferido: vigência das regras", texto)

    def test_pre_voo_sem_regras_nao_afirma_nada(self):
        (c,), texto, _ = self.registrar([cenario(referencia())], self.exportar())
        self.assertEqual(c["bloqueio"], [])
        self.assertIn("Não conferido: regras do Configurador", texto)
        self.assertIn("Não veio: Q17_regras.csv", texto)

    def test_pre_voo_dos_cadastros(self):
        difal = dict(resultado_esperado="ICMS CST 00: 12%\nDIFAL e FECP: 8%")
        vazio = CSVS["Q01_clientes"].replace(";J;1;", ";J;;").replace(";J;2;", ";J;;")
        (c,), _, _ = self.registrar([cenario(referencia(indIEDest="9"), **difal)], self.exportar(Q01_clientes=vazio))
        self.assertIn("Cliente sem A1_CONTRIB: DIFAL", c["bloqueio"][0])
        # Havendo cadastro do mesmo CNPJ coerente com a NF, ele vence o da última nota.
        (c,), _, _ = self.registrar([cenario(referencia(indIEDest="9"), **difal)], self.exportar())
        self.assertIn("- Cliente: 000002/01", c["como_incluir"])
        self.assertEqual(c["bloqueio"], [])
        # Filial de destino fora do cadastro de clientes: não há transferência.
        (c,), _, _ = self.registrar([cenario(referencia(documento=FILIAL_B, cfop="6152"))], self.exportar())
        self.assertIn("Filial da transferência sem cadastro de cliente", c["bloqueio"][0])
        (c,), _, _ = self.registrar([cenario(referencia(produto="P2"))], self.exportar())
        self.assertIn("Produto bloqueado", c["bloqueio"][0])

    def test_bloqueio_aparece_ao_gerar(self):
        entrada = self.json(projeto(cenarios=[cenario(bloqueio=["Falta a regra."])]))
        codigo, texto, erro = self.rodar("gerar", entrada, os.path.join(self.pasta, "b.xlsx"))
        self.assertEqual(codigo, 0, erro)
        self.assertIn("Bloqueados até resolver", texto)
        self.assertEqual(self.rodar("gerar", self.json(projeto(cenarios=[cenario(bloqueio="x")])), os.path.join(self.pasta, "c.xlsx"))[0],
                         cenarios.CODIGO_USO)

    def test_tributos_do_resultado_esperado(self):
        texto = "ICMS-ST CST 10: 18%\n- ICMS CST 10: 12%\nIBS/CBS CST 000: 0,1% e 0,9%\nDIFAL e FECP: 6% e 2%\nIPI CST 53: sem valor\nConferir o PIS."
        self.assertEqual(cenarios.cenarios_erp.tributos_esperados(texto), ["ICMS-ST", "ICMS", "IBS", "CBS", "DIFAL", "FCP", "IPI"])

    def test_registros_seguem_para_a_planilha(self):
        saida = os.path.join(self.pasta, "cenarios-erp.json")
        self.assertEqual(self.rodar("registros", self.json(projeto(cenarios=[cenario(referencia())])), self.exportar(), saida)[0], 0)
        codigo, _, erro = self.rodar("gerar", saida, os.path.join(self.pasta, "p.xlsx"))
        self.assertEqual(codigo, 0, erro)


class TestAcrescentar(Base):
    """Sobre uma planilha como a do time: status, imagem na célula, textos compartilhados, filtro ativo e linhas ocultas."""

    def em_uso(self, trocar=()):
        inicial, usada = os.path.join(self.pasta, "inicial.xlsx"), os.path.join(self.pasta, "em uso.xlsx")
        self.assertEqual(self.rodar("gerar", self.json(projeto()), inicial, "--substituir")[0], 0)
        with zipfile.ZipFile(inicial) as pacote:
            partes = {n: pacote.read(n) for n in pacote.namelist()}
        aba = partes[cenarios.PARTE_CENARIOS].decode("utf-8")
        trocas = [
            (r'<c r="L5" s="(\d+)".*?</c>', r'<c r="L5" s="\1" t="s"><v>0</v></c>'),
            (r'<c r="M5" s="(\d+)"/>', r'<c r="M5" s="\1"><v>4321</v></c>'),
            (r'(<row r="5".*?)</row>', r'\1<c r="O5" s="24" t="e" vm="1"><v>#VALUE!</v></c></row>'),
            (r'<row r="7" ', '<row r="7" hidden="1" '), (r'<row r="8" ', '<row r="8" hidden="1" '),
            (r'<autoFilter ref="A4:N400" */>', '<autoFilter ref="A4:N400"><filterColumn colId="1"><filters><filter val="Alfa"/></filters></filterColumn></autoFilter>'),
        ] + list(trocar)
        for padrao, novo in trocas:
            aba, vezes = re.subn(padrao, novo, aba, count=1, flags=re.S)
            self.assertEqual(vezes, 1, padrao)
        partes[cenarios.PARTE_CENARIOS] = aba.encode("utf-8")
        ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
        partes["xl/sharedStrings.xml"] = ('<sst xmlns="%s" count="1" uniqueCount="1"><si><t>Aprovado</t></si></sst>' % ns).encode()
        partes["xl/media/image1.png"] = b"\x89PNG imagem do time"
        partes["xl/richData/richValue.xml"] = b"<rvData/>"
        partes["[Content_Types].xml"] = partes["[Content_Types].xml"].replace(b"</Types>", (
            '<Default Extension="png" ContentType="image/png"/><Override PartName="/xl/sharedStrings.xml" ContentType="application/'
            'vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/></Types>').encode())
        partes["xl/_rels/workbook.xml.rels"] = partes["xl/_rels/workbook.xml.rels"].replace(b"</Relationships>", (
            '<Relationship Id="rId90" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" '
            'Target="sharedStrings.xml"/></Relationships>').encode())
        with zipfile.ZipFile(usada, "w", zipfile.ZIP_DEFLATED) as pacote:
            for nome, dados in partes.items():
                pacote.writestr(nome, dados)
        return usada

    def partes(self, caminho):
        with zipfile.ZipFile(caminho) as pacote:
            return {n: pacote.read(n) for n in pacote.namelist()}

    def linhas_xml(self, caminho):
        xml = self.partes(caminho)[cenarios.PARTE_CENARIOS].decode("utf-8")
        linhas = {int(m.group(1)): m.group(0) for m in cenarios._LINHA.finditer(xml)}
        return linhas, re.sub(r"<sheetData>.*</sheetData>", "", xml, flags=re.S)

    def celulas(self, caminho):
        return {a["nome"]: a for a in planilha.ler_pasta(caminho)["abas"]}["Cenários de testes"]["linhas"]

    def acrescentar(self, atual, dados, *opcoes):
        saida = os.path.join(self.pasta, "nova.xlsx")
        if os.path.exists(saida):
            os.remove(saida)
        antes = sha256(atual)
        resultado = self.rodar("acrescentar", atual, self.json(dados, "novos.json"), saida, *opcoes)
        self.assertEqual(sha256(atual), antes, "a planilha do time não pode ser alterada")
        self.assertEqual(os.path.exists(saida), resultado[0] == 0)
        return resultado + (saida,)

    def test_so_as_linhas_novas_mudam(self):
        atual = self.em_uso()
        codigo, texto, erro, nova = self.acrescentar(atual, projeto())
        self.assertEqual(codigo, 0, erro)
        self.assertIn("CT-003 a CT-004, linhas 7 a 8", texto)
        self.assertIn("filtro ativo", texto)
        a, b = self.partes(atual), self.partes(nova)
        self.assertEqual({n for n in a if a[n] != b.get(n)} - {"xl/workbook.xml"}, {cenarios.PARTE_CENARIOS})
        self.assertEqual(set(a), set(b))
        (la, fora_a), (lb, fora_b) = self.linhas_xml(atual), self.linhas_xml(nova)
        self.assertEqual(fora_a, fora_b)
        self.assertEqual({n for n in la if la[n] != lb[n]}, {7, 8})
        self.assertEqual(set(la), set(lb))
        for n in (7, 8):
            abertura = lb[n][:lb[n].index(">")]
            self.assertNotIn("hidden", abertura)
            self.assertIn("customHeight", abertura)
            self.assertNotIn('t="s"', lb[n])
        celulas = self.celulas(nova)
        self.assertEqual(celulas[7]["A"]["valor"], "CT-003")
        self.assertEqual(celulas[7]["G"]["valor"], CHAVE_A)
        self.assertEqual(celulas[8]["L"]["valor"], "Não iniciado")
        self.assertEqual(celulas[5]["L"]["valor"], "Aprovado")
        estilos = {a["nome"]: a for a in planilha.ler_pasta(nova)["abas"]}["Cenários de testes"]["estilos"]
        self.assertEqual({k: v for k, v in estilos[6].items() if k in "ABCDEFGHIJKLMN"},
                         {k: v for k, v in estilos[7].items() if k in "ABCDEFGHIJKLMN"})
        self.assertIn(b'fullCalcOnLoad="1"', b["xl/workbook.xml"])

    def test_recusa_ids(self):
        atual = self.em_uso()
        base = projeto()["cenarios"][0]
        for nome, ids, trecho in (("repetido", ["CT-002"], "já existe"), ("menor", ["CT-000"], "não continua"),
                                  ("fora de ordem", ["CT-009", "CT-008"], "não continua")):
            with self.subTest(caso=nome):
                codigo, _, erro, _ = self.acrescentar(atual, projeto(cenarios=[dict(base, id=i) for i in ids]))
                self.assertEqual(codigo, cenarios.CODIGO_USO)
                self.assertIn(trecho, erro)

    def test_recusa_empresa_e_responsavel_fora_da_planilha(self):
        c = dict(projeto()["cenarios"][0], empresa="Gama", responsavel="Outra")
        codigo, _, erro, _ = self.acrescentar(self.em_uso(), projeto(empresas=["Gama"], consultoria="Outra", cenarios=[c]))
        self.assertEqual(codigo, cenarios.CODIGO_USO)
        self.assertIn("Gama não está na lista suspensa da coluna Cliente", erro)
        self.assertIn('Gama não tem linha na seção "Por cliente"', erro)
        self.assertIn("Outra não está na lista suspensa da coluna Responsável", erro)

    def test_recusa_linha_ocupada_mesclada_e_sem_espaco(self):
        ocupada = [(r'<c r="N7" s="(\d+)"/>', r'<c r="N7" s="\1" t="inlineStr"><is><t>recado</t></is></c>')]
        codigo, _, erro, _ = self.acrescentar(self.em_uso(ocupada), projeto())
        self.assertEqual(codigo, cenarios.CODIGO_USO)
        self.assertIn("N7 já tem conteúdo", erro)
        mesclada = [(r'<mergeCells count="1">', '<mergeCells count="2"><mergeCell ref="A8:C8"/>')]
        self.assertIn("mesclada", self.acrescentar(self.em_uso(mesclada), projeto())[2])
        muitos = projeto(cenarios=[projeto()["cenarios"][0]] * 395)
        self.assertIn("iriam até a 401", self.acrescentar(self.em_uso(), muitos)[2])

    def test_recusa_colunas_diferentes_e_saida_existente(self):
        trocada = [(r"<t([^>]*)>Quem\?</t>", r"<t\1>Testador</t>")]
        self.assertIn("coluna I", self.acrescentar(self.em_uso(trocada), projeto())[2])
        atual = self.em_uso()
        for saida in (atual, os.path.join(self.pasta, "inicial.xlsx")):
            antes = sha256(saida)
            codigo, _, erro = self.rodar("acrescentar", atual, self.json(projeto()), saida)
            self.assertEqual(codigo, cenarios.CODIGO_USO)
            self.assertIn("já existe", erro)
            self.assertEqual(sha256(saida), antes)

    def test_conferencia_falha_nao_deixa_arquivo(self):
        original = cenarios._PlanilhaEmUso.montar
        self.addCleanup(setattr, cenarios._PlanilhaEmUso, "montar", original)

        def montar(uso, trocadas):
            return [(i, d.replace(b"4321", b"9999") if i.filename == uso.parte else d) for i, d in original(uso, trocadas)]
        cenarios._PlanilhaEmUso.montar = montar
        codigo, _, erro, _ = self.acrescentar(self.em_uso(), projeto())
        self.assertEqual(codigo, cenarios.CODIGO_GRAVACAO)
        self.assertIn("a linha 5 mudou", erro)
        self.assertFalse([n for n in os.listdir(self.pasta) if n.endswith(".tmp")])

    def test_coluna_so_completa_o_texto(self):
        atual = self.em_uso()
        texto = projeto()["cenarios"][0]["como_incluir"] + "\n\nRegistros no ERP:\n- Produto: P1"
        codigo, saida, erro, nova = self.acrescentar(atual, {"CT-001": texto, "CT-099": "x"}, "--coluna", "E")
        self.assertEqual(codigo, 0, erro)
        self.assertIn("não encontrados na planilha: CT-099", saida)
        (la, fora_a), (lb, fora_b) = self.linhas_xml(atual), self.linhas_xml(nova)
        self.assertEqual(fora_a, fora_b)
        self.assertEqual({n for n in la if la[n] != lb[n]}, {5})
        sem_e = lambda linha: re.sub(r'<c r="E5".*?</c>', "", linha, flags=re.S)
        self.assertEqual(sem_e(la[5]), sem_e(lb[5]))
        self.assertEqual(self.celulas(nova)[5]["E"]["valor"], texto)

    def test_coluna_nao_apaga_texto_do_time(self):
        atual = self.em_uso()
        codigo, _, erro, _ = self.acrescentar(atual, {"CT-001": "outro texto"}, "--coluna", "E")
        self.assertEqual(codigo, cenarios.CODIGO_USO)
        self.assertIn("CT-001", erro)
        codigo, _, erro, nova = self.acrescentar(atual, {"CT-001": "outro texto"}, "--coluna", "E", "--trocar-texto")
        self.assertEqual(codigo, 0, erro)
        self.assertEqual(self.celulas(nova)[5]["E"]["valor"], "outro texto")

    def test_coluna_a_partir_do_cenarios_json(self):
        dados = projeto()
        dados["cenarios"][1]["como_incluir"] += "\n\nRegistros no ERP:\n- x"
        codigo, texto, erro, nova = self.acrescentar(self.em_uso(), dados, "--coluna", "e")
        self.assertEqual(codigo, 0, erro)
        self.assertIn("1 células preenchidas, 1 já iguais", texto)
        self.assertTrue(self.celulas(nova)[6]["E"]["valor"].endswith("- x"))

    def test_coluna_recusas(self):
        atual = self.em_uso()
        for dados, coluna, trecho in (({"CT-001": "x"}, "A", "aceita"), ({"CT-001": "x"}, "O", "aceita"), ({"CT-001": "x"}, "EF", "aceita"),
                                      ({"CT-001": "Zé"}, "I", "lista suspensa"), ({"CT-009": "x"}, "E", "nada a gravar"), ({}, "E", "não vazio")):
            with self.subTest(coluna=coluna, dados=dados):
                codigo, _, erro, _ = self.acrescentar(atual, dados, "--coluna", coluna)
                self.assertEqual(codigo, cenarios.CODIGO_USO)
                self.assertIn(trecho, erro)

    def test_imagem_solta_sobre_a_linha(self):
        atual = self.em_uso([(r"</worksheet>", '<drawing xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" r:id="rId1"/></worksheet>')])
        partes = self.partes(atual)
        partes["xl/worksheets/_rels/sheet3.xml.rels"] = (
            b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.'
            b'openxmlformats.org/officeDocument/2006/relationships/drawing" Target="../drawings/drawing1.xml"/></Relationships>')
        partes["xl/drawings/drawing1.xml"] = (
            b'<d:wsDr xmlns:d="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing"><d:twoCellAnchor><d:from><d:col>1</d:col>'
            b'<d:row>4</d:row></d:from><d:to><d:col>2</d:col><d:row>7</d:row></d:to></d:twoCellAnchor></d:wsDr>')
        with zipfile.ZipFile(atual, "w") as pacote:
            for nome, dados in partes.items():
                pacote.writestr(nome, dados)
        codigo, _, erro, _ = self.acrescentar(atual, projeto())
        self.assertEqual(codigo, cenarios.CODIGO_USO)
        self.assertIn("a linha 7 tem imagem", erro)


class _Cor:
    def __init__(self, **atributos):
        self.atributos = atributos

    def get(self, nome):
        return self.atributos.get(nome)


if __name__ == "__main__":
    unittest.main()

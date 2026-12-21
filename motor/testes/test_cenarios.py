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
        self.assertNotIn("00000000191", texto)
        self.assertNotIn("00000000272", texto)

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


class _Cor:
    def __init__(self, **atributos):
        self.atributos = atributos

    def get(self, nome):
        return self.atributos.get(nome)


if __name__ == "__main__":
    unittest.main()

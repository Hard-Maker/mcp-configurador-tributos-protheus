# Testes de motor/consultar.py (leitura das saídas de gerar.py). Rodar na raiz do repositório:
#
#   python3 -I motor/testes/test_consultar.py
#
# Montam uma execução fictícia com test_gerar.preparar e gravam a geração com gerar.processar e
# gerar.gravar_saidas. Nenhum dado de cliente.

import collections
import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

TESTES = os.path.dirname(os.path.abspath(__file__))
MOTOR = os.path.dirname(TESTES)
sys.dont_write_bytecode = True
sys.path.insert(0, MOTOR)
sys.path.insert(0, TESTES)

import comum  # noqa: E402
import conferir  # noqa: E402
import consultar  # noqa: E402
import gerar  # noqa: E402
import planilha  # noqa: E402
import test_gerar  # noqa: E402

_pastas = []


def montar_execucao(pasta):
    """Execução fictícia com geracao/ gravada (sem o .xlsx, que estes testes não usam)."""
    test_gerar.preparar(pasta)
    resultado = gerar.processar(pasta, test_gerar.modelo(), gerar.ler_parametros(None))
    gerar.gravar_saidas(resultado, os.path.join(pasta, "geracao"))


def setUpModule():
    _pastas.append(tempfile.mkdtemp())
    montar_execucao(_pastas[0])


def tearDownModule():
    shutil.rmtree(_pastas[0])


def rodar(*argv):
    """Roda consultar.main com a saída capturada: (código, stdout, stderr)."""
    saida, erro = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
        codigo = consultar.main(list(argv))
    return codigo, saida.getvalue(), erro.getvalue()


class ComExecucao(unittest.TestCase):
    def setUp(self):
        self.pasta = _pastas[0]
        self.geracao = consultar.carregar_geracao(self.pasta)

    def copia(self):
        """Cópia da execução, para os testes que mexem nos arquivos."""
        destino = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, destino)
        pasta = os.path.join(destino, "execucao")
        shutil.copytree(self.pasta, pasta)
        return pasta


class Incompleta(unittest.TestCase):
    def test_incompleta(self):
        with tempfile.TemporaryDirectory() as pasta:
            test_gerar.preparar(pasta)  # só o que extrair.py deixa: sem geracao/
            with self.assertRaises(consultar.ExecucaoIncompleta) as contexto:
                consultar.carregar_geracao(pasta)
            self.assertIn("gerar.py", str(contexto.exception))
            self.assertIn("geracao", str(contexto.exception))
            codigo, saida, erro = rodar("resumo", pasta)
        self.assertEqual(codigo, 2)
        self.assertEqual(saida, "")
        self.assertIn("rode motor/gerar.py".lower(), erro.lower())
        self.assertNotIn("Traceback", erro)

    def test_sem_extracao_manda_para_o_extrair(self):
        with tempfile.TemporaryDirectory() as pasta:
            codigo, _, erro = rodar("pendencias", pasta)
            self.assertEqual(codigo, 2)
            self.assertIn("extrair.py", erro)
            codigo, _, erro = rodar("resumo", os.path.join(pasta, "nao-existe"))
        self.assertEqual(codigo, 2)
        self.assertNotIn("Traceback", erro)

    def test_arquivo_que_falta_e_arquivo_ilegivel(self):
        with tempfile.TemporaryDirectory() as pasta:
            montar_execucao(pasta)
            geracao = os.path.join(pasta, "geracao")
            os.remove(os.path.join(geracao, "estado.jsonl"))
            with self.assertRaises(consultar.ExecucaoIncompleta) as contexto:
                consultar.carregar_geracao(pasta)
            self.assertIn("estado.jsonl", str(contexto.exception))
            self.assertIn("gerar.py", str(contexto.exception))
            self.assertIn("--substituir", str(contexto.exception))  # a pasta existe: gerar.py recusaria sem isso
            with open(os.path.join(geracao, "estado.jsonl"), "w", encoding="utf-8") as arq:
                arq.write("isto não é JSON\n")
            codigo, _, erro = rodar("resumo", pasta)
            self.assertEqual(codigo, 2)
            self.assertIn("estado.jsonl", erro)
            self.assertNotIn("Traceback", erro)

    def test_pasta_geracao_no_lugar_da_execucao_sugere_a_pasta_acima(self):
        with tempfile.TemporaryDirectory() as pasta:
            montar_execucao(pasta)
            geracao = os.path.join(pasta, "geracao")
            for argv in (("resumo", geracao), ("pendencias", geracao), ("fiscal", geracao),
                         ("estado", geracao, "--linha", "L1"), ("itens", geracao, "--pendencia", "Pxxxx"),
                         ("resumo", geracao + os.sep)):
                codigo, saida, erro = rodar(*argv)
                self.assertEqual((codigo, saida), (2, ""), argv)
                self.assertIn("pasta geracao/", erro, argv)
                self.assertIn("pasta de execução", erro, argv)
                self.assertIn('Rode de novo com %s' % os.path.abspath(pasta), erro, argv)
                self.assertNotIn("extração ainda não foi feita", erro, argv)  # a dica enganosa de antes
                self.assertNotIn("Traceback", erro, argv)
            self.assertFalse(os.path.exists(os.path.join(pasta, "pendencias-para-o-fiscal.md")))
            self.assertFalse(os.path.exists(os.path.join(geracao, "pendencias-para-o-fiscal.md")))
            # a pasta de execução certa continua funcionando, e --saida diz onde está a geração sem sugerir nada
            self.assertEqual(rodar("resumo", pasta)[0], 0)
            self.assertEqual(rodar("resumo", geracao, "--saida", geracao)[0], 0)
            # pasta com o nome geracao mas sem arquivo de geração dentro: vale a mensagem de sempre
            vazia = os.path.join(pasta, "outra", "geracao")
            os.makedirs(vazia)
            codigo, _, erro = rodar("resumo", vazia)
            self.assertEqual(codigo, 2)
            self.assertIn("extração ainda não foi feita", erro)
            self.assertNotIn("Rode de novo com", erro)

    def test_saida_diferente_da_padrao(self):
        with tempfile.TemporaryDirectory() as pasta:
            montar_execucao(pasta)
            shutil.move(os.path.join(pasta, "geracao"), os.path.join(pasta, "outra"))
            self.assertEqual(rodar("resumo", pasta)[0], 2)
            codigo, saida, _ = rodar("resumo", pasta, "--saida", os.path.join(pasta, "outra"))
        self.assertEqual(codigo, 0)
        self.assertIn("11111111000191", saida)


class Carga(ComExecucao):
    def test_chaves_e_tipos(self):
        self.assertEqual(set(self.geracao), {"pasta", "resumo", "linhas", "pendencias", "celulas"})
        self.assertEqual(self.geracao["pasta"], os.path.join(self.pasta, "geracao"))
        self.assertTrue(self.geracao["pendencias"])
        for p in self.geracao["pendencias"]:
            self.assertEqual(list(p), list(gerar.CAMPOS_TSV))
            self.assertIsInstance(p["itens"], int)
            self.assertIsInstance(p["documentos"], int)
        globais = [p for p in self.geracao["pendencias"] if p["tipo"] == "VIGENCIA"]
        self.assertEqual([(p["itens"], p["documentos"]) for p in globais], [(0, 0)])
        for id_, linha in self.geracao["linhas"].items():
            self.assertEqual(linha["id"], id_)

    def test_toda_pendencia_de_celula_tem_estado(self):
        de_celula = [p for p in self.geracao["pendencias"] if p["escopo"] == "celula"]
        self.assertTrue(de_celula)
        for p in de_celula:
            self.assertIn(p["id"], self.geracao["celulas"], p["id"])
            registro = self.geracao["celulas"][p["id"]]
            self.assertEqual(registro["estado"], "P")
            self.assertEqual(registro["linha_id"], p["linha_id"])
        # os globais por coluna vazia (por desenho) também têm registro, com a coluna
        globais = [p for p in self.geracao["pendencias"]
                   if p["escopo"] == "global" and p["id"] in self.geracao["celulas"]]
        self.assertTrue(globais)


class Agrupamento(ComExecucao):
    def test_agrupamento_soma(self):
        grupos = consultar.agrupar_pendencias(self.geracao)
        self.assertEqual(sum(g["pendencias"] for g in grupos), len(self.geracao["pendencias"]))
        self.assertEqual(sorted(i for g in grupos for i in g["ids"]),
                         sorted(p["id"] for p in self.geracao["pendencias"]))
        for g in grupos:
            self.assertEqual(g["pendencias"], len(g["ids"]))
            self.assertLessEqual(len(g["exemplos"]), 3)
            self.assertLessEqual(len(g["perguntas"]), 3)
            self.assertEqual(len(set(g["perguntas"])), len(g["perguntas"]))
        campo = consultar.agrupar_pendencias(self.geracao, tipo="CAMPO_FISCAL")
        self.assertTrue(campo)
        for g in campo:
            self.assertEqual(g["tipo"], "CAMPO_FISCAL")
            self.assertTrue(g["coluna"], g)
            self.assertTrue(g["cabecalho"], g)
        self.assertEqual(sum(g["pendencias"] for g in campo),
                         sum(1 for p in self.geracao["pendencias"] if p["tipo"] == "CAMPO_FISCAL"))

    def test_chaves_do_grupo_e_ordem(self):
        grupos = consultar.agrupar_pendencias(self.geracao)
        for g in grupos:
            self.assertEqual(set(g), {"tipo", "coluna", "cabecalho", "tributo", "pendencias", "itens",
                                      "documentos", "exemplos", "perguntas", "ids"})
        chaves = [(g["tipo"], g["tributo"], (len(g["coluna"]), g["coluna"])) for g in grupos]
        self.assertEqual(chaves, sorted(chaves))
        self.assertEqual(len(chaves), len(set((g["tipo"], g["coluna"], g["tributo"]) for g in grupos)))
        # só pendência de célula tem coluna; as demais agrupam por (tipo, "", tributo)
        for g in grupos:
            if g["tipo"] in ("VIGENCIA", "ISS_RETENCOES", "PERFIL_INSEPARAVEL", "TERCEIROS_CFOP_INTERNO"):
                self.assertEqual((g["coluna"], g["cabecalho"]), ("", ""))

    def test_tributo_da_primeira_linha(self):
        geracao = {
            "linhas": {"L1": {"tributo": "ICMS", "cfop": "5102"}, "L2": {"tributo": "IPI", "cfop": "5101"}},
            "celulas": {},
            "pendencias": [
                {"id": "Pa", "aba": "jornada", "escopo": "linhas", "linha_id": "L2,L1", "tipo": "CONFLITO_CIU",
                 "pergunta": "q1", "itens": 2, "documentos": 1, "exemplos": "Z0001 / 1; Z0002 / 1", "sugestao": ""},
                {"id": "Pb", "aba": "jornada", "escopo": "linhas", "linha_id": "L1,L2", "tipo": "CONFLITO_CIU",
                 "pergunta": "q2", "itens": 3, "documentos": 2, "exemplos": "Z0002 / 1; Z0009 / 1", "sugestao": ""},
                {"id": "Pc", "aba": "jornada", "escopo": "global", "linha_id": "", "tipo": "CONFLITO_CIU",
                 "pergunta": "q1", "itens": 0, "documentos": 0, "exemplos": "", "sugestao": ""},
            ],
        }
        grupos = consultar.agrupar_pendencias(geracao)
        self.assertEqual([(g["tributo"], g["ids"]) for g in grupos], [("", ["Pc"]), ("ICMS", ["Pb"]), ("IPI", ["Pa"])])
        icms = grupos[1]
        self.assertEqual((icms["pendencias"], icms["itens"], icms["documentos"]), (1, 3, 2))
        self.assertEqual(icms["exemplos"], ["Z0002 / 1", "Z0009 / 1"])
        self.assertEqual(consultar.agrupar_pendencias(geracao, cfop="5101")[0]["ids"], ["Pa"])
        self.assertEqual(consultar.agrupar_pendencias(geracao, cfop="9999"), [])
        # junta o que é do mesmo grupo e soma, sem repetir exemplo nem pergunta
        geracao["pendencias"][2]["linha_id"] = "L2"
        geracao["pendencias"][2]["exemplos"] = "Z0001 / 1; Z0002 / 1; Z0003 / 1; Z0004 / 1"
        geracao["pendencias"][2]["itens"] = 4
        ipi = consultar.agrupar_pendencias(geracao, tributo="ipi")[0]
        self.assertEqual((ipi["pendencias"], ipi["itens"]), (2, 6))
        self.assertEqual(ipi["exemplos"], ["Z0001 / 1", "Z0002 / 1", "Z0003 / 1"])
        self.assertEqual(ipi["perguntas"], ["q1"])

    def test_filtros(self):
        todos = consultar.agrupar_pendencias(self.geracao)
        linhas = self.geracao["linhas"]

        def linha_de(id_):
            p = next(p for p in self.geracao["pendencias"] if p["id"] == id_)
            return linhas.get(p["linha_id"].split(",")[0]) if p["linha_id"] else None

        tributos = {g["tributo"] for g in todos if g["tributo"]}
        self.assertGreater(len(tributos), 1)
        for tributo in sorted(tributos):
            grupos = consultar.agrupar_pendencias(self.geracao, tributo=tributo)
            self.assertTrue(grupos)
            self.assertTrue(all(g["tributo"] == tributo for g in grupos))
            esperado = sum(1 for g in todos if g["tributo"] == tributo for _ in g["ids"])
            self.assertEqual(sum(g["pendencias"] for g in grupos), esperado)

        colunas = {g["coluna"] for g in todos if g["coluna"]}
        for coluna in sorted(colunas):
            grupos = consultar.agrupar_pendencias(self.geracao, coluna=coluna)
            self.assertTrue(grupos)
            self.assertTrue(all(g["coluna"] == coluna for g in grupos))
        self.assertEqual(consultar.agrupar_pendencias(self.geracao, coluna="k"),
                         consultar.agrupar_pendencias(self.geracao, coluna="K"))

        cfops = {l["cfop"] for l in linhas.values() if l.get("cfop")}
        self.assertGreater(len(cfops), 1)
        for cfop in sorted(cfops):
            grupos = consultar.agrupar_pendencias(self.geracao, cfop=cfop)
            self.assertTrue(grupos, cfop)
            for g in grupos:
                for id_ in g["ids"]:
                    self.assertEqual(linha_de(id_)["cfop"], cfop)

        combinado = consultar.agrupar_pendencias(self.geracao, tipo="CAMPO_FISCAL", tributo="ICMS", cfop="5102")
        for g in combinado:
            self.assertEqual((g["tipo"], g["tributo"]), ("CAMPO_FISCAL", "ICMS"))
            for id_ in g["ids"]:
                self.assertEqual(linha_de(id_)["cfop"], "5102")
        self.assertEqual(consultar.agrupar_pendencias(self.geracao, tipo="NAO_EXISTE"), [])
        self.assertEqual(consultar.agrupar_pendencias(self.geracao, cfop="0000"), [])


class Resumo(ComExecucao):
    def test_linhas_da_aba_ncm_com_validar(self):
        texto = consultar.texto_resumo(self.geracao)
        self.assertNotIn("VALIDAR na descrição", texto)        # a execução fictícia não tem marca
        self.geracao["resumo"]["contagens"]["ncm_com_validar"] = 4
        self.assertIn("    com VALIDAR na descrição: 4 (cada uma tem a sua pendência)",
                      consultar.texto_resumo(self.geracao))

    def test_texto_do_resumo(self):
        texto = consultar.texto_resumo(self.geracao)
        self.assertNotIn("não foi gravada", texto)
        for esperado in ("11111111000191", "SP", "2030-01-10", "Jornada", "Regras por NCM", "ICMS", "CAMPO_FISCAL",
                         "DUPLICIDADE_CIU", "resumo.json", "pendencias.tsv", "estado.jsonl"):
            self.assertIn(esperado, texto)
        self.assertIn("Verificações", texto)
        self.assertEqual(texto, consultar.texto_resumo(self.geracao))
        codigo, saida, erro = rodar("resumo", self.pasta)
        self.assertEqual((codigo, erro), (0, ""))
        self.assertEqual(saida, texto + "\n")

    def test_geracao_bloqueada(self):
        pasta = self.copia()
        caminho = os.path.join(pasta, "geracao", "resumo.json")
        resumo = comum.ler_json(caminho)
        resumo["verificacoes"]["ok"] = False
        resumo["verificacoes"]["falhas"] = ["sobreposição: 2 par(es)", "autoconferência falhou"]
        resumo["verificacoes"]["autoconferencia"]["ok"] = False
        resumo["verificacoes"]["autoconferencia"]["sem_tributo_enquadrado"] = {"ICMS": 3}
        comum.gravar_json(caminho, resumo)
        texto = consultar.texto_resumo(consultar.carregar_geracao(pasta))
        self.assertTrue(texto.startswith("ATENÇÃO: a planilha não foi gravada"), texto[:120])
        primeiro_bloco = texto.split("\n\n")[0]
        self.assertIn("sobreposição: 2 par(es)", primeiro_bloco)
        self.assertIn("autoconferência falhou", primeiro_bloco)
        self.assertIn("gerar.py", primeiro_bloco)
        self.assertIn("sem_tributo_enquadrado", texto)
        # o resumo continua trazendo o escopo e as contagens
        self.assertIn("11111111000191", texto)
        self.assertIn("CAMPO_FISCAL", texto)
        codigo, saida, _ = rodar("resumo", pasta)
        self.assertEqual(codigo, 0)
        self.assertTrue(saida.startswith("ATENÇÃO: a planilha não foi gravada"))

    def test_resumo_enxuto_nao_quebra(self):
        geracao = {"pasta": self.geracao["pasta"], "resumo": {}, "linhas": {}, "pendencias": [], "celulas": {}}
        texto = consultar.texto_resumo(geracao)
        self.assertIn("Pendências: 0", texto)
        self.assertNotIn("não foi gravada", texto)


class Comandos(ComExecucao):
    def test_deterministico(self):
        for argv in (("pendencias", self.pasta, "--json"), ("pendencias", self.pasta),
                     ("estado", self.pasta, "--linha", next(iter(self.geracao["linhas"]))),
                     ("resumo", self.pasta)):
            primeiro, segundo = rodar(*argv), rodar(*argv)
            self.assertEqual(primeiro, segundo, argv)
            self.assertEqual(primeiro[0], 0)
            self.assertEqual(primeiro[2], "")
        codigo, saida, _ = rodar("pendencias", self.pasta, "--json", "--limite", "0")
        dados = json.loads(saida)
        self.assertEqual(sum(g["pendencias"] for g in dados["grupos"]), len(self.geracao["pendencias"]))
        self.assertEqual(dados["total_de_pendencias"], len(self.geracao["pendencias"]))
        self.assertEqual(dados["total_de_grupos"], len(dados["grupos"]))
        self.assertEqual(saida, json.dumps(dados, ensure_ascii=False, sort_keys=True, indent=2) + "\n")

    def test_pendencias_filtros_e_limite(self):
        codigo, saida, _ = rodar("pendencias", self.pasta, "--tipo", "CAMPO_FISCAL", "--tributo", "ICMS",
                                 "--json", "--limite", "0")
        dados = json.loads(saida)
        esperado = consultar.agrupar_pendencias(self.geracao, tipo="CAMPO_FISCAL", tributo="ICMS")
        self.assertEqual(dados["grupos"], esperado)
        self.assertEqual(dados["filtros"], {"tipo": "CAMPO_FISCAL", "tributo": "ICMS", "coluna": None, "cfop": None})
        codigo, saida, _ = rodar("pendencias", self.pasta, "--json", "--limite", "2")
        dados = json.loads(saida)
        self.assertEqual(len(dados["grupos"]), 2)
        self.assertGreater(dados["total_de_grupos"], 2)
        codigo, saida, _ = rodar("pendencias", self.pasta, "--limite", "2")
        self.assertIn("2 de %d" % dados["total_de_grupos"], saida)
        codigo, saida, erro = rodar("pendencias", self.pasta, "--tipo", "NAO_EXISTE")
        self.assertEqual((codigo, erro), (0, ""))
        self.assertIn("Nenhuma pendência", saida)
        self.assertEqual(rodar("pendencias", self.pasta, "--limite", "-1")[0], 2)

    def test_pendencias_texto(self):
        codigo, saida, _ = rodar("pendencias", self.pasta, "--tipo", "CAMPO_FISCAL", "--limite", "0")
        self.assertEqual(codigo, 0)
        for g in consultar.agrupar_pendencias(self.geracao, tipo="CAMPO_FISCAL"):
            self.assertIn(g["cabecalho"], saida)
            self.assertIn(g["perguntas"][0], saida)
            self.assertIn(g["ids"][0], saida)
        # itens e documentos são somas por pendência, e o texto diz isso, como o arquivo do Fiscal
        grupos = consultar.agrupar_pendencias(self.geracao, tipo="CAMPO_FISCAL")
        self.assertTrue(any(g["itens"] for g in grupos))
        for g in grupos:
            if g["itens"]:
                self.assertIn("   %d pendência" % g["pendencias"], saida)
                self.assertIn("; itens (soma): %d; documentos (soma): %d\n" % (g["itens"], g["documentos"]), saida)
        self.assertNotRegex(saida, r"\d+ itens? em \d+ documentos?")
        # grupo sem item (pendência global): só a quantidade de pendências
        codigo, saida, _ = rodar("pendencias", self.pasta, "--tipo", "VIGENCIA")
        self.assertNotIn("(soma)", saida)

    def test_estado_e_itens(self):
        # linha de uma pendência de célula: todos os registros daquela linha, e só eles
        pendencia = next(p for p in self.geracao["pendencias"] if p["escopo"] == "celula")
        linha_id = pendencia["linha_id"]
        esperados = [r for r in consultar.ler_estado(self.geracao["pasta"]) if r["linha_id"] == linha_id]
        self.assertGreater(len(esperados), 5)
        codigo, saida, erro = rodar("estado", self.pasta, "--linha", linha_id, "--json")
        self.assertEqual((codigo, erro), (0, ""))
        dados = json.loads(saida)
        self.assertEqual(dados["registros"], esperados)
        self.assertEqual(dados["linha"], self.geracao["linhas"][linha_id])
        codigo, saida, _ = rodar("estado", self.pasta, "--linha", linha_id)
        self.assertEqual(codigo, 0)
        self.assertIn(linha_id, saida)
        self.assertIn(pendencia["pergunta"], saida)
        for r in esperados:
            self.assertIn(r["celula"], saida)

        # uma célula
        registro = self.geracao["celulas"][pendencia["id"]]
        referencia = "%s!%s" % (registro["aba"], registro["celula"])
        codigo, saida, _ = rodar("estado", self.pasta, "--celula", referencia, "--json")
        self.assertEqual(json.loads(saida)["registros"], [registro])
        codigo, saida, _ = rodar("estado", self.pasta, "--celula", referencia.lower())
        self.assertEqual(codigo, 0)
        self.assertIn(registro["regra"], saida)
        self.assertIn(pendencia["pergunta"], saida)
        # o registro global de uma coluna vazia por desenho tem a célula escrita como intervalo
        global_ = next(r for r in self.geracao["celulas"].values() if r["linha_id"] is None)
        self.assertEqual(rodar("estado", self.pasta, "--celula", "%s!%s" % (global_["aba"], global_["celula"]))[0], 0)

        # erros de uso
        for argv in (("estado", self.pasta), ("estado", self.pasta, "--celula", "K12"),
                     ("estado", self.pasta, "--celula", "jornada!ZZ999"), ("estado", self.pasta, "--linha", "Lxxxx"),
                     ("estado", self.pasta, "--linha", "L1", "--celula", "jornada!B6"),
                     ("itens", self.pasta), ("itens", self.pasta, "--pendencia", "Pxxxx")):
            codigo, saida, erro = rodar(*argv)
            self.assertEqual(codigo, 2, argv)
            self.assertNotIn("Traceback", erro)

        # itens de uma pendência: exemplos e como abri-los com localizar.py
        codigo, saida, erro = rodar("itens", self.pasta, "--pendencia", pendencia["id"])
        self.assertEqual((codigo, erro), (0, ""))
        exemplos = [e for e in pendencia["exemplos"].split("; ") if e]
        self.assertTrue(exemplos)
        for ref in exemplos:
            self.assertIn('"%s"' % ref, saida)
        self.assertEqual(saida.count("localizar.py"), len(exemplos))
        self.assertIn(os.path.join(os.path.abspath(self.pasta), "inventario.json"), saida)
        self.assertIn(pendencia["pergunta"], saida)
        codigo, saida, _ = rodar("itens", self.pasta, "--pendencia", pendencia["id"], "--json")
        dados = json.loads(saida)
        self.assertEqual(dados["pendencia"]["id"], pendencia["id"])
        self.assertEqual([e["ref"] for e in dados["exemplos"]], exemplos)
        self.assertTrue(all("localizar.py" in e["comando"] for e in dados["exemplos"]))

        # pendência sem item de exemplo (global): diz isso
        vigencia = next(p for p in self.geracao["pendencias"] if p["tipo"] == "VIGENCIA")
        codigo, saida, _ = rodar("itens", self.pasta, "--pendencia", vigencia["id"])
        self.assertEqual(codigo, 0)
        self.assertNotIn("localizar.py", saida)
        self.assertIn("sem item de exemplo", saida)

    def test_caminho_com_espaco_acento_e_parenteses(self):
        with tempfile.TemporaryDirectory() as raiz:
            pasta = os.path.join(raiz, "(Cliente) - Lote açaí")
            shutil.copytree(self.pasta, pasta)
            pendencia = next(p for p in self.geracao["pendencias"] if p["escopo"] == "celula")
            codigo, saida, _ = rodar("itens", pasta, "--pendencia", pendencia["id"])
        self.assertEqual(codigo, 0)
        self.assertIn('--inventario "%s"' % os.path.join(os.path.abspath(pasta), "inventario.json"), saida)
        self.assertIn('"%s"' % os.path.join(MOTOR, "localizar.py"), saida)

    def test_uso(self):
        for argv in ((), ("nada",), ("resumo",), ("pendencias", self.pasta, "--cfop")):
            codigo, saida, erro = rodar(*argv)
            self.assertEqual(codigo, 2, argv)
            self.assertNotIn("Traceback", erro)
        self.assertEqual(rodar("--help")[0], 0)


def tipos_citados(texto):
    """Os tipos de pendência (códigos do pendencias.tsv) que o texto cita."""
    return {t for t in consultar.TIPOS_DE_PENDENCIA if re.search(r"\b%s\b" % t, texto)}


class Fiscal(ComExecucao):
    def setUp(self):
        super().setUp()
        self.perguntas = consultar.carregar_perguntas()

    def tabela(self, sem=(), campo_fiscal=None):
        """Grava uma cópia da tabela de perguntas, sem os tipos de `sem`; devolve o caminho."""
        tabela = consultar.carregar_perguntas()
        for tipo in sem:
            del tabela["tipos"][tipo]
        if campo_fiscal is not None:
            tabela["campo_fiscal"] = campo_fiscal
        pasta = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, pasta)
        caminho = os.path.join(pasta, "perguntas.json")
        comum.gravar_json(caminho, tabela)
        return caminho

    def bloco(self, texto, tipo):
        """O bloco do tipo em pendencias-para-o-fiscal.md (do título da seção até a próxima)."""
        titulo = self.perguntas["tipos"][tipo]["titulo"]
        return next(b for b in re.split(r"\n## \d+\. ", texto) if b.split("\n")[0] == titulo)

    def com_produtos(self, geracao, pasta):
        return consultar.texto_fiscal(geracao, self.perguntas, consultar.carregar_exemplos(
            pasta, consultar.refs_dos_exemplos(geracao)))

    def fiscal(self, pasta, *extra):
        codigo, saida, erro = rodar("fiscal", pasta, *extra)
        caminho = os.path.join(pasta, "pendencias-para-o-fiscal.md")
        texto = None
        if os.path.exists(caminho):
            with open(caminho, encoding="utf-8", newline="") as arq:
                texto = arq.read()
        return codigo, saida, erro, texto

    def test_tabela_cobre_os_tipos(self):
        self.assertEqual(len(consultar.TIPOS_DE_PENDENCIA), 19)
        self.assertEqual(len(set(consultar.TIPOS_DE_PENDENCIA)), 19)
        self.assertEqual(set(self.perguntas["tipos"]), set(consultar.TIPOS_DE_PENDENCIA))
        self.assertEqual(self.perguntas["versao"], 1)
        for tipo, entrada in self.perguntas["tipos"].items():
            self.assertEqual(set(entrada), {"titulo", "pergunta", "impacto"}, tipo)
            for campo, texto in entrada.items():
                self.assertTrue(texto.strip(), (tipo, campo))
        for coluna, entrada in self.perguntas["campo_fiscal"].items():
            self.assertRegex(coluna, r"^([a-z_]+!)?[A-Z]{1,2}$")
            self.assertEqual(set(entrada), {"titulo", "pergunta"}, coluna)
            for campo, texto in entrada.items():
                self.assertTrue(texto.strip(), (coluna, campo))
        # só os tipos que o gerador usa: os da fixture estão todos entre os 19
        self.assertLessEqual({p["tipo"] for p in self.geracao["pendencias"]}, set(consultar.TIPOS_DE_PENDENCIA))

    def test_tipos_batem_com_a_especificacao(self):
        with open(os.path.join(MOTOR, "ESPECIFICACAO-GERAR.md"), encoding="utf-8") as arq:
            linhas = arq.read().split("\n")
        inicio = linhas.index("**Tipos de pendência**")
        trecho = " ".join(l for l in linhas[inicio + 1:inicio + 5])
        da_especificacao = re.findall(r"\b[A-Z]{2,}(?:_[A-Z]+)*\b", trecho)
        self.assertEqual(len(da_especificacao), 19)
        self.assertEqual(list(consultar.TIPOS_DE_PENDENCIA), da_especificacao)

    def test_tabela_cobre_as_colunas_do_gerador(self):
        # com a tabela do projeto nenhuma coluna da fixture cai na pergunta do motor
        texto = consultar.texto_fiscal(self.geracao, self.perguntas)
        self.assertNotIn("texto do motor", texto)
        # e a tabela sem texto para as colunas cai, sinalizando
        vazia = dict(self.perguntas, campo_fiscal={})
        self.assertIn("texto do motor", consultar.texto_fiscal(self.geracao, vazia))

    def test_tipo_fora_da_tabela_falha(self):
        tabela = self.tabela(sem=("VIGENCIA",))
        pasta = self.copia()
        codigo, saida, erro, texto = self.fiscal(pasta, "--perguntas", tabela)
        self.assertEqual(codigo, 2)
        self.assertEqual(saida, "")
        self.assertIn("VIGENCIA", erro)
        self.assertNotIn("Traceback", erro)
        self.assertIsNone(texto)
        # tipo que nem a lista de tipos conhece: também falha, nomeando o tipo
        geracao = dict(self.geracao, pendencias=[dict(self.geracao["pendencias"][0], tipo="TIPO_NOVO")])
        with self.assertRaises(consultar.TabelaDePerguntas) as contexto:
            consultar.texto_fiscal(geracao, self.perguntas)
        self.assertIn("TIPO_NOVO", str(contexto.exception))
        # com texto na tabela, um tipo novo entra depois dos conhecidos
        tabela_nova = dict(self.perguntas, tipos=dict(self.perguntas["tipos"], TIPO_NOVO={
            "titulo": "Tipo novo", "pergunta": "Pergunta nova?", "impacto": "Muda nada."}))
        self.assertIn("Tipo novo", consultar.texto_fiscal(geracao, tabela_nova))

    def test_tabela_ilegivel_ou_mal_formada(self):
        pasta = self.copia()
        with tempfile.TemporaryDirectory() as dados:
            falta = os.path.join(dados, "nao-existe.json")
            ruim = os.path.join(dados, "ruim.json")
            with open(ruim, "w", encoding="utf-8") as arq:
                arq.write("{isto não é JSON")
            sem_tipos = os.path.join(dados, "sem-tipos.json")
            comum.gravar_json(sem_tipos, {"versao": 1})
            tabela = consultar.carregar_perguntas()
            tabela["tipos"]["CADASTRO"]["pergunta"] = "  "
            em_branco = os.path.join(dados, "em-branco.json")
            comum.gravar_json(em_branco, tabela)
            tabela = consultar.carregar_perguntas()
            tabela["campo_fiscal"]["AG"] = {"titulo": "Livro"}
            sem_pergunta = os.path.join(dados, "sem-pergunta.json")
            comum.gravar_json(sem_pergunta, tabela)
            for caminho, citado in ((falta, "nao-existe.json"), (ruim, "ruim.json"), (sem_tipos, "tipos"),
                                    (em_branco, "CADASTRO"), (sem_pergunta, "AG")):
                codigo, saida, erro, texto = self.fiscal(pasta, "--perguntas", caminho)
                self.assertEqual(codigo, 2, caminho)
                self.assertEqual(saida, "")
                self.assertIn(citado, erro)
                self.assertNotIn("Traceback", erro)
                self.assertIsNone(texto)

    def test_coluna_sem_texto_usa_pergunta_do_motor(self):
        tabela = self.tabela(campo_fiscal={})
        pasta = self.copia()
        codigo, saida, erro, texto = self.fiscal(pasta, "--perguntas", tabela)
        self.assertEqual((codigo, erro), (0, ""))
        self.assertIsNotNone(texto)
        grupos = consultar.agrupar_pendencias(self.geracao, tipo="CAMPO_FISCAL")
        self.assertTrue(grupos)
        for g in grupos:
            self.assertTrue(g["perguntas"], g)
            for pergunta in g["perguntas"]:
                self.assertIn(pergunta, texto)
            self.assertIn(g["cabecalho"], texto)

    def test_fiscal_deterministico(self):
        pasta = self.copia()
        primeiro = self.fiscal(pasta)
        segundo = self.fiscal(pasta)
        self.assertEqual(primeiro[0], 0)
        self.assertEqual(primeiro, segundo)
        self.assertEqual(primeiro[2], "")
        with open(os.path.join(pasta, "pendencias-para-o-fiscal.md"), "rb") as arq:
            bytes_ = arq.read()
        self.assertEqual(bytes_, primeiro[3].encode("utf-8"))
        self.assertNotIn(b"\r", bytes_)  # fim de linha igual em qualquer sistema
        self.assertTrue(bytes_.endswith(b"\n") and not bytes_.endswith(b"\n\n"))
        # o mesmo texto sai de uma cópia da execução e da própria função
        outra = self.fiscal(self.copia())
        self.assertEqual(outra[3], primeiro[3])
        self.assertEqual(primeiro[3], self.com_produtos(consultar.carregar_geracao(pasta), pasta))
        # o caminho impresso é o do arquivo, na pasta de execução
        self.assertEqual(primeiro[1].strip(), os.path.join(os.path.abspath(pasta), "pendencias-para-o-fiscal.md"))

    def test_fiscal_nao_mexe_na_geracao_e_grava_na_execucao(self):
        pasta = self.copia()
        geracao = os.path.join(pasta, "geracao")

        def conteudo():
            saida = {}
            for nome in sorted(os.listdir(geracao)):
                with open(os.path.join(geracao, nome), "rb") as arq:
                    saida[nome] = arq.read()
            return saida

        antes = conteudo()
        self.assertEqual(self.fiscal(pasta)[0], 0)
        self.assertEqual(conteudo(), antes)
        self.assertEqual(sorted(os.listdir(pasta)),
                         sorted(["geracao", "inventario.json", "itens.jsonl", "resumo.json",
                                 "pendencias-para-o-fiscal.md"]))
        # com --saida, o arquivo continua indo para a pasta de execução
        shutil.move(geracao, os.path.join(pasta, "outra"))
        os.remove(os.path.join(pasta, "pendencias-para-o-fiscal.md"))
        self.assertEqual(self.fiscal(pasta)[0], 2)
        codigo, saida, erro, texto = self.fiscal(pasta, "--saida", os.path.join(pasta, "outra"))
        self.assertEqual((codigo, erro), (0, ""))
        self.assertIn("11111111000191", texto)
        self.assertEqual(sorted(os.listdir(os.path.join(pasta, "outra"))), sorted(antes))

    def test_fiscal_sem_pendencias(self):
        vazio = {"pasta": self.geracao["pasta"], "resumo": self.geracao["resumo"], "linhas": {},
                 "pendencias": [], "celulas": {}}
        texto = consultar.texto_fiscal(vazio, self.perguntas)
        self.assertIn("Não há pendências", texto)
        self.assertIn("## Escopo", texto)
        self.assertIn("11111111000191", texto)
        self.assertIn("## Como ler", texto)
        self.assertEqual(tipos_citados(texto), set())
        self.assertEqual(texto, consultar.texto_fiscal(vazio, self.perguntas))
        # sem resumo nenhum o texto também sai
        enxuto = dict(vazio, resumo={})
        texto = consultar.texto_fiscal(enxuto, self.perguntas)
        self.assertIn("Não há pendências", texto)
        self.assertIn("não informado", texto)
        # pela linha de comando, com o tsv só com o cabeçalho
        pasta = self.copia()
        with open(os.path.join(pasta, "geracao", "pendencias.tsv"), "w", encoding="utf-8", newline="\n") as arq:
            arq.write("\t".join(gerar.CAMPOS_TSV) + "\n")
        codigo, _, erro, texto = self.fiscal(pasta)
        self.assertEqual((codigo, erro), (0, ""))
        self.assertIn("Não há pendências", texto)

    def test_tipo_sem_pendencia_no_lote(self):
        texto = consultar.texto_fiscal(self.geracao, self.perguntas)
        presentes = {p["tipo"] for p in self.geracao["pendencias"]}
        self.assertLess(presentes, set(consultar.TIPOS_DE_PENDENCIA))
        faltam = len(consultar.TIPOS_DE_PENDENCIA) - len(presentes)
        self.assertIn("Neste lote não há pendências dos outros %d tipos" % faltam, texto)
        # com todos os tipos presentes a frase não aparece
        todos = [dict(self.geracao["pendencias"][0], id="X%d" % n, tipo=t, escopo="global", linha_id="",
                      itens=0, documentos=0, exemplos="")
                 for n, t in enumerate(consultar.TIPOS_DE_PENDENCIA)]
        completo = consultar.texto_fiscal(dict(self.geracao, pendencias=todos, celulas={}), self.perguntas)
        self.assertNotIn("Neste lote não há pendências", completo)
        self.assertEqual(tipos_citados(completo), set(consultar.TIPOS_DE_PENDENCIA))

    def test_fiscal_nao_inventa(self):
        texto = consultar.texto_fiscal(self.geracao, self.perguntas)
        presentes = {p["tipo"] for p in self.geracao["pendencias"]}
        self.assertEqual(tipos_citados(texto), presentes)
        # só com um tipo no lote, só ele aparece
        so_vigencia = [p for p in self.geracao["pendencias"] if p["tipo"] == "VIGENCIA"]
        texto = consultar.texto_fiscal(dict(self.geracao, pendencias=so_vigencia), self.perguntas)
        self.assertEqual(tipos_citados(texto), {"VIGENCIA"})
        # nenhum texto de pergunta de tipo ausente
        for tipo, entrada in self.perguntas["tipos"].items():
            if tipo != "VIGENCIA":
                self.assertNotIn(entrada["pergunta"], texto)

    def test_fiscal_conteudo(self):
        texto = consultar.texto_fiscal(self.geracao, self.perguntas)
        for esperado in ("# Pendências para o Fiscal", "## Escopo", "## Como ler", "## Resumo das pendências",
                         "11111111000191", "SP", "2030-01-10", "O ", "S ", "P ", "pendencias.tsv", "oficiais"):
            self.assertIn(esperado, texto)
        self.assertIn("soma", texto)
        self.assertNotIn("Z0001 / 1 ", texto.replace("`Z0001 / 1`", ""))  # exemplos sempre entre crases
        por_tipo = collections.Counter(p["tipo"] for p in self.geracao["pendencias"])
        posicao = -1
        for tipo in consultar.TIPOS_DE_PENDENCIA:
            if tipo not in por_tipo:
                continue
            entrada = self.perguntas["tipos"][tipo]
            achado = texto.find("`%s`" % tipo, posicao + 1)
            self.assertGreater(achado, posicao, tipo)  # um bloco por tipo, na ordem de TIPOS_DE_PENDENCIA
            posicao = achado
            for campo in ("titulo", "pergunta", "impacto"):
                self.assertIn(entrada[campo], texto)
        # a tabela-resumo soma o total de pendências
        resumo = texto.split("## Resumo das pendências")[1].split("\n## ")[0]
        linhas = [l for l in resumo.split("\n") if l.startswith("| ") and not l.startswith("| ---")][1:]
        self.assertEqual(len(linhas), len(por_tipo))
        self.assertEqual(sum(int(l.strip("| ").split("|")[-1]) for l in linhas), len(self.geracao["pendencias"]))
        # itens e documentos aparecem rotulados como soma, nunca como contagem exata
        self.assertNotRegex(texto, r"\| Documentos \|")
        self.assertIn("Documentos (soma)", texto)

    def test_campo_fiscal_por_coluna_e_tributo(self):
        texto = consultar.texto_fiscal(self.geracao, self.perguntas)
        bloco = self.bloco(texto, "CAMPO_FISCAL")
        grupos = consultar.agrupar_pendencias(self.geracao, tipo="CAMPO_FISCAL")
        globais = {(g["coluna"]) for g in grupos if g["tributo"] == ""}
        por_linha = {g["coluna"] for g in grupos if g["tributo"] != ""}
        self.assertIn("AF", globais)
        self.assertIn("AG", por_linha)
        partes = bloco.split("\n### ")[1:]
        por_desenho = [p for p in partes if p.startswith("Colunas que o método deixa em branco por desenho")]
        subsecoes = [p for p in partes if p not in por_desenho]
        self.assertEqual(len(por_desenho), 1)
        # uma subseção por (aba, coluna) com tributo, e uma linha de tabela por tributo
        esperadas = {(g["tributo"], g["coluna"]) for g in grupos if g["tributo"]}
        achadas = set()
        for parte in subsecoes:
            coluna = re.match(r"[^,]+, coluna (\S+)", parte).group(1)
            linhas = [l for l in parte.split("\n") if l.startswith("| ") and not l.startswith("| ---")][1:]
            for linha in linhas:
                achadas.add((linha.split("|")[1].strip(), coluna))
        self.assertEqual(achadas, esperadas)
        # colunas por desenho: uma tabela só, uma linha por coluna, cada uma com a sua pergunta
        tabela = [l for l in por_desenho[0].split("\n") if l.startswith("| ") and not l.startswith("| ---")][1:]
        esperadas = {(consultar.NOMES_DAS_ABAS[p["aba"]], self.geracao["celulas"][p["id"]]["coluna"])
                     for p in self.geracao["pendencias"] if p["tipo"] == "CAMPO_FISCAL" and p["escopo"] == "global"}
        self.assertEqual({(l.split("|")[1].strip(), l.split("|")[2].strip().split(" ")[0]) for l in tabela},
                         esperadas)
        self.assertEqual(len(tabela), len(esperadas))
        self.assertEqual({c for _, c in esperadas}, globais)
        for linha in tabela:
            self.assertGreater(len(linha.split("|")[4].strip()), 10)  # a pergunta de cada coluna

    def linhas_da_tabela(self, texto, titulo):
        """As linhas de dados da tabela da subseção "### <titulo>": cada uma como lista de células."""
        parte = texto.split("### %s" % titulo)[1].split("\n### ")[0].split("\n## ")[0]
        linhas = [l for l in parte.split("\n") if l.startswith("| ") and not l.startswith("| ---")][1:]  # sem o cabeçalho
        return [[c.strip() for c in re.split(r"(?<!\\)\|", l)[1:-1]] for l in linhas]

    def test_campo_fiscal_lista_os_cfops_e_as_ncms_das_linhas(self):
        # G e regras_ncm!G perguntam "de cada CFOP" e "das NCMs listadas": a tabela tem de listá-los.
        # A execução ganha um item com CFOP fora da tabela do CONFAZ e ICMS-ST sem pMVAST.
        pasta = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, pasta)
        test_gerar.preparar(pasta, test_gerar.lote() + [test_gerar.item(
            cProd="301", NCM="02011000", CFOP="5998",
            ICMS={"CST": "10", "pICMSST": "18.00", "vICMSST": "1.00", "vBCST": "140.00", "modBCST": "6"})])
        resultado = gerar.processar(pasta, test_gerar.modelo(), gerar.ler_parametros(None))
        gerar.gravar_saidas(resultado, os.path.join(pasta, "geracao"))
        self.geracao = consultar.carregar_geracao(pasta)
        texto = consultar.texto_fiscal(self.geracao, self.perguntas)
        por_id = {p["id"]: p for p in self.geracao["pendencias"]}
        for aba, coluna, titulo, rotulo, campo in (
                ("jornada", "G", "Jornada Unificada, coluna G ", "CFOPs", "cfop"),
                ("jornada", "AG", "Jornada Unificada, coluna AG ", "CFOPs", "cfop"),
                ("regras_ncm", "G", "Regras por NCM, coluna G ", "NCMs", "ncm")):
            parte = texto.split("### %s" % titulo)[1].split("\n### ")[0]
            cabecalho = next(l for l in parte.split("\n") if l.startswith("| Tributo"))
            colunas = [c.strip() for c in cabecalho.strip("|").split("|")]
            self.assertEqual(colunas, ["Tributo", "Pendências", "Itens (soma)", "Documentos (soma)", rotulo,
                                       "Exemplos"], (aba, coluna))
            # a coluna G existe nas duas abas: os grupos saem separados por aba, como no texto
            grupos = [g for a, g in consultar._grupos_do_tipo(self.geracao, "CAMPO_FISCAL")
                      if a == aba and g["coluna"] == coluna]
            self.assertTrue(all(por_id[i]["aba"] == aba for g in grupos for i in g["ids"]), (aba, coluna))
            tabela = {l[0]: l for l in self.linhas_da_tabela(texto, titulo.rstrip())}
            self.assertEqual(set(tabela), {g["tributo"] for g in grupos}, (aba, coluna))
            for g in grupos:
                esperado = sorted({str(self.geracao["linhas"][por_id[i]["linha_id"]][campo]) for i in g["ids"]})
                self.assertTrue(esperado and all(esperado), (aba, coluna, g["tributo"]))
                self.assertEqual(tabela[g["tributo"]][4], ", ".join(esperado), (aba, coluna, g["tributo"]))
        # a Jornada traz CFOPs de verdade e a aba NCM, a NCM da fixture
        linha_icms = next(l for l in self.linhas_da_tabela(texto, "Jornada Unificada, coluna G ") if l[0] == "ICMS")
        self.assertEqual(linha_icms[4], "5998")
        linha_ncm = next(l for l in self.linhas_da_tabela(texto, "Regras por NCM, coluna G ") if l[0] == "ICMSST")
        self.assertEqual(linha_ncm[4], "02011000")
        self.assertIn("Regras por NCM, coluna G (`MVA`): MVA", texto)
        # a tabela das colunas por desenho não ganha coluna: a pendência é da planilha inteira
        self.assertEqual(self.linhas_da_tabela(texto, "Colunas que o método deixa em branco por desenho")[0][:2],
                         ["Jornada Unificada", "C (`REGRA`)"])

    def test_cfops_da_tabela_com_limite_ordem_e_sem_valor(self):
        def geracao(cfops, aba="jornada", campo="cfop", repetir=1):
            linhas = {"L%02d" % n: {"id": "L%02d" % n, "aba": aba, "tributo": "ICMS", campo: cfop}
                      for n, cfop in enumerate(cfops)}
            pendencias = [{"id": "P%02d-%d" % (n, r), "aba": aba, "escopo": "celula", "linha_id": "L%02d" % n,
                           "tipo": "CAMPO_FISCAL", "pergunta": "texto", "itens": 1, "documentos": 1,
                           "exemplos": "", "sugestao": ""} for n in range(len(cfops)) for r in range(repetir)]
            celulas = {p["id"]: {"aba": aba, "coluna": "G" if aba == "jornada" else "D", "cabecalho": "X",
                                 "estado": "P"} for p in pendencias}
            return {"pasta": self.geracao["pasta"], "resumo": {}, "linhas": linhas, "celulas": celulas,
                    "pendencias": pendencias}

        def celula(texto, titulo):
            return self.linhas_da_tabela(texto, titulo)[0][4]

        sub = "Jornada Unificada, coluna G "
        # 25 CFOPs distintos, dados fora de ordem e repetidos: os 20 primeiros em ordem e a conta do resto
        cfops = ["%d" % (5100 + (n * 7) % 25) for n in range(25)]
        texto = consultar.texto_fiscal(geracao(cfops, repetir=2), self.perguntas)
        esperado = sorted(set(cfops))
        self.assertEqual(len(esperado), 25)
        self.assertEqual(celula(texto, sub), ", ".join(esperado[:20]) + " e mais 5")
        self.assertNotIn(esperado[20], celula(texto, sub))
        # no limite exato não há "e mais"; abaixo dele, a lista inteira, sem repetição
        self.assertEqual(celula(consultar.texto_fiscal(geracao(cfops[:20]), self.perguntas), sub),
                         ", ".join(sorted(cfops[:20])))
        self.assertEqual(celula(consultar.texto_fiscal(geracao(["5102", "5102", "1202"]), self.perguntas), sub),
                         "1202, 5102")
        # a ordem das pendências não muda o texto
        invertida = geracao(cfops)
        invertida["pendencias"] = invertida["pendencias"][::-1]
        self.assertEqual(consultar.texto_fiscal(invertida, self.perguntas),
                         consultar.texto_fiscal(geracao(cfops), self.perguntas))
        # NCMs na aba NCM, pelo campo ncm
        ncms = ["0101%04d" % n for n in range(21)]
        texto = consultar.texto_fiscal(geracao(ncms, aba="regras_ncm", campo="ncm"), self.perguntas)
        self.assertEqual(celula(texto, "Regras por NCM, coluna D "), ", ".join(ncms[:20]) + " e mais 1")
        self.assertIn("| NCMs |", texto)
        self.assertNotIn("| CFOPs |", texto)
        # linha sem CFOP (ou sem a linha em linhas.json): a coluna não aparece, e o texto sai igual ao de antes
        sem = geracao(["5102"])
        sem["linhas"]["L00"]["cfop"] = None
        texto = consultar.texto_fiscal(sem, self.perguntas)
        self.assertNotIn("| CFOPs |", texto)
        sem["linhas"] = {}
        self.assertNotIn("| CFOPs |", consultar.texto_fiscal(sem, self.perguntas))
        # pendência que cita mais de uma linha: todas entram, não só a primeira
        duas = geracao(["5102", "6108"])
        duas["pendencias"] = [dict(duas["pendencias"][0], linha_id="L00,L01")]
        self.assertEqual(celula(consultar.texto_fiscal(duas, self.perguntas), sub), "5102, 6108")

    def test_abas_com_a_mesma_letra_nao_se_misturam(self):
        # I é a memória de cálculo na Jornada e a majoração na aba NCM; D e G também mudam de sentido
        texto = consultar.texto_fiscal(self.geracao, self.perguntas)
        jornada_i = self.perguntas["campo_fiscal"]["I"]
        ncm_i = self.perguntas["campo_fiscal"]["regras_ncm!I"]
        self.assertNotEqual(jornada_i["pergunta"], ncm_i["pergunta"])
        self.assertEqual(texto.count(jornada_i["pergunta"]), 1)
        self.assertEqual(texto.count(ncm_i["pergunta"]), 1)
        # a coluna I da Jornada tem subseção; a da aba NCM (global) está na tabela das colunas por desenho
        jornada = texto.split("### Jornada Unificada, coluna I ")[1].split("\n### ")[0]
        self.assertIn(jornada_i["pergunta"], jornada)
        linha_ncm = next(l for l in texto.split("\n") if l.startswith("| Regras por NCM | I "))
        self.assertIn(ncm_i["pergunta"], linha_ncm)
        # sem entrada própria da aba NCM, a coluna dela não herda o texto da Jornada: cai no texto do motor
        tabela = dict(self.perguntas, campo_fiscal={k: v for k, v in self.perguntas["campo_fiscal"].items()
                                                    if not k.startswith("regras_ncm!")})
        sem = consultar.texto_fiscal(self.geracao, tabela)
        self.assertEqual(sem.count(jornada_i["pergunta"]), 1)
        linha_ncm = next(l for l in sem.split("\n") if l.startswith("| Regras por NCM | I "))
        self.assertIn("(texto do motor)", linha_ncm)
        self.assertNotIn(jornada_i["pergunta"], linha_ncm)
        # a chave "<aba>!<coluna>" também vale para a Jornada e vem antes da letra sozinha
        com_prefixo = dict(self.perguntas, campo_fiscal=dict(self.perguntas["campo_fiscal"], **{
            "jornada!I": {"titulo": "Outro título", "pergunta": "Outra pergunta?"}}))
        texto = consultar.texto_fiscal(self.geracao, com_prefixo)
        self.assertIn("Outra pergunta?", texto)
        self.assertNotIn(jornada_i["pergunta"], texto)

    def test_tipo_com_caso_lista_as_perguntas_do_motor(self):
        texto = consultar.texto_fiscal(self.geracao, self.perguntas)
        marca = "**Casos levantados pelo motor**, uma pergunta por linha:"
        por_tipo = collections.defaultdict(collections.Counter)
        for p in self.geracao["pendencias"]:
            por_tipo[p["tipo"]][" ".join(p["pergunta"].split())] += 1
        for tipo in ("CADASTRO", "PERFIL_INSEPARAVEL"):
            self.assertIn(tipo, consultar.TIPOS_COM_CASO)
            esperadas = sorted(por_tipo[tipo].items())
            linhas = [l for l in self.bloco(texto, tipo).split(marca)[1].split("\n") if l.startswith("- ")]
            self.assertEqual(len(linhas), len(esperadas), tipo)
            for linha, (pergunta, quantas) in zip(linhas, esperadas):  # uma por pergunta distinta, em ordem
                self.assertEqual(linha, "- %s%s" % (pergunta, " (%d pendências)" % quantas if quantas > 1 else ""))
        self.assertGreater(max(por_tipo["CADASTRO"].values()), 1)  # pergunta repetida sai com a contagem
        # os tipos de pergunta fixa não listam o texto do motor, só o da tabela
        for tipo in ("CST_DEVOLUCAO", "ALIQUOTA_AUSENTE", "PARCELA_REDUZIDA", "TERCEIROS_CFOP_INTERNO",
                     "ISS_RETENCOES", "VIGENCIA"):
            self.assertNotIn(marca, self.bloco(texto, tipo), tipo)
            for pergunta in por_tipo[tipo]:
                self.assertNotIn(pergunta, texto)
        # CAMPO_FISCAL mantém a subdivisão por coluna, sem a lista de casos
        self.assertNotIn(marca, self.bloco(texto, "CAMPO_FISCAL"))

    def test_casos_do_motor_com_limite_e_regra_geral(self):
        def geracao(tipo, perguntas):
            return {"pasta": self.geracao["pasta"], "resumo": {}, "linhas": {}, "celulas": {}, "pendencias": [
                {"id": "P%d" % n, "aba": "regras_ncm", "escopo": "linhas", "linha_id": "", "tipo": tipo,
                 "pergunta": texto, "itens": 0, "documentos": 0, "exemplos": "", "sugestao": ""}
                for n, texto in enumerate(perguntas)]}

        marca = "**Casos levantados pelo motor**"
        # mais casos que o limite: os 20 primeiros em ordem alfabética e a conta do resto
        casos = ["Caso %02d da NCM" % n for n in range(25)] + ["Caso 00 da NCM"]  # um deles repetido
        texto = consultar.texto_fiscal(geracao("NCM_SEM_REGRA", casos), self.perguntas)
        linhas = [l for l in texto.split(marca)[1].split("\n") if l.startswith("- ")]
        self.assertEqual(len(linhas), consultar.MAX_CASOS)
        self.assertEqual(linhas[0], "- Caso 00 da NCM (2 pendências)")
        self.assertEqual(linhas[-1], "- Caso 19 da NCM")
        self.assertIn("E mais 5 casos em `geracao/pendencias.tsv`.\n", texto)
        self.assertNotIn("lista todos", texto)  # o Fiscal não roda o motor: o rodapé só aponta o arquivo
        self.assertNotIn("consultar.py pendencias", texto)
        self.assertNotIn("Caso 20 da NCM", texto)
        # no limite exato não há "E mais"
        texto = consultar.texto_fiscal(geracao("NCM_SEM_REGRA", casos[:20]), self.perguntas)
        self.assertNotIn("E mais", texto)
        # tipo do caso com uma pergunta só também lista
        texto = consultar.texto_fiscal(geracao("NCM_SEM_REGRA", ["Só este caso"]), self.perguntas)
        self.assertIn("- Só este caso\n", texto)
        # tipo fora de TIPOS_COM_CASO: lista se as perguntas diferem, não se é uma só
        self.assertNotIn("CST_DEVOLUCAO", consultar.TIPOS_COM_CASO)
        self.assertNotIn(marca, consultar.texto_fiscal(geracao("CST_DEVOLUCAO", ["mesma"] * 3), self.perguntas))
        texto = consultar.texto_fiscal(geracao("CST_DEVOLUCAO", ["uma", "outra", "uma"]), self.perguntas)
        self.assertIn("- outra\n- uma (2 pendências)", texto)
        # pergunta vazia não vira caso
        self.assertNotIn(marca, consultar.texto_fiscal(geracao("CST_DEVOLUCAO", ["", "  ", "só uma"]), self.perguntas))

    def test_exemplos_mostram_produto_e_ncm(self):
        itens = {i["ref"]: i for i in comum.ler_itens(self.pasta)}
        refs = consultar.refs_dos_exemplos(self.geracao)
        self.assertGreater(len(refs), 3)
        produtos = consultar.carregar_exemplos(self.pasta, refs)
        self.assertEqual(set(produtos), refs)
        for ref in refs:
            self.assertEqual(produtos[ref], {"cProd": itens[ref]["cProd"], "NCM": itens[ref]["NCM"]})
        self.assertGreater(len({p["cProd"] for p in produtos.values()}), 1)  # produtos diferentes na fixture
        texto = consultar.texto_fiscal(self.geracao, self.perguntas, produtos)
        for ref in refs:
            self.assertIn("`%s`: produto %s, NCM %s" % (ref, itens[ref]["cProd"], itens[ref]["NCM"]), texto)
        # depois da explicação de "Como ler", todo exemplo tem produto e NCM
        corpo = texto.split("## Resumo das pendências")[1]
        self.assertEqual(len(re.findall(r"`Z\d{4} / \d+`", corpo)),
                         len(re.findall(r"`Z\d{4} / \d+`: produto \S+, NCM \d{8}", corpo)))
        # sem a tabela de produtos, ou sem uma referência nela, o exemplo sai só com a referência
        self.assertNotIn(": produto", consultar.texto_fiscal(self.geracao, self.perguntas))
        parcial = dict(produtos)
        del parcial["Z0001 / 1"]
        texto = consultar.texto_fiscal(self.geracao, self.perguntas, parcial)
        self.assertIn("`Z0001 / 1`", texto)
        self.assertNotIn("`Z0001 / 1`: produto", texto)
        # item sem cProd ou NCM no itens.jsonl: traço
        sem = dict(produtos, **{"Z0001 / 1": {"cProd": None, "NCM": ""}})
        self.assertIn("`Z0001 / 1`: produto -, NCM -", consultar.texto_fiscal(self.geracao, self.perguntas, sem))
        # o arquivo do comando traz o mesmo
        pasta = self.copia()
        codigo, _, erro, arquivo = self.fiscal(pasta)
        self.assertEqual((codigo, erro), (0, ""))
        self.assertIn("`Z0002 / 1`: produto 102, NCM %s" % itens["Z0002 / 1"]["NCM"], arquivo)

    def test_exemplos_sem_itens_jsonl_ou_com_itens_que_nao_batem(self):
        # sem itens.jsonl na execução: recusa, nomeando o arquivo e o script que o produz; nada é gravado
        pasta = self.copia()
        os.remove(os.path.join(pasta, "itens.jsonl"))
        codigo, saida, erro, texto = self.fiscal(pasta)
        self.assertEqual((codigo, saida), (2, ""))
        self.assertIn("itens.jsonl", erro)
        self.assertIn("extrair.py", erro)
        self.assertNotIn("Traceback", erro)
        self.assertIsNone(texto)
        # sem exemplo para mostrar, o arquivo não é necessário
        with open(os.path.join(pasta, "geracao", "pendencias.tsv"), "w", encoding="utf-8", newline="\n") as arq:
            arq.write("\t".join(gerar.CAMPOS_TSV) + "\n")
        self.assertEqual(self.fiscal(pasta)[0], 0)
        # itens.jsonl que perdeu uma das referências citadas: recusa, nomeando a referência
        pasta = self.copia()
        caminho = os.path.join(pasta, "itens.jsonl")
        with open(caminho, encoding="utf-8") as arq:
            linhas = arq.readlines()
        with open(caminho, "w", encoding="utf-8", newline="\n") as arq:
            arq.writelines(l for l in linhas if '"Z0005 / 1"' not in l)
        codigo, saida, erro, texto = self.fiscal(pasta)
        self.assertEqual((codigo, saida), (2, ""))
        self.assertIn('"Z0005 / 1"', erro)
        self.assertIn("gerar.py", erro)
        self.assertIsNone(texto)
        # itens.jsonl ilegível
        pasta = self.copia()
        with open(os.path.join(pasta, "itens.jsonl"), "w", encoding="utf-8") as arq:
            arq.write("isto não é JSON\n")
        codigo, _, erro, texto = self.fiscal(pasta)
        self.assertEqual(codigo, 2)
        self.assertIn("itens.jsonl", erro)
        self.assertNotIn("Traceback", erro)
        self.assertIsNone(texto)

    def test_itens_jsonl_e_lido_numa_passada_que_para_ao_achar_tudo(self):
        pasta = self.copia()
        refs = consultar.refs_dos_exemplos(self.geracao)
        # tudo o que interessa vem antes do lixo no fim do arquivo: se a leitura seguisse até o fim, falharia
        with open(os.path.join(pasta, "itens.jsonl"), "a", encoding="utf-8") as arq:
            arq.write("isto não é JSON\n")
        self.assertEqual(set(consultar.carregar_exemplos(pasta, refs)), refs)
        self.assertEqual(consultar.carregar_exemplos(pasta, []), {})
        self.assertEqual(self.fiscal(pasta)[0], 0)

    def test_mesma_coluna_e_mesmo_tributo_em_duas_abas(self):
        # G é a descrição do CFOP na Jornada e a MVA na aba NCM; as duas com ICMSST não podem virar um grupo só
        def pendencia(id_, aba, linha_id, texto):
            return {"id": id_, "aba": aba, "escopo": "celula", "linha_id": linha_id, "tipo": "CAMPO_FISCAL",
                    "pergunta": texto, "itens": 3, "documentos": 2, "exemplos": "Z0001 / 1", "sugestao": ""}

        geracao = {
            "pasta": self.geracao["pasta"], "resumo": {},
            "linhas": {"L1": {"id": "L1", "tributo": "ICMSST"}, "N1": {"id": "N1", "tributo": "ICMSST"}},
            "celulas": {"Pj": {"aba": "jornada", "coluna": "G", "cabecalho": "DESC_OP", "estado": "P"},
                        "Pn": {"aba": "regras_ncm", "coluna": "G", "cabecalho": "MVA", "estado": "P"}},
            "pendencias": [pendencia("Pj", "jornada", "L1", "texto da descrição"),
                           pendencia("Pn", "regras_ncm", "N1", "texto da MVA")]}
        self.assertEqual(len(consultar.agrupar_pendencias(geracao)), 1)  # o agrupamento do consultar junta as duas
        texto = consultar.texto_fiscal(geracao, self.perguntas)
        campos = self.perguntas["campo_fiscal"]
        jornada = texto.split("### Jornada Unificada, coluna G ")[1].split("\n### ")[0]
        ncm = texto.split("### Regras por NCM, coluna G ")[1].split("\n### ")[0].split("\n## ")[0]
        self.assertIn(campos["G"]["pergunta"], jornada)
        self.assertIn("(`DESC_OP`)", texto)
        self.assertIn(campos["regras_ncm!G"]["pergunta"], ncm)
        self.assertIn("(`MVA`)", texto)
        for parte in (jornada, ncm):
            self.assertIn("| ICMSST | 1 | 3 | 2 |", parte)  # cada aba com a sua linha, sem somar com a outra
        self.assertNotIn(campos["regras_ncm!G"]["pergunta"], jornada)
        self.assertNotIn(campos["G"]["pergunta"], ncm)

    def test_escopo_e_cliente(self):
        pasta = self.copia()
        self.assertIn("- Cliente: não informado", self.fiscal(pasta)[3])
        geracao = os.path.join(pasta, "geracao")
        for nome, esperado in (("(Cliente)", "não informado"), ("Acme Teste", "Acme Teste")):
            for antigo in os.listdir(geracao):
                if antigo.endswith(gerar.SUFIXO_XLSX):
                    os.remove(os.path.join(geracao, antigo))
            for travado in ("~$" + nome,):  # o Excel deixa ~$ ao lado do arquivo aberto
                open(os.path.join(geracao, travado + gerar.SUFIXO_XLSX), "w").close()
            open(os.path.join(geracao, nome + gerar.SUFIXO_XLSX), "w").close()
            self.assertIn("- Cliente: %s\n" % esperado, self.fiscal(pasta)[3])
        texto = self.fiscal(pasta)[3]
        escopo = texto.split("## Escopo")[1].split("\n## ")[0]
        for esperado in ("CNPJ da filial: 11111111000191", "UF da filial: SP",
                         "Código da filial no ERP: não informado", "Período: 2030-01-10 a 2030-01-10 (1 mês)",
                         "XMLs lidos: 8", "Itens: 8", "DIFAL e FCPCMP: incluídos"):
            self.assertIn(esperado, escopo)
        self.assertIn("Jornada Unificada 31", escopo)
        self.assertIn("Regras por NCM 6", escopo)

    def test_geracao_bloqueada_nao_gera_o_arquivo(self):
        pasta = self.copia()
        caminho = os.path.join(pasta, "geracao", "resumo.json")
        resumo = comum.ler_json(caminho)
        resumo["verificacoes"]["ok"] = False
        resumo["verificacoes"]["falhas"] = ["sobreposição: 2 par(es)"]
        comum.gravar_json(caminho, resumo)
        codigo, saida, erro, texto = self.fiscal(pasta)
        self.assertEqual(codigo, 2)
        self.assertEqual(saida, "")
        self.assertIsNone(texto)
        self.assertIn("a planilha não foi gravada", erro)
        self.assertIn("sobreposição: 2 par(es)", erro)
        self.assertIn("gerar.py", erro)
        self.assertNotIn("Traceback", erro)
        # o aviso é o mesmo do resumo
        resumo_texto = consultar.texto_resumo(consultar.carregar_geracao(pasta))
        for linha in resumo_texto.split("\n\n")[0].split("\n"):
            self.assertIn(linha, erro)

    def test_execucao_incompleta(self):
        with tempfile.TemporaryDirectory() as pasta:
            test_gerar.preparar(pasta)
            codigo, saida, erro, texto = self.fiscal(pasta)
        self.assertEqual(codigo, 2)
        self.assertIn("gerar.py", erro)
        self.assertIsNone(texto)

    def test_caminho_com_espaco_acento_e_parenteses(self):
        with tempfile.TemporaryDirectory() as raiz:
            pasta = os.path.join(raiz, "(Cliente) - Lote açaí")
            shutil.copytree(self.pasta, pasta)
            codigo, saida, erro, texto = self.fiscal(pasta)
            self.assertEqual((codigo, erro), (0, ""))
            self.assertIn("Pendências para o Fiscal", texto)
            self.assertEqual(saida.strip(), os.path.join(os.path.abspath(pasta), "pendencias-para-o-fiscal.md"))

    def test_celula_de_tabela_nao_quebra_com_barra_vertical(self):
        geracao = {"pasta": self.geracao["pasta"], "resumo": {}, "linhas": {}, "celulas": {
            "P1": {"aba": "jornada", "celula": "X6:X9", "coluna": "X", "cabecalho": "A|B", "estado": "P"}},
            "pendencias": [{"id": "P1", "aba": "jornada", "escopo": "global", "linha_id": "", "tipo": "CAMPO_FISCAL",
                            "pergunta": "Pergunta com | barra", "itens": 0, "documentos": 0, "exemplos": "",
                            "sugestao": ""}]}
        texto = consultar.texto_fiscal(geracao, dict(self.perguntas, campo_fiscal={}))
        linha = next(l for l in texto.split("\n") if l.startswith("| Jornada Unificada | X "))
        self.assertIn("A\\|B", linha)
        self.assertIn("Pergunta com \\| barra", linha)
        self.assertEqual(len(re.split(r"(?<!\\)\|", linha)), 6)  # 4 células e as duas bordas


# ------------------------------------------------------------------ revisão

def resumo_do_tributo(tributo, **mudancas):
    """O resumo de um tributo em comparacao.json (chaves de conferir.triar_jornada), sem achado nenhum."""
    resumo = {"tributo": tributo, "leitura": "ampla", "linhas": 4, "linhas_sem_item": [], "linhas_com_validar": [],
              "itens_com_o_tributo": 10, "itens_sem_linha": 0, "itens_com_mais_de_uma_linha": 0,
              "sem_linha_por_grupo": [], "linhas_com_aliquota_divergente": [],
              "por_classe": por_classe(),
              "leitura_estrita": {"itens_sem_linha": 0, "itens_com_mais_de_uma_linha": 0}}
    resumo.update(mudancas)
    return resumo


def por_classe(**totais):
    """O por_classe de comparacao.json: todas as classes de conferir.CLASSES, com total 0 salvo o que for dado
    (cfop_interno=N, cst_pendente=N)."""
    chaves = {"cfop_interno": "CFOP interno a confirmar", "cst_pendente": "CST e perfis pendentes"}
    resultado = {classe: {"total": 0} for classe in conferir.CLASSES}
    for nome, total in totais.items():
        resultado[chaves[nome]] = {"total": total}
    return resultado


def grupo_sem_linha(cfop, itens, **campos):
    grupo = {"sentido": "SAIDA", "CFOP": cfop, "CST": "00", "cClassTrib": "", "cBenef": "", "pRedBC": "",
             "aliquota": "18", "itens": itens, "ncms": ["01012100"], "total_de_ncms": 1,
             "exemplos": ["Z%s / 1" % cfop]}
    grupo.update(campos)
    return grupo


def resumo_ncm(**mudancas):
    """O resumo de conferir.reconstruir_ncm, sem achado nenhum."""
    resumo = {"linhas_da_planilha": 4, "linhas_sem_evidencia": [], "linhas_so_fora_do_recorte": [],
              "linhas_repetidas": [], "no_recorte_e_fora_da_planilha": 0, "chaves_com_mais_de_uma_aliquota": []}
    resumo.update(mudancas)
    return resumo


def comparacao_limpa():
    """comparacao.json de uma planilha sem achado: o ICMS vem de "jornada" e se repete em "tributos"."""
    icms = resumo_do_tributo("ICMS")
    return {"planilha": {"jornada_registros": 8, "jornada_por_tributo": {"ICMS": 4, "IPI": 4},
                         "regras_ncm_registros": 4, "regras_ncm_por_tributo": {"ICMS": 4}},
            "lote": {"itens": 10, "itens_de_emissao_propria": 10},
            "ncm": resumo_ncm(), "jornada": icms, "tributos": {"ICMS": dict(icms), "IPI": resumo_do_tributo("IPI")}}


def comparacao_completa():
    """Um caso de cada código da revisão. O ICMS (de "jornada") se repete em "tributos", como no conferir.py."""
    icms = resumo_do_tributo(
        "ICMS", itens_sem_linha=3, itens_com_mais_de_uma_linha=1, linhas_sem_item=[21], linhas_com_validar=[30, 31],
        por_classe=por_classe(cfop_interno=1, cst_pendente=2),
        sem_linha_por_grupo=[grupo_sem_linha("5102", 1), grupo_sem_linha("6108", 2, CST="20", pRedBC="33.33")],
        linhas_com_aliquota_divergente=[{"linha": 13, "cfop": "5102", "cst": "00", "esperada": "18", "iguais": 1,
                                         "diferentes": 2, "observadas": {"12": 2, "18": 1}}],
        leitura_estrita={"itens_sem_linha": 5, "itens_com_mais_de_uma_linha": 1, "linhas_sem_item": [21, 22],
                         "sem_linha_por_grupo": []})
    pis = resumo_do_tributo("PIS", itens_sem_linha=1, sem_linha_por_grupo=[grupo_sem_linha("5102", 1)],
                            linhas_sem_item=[23], por_classe=por_classe(cfop_interno=1),
                            leitura_estrita={"itens_sem_linha": 1, "itens_com_mais_de_uma_linha": 0})
    return {
        "planilha": {"jornada_registros": 31, "jornada_por_tributo": {"ICMS": 5, "PIS": 4, "IPI": 4, "ISS": 2},
                     "regras_ncm_registros": 7, "regras_ncm_por_tributo": {"DIFAL": 1, "ICMS": 5, "IPI": 1}},
        "lote": {"itens": 20, "itens_de_emissao_propria": 15},
        "ncm": resumo_ncm(
            linhas_sem_evidencia=[7], linhas_so_fora_do_recorte=[8], linhas_repetidas=[9, 10],
            no_recorte_e_fora_da_planilha=2,
            chaves_com_mais_de_uma_aliquota=[{"sentido": "SAIDA", "ncm": "01012100", "uf_origem": "SP",
                                              "uf_destino": "SP", "orig": "0", "aliquotas": ["12", "18"],
                                              "linhas": [5, 6]}]),
        "jornada": icms,
        "tributos": {"ICMS": dict(icms), "PIS": pis, "IPI": resumo_do_tributo("IPI"),
                     "ISS": {"tributo": "ISS", "linhas": 2, "classe": conferir.SEM_LEITURA,
                             "numeros_das_linhas": [40, 41]}},
        "piloto": {},
    }


def codigos(lista):
    return [(e["codigo"], e["tributo"]) for e in lista]


CHAVES_DA_ENTRADA = {"codigo", "tributo", "descricao", "quantidade", "linhas", "exemplos"}
FIXAS_DO_NAO_CONFERIDO = [("NCM_SO_ICMS", ""), ("NFCE_FORA_DO_UNIVERSO", "")]


class Revisao(unittest.TestCase):
    def test_classificacao_por_codigo(self):
        c = consultar.classificar_revisao(comparacao_completa())
        self.assertEqual(list(c), ["erros", "ajustes", "nao_conferido"])
        self.assertEqual(codigos(c["erros"]), [
            ("SEM_LINHA", "ICMS"), ("SEM_LINHA", "PIS"), ("MAIS_DE_UMA_LINHA", "ICMS"),
            ("ALIQUOTA_DIVERGENTE", "ICMS"), ("NCM_CONFLITO", "ICMS"), ("NCM_REPETIDA", "ICMS"),
            ("NCM_FALTANDO", "ICMS")])
        self.assertEqual(codigos(c["ajustes"]), [
            ("LINHA_SEM_ITEM", "ICMS"), ("LINHA_SEM_ITEM", "PIS"), ("LINHA_COM_VALIDAR", "ICMS"),
            ("NCM_SEM_EVIDENCIA", "ICMS"), ("NCM_SO_FORA_DO_RECORTE", "ICMS")])
        self.assertEqual(codigos(c["nao_conferido"]), [
            ("SEM_LEITURA", "ISS"), ("ENTRADA_CFOP_INTERNO", "ICMS"), ("ENTRADA_CFOP_INTERNO", "PIS"),
            ("CST_PENDENTE", "ICMS")] + FIXAS_DO_NAO_CONFERIDO)
        for lista in c.values():
            for e in lista:
                self.assertEqual(set(e), CHAVES_DA_ENTRADA, e)
                self.assertTrue(e["descricao"].strip(), e)
                self.assertIsInstance(e["quantidade"], int, e)
                self.assertIsInstance(e["linhas"], list, e)
                self.assertIsInstance(e["exemplos"], list, e)
                self.assertLessEqual(len(e["exemplos"]), consultar.MAX_EXEMPLOS_REVISAO, e)

    def test_quantidades_linhas_e_exemplos(self):
        c = consultar.classificar_revisao(comparacao_completa())
        por = {(e["codigo"], e["tributo"]): e for lista in c.values() for e in lista}
        # item sem linha: a quantidade é a de itens (soma dos grupos), sem número de linha; um exemplo por grupo
        sem_linha = por[("SEM_LINHA", "ICMS")]
        self.assertEqual((sem_linha["quantidade"], sem_linha["linhas"]), (3, []))
        self.assertEqual(len(sem_linha["exemplos"]), 2)
        self.assertIn("Z6108 / 1", sem_linha["exemplos"][0])  # o grupo com mais itens vem primeiro
        self.assertIn("CFOP 6108", sem_linha["exemplos"][0])
        self.assertIn("CST 20", sem_linha["exemplos"][0])
        self.assertIn("redução 33.33", sem_linha["exemplos"][0])
        self.assertEqual(por[("SEM_LINHA", "PIS")]["quantidade"], 1)
        self.assertEqual(por[("MAIS_DE_UMA_LINHA", "ICMS")]["quantidade"], 1)
        divergente = por[("ALIQUOTA_DIVERGENTE", "ICMS")]
        self.assertEqual((divergente["quantidade"], divergente["linhas"]), (1, [13]))
        for esperado in ("linha 13", "CFOP 5102", "esperada 18", "12 (2)", "18 (1)"):
            self.assertIn(esperado, divergente["exemplos"][0])
        conflito = por[("NCM_CONFLITO", "ICMS")]
        self.assertEqual((conflito["quantidade"], conflito["linhas"]), (1, [5, 6]))
        for esperado in ("NCM 01012100", "SAIDA", "SP", "origem 0", "12 e 18"):
            self.assertIn(esperado, conflito["exemplos"][0])
        self.assertEqual((por[("NCM_REPETIDA", "ICMS")]["quantidade"], por[("NCM_REPETIDA", "ICMS")]["linhas"]),
                         (2, [9, 10]))
        self.assertEqual((por[("NCM_FALTANDO", "ICMS")]["quantidade"], por[("NCM_FALTANDO", "ICMS")]["linhas"]),
                         (2, []))
        for codigo, tributo, linhas in (("LINHA_SEM_ITEM", "ICMS", [21]), ("LINHA_SEM_ITEM", "PIS", [23]),
                                        ("LINHA_COM_VALIDAR", "ICMS", [30, 31]), ("NCM_SEM_EVIDENCIA", "ICMS", [7]),
                                        ("NCM_SO_FORA_DO_RECORTE", "ICMS", [8]), ("SEM_LEITURA", "ISS", [40, 41])):
            e = por[(codigo, tributo)]
            self.assertEqual((e["linhas"], e["quantidade"]), (linhas, len(linhas)), (codigo, tributo))
        # as duas entradas fixas dizem quanto ficou de fora
        self.assertEqual(por[("NCM_SO_ICMS", "")]["quantidade"], 2)  # DIFAL 1 e IPI 1 em Regras por NCM
        # a ordem do gerar.py
        self.assertEqual(por[("NCM_SO_ICMS", "")]["exemplos"], ["IPI: 1 linha", "DIFAL: 1 linha"])
        self.assertEqual(por[("NFCE_FORA_DO_UNIVERSO", "")]["quantidade"], 5)  # 20 itens, 15 de emissão própria

    def test_icms_vem_de_jornada_e_nao_conta_duas_vezes(self):
        comparacao = comparacao_completa()
        # o ICMS de "tributos" é ignorado: se ele mandasse, esta mudança apareceria
        comparacao["tributos"]["ICMS"]["itens_sem_linha"] = 99
        comparacao["tributos"]["ICMS"]["sem_linha_por_grupo"] = [grupo_sem_linha("1111", 99)]
        c = consultar.classificar_revisao(comparacao)
        self.assertEqual([(e["tributo"], e["quantidade"]) for e in c["erros"] if e["codigo"] == "SEM_LINHA"],
                         [("ICMS", 3), ("PIS", 1)])
        # sem o ICMS em "tributos", o resultado é o mesmo: "jornada" basta
        del comparacao["tributos"]["ICMS"]
        self.assertEqual(consultar.classificar_revisao(comparacao), c)

    def test_nao_conferido_sempre_presente(self):
        c = consultar.classificar_revisao(comparacao_limpa())
        self.assertEqual((c["erros"], c["ajustes"]), ([], []))
        self.assertEqual(codigos(c["nao_conferido"]), FIXAS_DO_NAO_CONFERIDO)
        for e in c["nao_conferido"]:
            self.assertEqual(set(e), CHAVES_DA_ENTRADA, e)
            self.assertTrue(e["descricao"].strip())
        self.assertIn("Regras por NCM", c["nao_conferido"][0]["descricao"])
        self.assertIn("ICMS", c["nao_conferido"][0]["descricao"])
        self.assertIn("NFC-e", c["nao_conferido"][1]["descricao"])
        # nem a comparacao mais enxuta tira as duas entradas
        c = consultar.classificar_revisao({"jornada": resumo_do_tributo("ICMS"), "tributos": {}, "ncm": {}})
        self.assertEqual((c["erros"], c["ajustes"], codigos(c["nao_conferido"])), ([], [], FIXAS_DO_NAO_CONFERIDO))

    def test_linhas_que_a_conferencia_nao_verifica(self):
        # as duas classes vêm do por_classe de cada tributo (o ICMS, de "jornada"); zero não gera entrada
        self.assertLessEqual({"CFOP interno a confirmar", "CST e perfis pendentes"}, set(conferir.CLASSES))
        c = consultar.classificar_revisao(comparacao_limpa())
        self.assertEqual(codigos(c["nao_conferido"]), FIXAS_DO_NAO_CONFERIDO)
        comparacao = comparacao_limpa()
        comparacao["jornada"]["por_classe"] = por_classe(cfop_interno=2)
        comparacao["tributos"]["ICMS"]["por_classe"] = por_classe(cfop_interno=99)  # o ICMS de "tributos" não manda
        comparacao["tributos"]["IPI"]["por_classe"] = por_classe(cst_pendente=3)
        c = consultar.classificar_revisao(comparacao)
        self.assertEqual((c["erros"], c["ajustes"]), ([], []))  # não é erro nem ajuste
        self.assertEqual(codigos(c["nao_conferido"]),
                         [("ENTRADA_CFOP_INTERNO", "ICMS"), ("CST_PENDENTE", "IPI")] + FIXAS_DO_NAO_CONFERIDO)
        entrada, cst = c["nao_conferido"][:2]
        self.assertEqual((entrada["quantidade"], entrada["linhas"], entrada["exemplos"]), (2, [], []))  # só a conta
        self.assertEqual((cst["quantidade"], cst["linhas"]), (3, []))
        self.assertIn("CFOP", entrada["descricao"])
        self.assertIn("CST", cst["descricao"])
        for e in (entrada, cst):
            self.assertEqual(set(e), CHAVES_DA_ENTRADA)
        # sem o por_classe (uma comparação mais enxuta), nada a dizer
        for resumo in (comparacao["jornada"], comparacao["tributos"]["ICMS"], comparacao["tributos"]["IPI"]):
            resumo.pop("por_classe")
        self.assertEqual(codigos(consultar.classificar_revisao(comparacao)["nao_conferido"]), FIXAS_DO_NAO_CONFERIDO)

    def test_as_classes_nao_verificadas_aparecem_no_texto(self):
        comparacao = comparacao_limpa()
        comparacao["jornada"]["por_classe"] = por_classe(cfop_interno=2, cst_pendente=1)
        c = consultar.classificar_revisao(comparacao, {("ICMS", "CFOP interno a confirmar"): [6, 9],
                                                       ("ICMS", "CST e perfis pendentes"): [13]})
        self.assertEqual([(e["codigo"], e["linhas"]) for e in c["nao_conferido"][:2]],
                         [("ENTRADA_CFOP_INTERNO", [6, 9]), ("CST_PENDENTE", [13])])
        texto = consultar.texto_revisao(c, comparacao)
        nao = texto.split("## O que não foi conferido")[1].split("\n## ")[0]
        self.assertIn("### `ENTRADA_CFOP_INTERNO`", nao)
        self.assertIn("### `CST_PENDENTE`", nao)
        self.assertIn("| ICMS | 2 linhas | 6, 9 |", nao)
        self.assertIn("| ICMS | 1 linha | 13 |", nao)
        achar = texto.split("## Como achar o detalhe")[1]
        self.assertRegex(achar, r"`ENTRADA_CFOP_INTERNO`, ICMS \| `jornada.json`[^\n]*CFOP interno a confirmar")
        self.assertRegex(achar, r"`CST_PENDENTE`, ICMS \| `jornada.json`[^\n]*CST e perfis pendentes")
        # sem os números de linha, só a conta, e a tabela não ganha coluna de linhas
        sem = consultar.texto_revisao(consultar.classificar_revisao(comparacao), comparacao)
        bloco = sem.split("### `CST_PENDENTE`")[1].split("### ")[0]
        self.assertIn("| ICMS | 1 linha |", bloco)
        self.assertNotIn("Linhas (", bloco)

    def test_carregar_linhas_das_classes(self):
        comparacao = comparacao_limpa()
        comparacao["jornada"]["por_classe"] = por_classe(cfop_interno=2, cst_pendente=1)
        comparacao["tributos"]["IPI"]["por_classe"] = por_classe(cst_pendente=1)
        registros = [{"linha": 9, "classe": "CFOP interno a confirmar"},
                     {"linha": 6, "classe": "CFOP interno a confirmar"},
                     {"linha": 13, "classe": "CST e perfis pendentes"}, {"linha": 14, "classe": "Evidência parcial"}]
        with tempfile.TemporaryDirectory() as pasta:
            # sem os arquivos: só a conta
            self.assertEqual(consultar.carregar_linhas_das_classes(pasta, comparacao), {})
            comum.gravar_json(os.path.join(pasta, "conferencia", "jornada.json"), registros)
            self.assertEqual(consultar.carregar_linhas_das_classes(pasta, comparacao), {
                ("ICMS", "CFOP interno a confirmar"): [6, 9], ("ICMS", "CST e perfis pendentes"): [13]})
            comum.gravar_json(os.path.join(pasta, "conferencia", "tributos.json"),
                              {"IPI": [{"linha": 23, "classe": "CST e perfis pendentes"}]})
            achadas = consultar.carregar_linhas_das_classes(pasta, comparacao)
            self.assertEqual(achadas[("IPI", "CST e perfis pendentes")], [23])
            # o arquivo não bate com a conta do resumo (a conferência mudou depois): vale só a conta
            comum.gravar_json(os.path.join(pasta, "conferencia", "jornada.json"), registros[:1])
            self.assertEqual(consultar.carregar_linhas_das_classes(pasta, comparacao),
                             {("IPI", "CST e perfis pendentes"): [23]})
            # arquivo ilegível ou de outro formato: também só a conta, sem erro
            for conteudo in ("isto não é JSON", "[1, 2]", "{}"):
                with open(os.path.join(pasta, "conferencia", "jornada.json"), "w", encoding="utf-8") as arq:
                    arq.write(conteudo)
                with open(os.path.join(pasta, "conferencia", "tributos.json"), "w", encoding="utf-8") as arq:
                    arq.write(conteudo)
                self.assertEqual(consultar.carregar_linhas_das_classes(pasta, comparacao), {}, conteudo)
            # sem nada a achar, nem abre os arquivos
            self.assertEqual(consultar.carregar_linhas_das_classes(pasta, comparacao_limpa()), {})

    def test_classes_nao_verificadas_numa_conferencia_de_verdade(self):
        """Planilha do motor com uma linha de ENTRADA de CFOP sem nota própria e duas linhas com CST em branco."""
        with tempfile.TemporaryDirectory() as raiz:
            pasta, _ = self.ponta_a_ponta(raiz)
            caminho = os.path.join(pasta, "planilha", "jornada.json")
            dados = comum.ler_json(caminho)
            alteradas = {}
            for bruto in dados["registros"]:
                r = comum.Registro(bruto)
                tributo = r.texto("TRIBUTO")
                if tributo == "ICMS" and r.texto("E/S") == "ENTRADA":
                    letra, novo = r.letra("CFOP"), "1949"  # CFOP que o lote não tem como nota própria
                elif tributo == "ICMS" and r.texto("CFOP") == "5102" and r.texto("CST") == "00":
                    letra, novo = r.letra("CST"), "VALIDAR"
                elif tributo == "IPI" and r.texto("CFOP") == "5102" and ("IPI", "VALIDAR") not in alteradas:
                    letra, novo = r.letra("CST"), "VALIDAR"
                else:
                    continue
                for campo in ("valor", "bruto"):
                    if campo in bruto["colunas"][letra]:
                        bruto["colunas"][letra][campo] = novo
                alteradas[(r.texto("TRIBUTO"), novo)] = r.linha
            comum.gravar_json(caminho, dados)
            self.assertEqual(len(alteradas), 3, alteradas)  # ICMS entrada, ICMS CST, IPI CST
            with contextlib.redirect_stdout(io.StringIO()):
                comparacao = conferir.executar(pasta)
            self.assertEqual(comparacao["jornada"]["por_classe"]["CFOP interno a confirmar"]["total"], 1)
            self.assertEqual(comparacao["jornada"]["por_classe"]["CST e perfis pendentes"]["total"], 1)
            self.assertEqual(comparacao["tributos"]["IPI"]["por_classe"]["CST e perfis pendentes"]["total"], 1)
            codigo, saida, erro = rodar("revisao", pasta)
            self.assertEqual((codigo, erro), (0, ""))
            with open(os.path.join(pasta, "revisao.md"), encoding="utf-8") as arq:
                texto = arq.read()
            nao = texto.split("## O que não foi conferido")[1].split("\n## ")[0]
            self.assertIn("| ICMS | 1 linha | %d |" % alteradas[("ICMS", "1949")], nao)
            self.assertIn("| ICMS | 1 linha | %d |" % alteradas[("ICMS", "VALIDAR")], nao)
            self.assertIn("| IPI | 1 linha | %d |" % alteradas[("IPI", "VALIDAR")], nao)
            self.assertIn("ENTRADA_CFOP_INTERNO: 1 linha (ICMS)", saida)
            self.assertIn("CST_PENDENTE: 2 linhas (ICMS 1, IPI 1)", saida)
            # nenhuma das duas classes é erro nem ajuste
            erros = texto.split("## Erros")[1].split("\n## ")[0]
            ajustes = texto.split("## Ajustes a verificar")[1].split("\n## ")[0]
            for codigo in ("ENTRADA_CFOP_INTERNO", "CST_PENDENTE"):
                self.assertNotIn(codigo, erros + ajustes)

    def test_o_que_nao_e_achado_nao_entra(self):
        comparacao = comparacao_limpa()
        comparacao["ncm"]["no_recorte_e_fora_da_planilha"] = 0
        comparacao["tributos"]["IPI"]["itens_com_mais_de_uma_linha"] = 0
        c = consultar.classificar_revisao(comparacao)
        self.assertEqual((c["erros"], c["ajustes"]), ([], []))
        # a leitura estrita é só informação: não gera erro nem ajuste
        comparacao["jornada"]["leitura_estrita"] = {
            "itens_sem_linha": 7, "itens_com_mais_de_uma_linha": 2, "linhas_sem_item": [1, 2],
            "sem_linha_por_grupo": [grupo_sem_linha("5102", 7)]}
        c = consultar.classificar_revisao(comparacao)
        self.assertEqual((c["erros"], c["ajustes"]), ([], []))

    def test_ordem_dos_tributos(self):
        comparacao = comparacao_limpa()
        for t in ("COF", "ZZZ", "IPI", "PIS"):
            comparacao["tributos"][t] = resumo_do_tributo(t, linhas_sem_item=[1])
        comparacao["tributos"]["IPI"]["linhas_sem_item"] = [1]
        c = consultar.classificar_revisao(comparacao)
        self.assertEqual([e["tributo"] for e in c["ajustes"]], ["IPI", "PIS", "COF", "ZZZ"])  # a ordem do gerar.py

    def test_texto_da_revisao(self):
        comparacao = comparacao_completa()
        c = consultar.classificar_revisao(comparacao)
        texto = consultar.texto_revisao(c, comparacao)
        self.assertTrue(texto.startswith("# Revisão da planilha\n"))
        self.assertTrue(texto.endswith("\n") and not texto.endswith("\n\n"))
        secoes = [l for l in texto.split("\n") if l.startswith("## ")]
        self.assertEqual(secoes, ["## Escopo", "## Resultado", "## Erros", "## Ajustes a verificar",
                                  "## O que não foi conferido", "## Leitura estrita (só informação)",
                                  "## Como achar o detalhe"])
        escopo = texto.split("## Escopo")[1].split("\n## ")[0]
        for esperado in ("Jornada Unificada: 31 linhas (ICMS 5, IPI 4, PIS 4, ISS 2)",
                         "Regras por NCM: 7 linhas (ICMS 5, IPI 1, DIFAL 1)", "20 itens", "15", "leitura ampla"):
            self.assertIn(esperado, escopo)
        resultado = texto.split("## Resultado")[1].split("\n## ")[0]
        self.assertIn("| Erros | 7 |", resultado)
        self.assertIn("| Ajustes a verificar | 5 |", resultado)
        self.assertIn("| Não conferido | 6 |", resultado)
        # um bloco por código, com a descrição uma vez só e uma linha por tributo
        erros = texto.split("## Erros")[1].split("\n## ")[0]
        self.assertEqual([l for l in erros.split("\n") if l.startswith("### ")],
                         ["### `SEM_LINHA`", "### `MAIS_DE_UMA_LINHA`", "### `ALIQUOTA_DIVERGENTE`",
                          "### `NCM_CONFLITO`", "### `NCM_REPETIDA`", "### `NCM_FALTANDO`"])
        for e in c["erros"] + c["ajustes"] + c["nao_conferido"]:
            self.assertEqual(texto.count(e["descricao"]), 1, e["codigo"])
        bloco = erros.split("### `SEM_LINHA`")[1].split("### ")[0]
        self.assertIn("| ICMS | 3 itens |", bloco)
        self.assertIn("| PIS | 1 item |", bloco)
        self.assertIn("Linhas (Jornada Unificada)", texto.split("### `LINHA_SEM_ITEM`")[1])
        self.assertIn("Linhas (Regras por NCM)", erros.split("### `NCM_CONFLITO`")[1])
        # a leitura estrita aparece como informação, com a ampla ao lado
        estrita = texto.split("## Leitura estrita (só informação)")[1].split("\n## ")[0]
        self.assertIn("| ICMS | 3 | 5 | 1 | 1 |", estrita)
        self.assertNotIn("| PIS |", estrita)  # onde as duas leituras dão o mesmo, só se diz isso
        self.assertIn("não entra", estrita)

    def test_como_achar_o_detalhe_cobre_todo_codigo(self):
        comparacao = comparacao_completa()
        c = consultar.classificar_revisao(comparacao)
        achar = consultar.texto_revisao(c, comparacao).split("## Como achar o detalhe")[1]
        presentes = {e["codigo"] for lista in c.values() for e in lista}
        self.assertEqual(presentes, set(consultar.CODIGOS_DA_REVISAO))  # a classificação usa todos os códigos
        for codigo in presentes:
            self.assertIn("`%s`" % codigo, achar)
        for arquivo, campo in (("sem_linha.json", "linhas_do_cfop"), ("sem_linha.json", "mais_de_uma_linha"),
                               ("vinculos_tributos.jsonl", "linhas."), ("jornada.json", "aliquota"),
                               ("jornada.json", "colunas_com_validar"), ("tributos.json", "classe"),
                               ("ncm.json", "conflito_de_aliquota"), ("ncm.json", "linha_repetida"),
                               ("ncm.json", "SEM_EVIDENCIA"), ("ncm.json", "SO_FORA_DO_RECORTE"),
                               ("extras.json", "NO_RECORTE"), ("comparacao.json", "numeros_das_linhas"),
                               ("jornada.json", "CFOP interno a confirmar"),
                               ("tributos.json", "CFOP interno a confirmar"),
                               ("jornada.json", "CST e perfis pendentes")):
            self.assertRegex(achar, r"`%s`[^\n]*%s" % (re.escape(arquivo), re.escape(campo)))
        # ICMS e os outros tributos têm arquivos diferentes: cada linha diz de quais tributos fala
        self.assertRegex(achar, r"`SEM_LINHA`[^\n]*ICMS[^\n]*`sem_linha.json`")
        self.assertRegex(achar, r"`SEM_LINHA`[^\n]*PIS[^\n]*`vinculos_tributos.jsonl`")

    def test_como_achar_so_traz_o_que_apareceu(self):
        comparacao = comparacao_limpa()
        comparacao["tributos"]["IPI"]["linhas_com_validar"] = [8]
        c = consultar.classificar_revisao(comparacao)
        achar = consultar.texto_revisao(c, comparacao).split("## Como achar o detalhe")[1]
        self.assertIn("`LINHA_COM_VALIDAR`", achar)
        self.assertRegex(achar, r"`LINHA_COM_VALIDAR`[^\n]*IPI[^\n]*`tributos.json`")
        self.assertNotIn("sem_linha.json", achar)
        self.assertNotIn("`SEM_LINHA`", achar)

    def test_texto_sem_achados(self):
        comparacao = comparacao_limpa()
        c = consultar.classificar_revisao(comparacao)
        texto = consultar.texto_revisao(c, comparacao)
        erros = texto.split("## Erros")[1].split("\n## ")[0]
        ajustes = texto.split("## Ajustes a verificar")[1].split("\n## ")[0]
        self.assertIn("Nenhum erro", erros)
        self.assertIn("Nenhum ajuste", ajustes)
        self.assertNotIn("### ", erros + ajustes)
        # o que não foi conferido continua dito, e a leitura estrita sem diferença também
        nao = texto.split("## O que não foi conferido")[1].split("\n## ")[0]
        self.assertIn("`NCM_SO_ICMS`", nao)
        self.assertIn("`NFCE_FORA_DO_UNIVERSO`", nao)
        self.assertIn("mesmo resultado", texto.split("## Leitura estrita (só informação)")[1].split("\n## ")[0])
        self.assertIn("| Erros | 0 |", texto)

    def test_linhas_longas_sao_cortadas_no_texto(self):
        comparacao = comparacao_limpa()
        comparacao["tributos"]["IPI"]["linhas_sem_item"] = list(range(100, 160))
        c = consultar.classificar_revisao(comparacao)
        self.assertEqual(c["ajustes"][0]["linhas"], list(range(100, 160)))  # a classificação guarda todas
        texto = consultar.texto_revisao(c, comparacao)
        self.assertIn("100, 101", texto)
        self.assertIn("e mais 40", texto)
        self.assertNotIn("159", texto)

    def test_celula_de_tabela_nao_quebra_com_barra_vertical(self):
        comparacao = comparacao_limpa()
        comparacao["jornada"]["itens_sem_linha"] = 1
        comparacao["jornada"]["sem_linha_por_grupo"] = [grupo_sem_linha("5102", 1, exemplos=["pasta|a.xml / 1"])]
        texto = consultar.texto_revisao(consultar.classificar_revisao(comparacao), comparacao)
        linha = next(l for l in texto.split("\n") if l.startswith("| ICMS | 1 item |"))
        self.assertIn("pasta\\|a.xml / 1", linha)
        self.assertEqual(len(re.split(r"(?<!\\)\|", linha)), 5)  # 3 células e as duas bordas

    def test_comparacao_incompleta_nao_quebra(self):
        c = consultar.classificar_revisao({})
        self.assertEqual((c["erros"], c["ajustes"], codigos(c["nao_conferido"])), ([], [], FIXAS_DO_NAO_CONFERIDO))
        texto = consultar.texto_revisao(c, {})
        self.assertIn("## Como achar o detalhe", texto)

    # --- o subcomando

    def ponta_a_ponta(self, raiz):
        """Planilha gerada pelo próprio motor para o lote do fixture, lida pelo planilha.py e conferida."""
        pasta = os.path.join(raiz, "revisao")
        test_gerar.preparar(pasta)
        gerada = os.path.join(raiz, "gerada")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(gerar.main([pasta, "--saida", gerada]), 0)
            xlsx = os.path.join(gerada, next(n for n in sorted(os.listdir(gerada)) if n.endswith(gerar.SUFIXO_XLSX)))
            self.assertEqual(planilha.main([xlsx, os.path.join(pasta, "planilha")]), 0)
            comparacao = conferir.executar(pasta)
        return pasta, comparacao

    def test_ponta_a_ponta(self):
        with tempfile.TemporaryDirectory() as raiz:
            pasta, comparacao = self.ponta_a_ponta(raiz)
            codigo, saida, erro = rodar("revisao", pasta)
            self.assertEqual((codigo, erro), (0, ""))
            caminho = os.path.join(os.path.abspath(pasta), "revisao.md")
            self.assertTrue(os.path.isfile(caminho))
            with open(caminho, encoding="utf-8", newline="") as arq:
                texto = arq.read()
            c = consultar.classificar_revisao(comparacao)
            self.assertEqual(texto, consultar.texto_revisao(c, comparacao))
            self.assertIn(caminho, saida)
            # a planilha que o próprio motor gera não tem item sem linha no ICMS, nem outro erro
            self.assertNotIn(("SEM_LINHA", "ICMS"), codigos(c["erros"]))
            self.assertEqual(c["erros"], [], c["erros"])
            self.assertEqual(comparacao["jornada"]["itens_sem_linha"], 0)
            # o que sobra é ajuste: linha sem item, e só a de NFC-e, que a conferência não olha
            self.assertTrue(c["ajustes"])
            self.assertEqual({e["codigo"] for e in c["ajustes"]}, {"LINHA_SEM_ITEM"})
            with open(os.path.join(pasta, "conferencia", "jornada.json"), encoding="utf-8") as arq:
                cfops = {r["linha"]: r["cfop"] for r in json.load(arq)}
            for e in c["ajustes"]:
                if e["tributo"] == "ICMS":
                    self.assertEqual([cfops[n] for n in e["linhas"]], ["5405"], e)
            self.assertEqual(codigos(c["nao_conferido"]), FIXAS_DO_NAO_CONFERIDO)
            self.assertIn("Erros: nenhum", saida)

    def test_revisao_deterministica_e_nao_mexe_na_conferencia(self):
        with tempfile.TemporaryDirectory() as raiz:
            pasta, _ = self.ponta_a_ponta(raiz)

            def conteudo(subpasta):
                base = os.path.join(pasta, subpasta)
                dados = {}
                for nome in sorted(os.listdir(base)):
                    with open(os.path.join(base, nome), "rb") as arq:
                        dados[nome] = arq.read()
                return dados

            antes = conteudo("conferencia")
            primeiro = rodar("revisao", pasta)
            with open(os.path.join(pasta, "revisao.md"), "rb") as arq:
                bytes1 = arq.read()
            segundo = rodar("revisao", pasta)
            with open(os.path.join(pasta, "revisao.md"), "rb") as arq:
                bytes2 = arq.read()
            self.assertEqual(primeiro, segundo)
            self.assertEqual(bytes1, bytes2)
            self.assertNotIn(b"\r", bytes1)
            self.assertEqual(antes, conteudo("conferencia"))
            self.assertNotIn("revisao.md.tmp", os.listdir(pasta))

    def test_revisao_sem_conferencia(self):
        # execução com geracao/ e sem conferencia/: falta o conferir.py
        with tempfile.TemporaryDirectory() as pasta:
            montar_execucao(pasta)
            codigo, saida, erro = rodar("revisao", pasta)
            self.assertEqual(codigo, 2)
            self.assertEqual(saida, "")
            self.assertIn("conferir.py", erro)
            self.assertIn("comparacao.json", erro)
            self.assertNotIn("Traceback", erro)
            self.assertFalse(os.path.exists(os.path.join(pasta, "revisao.md")))
        # sem a extração: a mensagem manda começar pelo extrair.py e passa por planilha.py e conferir.py
        with tempfile.TemporaryDirectory() as pasta:
            codigo, _, erro = rodar("revisao", pasta)
            self.assertEqual(codigo, 2)
            for script in ("extrair.py", "planilha.py", "conferir.py"):
                self.assertIn(script, erro)
            codigo, _, erro = rodar("revisao", os.path.join(pasta, "nao-existe"))
            self.assertEqual(codigo, 2)
            self.assertIn("extrair.py", erro)
            self.assertNotIn("Traceback", erro)
        # extraída, mas a planilha ainda não foi lida: manda o planilha.py antes do conferir.py
        with tempfile.TemporaryDirectory() as pasta:
            test_gerar.preparar(pasta)
            codigo, _, erro = rodar("revisao", pasta)
            self.assertEqual(codigo, 2)
            self.assertIn("planilha.py", erro)
            self.assertIn("conferir.py", erro)

    def test_revisao_com_comparacao_ilegivel(self):
        with tempfile.TemporaryDirectory() as pasta:
            test_gerar.preparar(pasta)
            caminho = os.path.join(pasta, "conferencia", "comparacao.json")
            os.makedirs(os.path.dirname(caminho))
            for conteudo in ("isto não é JSON", "[1, 2]", '{"ncm": {}}'):
                with open(caminho, "w", encoding="utf-8") as arq:
                    arq.write(conteudo)
                codigo, saida, erro = rodar("revisao", pasta)
                self.assertEqual(codigo, 2, conteudo)
                self.assertEqual(saida, "")
                self.assertIn("comparacao.json", erro)
                self.assertIn("conferir.py", erro)
                self.assertNotIn("Traceback", erro)
                self.assertFalse(os.path.exists(os.path.join(pasta, "revisao.md")))

    def test_revisao_uso(self):
        self.assertEqual(rodar("revisao")[0], 2)
        self.assertEqual(rodar("revisao", "a", "--saida", "b")[0], 2)  # não lê geracao/: não há --saida

    def test_revisao_caminho_com_espaco_acento_e_parenteses(self):
        with tempfile.TemporaryDirectory() as raiz:
            self.ponta_a_ponta(raiz)
            destino = os.path.join(raiz, "(Cliente) - Revisão açaí")
            shutil.move(os.path.join(raiz, "revisao"), destino)
            codigo, saida, erro = rodar("revisao", destino)
            self.assertEqual((codigo, erro), (0, ""))
            self.assertIn(os.path.join(os.path.abspath(destino), "revisao.md"), saida)
            with open(os.path.join(destino, "revisao.md"), encoding="utf-8") as arq:
                self.assertIn("# Revisão da planilha", arq.read())

    def test_resumo_curto_do_comando(self):
        with tempfile.TemporaryDirectory() as pasta:
            test_gerar.preparar(pasta)
            comum.gravar_json(os.path.join(pasta, "conferencia", "comparacao.json"), comparacao_completa())
            codigo, saida, erro = rodar("revisao", pasta)
        self.assertEqual((codigo, erro), (0, ""))
        linhas = saida.rstrip("\n").split("\n")
        self.assertLess(len(linhas), 30)
        for esperado in ("Erros: 7 achados\n", "SEM_LINHA: 4 itens (ICMS 3, PIS 1)", "NCM_CONFLITO: 1 chave (ICMS)",
                         "Ajustes a verificar: 5 achados\n", "LINHA_SEM_ITEM: 2 linhas (ICMS 1, PIS 1)",
                         "Não conferido: 6 pontos\n", "NCM_SO_ICMS: 2 linhas\n", "SEM_LEITURA: 2 linhas (ISS)",
                         "ENTRADA_CFOP_INTERNO: 2 linhas (ICMS 1, PIS 1)", "CST_PENDENTE: 2 linhas (ICMS)"):
            self.assertIn(esperado, saida)
        self.assertTrue(linhas[-1].endswith("revisao.md"))


if __name__ == "__main__":
    unittest.main()

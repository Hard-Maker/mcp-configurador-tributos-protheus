# Testes de motor/cfop.py. Rodar na raiz do repositório:
#
#   python3 -I motor/testes/test_cfop.py
#
# A página usada aqui é um trecho inventado, com a mesma forma do Anexo II publicado pelo CONFAZ.

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

MOTOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
sys.path.insert(0, MOTOR)

import cfop  # noqa: E402
import gerar  # noqa: E402

PAGINA = """<html><head><title>CFOP</title><script>var x = "1.999 - falso";</script></head><body>
<p>Nova reda&ccedil;&atilde;o dada ao CFOP pelo Ajuste SINIEF 03/24, efeitos a partir de 01.06.24.</p>
<p><strong>1.000 - ENTRADAS OU AQUISI&Ccedil;&Otilde;ES DE SERVI&Ccedil;OS DO ESTADO</strong></p>
<p>Classificam-se neste grupo as opera&ccedil;&otilde;es do Estado.</p>
<p>1.100 - COMPRAS PARA INDUSTRIALIZA&Ccedil;&Atilde;O</p>
<p><b>1.102</b> - Compra para&nbsp;comercializa&ccedil;&atilde;o.</p>
<p>Classificam-se neste c&oacute;digo as compras; ver o c&oacute;digo &ldquo;5.102 - Venda&rdquo;.</p>
<p>5.102 - Venda de mercadoria adquirida
 ou recebida de terceiros.</p>
<p>Nova reda&ccedil;&atilde;o dada ao CFOP 7.667 pelo Ajuste SINIEF 39/25, efeitos a partir de 01.02.26.</p>
<p>7.667 - Sa&iacute;da de combust&iacute;veis a consumidor final.</p>
<p>Classificam-se neste c&oacute;digo as sa&iacute;das.</p>
<p>Reda&ccedil;&atilde;o anterior dada ao CFOP 7.667 pelo Ajuste SINIEF 03/24, efeitos de 01.06.24 a 31.01.26.</p>
<p>7.667 - Venda de combust&iacute;veis a consumidor final.</p>
<p>Classificam-se neste c&oacute;digo as vendas.</p>
<p>7.949 - Outra sa&iacute;da de mercadoria n&atilde;o especificada.</p>
</body></html>"""


def rodar(*argv):
    """main() com a tela capturada."""
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return cfop.main(list(argv))


def ler_bytes(caminho):
    with open(caminho, "rb") as arq:
        return arq.read()


class Cfop(unittest.TestCase):
    def test_le_os_codigos_e_fica_com_a_redacao_vigente(self):
        tabela, descartes = cfop.ler_pagina(PAGINA)
        self.assertEqual(tabela, {
            "1102": "Compra para comercialização.",
            "5102": "Venda de mercadoria adquirida ou recebida de terceiros.",
            "7667": "Saída de combustíveis a consumidor final.",
            "7949": "Outra saída de mercadoria não especificada.",
        })
        self.assertEqual(descartes, {"grupos": 2, "redacao_anterior": 1})

    def test_recusa_pagina_sem_codigo_e_redacao_repetida(self):
        with self.assertRaises(ValueError):
            cfop.ler_pagina("<html><body><p>nada aqui</p></body></html>")
        repetida = PAGINA.replace("Reda&ccedil;&atilde;o anterior dada ao CFOP 7.667", "Texto solto sobre o 7.667")
        with self.assertRaises(ValueError) as erro:
            cfop.ler_pagina(repetida)
        self.assertIn("7667", str(erro.exception))

    def test_grava_json_com_a_fonte_e_o_gerador_ignora_a_chave_de_fonte(self):
        with tempfile.TemporaryDirectory() as pasta:
            origem = os.path.join(pasta, "pagina.html")
            destino = os.path.join(pasta, "cfop.json")
            with open(origem, "w", encoding="utf-8") as arq:
                arq.write(PAGINA)
            self.assertEqual(rodar(origem, "--saida", destino, "--fonte", "CONFAZ, teste"), 0)
            with open(destino, encoding="utf-8") as arq:
                gravado = json.load(arq)
            self.assertEqual(gravado["_fonte"], "CONFAZ, teste")
            self.assertEqual(gravado["5102"], "Venda de mercadoria adquirida ou recebida de terceiros.")
            primeira = ler_bytes(destino)
            self.assertEqual(rodar(origem, "--saida", destino, "--fonte", "CONFAZ, teste"), 0)
            self.assertEqual(ler_bytes(destino), primeira)
            self.assertEqual(rodar(os.path.join(pasta, "nao-existe.html"), "--saida", destino), 2)

    def test_tabela_do_repositorio(self):
        dados = gerar._ler_dados("cfop.json")
        self.assertNotIn("_fonte", dados)
        self.assertGreater(len(dados), 500)
        for codigo, descricao in dados.items():
            self.assertRegex(codigo, r"^[1-7]\d{3}$")
            self.assertTrue(descricao.strip() and descricao != descricao.upper(), codigo)
        self.assertTrue(dados["5102"].startswith("Venda de mercadoria adquirida ou recebida de terceiros"))
        self.assertEqual(dados["1102"], "Compra para comercialização.")


if __name__ == "__main__":
    unittest.main()

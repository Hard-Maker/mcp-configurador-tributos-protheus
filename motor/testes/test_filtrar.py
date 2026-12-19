# Testes de motor/filtrar.py. Rodar na raiz do repositório:
#
#   python3 -I motor/testes/test_filtrar.py
#
# Os XMLs são os sintéticos de test_extrair.py e de lote_ficticio.py, com CNPJs e chaves fictícios.

import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile

TESTES = os.path.dirname(os.path.abspath(__file__))
MOTOR = os.path.dirname(TESTES)
sys.dont_write_bytecode = True
sys.path.insert(0, MOTOR)
sys.path.insert(0, TESTES)

import filtrar  # noqa: E402
import lote_ficticio  # noqa: E402
import test_extrair as base  # noqa: E402

OUTRO = "44444444000191"


def rodar(script, *argumentos):
    # Com -I o Python ignora PYTHONIOENCODING, e no Windows a tela sai na página de código local:
    # os acentos que não forem UTF-8 viram o caractere de troca, sem derrubar o teste.
    return subprocess.run([sys.executable, "-I", "-B", os.path.join(MOTOR, script), *argumentos],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def ler_filtro(pasta):
    with open(os.path.join(pasta, filtrar.FILTRO), encoding="utf-8") as f:
        filtro = json.load(f)
    with open(os.path.join(pasta, filtrar.ENTRADAS), encoding="utf-8") as f:
        filtro["entradas"] = [json.loads(linha) for linha in f]
    return filtro


def nomes_no_zip(caminho):
    with zipfile.ZipFile(caminho) as z:
        return [info.filename for info in z.infolist()]


def cte_sem_filial(n):
    return (base.cte(n).decode("utf-8")
            .replace(f"<rem><CNPJ>{base.FILIAL}</CNPJ>", f"<rem><CNPJ>{OUTRO}</CNPJ>")
            .encode("utf-8"))


def lote():
    return [
        ("lote/", None),
        ("lote/leia.txt", b"texto"),
        ("lote/saida.xml", base.nfe(1, base.FILIAL, base.CLIENTE)),
        ("lote/compra.xml", base.nfe(2, base.TERCEIRO, base.FILIAL, uf_emit="MG")),
        ("lote/outra-filial.xml", base.nfe(3, OUTRO, base.CLIENTE)),
        ("lote/outra-filial-2.xml", base.nfe(4, OUTRO, base.TERCEIRO)),
        ("lote/cancela-saida.xml", base.evento_cancelamento(1)),
        ("lote/cancela-outra.xml", base.evento_cancelamento(3)),
        ("lote/frete.xml", base.cte(50)),
        ("lote/frete-outro.xml", cte_sem_filial(51)),
        ("lote/quebrado.xml", b"<nfeProc"),
        ("lote/nfse.xml", b'<?xml version="1.0"?><CompNfse xmlns="http://www.abrasf.org.br/nfse.xsd"/>'),
        ("lote/vazio.xml", b""),
    ]


class TesteFiltro(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = self._tmp.name
        self.zip = os.path.join(self.tmp, "lote.zip")
        base.montar_zip(self.zip, lote())

    def tearDown(self):
        self._tmp.cleanup()

    def test_mantem_so_o_que_e_da_filial(self):
        exec_ = os.path.join(self.tmp, "exec")
        r = rodar("filtrar.py", self.zip, "11.111.111/0001-91", exec_)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(nomes_no_zip(os.path.join(exec_, filtrar.ZIP_FILTRADO)),
                         ["lote/saida.xml", "lote/compra.xml", "lote/cancela-saida.xml", "lote/frete.xml"])
        filtro = ler_filtro(exec_)
        por_nome = {e["nome"]: e for e in filtro["entradas"]}
        self.assertEqual(por_nome["lote/saida.xml"]["papel"], ["emitente"])
        self.assertEqual(por_nome["lote/saida.xml"]["ref_filtrado"], "Z0001")
        self.assertEqual(por_nome["lote/compra.xml"]["papel"], ["destinatario"])
        self.assertEqual(por_nome["lote/frete.xml"]["papel"], ["remetente"])
        self.assertEqual(por_nome["lote/cancela-saida.xml"]["motivo"], "evento de nota mantida")
        self.assertEqual(por_nome["lote/cancela-outra.xml"]["decisao"], filtrar.EVENTO_SEM_NOTA)
        self.assertEqual(por_nome["lote/outra-filial.xml"]["decisao"], filtrar.OUTRO_CNPJ)
        self.assertEqual(por_nome["lote/frete-outro.xml"]["decisao"], filtrar.OUTRO_CNPJ)
        for nome in ("lote/", "lote/leia.txt", "lote/quebrado.xml", "lote/nfse.xml", "lote/vazio.xml"):
            self.assertEqual(por_nome[nome]["decisao"], filtrar.NAO_LIDO, nome)
        self.assertIn("raiz não reconhecida (CompNfse)", filtro["arquivos"]["por_motivo"])
        self.assertEqual(filtro["arquivos"]["por_decisao"],
                         {"EVENTO_SEM_NOTA": 1, "MANTIDO": 4, "NAO_LIDO": 5, "OUTRO_CNPJ": 3})
        self.assertEqual(filtro["cnpjs_fora"][0], {"cnpj": OUTRO, "documentos": 2})

    def test_extrair_sobre_o_lote_filtrado(self):
        """O cancelamento acompanha a nota, e não sobra nota em que a filial não está."""
        exec_ = os.path.join(self.tmp, "exec")
        self.assertEqual(rodar("filtrar.py", self.zip, base.FILIAL, exec_).returncode, 0)
        r = rodar("extrair.py", os.path.join(exec_, filtrar.ZIP_FILTRADO), base.FILIAL, exec_)
        self.assertEqual(r.returncode, 0, r.stderr)
        inventario, resumo, itens, ctes = base.ler_saida(exec_)
        tratamentos = {e["nome"]: e["tratamento"] for e in inventario["entradas"]}
        self.assertEqual(tratamentos["lote/saida.xml"], "CANCELADO")
        self.assertEqual(tratamentos["lote/compra.xml"], "INCLUIDO")
        self.assertNotIn("REVISAR", resumo["por_sentido"])
        self.assertEqual(len(ctes), 1)

    def test_mesma_entrada_mesmos_bytes(self):
        saidas = []
        for nome in ("a", "b"):
            exec_ = os.path.join(self.tmp, nome)
            self.assertEqual(rodar("filtrar.py", self.zip, base.FILIAL, exec_).returncode, 0)
            with open(os.path.join(exec_, filtrar.ZIP_FILTRADO), "rb") as f:
                saidas.append(f.read())
        self.assertEqual(saidas[0], saidas[1])

    def test_pasta_como_lote(self):
        pasta = os.path.join(self.tmp, "pasta")
        base.montar_pasta(pasta, lote())
        exec_ = os.path.join(self.tmp, "exec")
        self.assertEqual(rodar("filtrar.py", pasta, base.FILIAL, exec_).returncode, 0)
        self.assertEqual(sorted(nomes_no_zip(os.path.join(exec_, filtrar.ZIP_FILTRADO))),
                         ["lote/cancela-saida.xml", "lote/compra.xml", "lote/frete.xml", "lote/saida.xml"])

    def test_cnpj_sem_documento(self):
        exec_ = os.path.join(self.tmp, "exec")
        r = rodar("filtrar.py", self.zip, "99999999000191", exec_)
        self.assertEqual(r.returncode, 3)
        self.assertFalse(os.path.exists(os.path.join(exec_, filtrar.ZIP_FILTRADO)))
        filtro = ler_filtro(exec_)
        self.assertIsNone(filtro["lote_filtrado"])
        self.assertIn({"cnpj": base.FILIAL, "documentos": 1}, filtro["cnpjs_fora"])

    def test_nao_grava_sobre_saida_existente(self):
        exec_ = os.path.join(self.tmp, "exec")
        self.assertEqual(rodar("filtrar.py", self.zip, base.FILIAL, exec_).returncode, 0)
        self.assertEqual(rodar("filtrar.py", self.zip, base.FILIAL, exec_).returncode, 2)

    def test_cnpj_invalido_e_uso(self):
        self.assertEqual(rodar("filtrar.py", self.zip, "123", os.path.join(self.tmp, "x")).returncode, 1)
        self.assertEqual(rodar("filtrar.py", self.zip).returncode, 2)


class TesteLoteFicticio(unittest.TestCase):
    """O lote fictício completo, com a nota de outra filial, chega à planilha depois do filtro."""

    def test_filtro_extrair_gerar(self):
        with tempfile.TemporaryDirectory() as tmp:
            origem = os.path.join(tmp, "lote.zip")
            lote_ficticio.gravar(origem)
            exec_ = os.path.join(tmp, "exec")
            self.assertEqual(rodar("filtrar.py", origem, base.FILIAL, exec_).returncode, 0)
            filtro = ler_filtro(exec_)
            self.assertEqual(filtro["cnpjs_fora"][0]["cnpj"], lote_ficticio.OUTRA_FILIAL)
            r = rodar("extrair.py", os.path.join(exec_, filtrar.ZIP_FILTRADO), base.FILIAL, exec_)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(os.path.join(exec_, "parametros.json"), "w", encoding="utf-8") as f:
                json.dump({"cliente": "Teste", "filiais": {base.FILIAL: "0101"}}, f)
            r = rodar("gerar.py", exec_)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()

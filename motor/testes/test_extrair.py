# Testes de motor/extrair.py e motor/localizar.py. Rodar na raiz do repositório:
#
#   python3 -I -B -m unittest discover -s motor/testes -p "test_extrair.py" -v
#
# Os XMLs são sintéticos e montados aqui mesmo, com CNPJs e chaves fictícios.

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile

MOTOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
sys.path.insert(0, MOTOR)

import extrair  # noqa: E402
import localizar  # noqa: E402

FILIAL = "11111111000191"
TERCEIRO = "22222222000191"
CLIENTE = "33333333000191"

ICMS00 = ("<ICMS00><orig>0</orig><CST>00</CST><modBC>3</modBC><vBC>100.00</vBC>"
          "<pICMS>18.00</pICMS><vICMS>18.00</vICMS></ICMS00>")
ICMS60 = "<ICMS60><orig>0</orig><CST>60</CST><vBCSTRet>0.00</vBCSTRet></ICMS60>"
ICMS90 = ("<ICMS90><orig>0</orig><CST>90</CST><modBC>3</modBC><vBC>0.00</vBC>"
          "<pICMS>0.00</pICMS><vICMS>0.00</vICMS></ICMS90>")
ICMSSN102 = "<ICMSSN102><orig>1</orig><CSOSN>102</CSOSN></ICMSSN102>"
OUTROS_TRIBUTOS = (
    "<IPI><cEnq>999</cEnq><IPITrib><CST>50</CST><vBC>100.00</vBC><pIPI>5.00</pIPI>"
    "<vIPI>5.00</vIPI></IPITrib></IPI>"
    "<PIS><PISAliq><CST>01</CST><vBC>100.00</vBC><pPIS>1.65</pPIS><vPIS>1.65</vPIS></PISAliq></PIS>"
    "<COFINS><COFINSAliq><CST>01</CST><vBC>100.00</vBC><pCOFINS>7.60</pCOFINS>"
    "<vCOFINS>7.60</vCOFINS></COFINSAliq></COFINS>"
    "<ICMSUFDest><vBCUFDest>100.00</vBCUFDest><pICMSUFDest>20.50</pICMSUFDest>"
    "<pICMSInter>7.00</pICMSInter><vICMSUFDest>13.50</vICMSUFDest></ICMSUFDest>"
    "<IBSCBS><CST>200</CST><cClassTrib>200003</cClassTrib><gIBSCBS><vBC>100.00</vBC>"
    "<gIBSUF><pIBSUF>0.1000</pIBSUF><gRed><pRedAliq>60.0000</pRedAliq>"
    "<pAliqEfet>0.0400</pAliqEfet></gRed><vIBSUF>0.04</vIBSUF></gIBSUF>"
    "<gIBSMun><pIBSMun>0.0000</pIBSMun><vIBSMun>0.00</vIBSMun></gIBSMun><vIBS>0.04</vIBS>"
    "<gCBS><pCBS>0.9000</pCBS><gDif><pDif>10.0000</pDif><vDif>0.09</vDif></gDif>"
    "<vCBS>0.81</vCBS></gCBS></gIBSCBS></IBSCBS>"
    "<IS><CSTIS>000</CSTIS><cClassTribIS>000001</cClassTribIS><vIS>1.00</vIS></IS>")
COBRANCA = ("<entrega><UF>PE</UF></entrega>"
            "<cobr><dup><nDup>001</nDup></dup><dup><nDup>002</nDup></dup></cobr>"
            "<pag><detPag><tPag>15</tPag><vPag>50.00</vPag></detPag>"
            "<detPag><tPag>01</tPag><vPag>25.00</vPag></detPag>"
            "<detPag><tPag>15</tPag><vPag>25.00</vPag></detPag></pag>")
DEST_EXTERIOR = ("<dest><idEstrangeiro>X1</idEstrangeiro><enderDest><UF>EX</UF></enderDest>"
                 "<indIEDest>9</indIEDest></dest>")


def chave(n):
    return f"{n:044d}"


def det(n, cfop="5102", icms=ICMS00, outros="", qcom="1.0000"):
    return (f'<det nItem="{n}"><prod><cProd>P{n}</cProd><xProd>Produto {n}</xProd>'
            f"<NCM>84818099</NCM><CFOP>{cfop}</CFOP><uCom>UN</uCom><qCom>{qcom}</qCom>"
            f"<vUnCom>100.00</vUnCom><vProd>100.00</vProd><indTot>1</indTot></prod>"
            f"<imposto><ICMS>{icms}</ICMS>{outros}</imposto></det>")


def nfe(n, emit, dest, uf_emit="SP", uf_dest="SP", tpNF="1", mod="55", tpAmb="1",
        cStat="100", crt="3", dets=None, extra="", dest_xml=None):
    if dest_xml is None and dest:
        dest_xml = (f"<dest><CNPJ>{dest}</CNPJ><enderDest><UF>{uf_dest}</UF></enderDest>"
                    f"<indIEDest>1</indIEDest></dest>")
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><nfeProc xmlns="{extrair.NS_NFE}" versao="4.00">'
        f'<NFe><infNFe Id="NFe{chave(n)}" versao="4.00">'
        f"<ide><natOp>Operação de teste</natOp><mod>{mod}</mod><serie>1</serie><nNF>{n}</nNF>"
        f"<dhEmi>2026-09-0{n}T10:00:00-03:00</dhEmi><tpNF>{tpNF}</tpNF><idDest>1</idDest>"
        f"<tpAmb>{tpAmb}</tpAmb><finNFe>1</finNFe><indFinal>0</indFinal><indPres>1</indPres></ide>"
        f"<emit><CNPJ>{emit}</CNPJ><enderEmit><UF>{uf_emit}</UF></enderEmit><IE>123</IE>"
        f"<CRT>{crt}</CRT></emit>{dest_xml or ''}{''.join(dets or [det(1)])}{extra}"
        f'</infNFe></NFe><protNFe versao="4.00"><infProt><tpAmb>{tpAmb}</tpAmb>'
        f"<chNFe>{chave(n)}</chNFe><cStat>{cStat}</cStat></infProt></protNFe></nfeProc>"
    ).encode("utf-8")


def evento_cancelamento(n):
    info = f"<chNFe>{chave(n)}</chNFe><tpEvento>110111</tpEvento>"
    return (f'<procEventoNFe xmlns="{extrair.NS_NFE}" versao="1.00"><evento><infEvento>{info}'
            f"</infEvento></evento><retEvento><infEvento><cStat>135</cStat>{info}</infEvento>"
            f"</retEvento></procEventoNFe>").encode("utf-8")


def cte(n):
    return (
        f'<cteProc xmlns="{extrair.NS_CTE}" versao="4.00"><CTe><infCte Id="CTe{chave(n)}">'
        f"<ide><CFOP>6353</CFOP><natOp>Transporte</natOp><mod>57</mod><serie>1</serie>"
        f"<nCT>{n}</nCT><dhEmi>2026-09-10T08:00:00-03:00</dhEmi><tpCTe>0</tpCTe>"
        f"<UFIni>SP</UFIni><UFFim>PR</UFFim><toma3><toma>0</toma></toma3></ide>"
        f"<emit><CNPJ>{TERCEIRO}</CNPJ><enderEmit><UF>SP</UF></enderEmit></emit>"
        f"<rem><CNPJ>{FILIAL}</CNPJ><enderReme><UF>SP</UF></enderReme></rem>"
        f"<dest><CNPJ>{CLIENTE}</CNPJ><enderDest><UF>PR</UF></enderDest></dest>"
        f"<vPrest><vTPrest>500.00</vTPrest><vRec>500.00</vRec></vPrest>"
        f"<imp><ICMS><ICMS00><CST>00</CST><vBC>500.00</vBC><pICMS>12.00</pICMS>"
        f"<vICMS>60.00</vICMS></ICMS00></ICMS></imp></infCte></CTe>"
        f"<protCTe><infProt><chCTe>{chave(n)}</chCTe><cStat>100</cStat></infProt></protCTe>"
        f"</cteProc>").encode("utf-8")


def lote():
    """Entradas na ordem do ZIP. A posição (a partir de 1) está no comentário."""
    terceiro = nfe(1, TERCEIRO, FILIAL, uf_emit="MG", crt="1", dets=[
        det(1, cfop="6102", icms=ICMSSN102),
        det(2, cfop="6101", icms=ICMS00.replace("18.00", "12.00"), qcom="0010.0000")])
    saida = nfe(3, FILIAL, CLIENTE, uf_dest="BA", extra=COBRANCA,
                dets=[det(1, cfop="6108", outros=OUTROS_TRIBUTOS)])
    return [
        ("lote/", None),                                                         # 1
        ("lote/desktop.ini", b"[.ShellClassInfo]\n"),                            # 2
        ("lote/entradas/terceiro.xml", terceiro),                                # 3
        ("lote/saidas/entrada_propria.xml",                                      # 4
         nfe(2, FILIAL, CLIENTE, uf_dest="RJ", tpNF="0", dets=[det(1, "2202", ICMS60)])),
        ("lote/saidas/saida.xml", saida),                                        # 5
        ("lote/saidas/nfce.xml",                                                 # 6
         nfe(4, FILIAL, None, mod="65", dets=[det(1, icms=ICMS90)])),
        ("lote/saidas/terceiro_copia.xml", terceiro),                            # 7
        ("lote/entradas/vazio.xml", b""),                                        # 8
        ("lote/entradas/cte.xml", cte(50)),                                      # 9
        ("lote/saidas/homologacao.xml", nfe(5, FILIAL, CLIENTE, tpAmb="2")),     # 10
        ("lote/saidas/saida_outra.xml", nfe(3, FILIAL, CLIENTE, uf_dest="BA")),  # 11
        ("lote/saidas/cancelada.xml", nfe(6, FILIAL, CLIENTE)),                  # 12
        ("lote/saidas/cancelada-evento.xml", evento_cancelamento(6)),            # 13
        ("lote/saidas/denegada.xml", nfe(7, FILIAL, CLIENTE, cStat="110")),      # 14
        ("lote/saidas/exportacao.xml", nfe(8, FILIAL, None, dest_xml=DEST_EXTERIOR)),  # 15
        ("lote/saidas/quebrado.xml", b"<nfeProc"),                               # 16
        ("lote/saidas/polos.xml", nfe(9, FILIAL, FILIAL)),                       # 17
    ]


def montar_zip(caminho, entradas):
    with zipfile.ZipFile(caminho, "w", zipfile.ZIP_DEFLATED) as z:
        for nome, dados in entradas:
            z.writestr(zipfile.ZipInfo(nome, date_time=(2026, 9, 1, 0, 0, 0)), dados or b"")


def montar_pasta(raiz, entradas):
    for nome, dados in entradas:
        if dados is not None:
            caminho = os.path.join(raiz, *nome.split("/"))
            os.makedirs(os.path.dirname(caminho), exist_ok=True)
            with open(caminho, "wb") as f:
                f.write(dados)


def ler_saida(pasta):
    with open(os.path.join(pasta, "inventario.json"), encoding="utf-8") as f:
        inventario = json.load(f)
    with open(os.path.join(pasta, "resumo.json"), encoding="utf-8") as f:
        resumo = json.load(f)
    with open(os.path.join(pasta, "itens.jsonl"), encoding="utf-8") as f:
        itens = {linha["ref"]: linha for linha in map(json.loads, f)}
    with open(os.path.join(pasta, "cte.jsonl"), encoding="utf-8") as f:
        ctes = [json.loads(linha) for linha in f]
    return inventario, resumo, itens, ctes


def rodar(script, *argumentos):
    return subprocess.run([sys.executable, "-I", "-B", os.path.join(MOTOR, script), *argumentos],
                          capture_output=True, text=True, encoding="utf-8")


class TesteClassificacao(unittest.TestCase):
    """Grupo, sentido e percurso pela visão da filial."""

    def visao(self, emit, dest, tpNF="1", mod="55", uf_emit="SP", uf_dest="RJ", **extras):
        doc = {"mod": mod, "tpNF": tpNF, "emit": {"CNPJ": emit, "UF": uf_emit}, **extras}
        if dest:
            doc["dest"] = {"CNPJ": dest, "UF": uf_dest}
        return extrair.classificar(doc, FILIAL)

    def test_quatro_grupos_e_sentido(self):
        casos = [
            ((TERCEIRO, FILIAL), ("TERCEIROS", "ENTRADA")),
            ((FILIAL, CLIENTE, "0"), ("PROPRIA_ENTRADA", "ENTRADA")),
            ((FILIAL, CLIENTE, "1"), ("PROPRIA_SAIDA", "SAIDA")),
            ((FILIAL, None, "1", "65"), ("NFCE_SAIDA", "SAIDA")),
        ]
        for argumentos, esperado in casos:
            visao = self.visao(*argumentos)
            self.assertEqual((visao["grupo"], visao["sentido"]), esperado)
            self.assertNotIn("revisar", visao)

    def test_filial_nos_dois_polos_segue_tpNF(self):
        self.assertEqual(self.visao(FILIAL, FILIAL, "1")["sentido"], "SAIDA")
        self.assertEqual(self.visao(FILIAL, FILIAL, "0")["sentido"], "ENTRADA")
        self.assertTrue(self.visao(FILIAL, FILIAL, "1")["filial_nos_dois_polos"])

    def test_sem_vinculo_pede_revisao(self):
        visao = self.visao(TERCEIRO, CLIENTE)
        self.assertEqual((visao["grupo"], visao["sentido"]), ("TERCEIROS", "REVISAR"))
        self.assertIn("revisar", visao)

    def test_percurso_invertido_so_na_entrada_propria(self):
        entrada = self.visao(FILIAL, CLIENTE, "0")
        self.assertEqual((entrada["uf_origem"], entrada["uf_destino"]), ("RJ", "SP"))
        saida = self.visao(FILIAL, CLIENTE, "1")
        self.assertEqual((saida["uf_origem"], saida["uf_destino"]), ("SP", "RJ"))
        terceiro = self.visao(TERCEIRO, FILIAL, uf_emit="MG", uf_dest="SP")
        self.assertEqual((terceiro["uf_origem"], terceiro["uf_destino"]), ("MG", "SP"))

    def test_uf_ausente_continua_ausente(self):
        visao = self.visao(FILIAL, None, "1", "65")
        self.assertEqual(visao["uf_origem"], "SP")
        self.assertNotIn("uf_destino", visao)

    def test_entrega_ou_retirada_divergente(self):
        self.assertTrue(self.visao(FILIAL, CLIENTE, uf_entrega="PE")["percurso_divergente"])
        self.assertFalse(self.visao(FILIAL, CLIENTE, uf_entrega="RJ")["percurso_divergente"])
        self.assertTrue(self.visao(FILIAL, CLIENTE, uf_retirada="MG")["percurso_divergente"])
        # Na entrada própria a retirada é comparada com a UF do destinatário da nota.
        self.assertFalse(self.visao(FILIAL, CLIENTE, "0", uf_retirada="RJ")["percurso_divergente"])


class TesteLote(unittest.TestCase):
    """Extração completa de um ZIP sintético."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.zip = os.path.join(cls.tmp.name, "lote.zip")
        cls.saida = os.path.join(cls.tmp.name, "saida")
        montar_zip(cls.zip, lote())
        extrair.extrair(cls.zip, FILIAL, cls.saida)
        cls.inventario, cls.resumo, cls.itens, cls.ctes = ler_saida(cls.saida)
        cls.entradas = {reg["posicao"]: reg for reg in cls.inventario["entradas"]}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_inventario_tem_uma_entrada_por_posicao(self):
        tratamentos = [self.entradas[p]["tratamento"] for p in range(1, 18)]
        self.assertEqual(tratamentos, [
            "PASTA", "AUXILIAR", "INCLUIDO", "INCLUIDO", "INCLUIDO", "INCLUIDO", "REPETIDO",
            "VAZIO", "CTE", "REJEITADO", "DIVERGENTE", "CANCELADO", "EVENTO", "REJEITADO",
            "INCLUIDO", "REJEITADO", "INCLUIDO"])
        self.assertTrue(all(reg["motivo"] for reg in self.entradas.values()))
        self.assertEqual(self.resumo["arquivos"]["entradas"], 17)
        self.assertEqual(self.resumo["arquivos"]["xml"], 15)          # sem pasta e auxiliar
        self.assertEqual(self.resumo["arquivos"]["xml_por_tratamento"]["INCLUIDO"], 6)

    def test_grupos_e_sentido(self):
        self.assertEqual(self.resumo["por_grupo"], {
            "TERCEIROS": {"documentos": 1, "itens": 2},
            "PROPRIA_ENTRADA": {"documentos": 1, "itens": 1},
            "PROPRIA_SAIDA": {"documentos": 3, "itens": 3},
            "NFCE_SAIDA": {"documentos": 1, "itens": 1}})
        self.assertEqual(self.resumo["por_sentido"]["ENTRADA"], {"documentos": 2, "itens": 3})
        self.assertEqual(self.resumo["por_sentido"]["SAIDA"], {"documentos": 4, "itens": 4})
        self.assertEqual(self.resumo["total"], {"documentos": 6, "itens": 7})
        self.assertEqual(self.resumo["filial_nos_dois_polos"]["documentos"], 1)
        self.assertEqual(self.itens["Z0017 / 1"]["sentido"], "SAIDA")

    def test_referencia_z_segue_a_posicao_no_zip(self):
        # A pasta e o arquivo auxiliar ocupam as posições 1 e 2.
        self.assertEqual(sorted(self.itens), [
            "Z0003 / 1", "Z0003 / 2", "Z0004 / 1", "Z0005 / 1", "Z0006 / 1", "Z0015 / 1",
            "Z0017 / 1"])
        self.assertEqual(self.itens["Z0003 / 2"]["arquivo"], "lote/entradas/terceiro.xml")
        self.assertEqual(self.itens["Z0003 / 2"]["chave"], chave(1))

    def test_percurso_invertido_na_entrada_propria(self):
        item = self.itens["Z0004 / 1"]
        self.assertEqual((item["grupo"], item["emit"]["UF"], item["dest"]["UF"]),
                         ("PROPRIA_ENTRADA", "SP", "RJ"))
        self.assertEqual((item["uf_origem"], item["uf_destino"]), ("RJ", "SP"))
        terceiro = self.itens["Z0003 / 1"]
        self.assertEqual((terceiro["uf_origem"], terceiro["uf_destino"]), ("MG", "SP"))

    def test_nfce_sem_destinatario_nao_ganha_uf(self):
        item = self.itens["Z0006 / 1"]
        self.assertNotIn("dest", item)
        self.assertNotIn("uf_destino", item)

    def test_entrega_divergente_do_percurso(self):
        self.assertTrue(self.itens["Z0005 / 1"]["percurso_divergente"])
        self.assertEqual(self.itens["Z0005 / 1"]["uf_entrega"], "PE")
        self.assertFalse(self.itens["Z0004 / 1"]["percurso_divergente"])
        self.assertEqual(self.resumo["percurso_divergente"], {"documentos": 1, "itens": 1})

    def test_picms_ausente_nao_e_zero(self):
        self.assertNotIn("pICMS", self.itens["Z0004 / 1"]["ICMS"])      # CST 60
        self.assertNotIn("pICMS", self.itens["Z0003 / 1"]["ICMS"])      # CSOSN 102
        self.assertEqual(self.itens["Z0006 / 1"]["ICMS"]["pICMS"], "0.00")
        self.assertEqual(self.resumo["pICMS"], {"positivo": 4, "zero": 1, "ausente": 2})
        self.assertEqual(self.resumo["tributos"]["ICMS"]["por_CST"]["60"]["itens"], 1)

    def test_csosn(self):
        icms = self.itens["Z0003 / 1"]["ICMS"]
        self.assertEqual(icms, {"grupo": "ICMSSN102", "orig": "1", "CSOSN": "102"})
        self.assertEqual(self.itens["Z0003 / 1"]["emit"]["CRT"], "1")
        self.assertEqual(self.resumo["csosn_por_sentido"],
                         {"ENTRADA": {"documentos": 1, "itens": 1}})

    def test_valores_ficam_como_texto_do_xml(self):
        item = self.itens["Z0003 / 2"]
        self.assertEqual(item["qCom"], "0010.0000")
        self.assertEqual(item["ICMS"]["pICMS"], "12.00")
        self.assertEqual(item["ICMS"]["CST"], "00")
        self.assertEqual(item["nItem"], "2")
        self.assertNotIn("CEST", item)                                   # tag ausente
        self.assertNotIn("vDesc", item)
        self.assertEqual(item["data"], "2026-09-01")

    def test_marca_da_suspensao_do_icms(self):
        for texto, marca in (("Saída com SUSPENSÃO do ICMS, art. 1", True), ("ICMS suspenso conforme o RICMS", True),
                             ("Suspensão do IPI. ICMS destacado", False), ("Sem observação", False)):
            with self.subTest(texto=texto):
                raiz = extrair.ET.fromstring("<nfeProc><NFe><infNFe Id='NFe1'><ide/><infAdic><infCpl>%s</infCpl></infAdic>"
                                             "</infNFe></NFe></nfeProc>" % texto)
                doc = extrair.ler_nfe(raiz)
                self.assertEqual(doc.get("cita_suspensao_icms", False), marca)
                self.assertNotIn(texto, repr(doc), "o texto das informações complementares não sai")

    def test_todos_os_tributos_e_grupos_aninhados(self):
        item = self.itens["Z0005 / 1"]
        self.assertEqual(item["IPI"], {"grupo": "IPITrib", "cEnq": "999", "CST": "50",
                                       "vBC": "100.00", "pIPI": "5.00", "vIPI": "5.00"})
        self.assertEqual(item["PIS"]["grupo"], "PISAliq")
        self.assertEqual(item["COFINS"]["pCOFINS"], "7.60")
        self.assertEqual(item["ICMSUFDest"]["pICMSUFDest"], "20.50")
        self.assertEqual(item["IS"], {"grupo": "IS", "CSTIS": "000",
                                      "cClassTribIS": "000001", "vIS": "1.00"})
        self.assertEqual(item["IBSCBS"], {
            "grupo": "gIBSCBS", "CST": "200", "cClassTrib": "200003", "vBC": "100.00",
            "gIBSUF.pIBSUF": "0.1000", "gIBSUF.gRed.pRedAliq": "60.0000",
            "gIBSUF.gRed.pAliqEfet": "0.0400", "gIBSUF.vIBSUF": "0.04",
            "gIBSMun.pIBSMun": "0.0000", "gIBSMun.vIBSMun": "0.00", "vIBS": "0.04",
            "gCBS.pCBS": "0.9000", "gCBS.gDif.pDif": "10.0000", "gCBS.gDif.vDif": "0.09",
            "gCBS.vCBS": "0.81"})
        self.assertNotIn("IPI", self.itens["Z0004 / 1"])                 # grupo ausente
        self.assertEqual(self.resumo["tributos"]["IBSCBS"]["itens"], 1)
        self.assertEqual(self.resumo["tributos"]["ICMS"]["itens"], 7)

    def test_duplicatas_e_formas_de_pagamento(self):
        item = self.itens["Z0005 / 1"]
        self.assertEqual(item["nDup"], 2)
        self.assertEqual(item["tPag"], ["01", "15"])                     # ordenada, sem repetir
        self.assertEqual(self.itens["Z0004 / 1"]["nDup"], 0)
        self.assertEqual(self.itens["Z0004 / 1"]["tPag"], [])

    def test_id_estrangeiro_do_destinatario(self):
        self.assertEqual(self.itens["Z0015 / 1"]["dest"]["idEstrangeiro"], "X1")
        self.assertEqual(self.itens["Z0015 / 1"]["uf_destino"], "EX")
        self.assertNotIn("idEstrangeiro", self.itens["Z0005 / 1"]["dest"])

    def test_chave_repetida_e_conteudo_divergente(self):
        repetido, divergente = self.entradas[7], self.entradas[11]
        self.assertEqual(repetido["primeira_ocorrencia"], "Z0003")
        self.assertEqual(repetido["chave"], chave(1))
        self.assertEqual(divergente["primeira_ocorrencia"], "Z0005")
        self.assertIn("CHAVE_COM_CONTEUDO_DIVERGENTE", self.entradas[5]["alertas"])
        self.assertNotIn("alertas", self.entradas[3])
        self.assertFalse([ref for ref in self.itens if ref.startswith(("Z0007", "Z0011"))])

    def test_vazio_homologacao_denegada_e_malformado(self):
        self.assertEqual(self.entradas[8]["tamanho"], 0)
        self.assertIn("tpAmb", self.entradas[10]["motivo"])
        self.assertIn("cStat 110", self.entradas[14]["motivo"])
        self.assertIn("malformado", self.entradas[16]["motivo"])

    def test_cancelamento_por_evento_do_lote(self):
        self.assertEqual(self.entradas[12]["motivo"], "evento de cancelamento em Z0013")
        self.assertFalse([ref for ref in self.itens if ref.startswith("Z0012")])

    def test_nome_que_sugere_cancelamento_vira_alerta(self):
        with tempfile.TemporaryDirectory() as tmp:
            origem = os.path.join(tmp, "lote.zip")
            montar_zip(origem, [("a-procNFe-canc.xml", nfe(1, FILIAL, CLIENTE))])
            resumo = extrair.extrair(origem, FILIAL, os.path.join(tmp, "saida"))
        self.assertEqual(resumo["arquivos"]["por_tratamento"], {"INCLUIDO": 1})
        self.assertEqual(resumo["arquivos"]["alertas"], {"NOME_SUGERE_CANCELAMENTO": 1})

    def test_cte_fica_separado(self):
        self.assertEqual(len(self.ctes), 1)
        registro = self.ctes[0]
        self.assertEqual((registro["ref"], registro["CFOP"], registro["mod"]),
                         ("Z0009", "6353", "57"))
        self.assertEqual((registro["UFIni"], registro["UFFim"]), ("SP", "PR"))
        self.assertEqual((registro["toma"], registro["tomador_papel"]), ("0", "rem"))
        self.assertTrue(registro["tomador_e_filial"])
        self.assertEqual(registro["ICMS"]["grupo"], "ICMS00")
        self.assertEqual(registro["vTPrest"], "500.00")
        self.assertEqual(self.resumo["cte"], {"documentos": 1})
        self.assertNotIn(chave(50), [item["chave"] for item in self.itens.values()])

    def test_pasta_usa_caminho_relativo(self):
        with tempfile.TemporaryDirectory() as tmp:
            origem = os.path.join(tmp, "xmls")
            montar_pasta(origem, lote())
            resumo = extrair.extrair(origem, FILIAL, os.path.join(tmp, "saida"))
            _, _, itens, _ = ler_saida(os.path.join(tmp, "saida"))
            self.assertEqual(resumo["total"], {"documentos": 6, "itens": 7})
            self.assertIn("lote/saidas/saida.xml / 1", itens)
            achado = localizar.localizar(origem, "lote/saidas/saida.xml / 1")
            self.assertEqual(achado["item"]["CFOP"], "6108")

    def test_cnpj_invalido(self):
        with self.assertRaises(extrair.ErroLote):
            extrair.extrair(self.zip, "123", os.path.join(self.tmp.name, "nao_criar"))
        self.assertEqual(extrair.normalizar_cnpj("11.111.111/0001-91"), FILIAL)


class TesteLinhaDeComando(unittest.TestCase):
    """extrair.py e localizar.py rodando com python3 -I."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.zip = os.path.join(cls.tmp.name, "lote.zip")
        montar_zip(cls.zip, lote())
        cls.saidas = [os.path.join(cls.tmp.name, nome) for nome in ("a", "b")]
        cls.execucoes = [rodar("extrair.py", cls.zip, FILIAL, saida) for saida in cls.saidas]
        cls.inventario = os.path.join(cls.saidas[0], "inventario.json")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_duas_execucoes_geram_os_mesmos_bytes(self):
        for execucao in self.execucoes:
            self.assertEqual(execucao.returncode, 0, execucao.stderr)
        for nome in ("inventario.json", "itens.jsonl", "resumo.json", "cte.jsonl"):
            with open(os.path.join(self.saidas[0], nome), "rb") as f:
                primeira = f.read()
            with open(os.path.join(self.saidas[1], nome), "rb") as f:
                self.assertEqual(primeira, f.read(), nome)
            self.assertTrue(primeira.endswith(b"\n"))
            self.assertNotIn(b"\r", primeira)

    def test_uso_incorreto(self):
        self.assertEqual(rodar("extrair.py", self.zip).returncode, 2)
        self.assertEqual(rodar("extrair.py", self.zip + ".nada", FILIAL, self.saidas[0]).returncode, 1)

    def test_localizar_com_inventario_devolve_a_linha_de_itens(self):
        execucao = rodar("localizar.py", self.zip, "Z0005 / 1", "--inventario", self.inventario)
        self.assertEqual(execucao.returncode, 0, execucao.stderr)
        achado = json.loads(execucao.stdout)
        _, _, itens, _ = ler_saida(self.saidas[0])
        self.assertEqual(achado["item"], itens["Z0005 / 1"])
        self.assertEqual(achado["arquivo"], "lote/saidas/saida.xml")
        self.assertEqual(achado["inventario"]["tratamento"], "INCLUIDO")

    def test_localizar_sem_inventario_nao_inventa_a_visao_da_filial(self):
        execucao = rodar("localizar.py", self.zip, "Z0003 / 2")
        self.assertEqual(execucao.returncode, 0, execucao.stderr)
        item = json.loads(execucao.stdout)["item"]
        self.assertEqual((item["CFOP"], item["ICMS"]["pICMS"]), ("6101", "12.00"))
        self.assertNotIn("grupo", item)
        self.assertNotIn("sentido", item)

    def test_localizar_trecho_xml(self):
        execucao = rodar("localizar.py", self.zip, "z3/2", "--xml")
        self.assertEqual(execucao.returncode, 0, execucao.stderr)
        self.assertTrue(execucao.stdout.startswith('<det nItem="2">'))

    def test_localizar_nao_acha(self):
        for referencia in ("Z0099 / 1", "Z0003 / 9", "Z0001 / 1", "Z0008 / 1"):
            self.assertEqual(rodar("localizar.py", self.zip, referencia).returncode, 1, referencia)

    def test_localizar_recusa_zip_recompactado(self):
        outro = os.path.join(self.tmp.name, "recompactado.zip")
        montar_zip(outro, lote()[1:])                    # sem a pasta: as posições mudam
        execucao = rodar("localizar.py", outro, "Z0005 / 1", "--inventario", self.inventario)
        self.assertEqual(execucao.returncode, 3)
        self.assertIn("inventário não corresponde", execucao.stderr)

    def test_separar_referencia(self):
        self.assertEqual(localizar.separar_referencia("Z0252 / 2"), ("Z0252", "2"))
        self.assertEqual(localizar.separar_referencia("z252/02"), ("Z0252", "2"))
        self.assertEqual(localizar.separar_referencia("Z12345 / 10"), ("Z12345", "10"))
        self.assertEqual(localizar.separar_referencia("a/b.xml / 3"), ("a/b.xml", "3"))
        self.assertEqual(localizar.separar_referencia("Z0007"), ("Z0007", None))


class TesteSemDadoDeCliente(unittest.TestCase):
    """Os arquivos do extrator só podem citar os CNPJs fictícios dos testes."""

    def test_sem_cnpj_ou_chave_real(self):
        ficticios = {FILIAL, TERCEIRO, CLIENTE}
        arquivos = ("extrair.py", "localizar.py", "ESQUEMA.md",
                    os.path.join("testes", "test_extrair.py"))
        for nome in arquivos:
            caminho = os.path.join(MOTOR, nome)
            if not os.path.exists(caminho):
                continue
            with open(caminho, encoding="utf-8") as f:
                longos = set(re.findall(r"\d{11,}", f.read()))
            self.assertEqual(longos - ficticios, set(), nome)


if __name__ == "__main__":
    unittest.main()

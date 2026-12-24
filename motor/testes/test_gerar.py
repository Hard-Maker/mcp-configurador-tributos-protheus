# Testes de motor/gerar.py (casos G1 a G11 da especificação, mais G12 a G15 da revisão adversarial).
# Rodar na raiz do repositório:
#
#   python3 -I motor/testes/test_gerar.py
#
# Usam o modelo de docs/ (sem dado de cliente) e itens fictícios montados aqui.
# Os testes que gravam o .xlsx dependem de motor/xlsx.py e são pulados enquanto ele não existir.

import collections
import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest
from decimal import Decimal

MOTOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
sys.path.insert(0, MOTOR)

import comum  # noqa: E402
import gerar  # noqa: E402

TEM_XLSX = gerar.xlsx is not None
MODELO = gerar.MODELO_PADRAO
FILIAL = "11111111000191"
CLIENTE = "22222222000191"
NCM = "01012100"
_sequencia = [0]
_modelo = []


def modelo():
    if not _modelo:
        _modelo.append(gerar.carregar_modelo(MODELO, assinatura=TEM_XLSX))
    return _modelo[0]


def item(**campos):
    """Item fictício de NF-e de emissão própria, saída interna SP, CST 00 a 18%."""
    _sequencia[0] += 1
    n = _sequencia[0]
    base = {
        "ref": "Z%04d / 1" % n, "chave": "CHAVE%04d" % n, "mod": "55", "data": "2030-01-10",
        "grupo": "PROPRIA_SAIDA", "sentido": "SAIDA", "finNFe": "1", "CFOP": "5102",
        "uf_origem": "SP", "uf_destino": "SP", "indFinal": "0", "natOp": "Venda",
        "emit": {"CNPJ": FILIAL, "UF": "SP", "CRT": "3"},
        "dest": {"CNPJ": CLIENTE, "UF": "SP", "indIEDest": "1"},
        "NCM": NCM, "cProd": "101", "xProd": "PRODUTO FICTICIO", "nDup": 1, "tPag": ["15"], "vProd": "100.00",
        "ICMS": {"grupo": "ICMS00", "orig": "0", "CST": "00", "vBC": "100.00", "pICMS": "18.00", "vICMS": "18.00"},
        "IPI": {"grupo": "IPINT", "CST": "53", "cEnq": "999"},
        "PIS": {"grupo": "PISAliq", "CST": "01", "vBC": "82.00", "pPIS": "1.6500"},
        "COFINS": {"grupo": "COFINSAliq", "CST": "01", "vBC": "82.00", "pCOFINS": "7.6000"},
        "IBSCBS": {"CST": "000", "cClassTrib": "000001", "gCBS.pCBS": "0.9000",
                   "gIBSUF.pIBSUF": "0.1000", "gIBSMun.pIBSMun": "0.0000"},
    }
    for nome, valor in campos.items():
        if isinstance(valor, dict) and isinstance(base.get(nome), dict):
            mesclado = dict(base[nome])
            mesclado.update(valor)
            base[nome] = {k: v for k, v in mesclado.items() if v is not None}
        else:
            base[nome] = valor
    return base


def contexto(uf="SP", sem_difal=False, **params):
    p = gerar.ler_parametros(None)
    p.update(params)
    return gerar.Contexto(modelo(), p, FILIAL, uf, ("2030-01-10", "2030-01-10"), sem_difal)


def jornada(itens, uf="SP", sem_difal=False):
    acc = gerar.acumular(itens, FILIAL, sem_difal)
    ctx = contexto(uf, sem_difal)
    linhas, pendencias, perfis = gerar.montar_jornada(acc, ctx.modelo, ctx.params, ctx)
    return linhas, pendencias, perfis, ctx


def do_tributo(linhas, tributo, cfop=None):
    return [l for l in linhas if l["tributo"] == tributo and (cfop is None or l["cfop"] == cfop)]


def celula(linhas, tributo, col, cfop=None):
    achadas = do_tributo(linhas, tributo, cfop)
    assert len(achadas) == 1, (tributo, cfop, len(achadas))
    return achadas[0]["celulas"].get(col)


class G1Tratamento(unittest.TestCase):
    def T(self, it, tributo):
        return gerar.tratamento(it, tributo)

    def test_tratamento_de_cada_tributo(self):
        self.assertEqual(self.T(item(ICMS={"CST": "20", "pRedBC": "33.3300"}), "ICMS"), ("20", "POSITIVO", "33.33", None))
        self.assertEqual(self.T(item(ICMS={"CST": "51", "pICMS": None, "pDif": "100.0000"}), "ICMS"),
                         ("51", "AUSENTE", None, "100"))
        self.assertEqual(self.T(item(ICMS={"CST": None, "CSOSN": "101", "pCredSN": "1.25"}), "ICMS SIMP.NAC"),
                         ("101", "POSITIVO"))
        st = item(ICMS={"CST": "10", "pICMSST": "18.00", "vICMSST": "1.00", "pRedBCST": "10.0000"})
        self.assertEqual(self.T(st, "ICMSST"), ("10", "POSITIVO", "10"))
        self.assertEqual(self.T(item(), "IPI"), ("53", "AUSENTE"))
        self.assertEqual(self.T(item(IPI={"CST": "50", "pIPI": "5.00"}), "IPI"), ("50", "POSITIVO"))
        self.assertEqual(self.T(item(), "PIS"), ("01", "1.65"))
        self.assertEqual(self.T(item(), "COF"), ("01", "7.6"))
        ibs = item(IBSCBS={"gCBS.gRed.pRedAliq": "60.0000", "gCBS.gDif.pDif": "10.0000"})
        self.assertEqual(self.T(ibs, "CBSFED"), ("000", "000001", "0.9", "60", "10"))
        self.assertEqual(self.T(ibs, "IBSEST"), ("000", "000001", "0.1", None, None))
        self.assertEqual(self.T(ibs, "IBSMUN"), ("000", "000001", "0", None, None))
        reg = item(IBSCBS={"gTribRegular.CSTReg": "000", "gTribRegular.cClassTribReg": "000001",
                           "gTribRegular.pAliqEfetRegCBS": "0.9000"})
        self.assertEqual(self.T(reg, "CBSREG"), ("000", "000001", "0.9"))
        self.assertEqual(self.T(item(II={"vII": "10.00"}), "II"), ())
        difal = item(ICMSUFDest={"pICMSUFDest": "18.00", "vICMSUFDest": "5.00", "pFCPUFDest": "0.00",
                                 "vFCPUFDest": "0.00"})
        self.assertEqual(self.T(difal, "DIFAL"), ("POSITIVO",))
        self.assertEqual(self.T(difal, "FCPCMP"), ("ZERO",))

    def test_universo_do_tributo(self):
        nomes = [t for t, _ in gerar.tributos_do_item(item(ICMS={"CST": None, "CSOSN": "102"}), gerar.ORDEM_TRIBUTOS)]
        self.assertIn("ICMS SIMP.NAC", nomes)
        self.assertNotIn("ICMS", nomes)
        self.assertNotIn("DIFAL", nomes)


class G2Agrupamento(unittest.TestCase):
    def test_um_tratamento_da_all(self):
        linhas, pendencias, _, _ = jornada([item(cProd="101"), item(cProd="102")])
        icms = do_tributo(linhas, "ICMS")
        self.assertEqual([l["produtos"] for l in icms], ["ALL"])
        self.assertTrue(icms[0]["celulas"]["AU"].valor.startswith("ALL - "))
        self.assertEqual(pendencias, [])

    def test_produtos_disjuntos_e_conflito(self):
        reducao = {"CST": "20", "pRedBC": "33.3300"}
        itens = [item(cProd="101"), item(cProd="102", ICMS=reducao),
                 item(cProd="103"), item(cProd="103", ICMS=reducao)]
        linhas, pendencias, perfis, _ = jornada(itens)
        icms = do_tributo(linhas, "ICMS")
        self.assertEqual(sorted(l["produtos"] for l in icms), [["101"], ["102"]])
        self.assertEqual(icms[0]["celulas"]["AU"].valor, "PRODUTOS: 101")
        self.assertEqual(len(pendencias), 1)
        self.assertEqual((pendencias[0]["tipo"], pendencias[0]["produtos"], pendencias[0]["itens"]),
                         ("PERFIL_INSEPARAVEL", ["103"], 2))
        self.assertEqual(set(perfis), {l["id"] for l in icms})
        self.assertEqual(perfis[icms[0]["id"]]["alerta"], "lista estática; produto novo não entra (vai pela TES)")

    def test_tratamento_so_com_produtos_em_conflito_nao_gera_linha(self):
        isento = {"CST": "40", "pICMS": None, "vBC": None, "vICMS": None}
        linhas, pendencias, _, _ = jornada([item(cProd="101"), item(cProd="103"), item(cProd="103", ICMS=isento)])
        icms = do_tributo(linhas, "ICMS")
        self.assertEqual([(l["T"][0], l["produtos"]) for l in icms], [("00", ["101"])])
        self.assertEqual(pendencias[0]["produtos"], ["103"])


class G3Sobreposicao(unittest.TestCase):
    def linha(self, ident, produtos, cfop="5102", ar=None):
        return {"id": ident, "tributo": "ICMS", "cfop": cfop, "ar": ar, "participantes": "ALL", "produtos": produtos}

    def test_all_com_lista_no_mesmo_cfop(self):
        with self.assertRaises(gerar.ErroSobreposicao):
            gerar.verificar_sobreposicao([self.linha("A", "ALL"), self.linha("B", ["101"])])

    def test_listas_que_se_cruzam(self):
        with self.assertRaises(gerar.ErroSobreposicao) as erro:
            gerar.verificar_sobreposicao([self.linha("A", ["101", "102"]), self.linha("B", ["102", "103"])])
        self.assertEqual(erro.exception.pares, [("A", "B")])

    def test_linhas_separaveis(self):
        rotulos = modelo().listas["tbListaOrigemDestino"]
        self.assertEqual(gerar.verificar_sobreposicao([
            self.linha("A", ["101"]), self.linha("B", ["102"]), self.linha("C", "ALL", cfop="6102"),
            self.linha("D", "ALL", cfop="5405", ar=rotulos[0]), self.linha("E", "ALL", cfop="5405", ar=rotulos[2]),
        ]), 0)


class G4Autoconferencia(unittest.TestCase):
    def test_nfce_sem_uf_de_destino_enquadra_em_000001(self):
        itens = [item(mod="65", grupo="NFCE_SAIDA", uf_destino=None, dest=None, cProd="101"),
                 item(cProd="102")]
        linhas, pendencias, _, ctx = jornada(itens)
        icms = do_tributo(linhas, "ICMS")[0]
        self.assertTrue(icms["ar"].startswith("000001"))
        self.assertEqual(icms["inferidos"], 1)
        self.assertEqual(icms["celulas"]["AR"].estado, "S")
        r = gerar.autoconferir(None, linhas, pendencias, ctx, itens)
        self.assertTrue(r["ok"], r)

    def test_item_em_duas_linhas_e_tratamento_divergente(self):
        itens = [item(cProd="101"), item(cProd="102")]
        linhas, pendencias, _, ctx = jornada(itens)
        icms = do_tributo(linhas, "ICMS")[0]
        copia = dict(icms, id="Lcopia")
        r = gerar.autoconferir(None, linhas + [copia], pendencias, ctx, itens)
        self.assertFalse(r["ok"])
        self.assertEqual(r["itens_em_mais_de_uma_linha"], {"ICMS": 2})
        icms["T"] = ("20",) + icms["T"][1:]
        r = gerar.autoconferir(None, linhas, pendencias, ctx, itens)
        self.assertFalse(r["ok"])
        self.assertEqual(r["tratamento_divergente"], {"ICMS": 2})

    def test_pendencia_cobre_os_itens_sem_linha(self):
        reducao = {"CST": "20", "pRedBC": "33.3300"}
        itens = [item(cProd="101"), item(cProd="103"), item(cProd="103", ICMS=reducao)]
        linhas, pendencias, _, ctx = jornada(itens)
        r = gerar.autoconferir(None, linhas, pendencias, ctx, itens)
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["itens_sem_linha"]["ICMS"], 2)


class G5PerfilDeUf(unittest.TestCase):
    def ar(self, pares, uf="SP", inferidos=0):
        return gerar.escolher_ar(collections.Counter(pares), inferidos, modelo().listas["tbListaOrigemDestino"], uf)

    def test_rotulos(self):
        p = self.ar({("SP", "SP"): 2})
        self.assertEqual((p.valor[:6], p.estado), ("000001", "O"))
        p = self.ar({("SP", "MG"): 1})
        self.assertEqual((p.valor[:6], p.estado), ("000003", "S"))
        p = self.ar({("EX", "SP"): 1})
        self.assertEqual((p.valor[:6], p.estado), ("000002", "S"))
        self.assertIn("EX", p.pergunta)
        p = self.ar({("SP", "SP"): 1}, inferidos=1)
        self.assertEqual((p.valor[:6], p.estado), ("000001", "S"))
        self.assertIn("NFC-e", p.justificativa)

    def test_sem_rotulo_que_cubra(self):
        p = self.ar({("SP", "SP"): 1, ("SP", None): 1})
        self.assertEqual((p.valor, p.estado), (None, "P"))
        p = self.ar({("RJ", "RJ"): 1}, uf="RJ")
        self.assertEqual((p.valor, p.estado), (None, "P"))
        self.assertIn("RJ", p.pergunta)


class G6Aliquota(unittest.TestCase):
    def test_k(self):
        itens = [item(), item(CFOP="5405", ICMS={"pICMS": "0.00", "vICMS": "0.00"})]
        linhas, _, _, _ = jornada(itens)
        k = celula(linhas, "IPI", "K", "5102")
        self.assertEqual((k.valor, k.estado), (None, "P"))
        self.assertTrue(k.sugestao.startswith("ALQ007"))
        k = celula(linhas, "ICMS", "K", "5405")
        self.assertEqual((k.valor, k.tipo, k.estado), (Decimal(0), "número", "O"))
        k = celula(linhas, "PIS", "K", "5102")
        self.assertEqual((comum.num(k.valor), k.estado), ("0.0165", "O"))
        k = celula(linhas, "ICMS", "K", "5102")
        self.assertEqual((k.valor, k.estado), ("ALQ001 - REGRA NCM", "S"))


class G7Memoria(unittest.TestCase):
    def icms(self, cfop, vbc, vipi, cprod="101"):
        vicms = str(comum.arredondar(Decimal(vbc) * Decimal("0.18")))
        return item(CFOP=cfop, cProd=cprod, vProd="1000.00", IPI={"vIPI": vipi},
                    ICMS={"vBC": vbc, "vICMS": vicms})

    def test_hipoteses_do_icms(self):
        itens = [self.icms("5101", "1050.00", "50.00"), self.icms("5102", "1000.00", "50.00"),
                 self.icms("5103", "1000.00", None), self.icms("5104", "1050.00", "50.00"),
                 self.icms("5104", "1000.00", "50.00", cprod="102")]
        linhas, _, _, _ = jornada(itens)
        i = celula(linhas, "ICMS", "I", "5101")
        self.assertEqual((i.valor, i.estado), (gerar.ICMS_COM_IPI, "S"))
        self.assertIn("C1", i.pergunta)
        self.assertTrue(celula(linhas, "ICMS", "I", "5102").valor.startswith("BC0001"))
        self.assertTrue(celula(linhas, "ICMS", "I", "5103").valor.startswith("BC0001"))
        i = celula(linhas, "ICMS", "I", "5104")
        self.assertEqual((i.valor, i.estado, i.pendencia), (None, "P", "MEMORIA_MISTA"))

    def test_bc0002_e_bc0003(self):
        isento = {"CST": "40", "pICMS": None, "vICMS": None}
        itens = [item(), item(CFOP="5103", ICMS=dict(isento, vBC=None)), item(CFOP="5104", ICMS=dict(isento)),
                 item(CFOP="5105", ICMS={"pICMS": "0.00", "vICMS": "0.00", "vBC": "0.00"})]
        linhas, _, _, _ = jornada(itens)
        self.assertTrue(celula(linhas, "PIS", "I", "5102").valor.startswith("BC0002"))
        self.assertTrue(celula(linhas, "COF", "I", "5102").valor.startswith("BC0002"))
        i = celula(linhas, "ICMS", "I", "5103")
        self.assertTrue(i.valor.startswith("BC0003"))
        self.assertIn("R13", i.alerta)
        self.assertEqual(celula(linhas, "ICMS", "I", "5104").estado, "P")      # CST 40 com vBC
        self.assertEqual(celula(linhas, "ICMS", "I", "5105").estado, "P")      # CST 00 com alíquota zero


class G8Escrituracao(unittest.TestCase):
    def test_livro(self):
        isento = {"CST": "40", "pICMS": None, "vBC": None, "vICMS": None}
        itens = [item(), item(CFOP="5103", ICMS=isento),
                 item(CFOP="1202", sentido="ENTRADA", grupo="PROPRIA_ENTRADA")]
        linhas, _, _, _ = jornada(itens)
        self.assertEqual(celula(linhas, "ICMS", "AG", "5102").valor, "1-Tributado")
        self.assertEqual(celula(linhas, "ICMS", "AG", "5103").valor, "2-Isento")
        self.assertEqual(celula(linhas, "ICMS", "AG", "1202").estado, "P")

    def test_total_da_nota_pela_duplicata(self):
        ipi = {"CST": "50", "pIPI": "5.00", "vIPI": "5.00", "vBC": "100.00"}
        itens = [item(IPI=ipi), item(CFOP="5101", IPI=ipi, nDup=0, tPag=["90"]),
                 item(CFOP="5103", IPI=ipi), item(CFOP="5103", IPI=ipi, nDup=0, tPag=["90"])]
        linhas, _, _, _ = jornada(itens)
        self.assertEqual(celula(linhas, "IPI", "AH", "5102").valor, "6-Soma NF e Duplicata")
        self.assertEqual(celula(linhas, "IPI", "AH", "5101").valor, "5-Soma Total NF")
        self.assertEqual(celula(linhas, "IPI", "AH", "5103").estado, "P")
        self.assertEqual(celula(linhas, "ICMS", "AH", "5102").valor, "1-Sem Ação")

    def test_codigo_de_escrituracao(self):
        ipi = {"CST": "49", "pIPI": "5.00", "vIPI": "5.00", "vBC": "100.00"}
        itens = [item(IPI=ipi), item(CFOP="5101", IPI=ipi, nDup=0, tPag=["90"])]
        linhas, _, _, _ = jornada(itens)
        ae = celula(linhas, "ICMS", "AE", "5102")
        self.assertEqual((ae.valor, ae.estado), ("IC0001 - ICMS | CST 00", "S"))
        for cfop in ("5101", "5102"):
            ae = celula(linhas, "IPI", "AE", cfop)
            self.assertEqual((ae.valor, ae.estado), (None, "P"))
        sugestoes = sorted(celula(linhas, "IPI", "AE", c).sugestao for c in ("5101", "5102"))
        self.assertEqual(sugestoes, ["IP4901 - IPI | CST 49", "IP4902 - IPI | CST 49"])


class PontosDoLote(unittest.TestCase):
    """PONTO_DO_LOTE: o que se repetiu nos mapas e vai ao Fiscal sem mudar célula nem linha."""

    def codigos(self, **campos):
        return list(gerar.pontos_do_item(item(**campos)))

    def test_item_normal_nao_levanta_nada(self):
        self.assertEqual(self.codigos(), [])
        self.assertEqual(gerar.pendencias_do_lote(gerar.acumular([item()], FILIAL)), [])

    def test_cada_ponto(self):
        entrada = {"sentido": "ENTRADA", "grupo": "PROPRIA_ENTRADA", "CFOP": "1202"}
        credito = {"PIS": {"CST": "50", "pPIS": "0.6500"}, "COFINS": {"CST": "50", "pCOFINS": "3.0000"}, "IPI": {"CST": "03"}}
        self.assertEqual(self.codigos(**entrada), ["CST_SAIDA_NA_ENTRADA"])
        self.assertEqual(self.codigos(**dict(entrada, **credito)), ["CREDITO_COM_ALIQUOTA_CUMULATIVA"])
        self.assertEqual(self.codigos(ICMS={"vBC": "60.00", "vICMS": "10.80"}), ["CST_00_COM_ICMS_MENOR"])
        self.assertEqual(self.codigos(dest={"indIEDest": "9", "IE": "123"}), ["IE_COMO_NAO_CONTRIBUINTE"])
        self.assertEqual(self.codigos(dest={"indIEDest": "9", "IE": "ISENTO"}), [])
        self.assertEqual(self.codigos(cita_suspensao_icms=True), ["SUSPENSAO_COM_ICMS"])
        sem_grupo = item()
        del sem_grupo["IBSCBS"]
        self.assertEqual(list(gerar.pontos_do_item(sem_grupo)), ["SEM_GRUPO_IBSCBS"])
        self.assertEqual(list(gerar.pontos_do_item(dict(sem_grupo, data="2025-12-31"))), [])
        self.assertEqual(list(gerar.pontos_do_item(dict(sem_grupo, emit={"CNPJ": FILIAL, "CRT": "1"}))), [])

    def test_uma_pendencia_por_ponto_e_por_ncm(self):
        importacao = {"sentido": "ENTRADA", "grupo": "PROPRIA_ENTRADA", "CFOP": "3102", "IPI": {"CST": "00"}, "PIS": {"CST": "50"}}
        itens = [item(cita_suspensao_icms=True), item(cita_suspensao_icms=True),
                 item(**dict(importacao, COFINS={"CST": "50", "pCOFINS": "9.6500"})),
                 item(**dict(importacao, COFINS={"CST": "50", "pCOFINS": "10.6500"}))]
        pendencias = gerar.pendencias_do_lote(gerar.acumular(itens, FILIAL))
        self.assertEqual([(p["tipo"], p["itens"], p["escopo"]) for p in pendencias], [("PONTO_DO_LOTE", 2, "global")] * 2)
        self.assertIn("9.65% e 10.65%", pendencias[1]["pergunta"])
        self.assertEqual(len({p["id"] for p in pendencias}), 2)


class G9RegrasPorNcm(unittest.TestCase):
    def ncm(self, itens, sem_difal=False):
        acc = gerar.acumular(itens, FILIAL, sem_difal)
        return gerar.montar_ncm(acc, contexto(sem_difal=sem_difal))

    def test_conflito_de_aliquota(self):
        linhas, pendencias, _ = self.ncm([item(), item(ICMS={"pICMS": "12.00"}), item(NCM="01012900")])
        self.assertEqual([(l["ncm"], l["tributo"], l["aliquota"]) for l in linhas],
                         [(NCM, "ICMS", "12"), (NCM, "ICMS", "18"), ("01012900", "ICMS", "18")])
        self.assertEqual([p["tipo"] for p in pendencias], ["CONFLITO_ALIQUOTA_NCM"])
        self.assertIn("alíquota 12; alíquota 18", pendencias[0]["pergunta"])
        self.assertEqual([v["itens"] for v in pendencias[0]["variacoes"]], [1, 1])
        em_conflito, em_conflito_2, sozinha = (l["celulas"]["D"] for l in linhas)
        for d in (em_conflito, em_conflito_2):
            self.assertEqual((d.valor, d.estado), ("PRODUTO FICTICIO | " + gerar.VALIDAR_CONFLITO, "S"))
        self.assertEqual((sozinha.valor, sozinha.estado, sozinha.origem), ("PRODUTO FICTICIO", "O", "xml"))
        self.assertEqual([l["conflito"] for l in linhas], [True, True, False])

    def test_situacao_e_descricao(self):
        itens = [item(xProd="CAFE  TORRADO 500G"), item(xProd="CAFE TORRADO 500G"), item(xProd="CAFE MOIDO"),
                 item(NCM="01012900", xProd=None)]
        linhas, _, _ = self.ncm(itens)
        com, sem = linhas
        self.assertEqual({l["celulas"]["B"].valor for l in linhas}, {"Regra Criada, Pendente Validação"})
        self.assertEqual(com["celulas"]["B"].estado, "S")
        d = com["celulas"]["D"]
        self.assertEqual((d.valor, d.estado), ("CAFE TORRADO 500G (e mais 1 descrição)", "O"))
        self.assertEqual((sem["celulas"]["D"].valor, sem["celulas"]["D"].estado), (gerar.VALIDAR_NCM, "S"))
        acc = gerar.acumular(itens, FILIAL)
        informada, _, _ = gerar.montar_ncm(acc, contexto(descricoes_ncm={NCM: " Cavalos reprodutores "}))
        d = informada[0]["celulas"]["D"]
        self.assertEqual((d.valor, d.estado, d.origem), ("Cavalos reprodutores", "S", "parâmetro"))
        aguardando, _, _ = gerar.montar_ncm(acc, contexto(status_inicial="Aguardando Validação Fiscal"))
        self.assertEqual(aguardando[0]["celulas"]["B"].valor, "Aguardando Validação Fiscal")

    def test_uma_linha_por_mva(self):
        st = {"CST": "10", "pICMSST": "18.00", "vICMSST": "1.00", "modBCST": "4"}
        itens = [item(ICMS=dict(st, pMVAST="40.00")), item(ICMS=dict(st, pMVAST="50.0000")),
                 item(NCM="01012900", ICMS=dict(st, modBCST="6"))]
        linhas, pendencias, _ = self.ncm(itens)
        sts = [l for l in linhas if l["tributo"] == "ICMSST"]
        self.assertEqual([(l["ncm"], l["aliquota"], l["mva"]) for l in sts],
                         [(NCM, "18", "40"), (NCM, "18", "50"), ("01012900", "18", None)])
        self.assertEqual([(comum.num(l["celulas"]["G"].valor), l["celulas"]["G"].estado) for l in sts[:2]],
                         [("40", "O"), ("50", "O")])
        self.assertEqual([(p["tipo"], p["tributo"]) for p in pendencias], [("CONFLITO_ALIQUOTA_NCM", "ICMSST")])
        self.assertIn("alíquota 18 MVA 40; alíquota 18 MVA 50", pendencias[0]["pergunta"])
        for l in sts[:2]:
            self.assertTrue(l["celulas"]["D"].valor.endswith(gerar.VALIDAR_CONFLITO))
        sem_mva = sts[2]["celulas"]
        self.assertEqual((sem_mva["G"].valor, sem_mva["G"].estado), (None, "P"))
        self.assertIn("modBCST=6", sem_mva["G"].pergunta)
        self.assertEqual(sem_mva["D"].valor, "PRODUTO FICTICIO | " + gerar.VALIDAR_NCM)
        self.assertEqual(gerar.verificar_ncm([], linhas)[0], [])

    def test_fcp_proprio_fcp_st_e_ii(self):
        fcp = item(ICMS={"CST": "10", "pICMSST": "20.00", "vICMSST": "1.00", "pMVAST": "40.00", "pFCP": "2.0000",
                         "vFCP": "2.00", "pFCPST": "1.00", "vFCPST": "0.50"})
        importado = dict(sentido="ENTRADA", grupo="PROPRIA_ENTRADA", CFOP="3102", uf_origem="EX", NCM="01012900",
                         ICMS={"orig": "1"})
        itens = [fcp, item(II={"vBC": "100.00", "vII": "14.00"}, **importado),
                 item(II={"vBC": "200.00", "vII": "28.00"}, **importado),
                 item(II={"vBC": "0.00", "vII": "0.00"}, NCM="01013000")]
        linhas, pendencias, _ = self.ncm(itens)
        por = {(l["ncm"], l["tributo"]): l for l in linhas}
        self.assertEqual(sorted(t for n, t in por if n == NCM), ["FCPST", "FECPIC", "ICMS", "ICMSST"])
        self.assertEqual([l["tributo"] for l in linhas if l["ncm"] == NCM], ["ICMS", "ICMSST", "FECPIC", "FCPST"])
        for chave, aliquota in (((NCM, "FECPIC"), "2"), ((NCM, "FCPST"), "1")):
            c = por[chave]["celulas"]
            self.assertEqual((comum.num(c["F"].valor), c["F"].estado), (aliquota, "O"))
            self.assertIn(c["E"].valor, modelo().listas["tbListaTributo"])
            self.assertNotIn("G", c)
            self.assertNotIn("VALIDAR", c["D"].valor)
        ii = por[("01012900", "II")]
        self.assertEqual((ii["sentido"], ii["uf_origem"], ii["orig"], ii["aliquota"], ii["grupo"].ev.itens),
                         ("ENTRADA", "EX", "1", None, 2))
        f = ii["celulas"]["F"]
        self.assertEqual((f.valor, f.estado, f.sugestao), (None, "P", "vII ÷ vBC no lote: 14 (2 itens)"))
        self.assertEqual(ii["celulas"]["D"].valor, "PRODUTO FICTICIO | " + gerar.VALIDAR_NCM)
        self.assertNotIn(("01013000", "II"), por)
        self.assertEqual(pendencias, [])

    def test_pauta_do_ipi(self):
        pauta = item(uTrib="LT", IPI={"CST": "50", "qUnid": "10.0000", "vUnid": "0.5000", "vIPI": "5.00"})
        linhas, pendencias, _ = self.ncm([pauta, item(IPI={"CST": "50", "qUnid": "1.0000", "vUnid": "0.0000"})])
        ipi = [l for l in linhas if l["tributo"] == "IPI"]
        self.assertEqual([(l["aliquota"], l["pauta"]) for l in ipi], [(None, "0.5")])
        c = ipi[0]["celulas"]
        self.assertNotIn("F", c)
        self.assertEqual((comum.num(c["H"].valor), c["H"].estado, c["H"].observados), ("0.5", "O", {"uTrib=LT": 1}))
        self.assertEqual(c["D"].valor, "PRODUTO FICTICIO")
        self.assertEqual(pendencias, [])
        percentual = item(IPI={"CST": "50", "pIPI": "5.00"})
        linhas, pendencias, _ = self.ncm([pauta, percentual])
        self.assertEqual([(l["aliquota"], l["pauta"]) for l in linhas if l["tributo"] == "IPI"],
                         [(None, "0.5"), ("5", None)])
        self.assertEqual([p["tributo"] for p in pendencias], ["IPI"])
        self.assertIn("pauta 0.5; alíquota 5", pendencias[0]["pergunta"])

    def test_nomes_da_lista_e_mva(self):
        st = item(ICMS={"CST": "10", "pICMSST": "18.00", "vICMSST": "1.00", "pMVAST": "81.4634"},
                  ICMSUFDest={"pICMSUFDest": "18.00", "vICMSUFDest": "1.00", "pFCPUFDest": "2.00",
                              "vFCPUFDest": "1.00"})
        linhas, _, _ = self.ncm([st])
        tributos = {l["tributo"]: l for l in linhas}
        self.assertEqual(sorted(tributos), ["DIFAL", "FCPCMP", "ICMS", "ICMSST"])
        for nome in tributos:
            self.assertIn(tributos[nome]["celulas"]["E"].valor, modelo().listas["tbListaTributo"])
        g = tributos["ICMSST"]["celulas"]["G"]
        self.assertEqual((comum.num(g.valor), g.estado), ("81.4634", "O"))
        self.assertEqual(comum.num(tributos["FCPCMP"]["celulas"]["F"].valor), "2")
        sem, _, _ = self.ncm([st], sem_difal=True)
        self.assertEqual(sorted({l["tributo"] for l in sem}), ["ICMS", "ICMSST"])

    def test_recorte(self):
        itens = [item(mod="65", grupo="NFCE_SAIDA"), item(NCM="00000000"),
                 item(grupo="PROPRIA_ENTRADA", sentido="ENTRADA", finNFe="4", CFOP="1202"),
                 item(uf_destino=None), item(ICMS={"pICMS": "0.00"}), item(ICMS={"pICMS": None}),
                 item(grupo="TERCEIROS", sentido="ENTRADA", uf_origem="MG", CFOP="6102")]
        linhas, _, _ = self.ncm(itens)
        self.assertEqual([(l["sentido"], l["uf_origem"], l["grupo"].terceiros) for l in linhas],
                         [("ENTRADA", "MG", 1)])

    def test_ciu(self):
        entrada = dict(sentido="ENTRADA", grupo="PROPRIA_ENTRADA", CFOP="1202")
        _, pendencias, avisos = self.ncm([item(), item(**entrada)])
        self.assertEqual([a["tipo"] for a in avisos], ["DUPLICIDADE_CIU"])
        self.assertEqual(pendencias, [])
        _, pendencias, avisos = self.ncm([item(), item(ICMS={"pICMS": "12.00"}, **entrada)])
        self.assertEqual(avisos, [])
        self.assertEqual([p["tipo"] for p in pendencias], ["CONFLITO_CIU"])


def lote():
    """Lote fictício variado para os testes de ponta a ponta."""
    reducao = {"CST": "20", "pRedBC": "33.3300", "vBC": "66.67", "vICMS": "12.00"}
    return [
        item(cProd="101"), item(cProd="102"), item(cProd="103", ICMS=reducao),
        item(cProd="102", ICMS=reducao),
        item(CFOP="6108", uf_destino="MG", dest={"UF": "MG", "indIEDest": "9"}, indFinal="1",
             ICMS={"pICMS": "12.00", "vICMS": "12.00"},
             ICMSUFDest={"pICMSUFDest": "18.00", "vICMSUFDest": "6.00", "pFCPUFDest": "2.00", "vFCPUFDest": "2.00"}),
        item(mod="65", grupo="NFCE_SAIDA", CFOP="5405", uf_destino=None, dest=None, nDup=0, tPag=["01"]),
        item(CFOP="1202", sentido="ENTRADA", grupo="PROPRIA_ENTRADA", cProd="103"),
        item(grupo="TERCEIROS", sentido="ENTRADA", uf_origem="MG", CFOP="6102",
             emit={"CNPJ": CLIENTE, "UF": "MG"}, dest={"CNPJ": FILIAL, "UF": "SP"}),
    ]


def preparar(pasta, itens=None):
    comum.gravar_jsonl(os.path.join(pasta, "itens.jsonl"), itens or lote())
    comum.gravar_json(os.path.join(pasta, "inventario.json"), {"cnpj_filial": FILIAL})
    comum.gravar_json(os.path.join(pasta, "resumo.json"), {"cnpj_filial": FILIAL, "arquivos": {"xml": 8}})


class G10Estado(unittest.TestCase):
    def test_estado_e_pendencias(self):
        with tempfile.TemporaryDirectory() as pasta:
            preparar(pasta)
            r = gerar.processar(pasta, modelo(), gerar.ler_parametros(None))
        self.assertEqual(r.falhas, [])
        self.assertTrue(r.autoconferencia["ok"])
        registros = {(e["aba"], e["celula"]): e for e in r.estado}
        for e in r.estado:
            if e["estado"] == "P":
                self.assertIsNone(e["valor"], e["celula"])
            if isinstance(e["valor"], str) and (e["aba"], e["coluna"]) not in gerar.TEXTO_LIVRE:
                self.assertNotIn("VALIDAR", e["valor"].upper())
                if "EXCETO" in comum.chave_texto(e["valor"]):
                    self.assertEqual(e["coluna"], "AR")
        for aba, linhas in (("jornada", r.jornada), ("regras_ncm", r.ncm)):
            for linha in linhas:
                for col, p in linha["celulas"].items():
                    self.assertIn((aba, "%s%d" % (col, linha["linha_planilha"])), registros)
        globais = [e for e in r.estado if e["linha_id"] is None]
        self.assertEqual(sorted(e["coluna"] for e in globais), sorted(gerar.GLOBAIS_JORNADA + gerar.GLOBAIS_NCM))
        self.assertTrue(any(e["celula"] == "C6:C%d" % (5 + len(r.jornada)) for e in globais))
        pendentes = sum(1 for e in r.estado if e["estado"] == "P")
        de_celula = [p for p in r.pendencias if p["escopo"] in ("celula", "global") and p.get("celula")]
        self.assertEqual(len(de_celula), pendentes)
        tipos = {p["tipo"] for p in r.pendencias}
        self.assertTrue({"PERFIL_INSEPARAVEL", "TERCEIROS_CFOP_INTERNO", "ISS_RETENCOES", "VIGENCIA"} <= tipos)
        self.assertEqual(len({p["id"] for p in r.pendencias}), len(r.pendencias))


class ComPasta(unittest.TestCase):
    """Base: pasta de execução fictícia, main() com saída capturada."""

    def setUp(self):
        self.pasta = tempfile.mkdtemp()
        preparar(self.pasta)

    def tearDown(self):
        shutil.rmtree(self.pasta)

    def rodar(self, *argv):
        saida, erro = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
            codigo = gerar.main(list(argv))
        return codigo, erro.getvalue()

    def arquivos(self, pasta):
        conteudo = {}
        for nome in sorted(os.listdir(pasta)):
            with open(os.path.join(pasta, nome), "rb") as arq:
                conteudo[nome] = arq.read()
        return conteudo


class G11Execucao(ComPasta):
    def test_saidas_paralelas_deterministicas(self):
        a, b = os.path.join(self.pasta, "a"), os.path.join(self.pasta, "b")
        for destino in (a, b):
            r = gerar.processar(self.pasta, modelo(), gerar.ler_parametros(None))
            gerar.gravar_saidas(r, destino)
        self.assertEqual(self.arquivos(a), self.arquivos(b))
        self.assertEqual(sorted(os.listdir(a)), ["candidatos_terceiros.json", "estado.jsonl", "linhas.json",
                                                 "pendencias.tsv", "perfis.json", "resumo.json"])

    def test_recusas(self):
        saida = os.path.join(self.pasta, "geracao")
        os.makedirs(saida)
        codigo, erro = self.rodar(self.pasta)
        self.assertEqual(codigo, gerar.USO)
        self.assertIn("--substituir", erro)
        self.assertEqual(self.rodar(self.pasta, "--saida", MODELO)[0], gerar.USO)
        self.assertEqual(self.rodar(self.pasta, "--saida", os.path.join(gerar.PASTA_DOCS, "x"))[0], gerar.USO)
        self.assertFalse(os.path.exists(os.path.join(gerar.PASTA_DOCS, "x")))
        comum.gravar_json(os.path.join(self.pasta, "parametros.json"), {"cliente": "C" * 12})
        self.assertEqual(self.rodar(self.pasta, "--substituir")[0], gerar.USO)

    @unittest.skipUnless(TEM_XLSX, "motor/xlsx.py ainda não existe")
    def test_nome_de_aba_recusado_pelo_excel_da_codigo_de_uso(self):
        saida = os.path.join(self.pasta, "geracao")
        for cliente in ("'Teste", "Te\x01ste", " "):
            comum.gravar_json(os.path.join(self.pasta, "parametros.json"), {"cliente": cliente})
            self.assertEqual(self.rodar(self.pasta, "--saida", saida)[0], gerar.USO, repr(cliente))
            self.assertFalse(os.path.exists(saida))
            self.assertFalse(os.path.exists(saida + ".tmp"))

    def test_sem_difal(self):
        com = gerar.processar(self.pasta, modelo(), gerar.ler_parametros(None))
        sem = gerar.processar(self.pasta, modelo(), gerar.ler_parametros(None), sem_difal=True)
        self.assertTrue({"DIFAL", "FCPCMP"} <= {l["tributo"] for l in com.jornada + com.ncm})
        self.assertFalse({"DIFAL", "FCPCMP"} & {l["tributo"] for l in sem.jornada + sem.ncm})
        self.assertEqual(sem.falhas, [])

    @unittest.skipUnless(TEM_XLSX, "motor/xlsx.py ainda não existe")
    def test_execucao_completa_deterministica(self):
        sha = gerar.sha256_arquivo(MODELO)
        comum.gravar_json(os.path.join(self.pasta, "parametros.json"),
                          {"cliente": "Teste", "filiais": {FILIAL: "0101"}})
        a, b = os.path.join(self.pasta, "a"), os.path.join(self.pasta, "b")
        for destino in (a, b):
            codigo, erro = self.rodar(self.pasta, "--saida", destino)
            self.assertEqual(codigo, gerar.OK, erro)
        self.assertEqual(self.arquivos(a), self.arquivos(b))
        self.assertIn("Teste - Mapeamento Configurador de Tributos.xlsx", os.listdir(a))
        self.assertEqual(gerar.sha256_arquivo(MODELO), sha)
        codigo, _ = self.rodar(self.pasta, "--saida", a, "--substituir")
        self.assertEqual(codigo, gerar.OK)
        self.assertFalse(os.path.exists(a + ".tmp"))


class G16RegraPorNcmDePontaAPonta(ComPasta):
    """FCP próprio, FCP-ST, II e pauta do IPI, da leitura do item até a planilha gravada."""

    def setUp(self):
        self.pasta = tempfile.mkdtemp()
        st = {"CST": "10", "pICMSST": "18.00", "vICMSST": "1.00", "vBCST": "140.00", "modBCST": "4"}
        preparar(self.pasta, lote() + [
            item(cProd="201", NCM="02011000", xProd="=CARNE COM FCP", CFOP="5401",
                 ICMS=dict(st, pMVAST="40.00", pFCP="2.00", vFCP="2.00", pFCPST="2.00", vFCPST="0.80")),
            item(cProd="202", NCM="02011000", xProd="=CARNE COM FCP", CFOP="5401",
                 ICMS=dict(st, pMVAST="50.00", pFCP="2.00", vFCP="2.00", pFCPST="2.00", vFCPST="0.80")),
            item(cProd="203", NCM="22021000", xProd="REFRIGERANTE", uTrib="LT", CFOP="5101",
                 IPI={"CST": "50", "qUnid": "10.0000", "vUnid": "0.5000", "vIPI": "5.00"}),
            item(cProd="204", NCM="84713012", xProd="NOTEBOOK", CFOP="3102", sentido="ENTRADA",
                 grupo="PROPRIA_ENTRADA", uf_origem="EX", dest={"idEstrangeiro": "X1", "UF": "EX", "CNPJ": None},
                 ICMS={"orig": "1"}, II={"vBC": "1000.00", "vII": "160.00", "vDespAdu": "0.00", "vIOF": "0.00"}),
        ])

    def test_processar(self):
        r = gerar.processar(self.pasta, modelo(), gerar.ler_parametros(None))
        self.assertEqual(r.falhas, [])
        self.assertTrue(r.autoconferencia["ok"])
        self.assertEqual(list(r.resumo["contagens"]["ncm_por_tributo"]),
                         ["ICMS", "ICMSST", "FECPIC", "FCPST", "IPI", "II", "DIFAL", "FCPCMP"])
        self.assertEqual(r.resumo["versao_gerador"], "gerar/2")
        self.assertEqual(r.resumo["contagens"]["ncm_com_validar"], 3)   # duas MVAs em conflito e o II
        avisos = {(a["tipo"], a.get("tributo")) for a in r.resumo["avisos"]}
        self.assertIn(("NCM_SEM_REGRA_NA_JORNADA", "FECPIC"), avisos)
        self.assertIn(("NCM_SEM_REGRA_NA_JORNADA", "FCPST"), avisos)
        self.assertNotIn(("NCM_SEM_REGRA_NA_JORNADA", "ICMS"), avisos)
        json_das_linhas = {l["id"]: gerar._linha_json(l) for l in r.ncm}
        st = [l for l in json_das_linhas.values() if l["tributo"] == "ICMSST"]
        self.assertEqual(sorted((l["mva"], l["validar"]) for l in st), [("40", True), ("50", True)])
        ii = [l for l in json_das_linhas.values() if l["tributo"] == "II"]
        self.assertEqual([(l["aliquota"], l["validar"], l["evidencia"]["observados"]) for l in ii],
                         [(None, True, {"16": 1})])
        # cada VALIDAR da aba tem a sua pendência: a célula vazia ou o conflito
        marcadas = {l["id"] for l in r.ncm if l["celulas"]["D"].alerta}
        cobertas = set()
        for p in r.pendencias:
            if p["aba"] == "regras_ncm" and p["tipo"] in ("CONFLITO_ALIQUOTA_NCM", "CAMPO_FISCAL") and p["linha_id"]:
                cobertas.update(p["linha_id"].split(","))
        self.assertTrue(marcadas and marcadas <= cobertas, marcadas - cobertas)

    @unittest.skipUnless(TEM_XLSX, "motor/xlsx.py ainda não existe")
    def test_planilha_gravada(self):
        saida = os.path.join(self.pasta, "geracao")
        comum.gravar_json(os.path.join(self.pasta, "parametros.json"), {"cliente": "Teste"})
        codigo, erro = self.rodar(self.pasta, "--saida", saida)
        self.assertEqual(codigo, gerar.OK, erro)
        lida = gerar.planilha.montar_saidas(os.path.join(saida, "Teste" + gerar.SUFIXO_XLSX))
        registros = [{col: c.get("valor") for col, c in reg["colunas"].items()}
                     for reg in lida["regras_ncm.json"]["registros"]]
        por = collections.defaultdict(list)
        for reg in registros:
            por[(reg["C"], reg["E"])].append(reg)
        self.assertEqual({reg["B"] for reg in registros}, {"Regra Criada, Pendente Validação"})
        self.assertEqual(sorted((reg["F"], reg["G"]) for reg in por[("02011000", "ICMSST")]), [(18, 40), (18, 50)])
        for reg in por[("02011000", "ICMSST")]:
            self.assertEqual(reg["D"], "=CARNE COM FCP | " + gerar.VALIDAR_CONFLITO)
        self.assertEqual([(reg["F"], reg["G"]) for reg in por[("02011000", "FECPIC")]], [(2, None)])
        self.assertEqual([(reg["F"], reg["G"]) for reg in por[("02011000", "FCPST")]], [(2, None)])
        ipi = por[("22021000", "IPI")]
        self.assertEqual([(reg["F"], reg["H"], reg["D"]) for reg in ipi], [(None, 0.5, "REFRIGERANTE")])
        ii = por[("84713012", "II")]
        self.assertEqual([(reg["A"], reg["F"], reg["J"], reg["K"], reg["L"], reg["D"]) for reg in ii],
                         [("ENTRADA", None, "EX", "SP", "1", "NOTEBOOK | " + gerar.VALIDAR_NCM)])
        jornada_lida = lida["jornada.json"]["registros"]
        descricoes = {reg["colunas"]["F"]["valor"]: reg["colunas"].get("G", {}).get("valor") for reg in jornada_lida}
        self.assertEqual(descricoes[5101], "Venda de produção do estabelecimento.")


# --------------------------------------------------------------- revisão
# Testes dos achados da revisão adversarial e das travas de segurança.

def com_cbsreg(**campos):
    ibs = {"gTribRegular.CSTReg": "000", "gTribRegular.cClassTribReg": "000001",
           "gTribRegular.pAliqEfetRegCBS": "0.9000"}
    return item(IBSCBS=ibs, **campos)


def nfce(**campos):
    base = dict(mod="65", grupo="NFCE_SAIDA", uf_destino=None, dest=None)
    base.update(campos)
    it = item(**base)
    del it["IPI"]
    return it


class G12TributoAusente(unittest.TestCase):
    def test_item_sem_o_tributo_impede_all(self):
        itens = [com_cbsreg(cProd="101", CFOP="6102", uf_destino="MG"), item(cProd="102", CFOP="6102", uf_destino="MG"),
                 item(cProd="103", IPI={"CST": "50", "pIPI": "5.00", "vIPI": "5.00", "vBC": "100.00"}),
                 nfce(cProd="104"), nfce(cProd="103")]
        linhas, pendencias, _, ctx = jornada(itens)
        self.assertEqual([l["produtos"] for l in do_tributo(linhas, "CBSREG")], [["101"]])
        self.assertEqual([l["produtos"] for l in do_tributo(linhas, "IPI", "5102")], [])
        ipi = [p for p in pendencias if p["operacao"]["tributo"] == "IPI"]
        self.assertEqual([(p["produtos"], [t["tratamento"] for t in p["por_tratamento"]]) for p in ipi],
                         [(["103"], [["50", "POSITIVO"], ["SEM_TRIBUTO"]])])
        self.assertIn("não trazem IPI", ipi[0]["pergunta"])
        self.assertTrue(ipi[0]["separadores"]["g_grupo_da_nota"])
        self.assertFalse(any(l["T"] == gerar.SEM_TRIBUTO for l in linhas))
        r = gerar.autoconferir(None, linhas, pendencias, ctx, itens)
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["itens_sem_linha"]["IPI"], 2)

    def test_autoconferencia_reprova_item_sem_tributo_em_linha(self):
        itens = [com_cbsreg(cProd="101"), item(cProd="102")]
        linhas, pendencias, _, ctx = jornada(itens)
        reg = do_tributo(linhas, "CBSREG")[0]
        self.assertEqual(reg["produtos"], ["101"])
        reg["produtos"] = "ALL"
        r = gerar.autoconferir(None, linhas, pendencias, ctx, itens)
        self.assertFalse(r["ok"])
        self.assertEqual(r["sem_tributo_enquadrado"], {"CBSREG": 1})


class G13RevisaoFiscal(unittest.TestCase):
    def test_ncm_sem_regra_para_item_em_linha_alq001(self):
        itens = [item(cProd="101"), nfce(cProd="102", NCM="01012900")]
        acc = gerar.acumular(itens, FILIAL)
        ctx = contexto()
        ncm, _, _ = gerar.montar_ncm(acc, ctx)
        linhas, pendencias, _ = gerar.montar_jornada(acc, ctx.modelo, ctx.params, ctx)
        self.assertEqual(do_tributo(linhas, "ICMS")[0]["produtos"], "ALL")
        r = gerar.autoconferir(None, linhas, pendencias, ctx, itens, ncm)
        self.assertTrue(r["ok"], r)
        faltas = r["ncm_sem_regra"]
        self.assertEqual([(f["tributo"], f["ncm"], f["uf_origem"], f["uf_destino"], f["aliquota"], f["modelos"])
                          for f in faltas], [("ICMS", "01012900", "SP", "SP", "18", {"65": 1})])
        p = gerar.pendencias_ncm_sem_regra(faltas)
        self.assertEqual([(x["tipo"], x["itens"]) for x in p], [("NCM_SEM_REGRA", 1)])
        self.assertIn("NFC-e", p[0]["pergunta"])
        r = gerar.autoconferir(None, linhas, pendencias, ctx, itens[:1], ncm)
        self.assertEqual(r["ncm_sem_regra"], [])

    def test_devolucao_vira_pendencia_e_tira_o_observado(self):
        dev = dict(CFOP="1202", sentido="ENTRADA", grupo="PROPRIA_ENTRADA", finNFe="4")
        linhas, _, _, _ = jornada([item(**dev), item(cProd="102")])
        pis = celula(linhas, "PIS", "K", "1202")
        self.assertEqual((comum.num(pis.valor), pis.estado), ("0.0165", "S"))
        self.assertIn("devolução", pis.justificativa)
        ar = celula(linhas, "ICMS", "AR", "1202")
        self.assertEqual((ar.valor[:6], ar.estado), ("000001", "S"))
        self.assertEqual(celula(linhas, "ICMS", "AR", "5102").estado, "O")
        pend = gerar.pendencias_devolucao(linhas)
        self.assertEqual({p["tipo"] for p in pend}, {"DEVOLUCAO"})
        self.assertEqual(sorted(p["linha_id"] for p in pend),
                         sorted(l["id"] for l in linhas if l["cfop"] == "1202"))

    def test_pauta_nao_sugere_aliquota_zero(self):
        it = item(PIS={"grupo": "PISQtde", "CST": "03", "qBCProd": "10.0000", "vAliqProd": "0.1000", "vPIS": "1.00",
                       "vBC": None, "pPIS": None},
                  COFINS={"CST": "03", "qBCProd": "10.0000", "vAliqProd": "0.4000", "vCOFINS": "4.00",
                          "vBC": None, "pCOFINS": None},
                  IPI={"CST": "50", "qUnid": "10.0000", "vUnid": "0.5000", "vIPI": "5.00"})
        self.assertEqual(gerar.tratamento(it, "PIS"), ("03", "UNIDADE:0.1"))
        self.assertEqual(gerar.tratamento(it, "IPI"), ("50", "UNIDADE:0.5"))
        linhas, _, _, _ = jornada([it])
        for tributo in ("PIS", "COF", "IPI"):
            k = celula(linhas, tributo, "K")
            self.assertEqual((k.valor, k.estado, k.pendencia, k.sugestao), (None, "P", "ALIQUOTA_UNIDADE", None))
            self.assertIn("pauta", k.pergunta)
        self.assertEqual(gerar.tratamento(item(), "IPI"), ("53", "AUSENTE"))


class G14Travas(unittest.TestCase):
    def test_autoconferencia_acusa_cada_regra(self):
        reducao = {"CST": "20", "pRedBC": "33.3300"}
        itens = [item(cProd="101"), item(cProd="103"), item(cProd="103", ICMS=reducao)]
        linhas, pendencias, _, ctx = jornada(itens)
        sem_linha = [l for l in linhas if l["tributo"] != "ICMS"]
        compensa = dict(pendencias[0], produtos=["999"], itens=1)      # mantém a soma (d) igual
        r = gerar.autoconferir(None, sem_linha, pendencias + [compensa], ctx, itens)
        self.assertFalse(r["ok"])
        self.assertEqual((r["sem_linha_fora_de_pendencia"], r["soma_divergente"]), ({"ICMS": 1}, {}))
        icms = do_tributo(linhas, "ICMS")[0]
        extra = dict(pendencias[0], produtos=["101", "103"])
        r = gerar.autoconferir(None, linhas, [extra], ctx, itens)
        self.assertFalse(r["ok"])
        self.assertEqual(r["com_linha_e_pendente"], {"ICMS": 1})
        self.assertIn("101", icms["produtos"])
        r = gerar.autoconferir(None, linhas, [dict(pendencias[0], itens=5)], ctx, itens)
        self.assertFalse(r["ok"])
        self.assertEqual(r["soma_divergente"], {"ICMS": {"sem_linha": 2, "pendencias": 5}})
        self.assertTrue(gerar.autoconferir(None, linhas, pendencias, ctx, itens)["ok"])

    def test_verificar_celulas_acusa_cada_regra(self):
        linhas, _, _, ctx = jornada([item(), item(CFOP="5405", ICMS={"pICMS": "0.00", "vICMS": "0.00"})])
        self.assertEqual(gerar.verificar_celulas(linhas, [], ctx), [])
        casos = [
            ("AM", gerar.Proposta("00", "P"), "pendente com valor"),
            ("N", gerar.Proposta("VALIDAR NCM"), "VALIDAR"),
            ("AU", gerar.sugerido("TODOS EXCETO 101", "x"), "EXCETO fora de AR"),
            ("AL", gerar.observado(Decimal(0), "x"), "número em coluna de código"),
            ("E", gerar.observado("SAIDA", "x"), "fora da lista"),
            ("N", gerar.sugerido("x" * 32768, "x"), "acima de"),
        ]
        for col, proposta, mensagem in casos:
            with self.subTest(col=col, mensagem=mensagem):
                linha = dict(linhas[0], celulas=dict(linhas[0]["celulas"], **{col: proposta}))
                falhas = gerar.verificar_celulas([linha], [], ctx)
                self.assertTrue(any(mensagem in f for f in falhas), falhas)
        zero = [l for l in linhas if l["tributo"] == "ICMS" and l["cfop"] == "5405"][0]
        linha = dict(zero, celulas=dict(zero["celulas"], I=gerar.sugerido("BC0001 - x", "x")))
        self.assertTrue(any("K zero" in f for f in gerar.verificar_celulas([linha], [], ctx)))
        icms = [l for l in linhas if l["tributo"] == "ICMS" and l["cfop"] == "5102"][0]
        linha = dict(icms, celulas=dict(icms["celulas"], J=gerar.observado(Decimal("0.1"), "x")))
        self.assertTrue(any("J > 0" in f for f in gerar.verificar_celulas([linha], [], ctx)))

    def test_texto_livre_so_na_descricao(self):
        ctx = contexto()
        itens = [item(xProd="KIT TODOS EXCETO TAMPA"), item(ICMS={"pICMS": "12.00"}, xProd="KIT TODOS EXCETO TAMPA")]
        ncm, _, _ = gerar.montar_ncm(gerar.acumular(itens, FILIAL), ctx)
        self.assertIn("VALIDAR", ncm[0]["celulas"]["D"].valor)
        self.assertEqual(gerar.verificar_celulas([], ncm, ctx), [])
        fora = dict(ncm[0], celulas=dict(ncm[0]["celulas"], J=gerar.observado("VALIDAR", "x")))
        self.assertTrue(any("VALIDAR na célula" in f for f in gerar.verificar_celulas([], [fora], ctx)))
        linhas, _, _, _ = jornada([item()])
        g = celula(linhas, "ICMS", "G", "5102")
        self.assertEqual((g.estado, g.valor[:55]), ("S", "Venda de mercadoria adquirida ou recebida de terceiros,"))
        exceto = dict(linhas[0], celulas=dict(linhas[0]["celulas"], G=gerar.sugerido("Venda, exceto a de ativo", "x")))
        self.assertEqual(gerar.verificar_celulas([exceto], [], ctx), [])

    def test_chave_ncm_repetida_e_sobreposicao_por_participante(self):
        acc = gerar.acumular([item()], FILIAL)
        ncm, _, _ = gerar.montar_ncm(acc, contexto())
        falhas, _ = gerar.verificar_ncm([], ncm + ncm)
        self.assertEqual(len(falhas), 1)
        jornada_icms, _, _, _ = jornada([item()])
        _, avisos = gerar.verificar_ncm(jornada_icms, ncm)
        self.assertEqual(avisos, [])
        fcp = item(ICMS={"pFCP": "2.00", "vFCP": "2.00"})
        ncm, _, _ = gerar.montar_ncm(gerar.acumular([fcp], FILIAL), contexto())
        _, avisos = gerar.verificar_ncm(jornada_icms, ncm)
        self.assertEqual([(a["tipo"], a["tributo"], a["linhas"]) for a in avisos],
                         [("NCM_SEM_REGRA_NA_JORNADA", "FECPIC", 1)])
        base = {"tributo": "ICMS", "cfop": "5102", "ar": None, "produtos": "ALL"}
        separadas = [dict(base, id="A", participantes=["1"]), dict(base, id="B", participantes=["2"])]
        self.assertEqual(gerar.verificar_sobreposicao(separadas), 0)
        with self.assertRaises(gerar.ErroSobreposicao):
            gerar.verificar_sobreposicao([dict(base, id="A", participantes=["1"]),
                                          dict(base, id="B", participantes="ALL")])

    def test_sobreposicao_falha_em_processar(self):
        original = gerar.montar_jornada

        def duplicar(*args):
            linhas, pendencias, perfis = original(*args)
            return linhas + [dict(linhas[0], id="Lcopia")], pendencias, perfis
        gerar.montar_jornada = duplicar
        try:
            with tempfile.TemporaryDirectory() as pasta:
                preparar(pasta)
                r = gerar.processar(pasta, modelo(), gerar.ler_parametros(None))
        finally:
            gerar.montar_jornada = original
        self.assertTrue(any(f.startswith("sobreposição") for f in r.falhas), r.falhas)

    def test_uf_da_filial(self):
        rj = {"CNPJ": FILIAL, "UF": "RJ"}
        itens = [nfce(uf_origem="RJ", emit=rj),
                 item(CFOP="1202", sentido="ENTRADA", grupo="PROPRIA_ENTRADA", uf_origem="RJ", uf_destino="RJ",
                      emit=rj)]
        acc = gerar.acumular(itens, FILIAL)
        self.assertEqual(gerar.uf_da_filial(acc, FILIAL), "RJ")
        linhas, _, _, _ = jornada(itens, uf="RJ")
        ar = celula(linhas, "ICMS", "AR", "1202")
        self.assertEqual((ar.valor, ar.estado), (None, "P"))
        self.assertIn("MV_ESTADO", ar.pergunta)
        with self.assertRaises(gerar.ErroGerador) as erro:
            gerar.uf_da_filial(gerar.acumular(itens, "33333333000191"), "33333333000191")
        self.assertEqual(erro.exception.codigo, gerar.USO)
        with self.assertRaises(gerar.ErroGerador) as erro:
            gerar.uf_da_filial(gerar.acumular([item(), item(emit={"UF": "MG"})], FILIAL), FILIAL)
        self.assertEqual(erro.exception.codigo, gerar.USO)
        self.assertIsNone(gerar.uf_da_filial(gerar.acumular([], FILIAL), FILIAL))

    def test_limites_de_texto(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "parametros.json")
            comum.gravar_json(caminho, {"descricoes_cfop": {"5102": "D" * 32768}})
            with self.assertRaises(gerar.ErroGerador) as erro:
                gerar.ler_parametros(caminho)
            self.assertEqual(erro.exception.codigo, gerar.USO)
        self.assertEqual(gerar.unidades_utf16("\U0001F600"), 2)
        linha = {"produtos": ["\U0001F600" * 16000], "tributo": "ICMS"}
        self.assertLess(len("PRODUTOS: " + linha["produtos"][0]), gerar.LIMITE_AU)
        au = gerar._perfil_produto(linha, modelo())
        self.assertEqual((au.estado, au.pendencia), ("P", "LISTA_PRODUTOS_LONGA"))


def modelo_alterado(destino, antigo=b'<calcPr calcId="191029"/>', novo=b'<calcPr calcId="1"/>'):
    """Cópia do modelo com um trecho da assinatura trocado em xl/workbook.xml."""
    import zipfile
    with zipfile.ZipFile(MODELO) as origem, zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as copia:
        for info in origem.infolist():
            dados = origem.read(info.filename)
            if info.filename == "xl/workbook.xml":
                dados = dados.replace(antigo, novo)
            copia.writestr(info, dados)


class G15Uso(ComPasta):
    def conteudo(self, pasta):
        return {os.path.relpath(os.path.join(r, n), pasta) for r, _, ns in os.walk(pasta) for n in ns}

    def test_saida_nunca_apaga_o_que_nao_e_geracao(self):
        externa = tempfile.mkdtemp()
        try:
            pasta = os.path.join(externa, "exec")
            shutil.copytree(self.pasta, pasta)
            comum.gravar_json(os.path.join(pasta, "parametros.json"), {})
            antes = self.conteudo(externa)
            alheia = os.path.join(externa, "alheia")
            os.makedirs(alheia)
            with open(os.path.join(alheia, "nota.txt"), "w") as arq:
                arq.write("x")
            arquivo = os.path.join(externa, "arquivo.xlsx")
            with open(arquivo, "w") as arq:
                arq.write("x")
            os.symlink(alheia, os.path.join(externa, "link"))
            casos = [(pasta, "pasta de execução"), (externa, "pasta de execução"), (alheia, "não será apagada"),
                     (arquivo, "não será apagada"), (os.path.join(externa, "link"), "não será apagada")]
            for saida, mensagem in casos:
                with self.subTest(saida=os.path.relpath(saida, externa)):
                    codigo, erro = self.rodar(pasta, "--saida", saida, "--substituir")
                    self.assertEqual(codigo, gerar.USO, erro)
                    self.assertIn(mensagem, erro)
            codigo, erro = self.rodar(pasta, "--saida", os.path.join(externa, "p"), "--parametros",
                                      os.path.join(externa, "p", "parametros.json"))
            self.assertEqual(codigo, gerar.USO)
            self.assertIn("parâmetros", erro)
            self.assertEqual(self.conteudo(externa), antes | {"alheia/nota.txt", "arquivo.xlsx"})
            self.assertTrue(os.path.islink(os.path.join(externa, "link")))
        finally:
            shutil.rmtree(externa)

    def test_temporaria_alheia_fica_intacta(self):
        saida = os.path.join(self.pasta, "saida")
        os.makedirs(saida + ".tmp")
        with open(os.path.join(saida + ".tmp", "nota.txt"), "w") as arq:
            arq.write("x")
        codigo, erro = self.rodar(self.pasta, "--saida", saida)
        self.assertEqual(codigo, gerar.OK, erro)
        self.assertTrue(os.path.exists(os.path.join(saida + ".tmp", "nota.txt")))
        self.assertEqual(sorted(n for n in os.listdir(self.pasta) if n.startswith(".")), [])

    def test_entradas_ruins_dao_codigo_de_uso(self):
        itens = os.path.join(self.pasta, "itens.jsonl")
        for conteudo, trecho in (("", "sem nenhum item"), ('{"a": 1}\n{ruim\n', "linha 2"), ("[1]\n", "linha 1")):
            with open(itens, "w", encoding="utf-8") as arq:
                arq.write(conteudo)
            codigo, erro = self.rodar(self.pasta, "--saida", os.path.join(self.pasta, "s"))
            with self.subTest(conteudo=conteudo):
                self.assertEqual(codigo, gerar.USO, erro)
                self.assertIn(trecho, erro)
        os.remove(itens)
        os.makedirs(itens)
        self.assertEqual(self.rodar(self.pasta)[0], gerar.USO)
        self.assertFalse(os.path.exists(os.path.join(self.pasta, "s")))

    def test_duas_ufs_dao_codigo_de_uso(self):
        preparar(self.pasta, lote() + [item(emit={"CNPJ": FILIAL, "UF": "MG"})])
        codigo, erro = self.rodar(self.pasta)
        self.assertEqual(codigo, gerar.USO)
        self.assertIn("mais de uma UF", erro)

    @unittest.skipUnless(TEM_XLSX, "motor/xlsx.py ainda não existe")
    def test_modelo_fora_de_docs(self):
        copia = os.path.join(self.pasta, "modelo", "m.xlsx")
        os.makedirs(os.path.dirname(copia))
        shutil.copyfile(MODELO, copia)
        sha = gerar.sha256_arquivo(copia)
        for saida in (copia, os.path.dirname(copia), os.path.join(copia, "sub")):
            with self.subTest(saida=saida):
                codigo, erro = self.rodar(self.pasta, "--modelo", copia, "--saida", saida, "--substituir")
                self.assertEqual(codigo, gerar.USO)
                self.assertIn("não pode ser o modelo", erro)
        self.assertEqual(gerar.sha256_arquivo(copia), sha)
        alterado = os.path.join(self.pasta, "alterado.xlsx")
        modelo_alterado(alterado)
        saida = os.path.join(self.pasta, "s")
        self.assertEqual(self.rodar(self.pasta, "--modelo", alterado, "--saida", saida)[0], gerar.ASSINATURA)
        self.assertFalse(os.path.exists(saida))

    @unittest.skipUnless(TEM_XLSX, "motor/xlsx.py ainda não existe")
    def test_falha_de_verificacao_nao_grava_a_planilha(self):
        original = gerar.verificar_celulas
        gerar.verificar_celulas = lambda *args: ["falha forçada"]
        saida = os.path.join(self.pasta, "s")
        try:
            codigo, erro = self.rodar(self.pasta, "--saida", saida)
        finally:
            gerar.verificar_celulas = original
        self.assertEqual(codigo, gerar.VERIFICACAO)
        self.assertIn("falha forçada", erro)
        self.assertEqual(sorted(os.listdir(saida)), sorted(gerar.ARQUIVOS_DA_SAIDA))
        resumo = comum.ler_json(os.path.join(saida, "resumo.json"))
        self.assertFalse(resumo["verificacoes"]["ok"])
        self.assertEqual(self.rodar(self.pasta, "--saida", saida, "--substituir")[0], gerar.OK)

    @unittest.skipUnless(TEM_XLSX, "motor/xlsx.py ainda não existe")
    def test_modelo_alterado_durante_a_geracao(self):
        copia = os.path.join(self.pasta, "m.xlsx")
        shutil.copyfile(MODELO, copia)
        original = gerar.gravar_saidas

        def gravar_e_alterar(r, pasta):
            original(r, pasta)
            with open(copia, "ab") as arq:
                arq.write(b"x")
        gerar.gravar_saidas = gravar_e_alterar
        saida = os.path.join(self.pasta, "s")
        try:
            codigo, _ = self.rodar(self.pasta, "--modelo", copia, "--saida", saida)
        finally:
            gerar.gravar_saidas = original
        self.assertEqual(codigo, gerar.MODELO_ALTERADO)
        self.assertFalse(os.path.exists(saida))
        self.assertEqual([n for n in os.listdir(self.pasta) if n.endswith(".tmp")], [])

    @unittest.skipUnless(TEM_XLSX, "motor/xlsx.py ainda não existe")
    def test_releitura_acusa_celula_diferente(self):
        r = gerar.processar(self.pasta, modelo(), gerar.ler_parametros(None))
        destino = os.path.join(self.pasta, "x.xlsx")
        self.assertEqual(gerar.gravar_xlsx(modelo(), destino, r.jornada, r.ncm, {}), [])
        r.jornada[0]["celulas"]["N"] = gerar.sugerido("outro texto", "x")
        r.ncm[0]["celulas"]["F"] = gerar.observado(Decimal("99"), "x")
        divergencias = gerar.conferir_releitura(destino, r.jornada, r.ncm)
        self.assertEqual([d.split(":")[0] for d in divergencias], ["jornada N6", "regras_ncm F5"])



if __name__ == "__main__":
    unittest.main()

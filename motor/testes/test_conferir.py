# Testes de motor/comum.py, motor/conferir.py, motor/retrospectiva.py e motor/mapa.py.
# Rodar na raiz do repositório:
#
#   python3 -I motor/testes/test_conferir.py
#
# Todos os itens, linhas de planilha e CNPJs são fictícios e montados aqui mesmo.

import json
import os
import sys
import tempfile
import unittest
from decimal import Decimal

MOTOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
sys.path.insert(0, MOTOR)

import comum  # noqa: E402
import conferir  # noqa: E402
import mapa  # noqa: E402
import retrospectiva  # noqa: E402

CLIENTE = "33333333000191"
OUTRO_CLIENTE = "44444444000191"
_sequencia = [0]


def item(**campos):
    """Item fictício de NF-e de emissão própria, saída interna, CST 00 a 18%."""
    _sequencia[0] += 1
    n = _sequencia[0]
    base = {
        "ref": "Z%04d / 1" % n, "chave": "CHAVE%04d" % n, "mod": "55", "data": "2030-01-10",
        "grupo": "PROPRIA_SAIDA", "sentido": "SAIDA", "finNFe": "1", "CFOP": "5102",
        "uf_origem": "SP", "uf_destino": "SP", "indFinal": "0", "natOp": "Venda",
        "emit": {"CRT": "3"}, "dest": {"CNPJ": CLIENTE, "indIEDest": "1"},
        "NCM": "11111111", "cProd": "P1", "nDup": 1, "tPag": ["15"],
        "vProd": "100.00",
        "ICMS": {"grupo": "ICMS00", "orig": "0", "CST": "00", "vBC": "100.00", "pICMS": "18.00", "vICMS": "18.00"},
        "IPI": {"grupo": "IPINT", "CST": "53", "cEnq": "999"},
        "PIS": {"grupo": "PISAliq", "CST": "01", "pPIS": "1.6500"},
        "COFINS": {"grupo": "COFINSAliq", "CST": "01", "pCOFINS": "7.6000"},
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


CABECALHOS = {
    "D": "STATUS", "E": "E/S", "F": "CFOP", "H": "TRIBUTO", "J": "REDUCAO BC", "K": "ALIQUOTA",
    "V": "* Participante", "AK": "* Class trib (cClassTrib)", "AL": "* CST",
    "AR": "ORIGEM_DESTINO(UF)", "AS": "PARTICIPANTE", "AU": "PRODUTO",
}


def linha_jornada(numero, **colunas):
    """Registro de jornada.json no formato de motor/planilha.py."""
    padrao = {"D": "Pendente Validação", "E": "SAÍDA", "F": "5102", "H": "ICMS", "J": 0, "K": "REGRA NCM",
              "V": "Cliente", "AL": "00", "AR": "000001 - ORIGEM SP | DESTINO SP", "AS": "TODOS", "AU": "TODOS"}
    padrao.update(colunas)
    celulas = {}
    for letra, valor in padrao.items():
        if isinstance(valor, tuple):                      # (número, formato)
            celulas[letra] = {"cabecalho": CABECALHOS[letra], "tipo": "numero", "valor": valor[0],
                              "bruto": str(valor[0]), "formato": valor[1]}
        elif isinstance(valor, (int, float)):
            celulas[letra] = {"cabecalho": CABECALHOS[letra], "tipo": "numero", "valor": valor,
                              "bruto": str(valor), "formato": "General"}
        else:
            celulas[letra] = {"cabecalho": CABECALHOS[letra], "tipo": "texto", "valor": valor, "bruto": valor}
    return {"linha": numero, "vazia": False, "colunas": celulas}


def registros(*linhas):
    return [comum.Registro(l) for l in linhas]


def linha_ncm(numero, ncm, aliquota, sentido="SAÍDA", uf_origem="SP", uf_destino="SP", orig="0", tributo="ICMS"):
    valores = {"A": ("TIPO_MOV", sentido), "B": ("SITUAÇÃO", "Pendente Validação"), "C": ("N.C.M", ncm),
               "E": ("TRIBUTO", tributo), "J": ("UF_ORIGEM", uf_origem), "K": ("UF_DESTINO", uf_destino),
               "L": ("ORIG_PROD", orig)}
    celulas = {l: {"cabecalho": c, "tipo": "texto", "valor": v, "bruto": v} for l, (c, v) in valores.items()}
    celulas["F"] = {"cabecalho": "ALIQUOTA", "tipo": "numero", "valor": aliquota, "bruto": str(aliquota),
                    "formato": "General"}
    return {"linha": numero, "vazia": False, "colunas": celulas}


class Comum(unittest.TestCase):
    def test_numero_canonico(self):
        self.assertEqual(comum.num("18.0000"), "18")
        self.assertEqual(comum.num("33.3300"), "33.33")
        self.assertEqual(comum.num(0), "0")
        self.assertIsNone(comum.num(None))
        self.assertIsNone(comum.num(""))

    def test_arredondamento_meio_para_cima(self):
        self.assertEqual(comum.arredondar(Decimal("2.345")), Decimal("2.35"))
        self.assertEqual(comum.arredondar(Decimal("2.344")), Decimal("2.34"))

    def test_tag_ausente_nao_e_zero(self):
        self.assertEqual(comum.situacao_aliquota(item()), "positivo")
        self.assertEqual(comum.situacao_aliquota(item(ICMS={"pICMS": "0.00"})), "zero")
        self.assertEqual(comum.situacao_aliquota(item(ICMS={"pICMS": None})), "ausente")

    def test_coluna_de_nome_repetido(self):
        reg = comum.Registro(linha_jornada(7, V="Cliente", AS="Somente X — " + CLIENTE))
        self.assertEqual(reg.texto("PARTICIPANTE"), "Cliente")
        self.assertIn(CLIENTE, reg.texto("PARTICIPANTE", -1))
        self.assertEqual(reg.letra("PARTICIPANTE", -1), "AS")

    def test_percentual_formatado_vira_ponto_percentual(self):
        reg = comum.Registro(linha_jornada(7, K=(0.0165, "0.00%")))
        self.assertEqual(comum.arredondar(reg.numero("ALIQUOTA"), Decimal("0.0001")), Decimal("1.6500"))


class AliquotasPorNcm(unittest.TestCase):
    def test_contexto_do_item(self):
        self.assertEqual(conferir.contexto_do_item(item()), "NO_RECORTE")
        self.assertEqual(conferir.contexto_do_item(item(mod="65")), "OUTRO_MODELO")
        self.assertEqual(conferir.contexto_do_item(item(NCM="00000000")), "NCM_ZERADA")
        self.assertEqual(conferir.contexto_do_item(item(grupo="PROPRIA_ENTRADA", finNFe="4")),
                         "DEVOLUCAO_EMISSAO_PROPRIA")

    def test_reconstrucao(self):
        itens = [
            item(), item(),                                          # linha 5, com evidência
            item(NCM="22222222", ICMS={"pICMS": "12.00"}),            # fora da planilha: extra no recorte
            item(mod="65", uf_destino=None),                         # NFC-e: extra fora do recorte
            item(ICMS={"pICMS": None}),                              # ausente: não vira zero
            item(ICMS={"pICMS": "0.00"}),
        ]
        linhas = conferir.regras_ncm_do_tributo(registros(
            linha_ncm(5, "11111111", 18), linha_ncm(6, "33333333", 18), linha_ncm(7, "11111111", 12),
            linha_ncm(8, "11111111", 4, tributo="IPI")))
        self.assertEqual([l["linha"] for l in linhas], [5, 6, 7])
        saida, extras, resumo = conferir.reconstruir_ncm(itens, linhas)
        por_linha = {l["linha"]: l for l in saida}
        self.assertEqual(por_linha[5]["situacao"], "COM_EVIDENCIA")
        self.assertEqual(por_linha[5]["evidencia"]["itens"], 2)
        self.assertEqual(por_linha[6]["situacao"], "SEM_EVIDENCIA")
        self.assertTrue(por_linha[5]["conflito_de_aliquota"])
        self.assertEqual(resumo["situacao_pICMS"], {"ausente": 1, "positivo": 4, "zero": 1})
        self.assertFalse(resumo["recorte_igual_a_planilha"])
        self.assertEqual(resumo["no_recorte_e_fora_da_planilha"], 1)
        self.assertEqual(sorted(e["contexto"] for e in extras), ["NO_RECORTE", "OUTRO_MODELO"])
        self.assertEqual(resumo["chaves_com_mais_de_uma_aliquota"][0]["aliquotas"], ["12", "18"])


class Perfis(unittest.TestCase):
    def test_perfil_de_uf(self):
        p = conferir.analisar_perfil_uf("000003 - ORIGEM SP | DESTINO TODAS UFS (EXCETO SP)")
        self.assertEqual(p["origem"], {"modo": "LISTA", "ufs": ["SP"]})
        self.assertEqual(p["destino"], {"modo": "TODAS", "exceto": ["SP"]})
        self.assertIsNone(conferir.analisar_perfil_uf("VALIDAR"))

    def test_perfil_de_produto(self):
        f = conferir.analisar_perfil_produto
        self.assertEqual(f("TODOS")["modo"], "TODOS")
        self.assertEqual(f("Somente NCM: 11111111, 22222222 | REDUÇÃO BC 51,11%")["ncms"], ["11111111", "22222222"])
        self.assertEqual(f("Todos exceto NCMs com redução")["modo"], "EXCETO")
        self.assertEqual(f("ORIGEM 1 e NCMs: 11111111")["orig"], ["1"])
        self.assertEqual(f("ORIGEM 1, 2, 6 e 7")["orig"], ["1", "2", "6", "7"])
        p = f("Nos XMLs, produtos 10001, 10002 e 10003 — VALIDAR PERFIL SEPARADOR")
        self.assertEqual((p["modo"], p["produtos"], p["validar"]), ("PRODUTOS", ["10001", "10002", "10003"], True))

    def test_perfil_de_participante(self):
        f = conferir.analisar_perfil_participante
        self.assertEqual(f("TODOS")["modo"], "TODOS")
        self.assertEqual(f("Somente FULANO — " + CLIENTE)["modo"], "SOMENTE_CNPJ")
        self.assertEqual(f("TODOS (exceto %s)" % CLIENTE)["modo"], "EXCETO_CNPJ")
        self.assertTrue(f("TODOS (exceto simples nacional)")["regime_nao_conferido"])

    def test_reducao_em_texto_e_em_numero(self):
        linhas = conferir.montar_linhas_jornada(registros(
            linha_jornada(5, J="51,11%\ncBenef XX000000"), linha_jornada(6, J=0), linha_jornada(7, J="26,66%")))
        self.assertEqual([comum.num(l["reducao"]) for l in linhas], ["51.11", "0", "26.66"])


class Triagem(unittest.TestCase):
    def setUp(self):
        self.jornada = registros(
            linha_jornada(10, AL="00", AU="Todos exceto NCMs com redução"),
            linha_jornada(11, AL="20", J="33,33%", AU="Somente NCM: 22222222 | REDUÇÃO BC 33,33%"),
            linha_jornada(12, AL="40", AU="Somente NCM: 33333333", AS="VALIDAR PERFIL SEPARADOR"),
            linha_jornada(13, AL="VALIDAR"),
            linha_jornada(14, E="ENTRADA", F="1102"),
            linha_jornada(15, F="6102", AR="000003 - ORIGEM SP | DESTINO TODAS UFS (EXCETO SP)",
                          AS="Somente FULANO — " + CLIENTE),
            linha_jornada(16, H="PIS", AL="01", K=(0.0165, "0.00%")),
            linha_jornada(17, H="IPI", AL="53", K="ZERO"),
            linha_jornada(18, H="ISS", AL="00"),
        )
        self.itens = [
            item(),                                                                    # linha 10
            item(NCM="22222222", ICMS={"CST": "20", "pRedBC": "33.3300"}),              # linha 11
            item(NCM="22222222"),                                                      # 10 só na leitura ampla
            item(NCM="33333333", ICMS={"CST": "40", "pICMS": None}),                    # linha 12
            item(NCM="44444444", ICMS={"CST": "40", "pICMS": None}),                    # sem linha
            item(CFOP="6102", uf_destino="MG"),                                        # linha 15
            item(CFOP="6102", uf_destino="MG", dest={"CNPJ": OUTRO_CLIENTE}),          # participante fora
            item(PIS={"pPIS": "0.00"}),                                                # PIS diverge da linha 16
            item(IPI={"CST": "50", "pIPI": "5.00"}),                                    # IPI sem linha
        ]

    def test_classes_e_itens_sem_linha(self):
        linhas = conferir.montar_linhas_jornada(self.jornada, "ICMS")
        saida, vinculos, sem_linha, mais_de_uma, resumo = conferir.triar_jornada(self.itens, linhas)
        classe = {r["linha"]: r["classe"] for r in saida}
        self.assertEqual(classe[10], "Evidência parcial")
        self.assertEqual(classe[12], "Candidato com perfil a confirmar")
        self.assertEqual(classe[13], "CST e perfis pendentes")
        self.assertEqual(classe[14], "CFOP interno a confirmar")
        self.assertEqual(classe[15], "Evidência parcial")
        self.assertEqual(sorted(s["NCM"] for s in sem_linha), ["11111111", "44444444"])
        self.assertEqual(sem_linha[1]["linhas_do_cfop"]["15"], "participante fora do perfil")
        self.assertEqual(mais_de_uma, [])
        self.assertEqual(resumo["itens_sem_linha"], 2)
        self.assertEqual(vinculos[self.itens[1]["ref"]], [11])

    def test_leitura_estrita_exclui_ncm_das_linhas_irmas(self):
        linhas = conferir.montar_linhas_jornada(self.jornada, "ICMS")
        ampla = conferir.triar_jornada(self.itens, linhas)
        estrita = conferir.triar_jornada(self.itens, linhas, estrita=True)
        ref = self.itens[2]["ref"]
        self.assertEqual(ampla[1][ref], [10])
        self.assertNotIn(ref, estrita[1])
        self.assertEqual(estrita[4]["itens_sem_linha"], ampla[4]["itens_sem_linha"] + 1)

    def test_outros_tributos(self):
        pis = conferir.triar_jornada(self.itens, conferir.montar_linhas_jornada(self.jornada, "PIS"), "PIS")
        linha = pis[0][0]
        self.assertEqual(linha["aliquota"]["esperada"], "1.65")
        self.assertEqual(linha["aliquota"]["diferentes"], 1)
        self.assertEqual(pis[4]["linhas_com_aliquota_divergente"][0]["linha"], 16)
        ipi = conferir.triar_jornada(self.itens, conferir.montar_linhas_jornada(self.jornada, "IPI"), "IPI")
        # sem linha de IPI: o item de CST 50 no CFOP 5102 e os dois itens do CFOP 6102, que não tem linha
        self.assertEqual(ipi[4]["itens_sem_linha"], 3)
        self.assertEqual(sorted((g["CFOP"], g["CST"], g["itens"]) for g in ipi[4]["sem_linha_por_grupo"]),
                         [("5102", "50", 1), ("6102", "53", 2)])
        self.assertEqual(ipi[0][0]["aliquota"]["iguais"], ipi[0][0]["candidatos"]["itens"])

    def test_universo_do_tributo(self):
        st = conferir.TRIBUTOS["ICMSST"]
        self.assertFalse(conferir.tem_tributo(item(), st))
        self.assertTrue(conferir.tem_tributo(item(ICMS={"CST": "10", "pICMSST": "18.00", "vICMSST": "1.00"}), st))
        self.assertFalse(conferir.tem_tributo(item(), conferir.TRIBUTOS["DIFAL"]))
        self.assertTrue(conferir.tem_tributo(item(ICMS=None), conferir.TRIBUTOS["ICMS"]))


class MemoriaDeCalculo(unittest.TestCase):
    def test_base_com_e_sem_ipi(self):
        def resultado(vbc, vipi):
            i = item(vProd="1000.00", vFrete="10.00", vDesc="5.00", IPI={"vIPI": vipi},
                     ICMS={"CST": "20", "pRedBC": "33.33", "vBC": vbc, "pICMS": "18.00",
                           "vICMS": str(comum.arredondar(Decimal(vbc) * Decimal("0.18")))})
            return conferir.memoria_de_calculo(i)
        self.assertEqual(resultado("670.03", "50.00")["resultado"], "SO_SEM_IPI")
        self.assertEqual(resultado("703.37", "50.00")["resultado"], "SO_COM_IPI")
        self.assertEqual(resultado("670.03", None)["resultado"], "AMBAS")
        self.assertEqual(resultado("1.00", "50.00")["resultado"], "NENHUMA")
        self.assertTrue(resultado("670.03", "50.00")["icms_confere"])

    def test_sem_base_nao_ha_memoria(self):
        self.assertIsNone(conferir.memoria_de_calculo(item(ICMS={"vBC": None})))

    def test_piloto(self):
        itens = [item(), item(ICMS={"CST": "40", "pICMS": None, "vBC": None, "vICMS": None}, cProd="P1"),
                 item(mod="65", grupo="NFCE_SAIDA"), item(uf_destino="MG")]
        registros_piloto, resumo = conferir.conferir_piloto(itens, {itens[0]["ref"]: [10]}, "5102", "SP", "SP")
        self.assertEqual((resumo["itens"], resumo["itens_com_o_cfop_no_lote"]), (2, 4))
        self.assertEqual(resumo["memoria"]["itens_testados"], 1)
        self.assertEqual(resumo["grupos_com_mais_de_um_cst"], 1)
        self.assertEqual(registros_piloto[0]["linhas"], [10])


class Retrospectiva(unittest.TestCase):
    def test_sugestao_pelo_unico_valor_do_historico(self):
        antes, depois = "2030-01-10", "2030-01-25"
        itens = [
            item(data=antes), item(data=antes, NCM="22222222"),
            item(data=antes, NCM="22222222", ICMS={"pICMS": "12.00"}),
            item(data=depois),                                   # igual
            item(data=depois, ICMS={"pICMS": "12.00"}),            # diferente
            item(data=depois, NCM="22222222"),                    # histórico ambíguo
            item(data=depois, NCM="55555555"),                    # chave nova
            item(data=depois, ICMS={"pICMS": None}),               # não elegível
        ]
        r = retrospectiva.simular(itens, "2030-01-20", retrospectiva.elegivel_aliquota,
                                  retrospectiva.chave_a, retrospectiva.valor_aliquota)
        self.assertEqual((r["elegiveis"], r["com_sugestao"], r["iguais"], r["diferentes"]), (4, 2, 1, 1))
        self.assertEqual((r["chave_nova"], r["historico_ambiguo"]), (1, 1))
        self.assertEqual((r["cobertura_pct"], r["concordancia_pct"]), (50.0, 50.0))
        self.assertEqual(r["casos_diferentes"][0]["sugerido"], "18")

    def test_execucao_completa(self):
        with tempfile.TemporaryDirectory() as pasta:
            comum.gravar_jsonl(os.path.join(pasta, "itens.jsonl"),
                               [item(data="2030-01-10"), item(data="2030-01-25")])
            r = retrospectiva.executar(pasta, "2030-01-20")
            self.assertEqual(r["cst"]["A"]["iguais"], 1)
            self.assertTrue(os.path.exists(os.path.join(pasta, "retrospectiva.json")))


class Mapa(unittest.TestCase):
    def test_percentual(self):
        self.assertEqual(mapa.pct("18.0000"), "18,00%")
        self.assertEqual(mapa.pct("0"), "0,00%")
        self.assertEqual(mapa.pct("0.0925"), "0,0925%")
        self.assertEqual(mapa.pct(None), "")

    def test_cenario_novo_a_cada_diferenca(self):
        itens = [item(), item(NCM="22222222"), item(ICMS={"pICMS": "12.00"}),
                 item(dest={"indIEDest": "9"}), item(IPI={"CST": "50", "pIPI": "5.00"})]
        cenarios, _ = mapa.montar_cenarios(itens)
        self.assertEqual(len(cenarios), 4)
        self.assertEqual(max(c.itens for c in cenarios), 2)

    def test_ncm_determinante_e_ncm_repetido(self):
        itens = [item(NCM="11111111"), item(NCM="22222222", ICMS={"CST": "20", "pRedBC": "33.33"}),
                 item(CFOP="5405", NCM="33333333"), item(CFOP="5405", NCM="33333333", ICMS={"pICMS": "12.00"})]
        cenarios, _ = mapa.montar_cenarios(itens)
        por_cfop = {}
        for c in cenarios:
            por_cfop.setdefault(c.chave["CFOP"], []).append(c)
        self.assertTrue(all(c.ncm_determinante for c in por_cfop["5102"]))
        self.assertTrue(all(c.ncms_repetidos == ["33333333"] for c in por_cfop["5405"]))
        self.assertTrue(any("MESMO NCM" in p for p in por_cfop["5405"][0].validar))

    def test_linha_tem_28_colunas_e_marca_o_que_o_xml_nao_informa(self):
        self.assertEqual(len(mapa.COLUNAS), 28)
        cenarios, _ = mapa.montar_cenarios([item(ICMS={"CST": "20", "pRedBC": "33.33"})])
        linha = mapa.linha_do_mapa(cenarios[0])
        self.assertEqual(len(linha), 28)
        self.assertEqual(linha[0], "5102")
        self.assertEqual((linha[2], linha[3], linha[9]), ("VALIDAR", "VALIDAR", "VALIDAR"))
        self.assertEqual((linha[5], linha[6], linha[7], linha[10]), ("SIM", "18,00%", "33,33%", "20"))
        self.assertIn("CARGA EFETIVA DE 12,00%", linha[11])
        self.assertEqual(linha[8], "N/A")                       # crédito não se aplica à saída
        self.assertEqual(linha[4], "SIM")                       # todas as notas têm duplicata

    def test_entrada_de_terceiros_nao_recebe_cfop_inventado(self):
        cenarios, _ = mapa.montar_cenarios([item(grupo="TERCEIROS", sentido="ENTRADA", uf_origem="MG")])
        linha = mapa.linha_do_mapa(cenarios[0])
        self.assertEqual(linha[0], "VALIDAR")
        self.assertIn("5102", linha[1])
        self.assertEqual(linha[8], "VALIDAR")

    def test_aliquota_ausente_fica_vazia(self):
        cenarios, _ = mapa.montar_cenarios([item(ICMS={"CST": "60", "pICMS": None})])
        linha = mapa.linha_do_mapa(cenarios[0])
        self.assertEqual((linha[5], linha[6]), ("NÃO", ""))

    def test_execucao_completa(self):
        with tempfile.TemporaryDirectory() as pasta:
            itens = [item(), item(grupo="TERCEIROS", sentido="ENTRADA")]
            comum.gravar_jsonl(os.path.join(pasta, "itens.jsonl"), itens)
            comum.gravar_jsonl(os.path.join(pasta, "conferencia", "vinculos_tributos.jsonl"),
                               [{"ref": itens[0]["ref"], "linhas": {"ICMS": [10], "IPI": []}}])
            resumo = mapa.executar(pasta)
            self.assertEqual(resumo["total_de_cenarios"], 2)
            self.assertEqual(resumo["cenarios_com_item_sem_linha_na_jornada"]["IPI"], 1)
            with open(os.path.join(pasta, "mapa", "mapa-nfe-saida.tsv"), encoding="utf-8") as arq:
                linhas = arq.read().splitlines()
            self.assertEqual(linhas[0].split("\t"), list(mapa.COLUNAS))
            self.assertEqual(len(linhas[1].split("\t")), 28)
            with open(os.path.join(pasta, "mapa", "cenarios.json"), encoding="utf-8") as arq:
                cenarios = json.load(arq)
            self.assertEqual(cenarios[0]["linhas_da_jornada"], {"ICMS": {"10": 1}})

    def test_celula_do_tsv_nao_vira_formula(self):
        # texto copiado do XML que o Excel leria como fórmula ganha apóstrofo; número e traço ficam como estão
        for valor, esperado in (("=CMD()", "'=CMD()"), ("+SOMA(A1)", "'+SOMA(A1)"), ("-2+3", "'-2+3"),
                                ("@A1", "'@A1"), ("  =A1", "'=A1"), ("VENDA\tA\nPRAZO", "VENDA A PRAZO"),
                                ("-", "-"), ("-5", "-5"), ("+1.50", "+1.50"), (18, "18"), ("", ""),
                                ("VENDA = REVENDA", "VENDA = REVENDA")):
            self.assertEqual(mapa.celula_tsv(valor), esperado, valor)
        with tempfile.TemporaryDirectory() as pasta:
            comum.gravar_jsonl(os.path.join(pasta, "itens.jsonl"), [item(natOp="=HYPERLINK(\"x\")")])
            mapa.executar(pasta)
            with open(os.path.join(pasta, "mapa", "mapa-nfe-saida.tsv"), encoding="utf-8") as arq:
                celulas = arq.read().splitlines()[1].split("\t")
            self.assertEqual(celulas[1], "'=HYPERLINK(\"X\")")
            self.assertFalse([c for c in celulas if c[:1] in ("=", "+", "@")])


class ExecucaoCompleta(unittest.TestCase):
    def test_conferencia_de_ponta_a_ponta(self):
        with tempfile.TemporaryDirectory() as pasta:
            comum.gravar_jsonl(os.path.join(pasta, "itens.jsonl"), [item(), item(NCM="22222222")])
            comum.gravar_json(os.path.join(pasta, "planilha", "jornada.json"),
                              {"registros": [linha_jornada(10), linha_jornada(11, H="PIS", AL="01", K="ZERO"),
                                             linha_jornada(12, H="ISS")]})
            comum.gravar_json(os.path.join(pasta, "planilha", "regras_ncm.json"),
                              {"registros": [linha_ncm(5, "11111111", 18), linha_ncm(6, "22222222", 18)]})
            c = conferir.executar(pasta, piloto="5102:SP:SP")
            self.assertTrue(c["ncm"]["recorte_igual_a_planilha"])
            self.assertEqual(c["jornada"]["itens_sem_linha"], 0)
            self.assertEqual(c["piloto"]["itens"], 2)
            self.assertEqual(c["tributos"]["ISS"]["classe"], conferir.SEM_LEITURA)
            self.assertEqual(c["tributos"]["PIS"]["linhas_com_aliquota_divergente"][0]["diferentes"], 2)
            for nome in ("ncm.json", "extras.json", "jornada.json", "vinculos.jsonl", "sem_linha.json",
                         "piloto.jsonl", "tributos.json", "vinculos_tributos.jsonl", "comparacao.json"):
                self.assertTrue(os.path.exists(os.path.join(pasta, "conferencia", nome)), nome)


if __name__ == "__main__":
    unittest.main()

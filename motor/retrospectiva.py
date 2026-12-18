#!/usr/bin/env python3
"""Retrospectiva temporal: quanto o histórico do lote antecipa o período seguinte.

Uso, a partir da raiz do repositório:

    python3 -I motor/retrospectiva.py <pasta-execucao> <data-de-corte AAAA-MM-DD>
                                      [--recorte-cst CFOP:UF_ORIGEM:UF_DESTINO]

Lê <pasta-execucao>/itens.jsonl e grava <pasta-execucao>/retrospectiva.json.
O histórico é o que foi emitido antes da data de corte; o teste é o restante.
Para cada chave, sugere o único valor distinto do histórico; chave nova ou com mais de
um valor não recebe sugestão. O método está em conhecimento/50-metodo/retrospectiva-temporal.
"""

import argparse
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import comum  # noqa: E402

MAX_CASOS = 50


def chave_a(item):
    return (item.get("sentido"), item.get("NCM"), item.get("uf_origem"), item.get("uf_destino"),
            comum.tributo(item, "ICMS").get("orig"))


def chave_b(item):
    return chave_a(item) + (item.get("cProd"),)


def elegivel_aliquota(item):
    """NF-e com pICMS positivo, chave completa e NCM diferente de 00000000."""
    return (item.get("mod") == "55" and comum.situacao_aliquota(item) == "positivo"
            and item.get("NCM") != "00000000" and all(p is not None for p in chave_a(item)))


def valor_aliquota(item):
    return comum.num(comum.tributo(item, "ICMS").get("pICMS"))


def valor_cst(item):
    return comum.tributo(item, "ICMS").get("CST")


def simular(itens, corte, elegivel, chave, valor):
    """Devolve o resultado da simulação para um alvo e uma chave."""
    historico = collections.defaultdict(set)
    teste = []
    for item in itens:
        if not elegivel(item) or not item.get("data"):
            continue
        if item["data"] < corte:
            historico[chave(item)].add(valor(item))
        else:
            teste.append(item)

    total = collections.Counter()
    por_classe = collections.defaultdict(collections.Counter)
    diferentes = []
    for item in teste:
        real = valor(item)
        vistos = historico.get(chave(item))
        if not vistos:
            resultado = "chave_nova"
        elif len(vistos) > 1:
            resultado = "historico_ambiguo"
        elif next(iter(vistos)) == real:
            resultado = "igual"
        else:
            resultado = "diferente"
            if len(diferentes) < MAX_CASOS:
                diferentes.append({"ref": item.get("ref"), "sugerido": next(iter(vistos)), "real": real})
        total[resultado] += 1
        por_classe[real][resultado] += 1

    elegiveis = len(teste)
    com_sugestao = total["igual"] + total["diferente"]

    def taxa(parte, todo):
        return None if not todo else float(comum.arredondar(comum.dec(parte) * 100 / comum.dec(todo), comum.dec("0.1")))

    return {
        "itens_no_historico": sum(1 for i in itens if elegivel(i) and i.get("data") and i["data"] < corte),
        "chaves_no_historico": len(historico),
        "elegiveis": elegiveis,
        "com_sugestao": com_sugestao,
        "iguais": total["igual"],
        "diferentes": total["diferente"],
        "chave_nova": total["chave_nova"],
        "historico_ambiguo": total["historico_ambiguo"],
        "cobertura_pct": taxa(com_sugestao, elegiveis),
        "concordancia_pct": taxa(total["igual"], com_sugestao),
        "por_classe_real": {
            str(classe): {
                "itens": sum(c.values()), "iguais": c["igual"], "diferentes": c["diferente"],
                "sem_sugestao": c["chave_nova"] + c["historico_ambiguo"],
                "chave_nova": c["chave_nova"], "historico_ambiguo": c["historico_ambiguo"],
            } for classe, c in sorted(por_classe.items(), key=lambda x: str(x[0]))},
        "casos_diferentes": diferentes,
    }


def executar(pasta_execucao, corte, recorte_cst="5102:SP:SP"):
    itens = list(comum.ler_itens(pasta_execucao))
    cfop, uf_origem, uf_destino = recorte_cst.split(":")

    def elegivel_cst(item):
        return (item.get("grupo") == "PROPRIA_SAIDA" and item.get("CFOP") == cfop
                and item.get("uf_origem") == uf_origem and item.get("uf_destino") == uf_destino
                and valor_cst(item) is not None)

    datas = sorted({i["data"] for i in itens if i.get("data")})
    resultado = {
        "parametros": {
            "data_de_corte": corte,
            "historico": {"inicio": datas[0] if datas else None, "fim_exclusivo": corte},
            "teste": {"inicio": corte, "fim": datas[-1] if datas else None},
            "recorte_cst": {"cfop": cfop, "uf_origem": uf_origem, "uf_destino": uf_destino,
                            "criterio": "NF-e de emissão própria, saída, com CST"},
            "chave_a": "sentido, NCM, UF de origem, UF de destino, origem da mercadoria",
            "chave_b": "chave A mais o código do produto",
        },
        "aliquota": {
            "A": simular(itens, corte, elegivel_aliquota, chave_a, valor_aliquota),
            "B": simular(itens, corte, elegivel_aliquota, chave_b, valor_aliquota),
        },
        "cst": {
            "A": simular(itens, corte, elegivel_cst, chave_a, valor_cst),
            "B": simular(itens, corte, elegivel_cst, chave_b, valor_cst),
        },
    }
    comum.gravar_json(os.path.join(pasta_execucao, "retrospectiva.json"), resultado)
    return resultado


def main(argv=None):
    parser = argparse.ArgumentParser(description="Simula a previsão do período seguinte pelo histórico do lote.")
    parser.add_argument("pasta_execucao")
    parser.add_argument("data_de_corte", help="AAAA-MM-DD; o teste começa nesta data")
    parser.add_argument("--recorte-cst", default="5102:SP:SP", help="CFOP:UF_ORIGEM:UF_DESTINO do alvo CST")
    args = parser.parse_args(argv)
    resultado = executar(args.pasta_execucao, args.data_de_corte, args.recorte_cst)
    for alvo in ("aliquota", "cst"):
        for chave in ("A", "B"):
            r = resultado[alvo][chave]
            print("%-8s %s: elegíveis %d, com sugestão %d, iguais %d, diferentes %d, chave nova %d, "
                  "ambíguo %d, cobertura %s%%, concordância %s%%" % (
                      alvo, chave, r["elegiveis"], r["com_sugestao"], r["iguais"], r["diferentes"],
                      r["chave_nova"], r["historico_ambiguo"], r["cobertura_pct"], r["concordancia_pct"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

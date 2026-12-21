#!/usr/bin/env python3
"""Converte a página do Anexo II do Convênio s/nº de 1970 (tabela de CFOP) em motor/dados/cfop.json.

    python3 -I motor/cfop.py <pagina.html> [--saida motor/dados/cfop.json] [--fonte "texto"]

A página é a publicada pelo CONFAZ, salva em arquivo: este script não acessa a rede. O endereço da redação
vigente está em https://www.confaz.fazenda.gov.br/legislacao/ajustes/sinief/cvsn_70, no link do Anexo II.

O que entra: cada código "N.NNN - Descrição", com a descrição como está na página. O que fica de fora: os
títulos de grupo (em maiúsculas, como "5.100 - VENDAS…"), o texto explicativo de cada código e a redação
anterior de um código alterado.

O arquivo gravado é lido por motor/gerar.py para a coluna DESC_OP (G) da Jornada. A chave "_fonte" diz de
onde a tabela veio; o gerador a ignora. Só biblioteca padrão.

Códigos de saída: 0 gravou; 2 uso incorreto ou página sem a tabela.
"""

import argparse
import html
import json
import os
import re
import sys

MOTOR = os.path.dirname(os.path.abspath(__file__))
SAIDA_PADRAO = os.path.join(MOTOR, "dados", "cfop.json")
FONTE_PADRAO = ("CONFAZ, Convênio s/nº de 15 de dezembro de 1970, Anexo II - Código Fiscal de Operações e de "
                "Prestações (CFOP)")

_CODIGO = re.compile(r"^([1-7])\.(\d{3}) - (\S.*)$")
_ANTERIOR = re.compile(r"^reda[cç][aã]o anterior", re.I)


def texto_da_pagina(pagina):
    """Linhas de texto da página, sem marcação: um parágrafo, uma linha."""
    corpo = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", pagina)
    corpo = re.sub(r"\s+", " ", corpo)                      # quebra de linha do arquivo não separa parágrafo
    corpo = re.sub(r"(?i)<br\s*/?>|</(p|tr|div|li|h\d)>", "\n", corpo)
    corpo = html.unescape(re.sub(r"<[^>]+>", "", corpo)).replace("\xa0", " ")
    linhas = (re.sub(r"[ \t]+", " ", linha).strip() for linha in corpo.split("\n"))
    return [linha for linha in linhas if linha]


def ler_pagina(pagina):
    """Devolve ({código de 4 dígitos: descrição}, {motivo: quantidade de linhas descartadas})."""
    tabela = {}
    descartes = {"grupos": 0, "redacao_anterior": 0}
    anterior = False
    for linha in texto_da_pagina(pagina):
        if _ANTERIOR.match(linha):
            anterior = True
            continue
        achado = _CODIGO.match(linha)
        if not achado:
            continue
        codigo, descricao = achado.group(1) + achado.group(2), achado.group(3).strip()
        if anterior:
            anterior = False
            descartes["redacao_anterior"] += 1
            continue
        if descricao == descricao.upper():
            descartes["grupos"] += 1
            continue
        if codigo in tabela:
            raise ValueError("código %s aparece duas vezes sem a marca de redação anterior" % codigo)
        tabela[codigo] = descricao
    if not tabela:
        raise ValueError("a página não traz nenhum código no formato 'N.NNN - Descrição'")
    return tabela, descartes


def gravar(tabela, destino, fonte):
    conteudo = dict(tabela, _fonte=fonte)
    os.makedirs(os.path.dirname(destino) or ".", exist_ok=True)
    with open(destino, "w", encoding="utf-8", newline="\n") as arq:
        json.dump(conteudo, arq, ensure_ascii=False, sort_keys=True, indent=1)
        arq.write("\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Converte a página do Anexo II (CFOP) do CONFAZ em cfop.json.")
    parser.add_argument("pagina", help="arquivo .html salvo do site do CONFAZ")
    parser.add_argument("--saida", default=SAIDA_PADRAO)
    parser.add_argument("--fonte", default=FONTE_PADRAO, help="texto gravado na chave _fonte")
    args = parser.parse_args(argv)
    try:
        with open(args.pagina, encoding="utf-8", errors="replace") as arq:
            tabela, descartes = ler_pagina(arq.read())
    except (OSError, ValueError) as erro:
        print("cfop.py: %s" % erro, file=sys.stderr)
        return 2
    gravar(tabela, args.saida, args.fonte)
    print("%d códigos gravados em %s (fora: %d títulos de grupo, %d redações anteriores)" % (
        len(tabela), args.saida, descartes["grupos"], descartes["redacao_anterior"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

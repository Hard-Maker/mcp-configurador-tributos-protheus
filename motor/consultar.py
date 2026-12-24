#!/usr/bin/env python3
"""Consulta as saídas de motor/gerar.py de uma execução, sem ler os arquivos inteiros.

Uso, a partir da raiz do repositório (<exec> é a pasta de execução, a que contém geracao/):

    python3 -I motor/consultar.py resumo <exec> [--saida <pasta>]
    python3 -I motor/consultar.py pendencias <exec> [--saida <pasta>] [--tipo T] [--tributo T] [--coluna C]
                                                    [--cfop N] [--limite 20] [--json]
    python3 -I motor/consultar.py estado <exec> [--saida <pasta>] (--celula <aba>!<célula> | --linha <id>) [--json]
    python3 -I motor/consultar.py itens <exec> [--saida <pasta>] --pendencia <id> [--json]
    python3 -I motor/consultar.py fiscal <exec> [--saida <pasta>] [--perguntas <arquivo>]
    python3 -I motor/consultar.py revisao <exec>

Os cinco primeiros subcomandos aceitam --saida <pasta> (padrão: <exec>/geracao). O revisao não lê geracao/.

resumo      escopo, linhas por aba e tributo, pendências por tipo, avisos, situação das
            verificações e os arquivos de geracao/. Se a geração parou na verificação (código 4 do
            gerar.py, sem .xlsx), o texto começa dizendo que a planilha não foi gravada e por quê.
pendencias  as pendências agrupadas por (tipo, coluna, tributo), com quantidade, itens, exemplos e
            a pergunta do motor. Filtros por tipo, tributo, coluna e CFOP. Mostra os --limite (20)
            primeiros grupos, na ordem tipo, tributo, coluna (não são os maiores); --limite 0 mostra
            todos. O CFOP e o tributo vêm da primeira linha citada pela pendência (linha_id).
estado      os registros de estado.jsonl de uma célula (aba!célula, como jornada!K12) ou de uma
            linha (id de linhas.json).
itens       os itens de exemplo de uma pendência (id de pendencias.tsv) e o comando de
            motor/localizar.py que abre cada um no lote.
fiscal      grava <exec>/pendencias-para-o-fiscal.md, o arquivo que o analista leva ao Fiscal do
            cliente: as pendências agrupadas por tipo, cada uma com a pergunta em linguagem do
            Fiscal (texto de motor/dados/perguntas.json, ou de --perguntas), o que a resposta muda
            na planilha, quantos itens e exemplos (documento, item, produto e NCM); nas tabelas de
            CAMPO_FISCAL, os CFOPs ou as NCMs das linhas de cada grupo (até 20). Nos tipos em
            que cada pendência tem a sua pergunta (operação, NCM, UF...), lista as perguntas do
            motor, até 20 por tipo. Recusa (código 2, sem gravar nada) a geração que parou na
            verificação, o tipo de pendência que a tabela de perguntas não cobre e a execução sem
            itens.jsonl, ou com um itens.jsonl que não tem um item citado nos exemplos.
revisao     revisão de planilha pronta: lê <exec>/conferencia/comparacao.json (o que motor/conferir.py grava
            depois de motor/extrair.py e motor/planilha.py, numa pasta de execução só da revisão) e
            grava <exec>/revisao.md com o escopo, os erros (item sem linha, item em mais de uma linha,
            alíquota divergente, chaves de Regras por NCM em conflito, repetidas ou faltando), os ajustes
            a verificar (linha sem item, linha com VALIDAR, linha de NCM sem evidência), o que não foi
            conferido (tributo sem leitura no XML, linha de ENTRADA de CFOP interno, linha com CST que não é
            número, aba NCM só para ICMS, NFC-e) e onde achar o detalhe de cada código em conferencia/.
            Classifica pela leitura ampla; a leitura estrita aparece só como informação. Mostra na saída
            um resumo curto.

Lê resumo.json, linhas.json, estado.jsonl e pendencias.tsv de geracao/; o fiscal lê também, numa
passada só, o itens.jsonl da pasta de execução (para o produto e a NCM dos exemplos). Só lê, com duas
exceções: o fiscal grava pendencias-para-o-fiscal.md e o revisao grava revisao.md, os dois na pasta de execução
(nunca em geracao/ nem em conferencia/). A saída é texto
para leitura; --json (em pendencias, estado e itens) dá o mesmo conteúdo em JSON, com chaves em
ordem fixa. Mesma entrada, mesmos bytes (os arquivos do fiscal e da revisão não levam data nem hora).

Códigos de saída: 0 ok; 2 uso incorreto, id ou célula que não existe, execução incompleta (a
mensagem diz qual arquivo falta e qual script o produz), geração bloqueada ou tabela de perguntas
que não cobre o lote.

Nenhum dado de cliente neste arquivo.
"""

from __future__ import annotations

import argparse
import collections
import contextlib
import json
import os
import sys

# Com "python3 -I" a pasta do script não entra em sys.path.
MOTOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, MOTOR)

import comum  # noqa: E402
import conferir  # noqa: E402
import gerar  # noqa: E402

OK, USO = 0, 2

PASTA_DA_GERACAO = "geracao"
PERGUNTAS_PADRAO = os.path.join(MOTOR, "dados", "perguntas.json")
ARQUIVO_DO_FISCAL = "pendencias-para-o-fiscal.md"
ARQUIVO_DA_REVISAO = "revisao.md"
# Os tipos de pendência de pendencias.tsv (ESPECIFICACAO-GERAR.md, seção 7), na ordem da seção: por célula, por
# linha, por operação e globais. É a ordem dos blocos de pendencias-para-o-fiscal.md.
TIPOS_DE_PENDENCIA = ("CADASTRO", "PERFIL_UF", "DIFERIMENTO", "PARCELA_REDUZIDA", "CST_DEVOLUCAO", "MEMORIA_MISTA",
                      "ALIQUOTA_AUSENTE", "ALIQUOTA_UNIDADE", "LISTA_PRODUTOS_LONGA", "CAMPO_FISCAL",
                      "DEVOLUCAO", "CONFLITO_ALIQUOTA_NCM", "CONFLITO_CIU", "NCM_SEM_REGRA",
                      "PERFIL_INSEPARAVEL",
                      "TERCEIROS_CFOP_INTERNO", "ISS_RETENCOES", "VIGENCIA", "PONTO_DO_LOTE")
NOMES_DAS_ABAS = {"jornada": "Jornada Unificada", "regras_ncm": "Regras por NCM"}
# Tipos cuja pergunta do motor traz o caso (operação, NCM, UF, produtos, item da lista): cada pendência tem a sua
# (gerar.py). O arquivo do fiscal lista essas perguntas sob o bloco do tipo. Qualquer outro tipo cujas pendências
# tragam mais de uma pergunta também é listado (CAMPO_FISCAL não: ele tem a sua subdivisão por coluna).
TIPOS_COM_CASO = ("CADASTRO", "PERFIL_UF", "MEMORIA_MISTA", "LISTA_PRODUTOS_LONGA", "CONFLITO_ALIQUOTA_NCM",
                  "CONFLITO_CIU", "NCM_SEM_REGRA", "PERFIL_INSEPARAVEL", "PONTO_DO_LOTE")
MAX_CASOS = 20
# Tabelas de CAMPO_FISCAL do arquivo do Fiscal: por aba, o rótulo da coluna e o campo de linhas.json que ela lista
# (CFOP na Jornada Unificada, NCM em Regras por NCM); até MAX_CHAVES_NA_TABELA valores por célula.
CHAVE_DA_LINHA_POR_ABA = {"jornada": ("CFOPs", "cfop"), "regras_ncm": ("NCMs", "ncm")}
MAX_CHAVES_NA_TABELA = 20
ARQUIVOS_DA_GERACAO = ("resumo.json", "linhas.json", "estado.jsonl", "pendencias.tsv")
# Verificações do autoconferir que têm de vir vazias (ESPECIFICACAO-GERAR.md, seção 6.2).
CHECAGENS_DA_AUTOCONFERENCIA = ("itens_em_mais_de_uma_linha", "sem_linha_fora_de_pendencia",
                                "com_linha_e_pendente", "tratamento_divergente", "soma_divergente",
                                "sem_tributo_enquadrado")
MAX_EXEMPLOS = 3
MAX_EXEMPLOS_REVISAO = 5
MAX_LINHAS_NO_TEXTO = 20
MAX_FALHAS_NO_AVISO = 20
MAX_IDS_NO_TEXTO = 5
MAX_VALOR_NO_TEXTO = 300
COMANDO_PYTHON = "python3"
SIGNIFICADO_DO_ESTADO = {"O": "observado no XML", "S": "sugerido pelo método, a confirmar",
                         "P": "pendente do Fiscal"}


class ExecucaoIncompleta(Exception):
    """A geração não existe ou está incompleta; a mensagem diz o arquivo que falta e o script que o produz."""


class TabelaDePerguntas(Exception):
    """A tabela de perguntas ao Fiscal não abre, está mal formada ou não tem texto para um tipo de pendência."""


# ------------------------------------------------------------------ leitura

def _aspas(caminho):
    """Caminho entre aspas duplas: vem inteiro mesmo com espaço, parêntese e acento (Windows)."""
    return '"%s"' % str(caminho).replace('"', '\\"')


def _ordem_coluna(coluna):
    """B antes de AA: a ordem das colunas da planilha, não a alfabética."""
    return (len(coluna), coluna)


def _falta(pasta_execucao, pasta, nome):
    caminho = os.path.join(pasta, nome)
    if not os.path.isfile(os.path.join(pasta_execucao, "itens.jsonl")):
        return ("Falta %s: a extração ainda não foi feita nesta pasta de execução. Rode motor/extrair.py "
                "e depois motor/gerar.py." % caminho)
    dica = " (a pasta já existe: use --substituir)" if os.path.isdir(pasta) else ""
    return "Falta %s. Rode motor/gerar.py para produzi-lo%s." % (caminho, dica)


def _e_a_pasta_da_geracao(pasta_execucao):
    """A pasta dada se chama geracao e tem arquivos de geração dentro: o analista passou <exec>/geracao em vez de
    <exec>. Sem arquivo de geração dentro, é só uma pasta com esse nome e a mensagem comum serve."""
    if os.path.basename(os.path.abspath(pasta_execucao)) != PASTA_DA_GERACAO:
        return False
    return any(os.path.isfile(os.path.join(pasta_execucao, nome)) for nome in ARQUIVOS_DA_GERACAO)


def _pasta_da_geracao_no_lugar_da_execucao(pasta_execucao):
    pai = os.path.dirname(os.path.abspath(pasta_execucao))
    return ("%s é a pasta geracao/ de uma execução, e este comando espera a pasta de execução, a que contém "
            "geracao/. Rode de novo com %s." % (os.path.abspath(pasta_execucao), pai))


def _ilegivel(caminho, motivo):
    return ("Não consegui ler %s (%s). Rode motor/gerar.py de novo, com --substituir, para refazer a geração."
            % (caminho, motivo))


def _ler_json(caminho):
    try:
        return comum.ler_json(caminho)
    except (OSError, ValueError) as erro:
        raise ExecucaoIncompleta(_ilegivel(caminho, erro)) from None


def _ler_pendencias(caminho):
    """Linhas de pendencias.tsv como dict (colunas de gerar.CAMPOS_TSV); itens e documentos como int."""
    campos = gerar.CAMPOS_TSV
    pendencias = []
    try:
        with open(caminho, encoding="utf-8", newline="\n") as arq:
            if arq.readline().rstrip("\r\n") != "\t".join(campos):
                raise ValueError("cabeçalho inesperado")
            for numero, linha in enumerate(arq, 2):
                linha = linha.rstrip("\r\n")
                if not linha:
                    continue
                valores = linha.split("\t")
                if len(valores) != len(campos):
                    raise ValueError("linha %d com %d colunas, esperadas %d" % (numero, len(valores), len(campos)))
                pendencia = dict(zip(campos, valores))
                for nome in ("itens", "documentos"):
                    pendencia[nome] = int(pendencia[nome]) if pendencia[nome] else 0
                pendencias.append(pendencia)
    except (OSError, ValueError) as erro:
        raise ExecucaoIncompleta(_ilegivel(caminho, erro)) from None
    return pendencias


def ler_estado(pasta):
    """Gera os registros de <pasta>/estado.jsonl, na ordem do arquivo (aba, linha, coluna)."""
    caminho = os.path.join(pasta, "estado.jsonl")
    try:
        with open(caminho, encoding="utf-8") as arq:
            for numero, linha in enumerate(arq, 1):
                if not linha.strip():
                    continue
                try:
                    registro = json.loads(linha)
                except ValueError:
                    raise ValueError("linha %d não é JSON" % numero) from None
                if not isinstance(registro, dict):
                    raise ValueError("linha %d não é um objeto" % numero)
                yield registro
    except (OSError, ValueError) as erro:
        raise ExecucaoIncompleta(_ilegivel(caminho, erro)) from None


def id_da_pendencia_de_celula(registro):
    """O id que gerar.pendencias_de_celulas dá à pendência do registro de estado."""
    return "P" + gerar._sha1([registro.get("aba"), registro.get("celula"), registro.get("regra")])


def carregar_geracao(pasta_execucao: str, saida: str | None = None) -> dict:
    """Lê as saídas de gerar.py e devolve um dict com:

    pasta       a pasta da geração (<pasta_execucao>/geracao, ou a saída dada);
    resumo      resumo.json;
    linhas      linhas.json por id;
    pendencias  pendencias.tsv como lista de dict (itens e documentos como int; 0 quando vazios;
                exemplos continua o texto do TSV, separado por "; ");
    celulas     id da pendência -> registro de estado.jsonl, para os registros com estado P.

    Levanta ExecucaoIncompleta se a pasta ou algum dos quatro arquivos faltar ou não puder ser lido.
    """
    pasta = saida or os.path.join(pasta_execucao, PASTA_DA_GERACAO)
    if not os.path.isdir(pasta_execucao):
        raise ExecucaoIncompleta("A pasta de execução %s não existe. Ela nasce de motor/extrair.py; "
                                 "depois rode motor/gerar.py." % pasta_execucao)
    for nome in ARQUIVOS_DA_GERACAO:
        if not os.path.isfile(os.path.join(pasta, nome)):
            if saida is None and _e_a_pasta_da_geracao(pasta_execucao):
                raise ExecucaoIncompleta(_pasta_da_geracao_no_lugar_da_execucao(pasta_execucao))
            raise ExecucaoIncompleta(_falta(pasta_execucao, pasta, nome))

    resumo = _ler_json(os.path.join(pasta, "resumo.json"))
    lista = _ler_json(os.path.join(pasta, "linhas.json"))
    if not isinstance(resumo, dict) or not isinstance(lista, list) \
            or not all(isinstance(l, dict) and "id" in l for l in lista):
        raise ExecucaoIncompleta(_ilegivel(pasta, "resumo.json ou linhas.json com formato inesperado"))
    celulas = {}
    for registro in ler_estado(pasta):
        if registro.get("estado") == "P":
            celulas[id_da_pendencia_de_celula(registro)] = registro
    return {"pasta": pasta, "resumo": resumo, "linhas": {l["id"]: l for l in lista},
            "pendencias": _ler_pendencias(os.path.join(pasta, "pendencias.tsv")), "celulas": celulas}


# --------------------------------------------------------------- pendências

def _exemplos_do_tsv(pendencia):
    return [e for e in pendencia["exemplos"].split("; ") if e]


def _primeira_linha(geracao, pendencia):
    """A linha de referência da pendência: a primeira de linha_id; {} quando não há."""
    primeira = pendencia["linha_id"].split(",")[0] if pendencia["linha_id"] else ""
    return geracao["linhas"].get(primeira) or {}


def agrupar_pendencias(geracao: dict, tipo=None, tributo=None, coluna=None, cfop=None) -> list[dict]:
    """Agrupa as pendências por (tipo, coluna, tributo), na ordem tipo, tributo, coluna.

    Pendência com registro de célula em geracao["celulas"] (as de célula e as globais de coluna vazia por
    desenho) agrupa pela coluna; as demais agrupam por (tipo, "", tributo). O tributo e o CFOP vêm da
    primeira linha de linha_id e são "" quando a pendência não tem linha. Os filtros (tipo, tributo,
    coluna e CFOP) valem para a pendência, antes de agrupar; tipo, tributo e coluna ignoram a caixa.
    Cada grupo traz: tipo, coluna, cabecalho, tributo, pendencias (quantidade), itens e documentos (soma
    das pendências; o mesmo item pode aparecer em pendências de colunas diferentes), exemplos (até 3,
    distintos), perguntas (até 3, distintas, as do motor) e ids.
    """
    grupos = {}
    for p in geracao["pendencias"]:
        linha = _primeira_linha(geracao, p)
        trib = linha.get("tributo") or ""
        registro = geracao["celulas"].get(p["id"])
        col = (registro.get("coluna") or "") if registro else ""
        if tipo and p["tipo"] != tipo.upper():
            continue
        if tributo and trib.casefold() != tributo.casefold():
            continue
        if coluna and col.casefold() != coluna.casefold():
            continue
        if cfop and str(linha.get("cfop") or "") != str(cfop).strip():
            continue
        grupo = grupos.setdefault((p["tipo"], col, trib), {
            "cabecalhos": set(), "pendencias": [], "itens": 0, "documentos": 0, "exemplos": set(),
            "perguntas": set()})
        if registro and registro.get("cabecalho"):
            grupo["cabecalhos"].add(registro["cabecalho"])
        grupo["pendencias"].append(p["id"])
        grupo["itens"] += p["itens"]
        grupo["documentos"] += p["documentos"]
        grupo["exemplos"].update(_exemplos_do_tsv(p))
        if p["pergunta"]:
            grupo["perguntas"].add(p["pergunta"])
    saida = []
    for (tipo_, col, trib), g in sorted(grupos.items(), key=lambda x: (x[0][0], x[0][2], _ordem_coluna(x[0][1]))):
        saida.append({"tipo": tipo_, "coluna": col, "cabecalho": " / ".join(sorted(g["cabecalhos"])),
                      "tributo": trib, "pendencias": len(g["pendencias"]), "itens": g["itens"],
                      "documentos": g["documentos"], "exemplos": sorted(g["exemplos"])[:MAX_EXEMPLOS],
                      "perguntas": sorted(g["perguntas"])[:MAX_EXEMPLOS], "ids": sorted(g["pendencias"])})
    return saida


def _plural(n, singular, plural):
    return "%d %s" % (n, singular if n == 1 else plural)


def texto_pendencias(grupos, total_de_grupos, total_de_pendencias, filtros):
    """Texto de `consultar.py pendencias`: os grupos já cortados pelo limite, e os totais antes do corte."""
    linhas = []
    if not total_de_grupos:
        linhas.append("Nenhuma pendência com esses filtros." if any(filtros.values()) else "Nenhuma pendência.")
    else:
        linhas.append("Pendências: %d em %s." % (total_de_pendencias, _plural(total_de_grupos, "grupo", "grupos")))
    usados = ", ".join("%s=%s" % (k, v) for k, v in filtros.items() if v)
    if usados:
        linhas.append("Filtros: %s." % usados)
    if grupos and len(grupos) < total_de_grupos:
        linhas.append("Mostrando %d de %d grupos (--limite 0 mostra todos)." % (len(grupos), total_de_grupos))
    for numero, g in enumerate(grupos, 1):
        linhas.append("")
        titulo = [g["tipo"]]
        if g["coluna"]:
            titulo.append("coluna %s%s" % (g["coluna"], " (%s)" % g["cabecalho"] if g["cabecalho"] else ""))
        if g["tributo"]:
            titulo.append("tributo %s" % g["tributo"])
        linhas.append("%d. %s" % (numero, " | ".join(titulo)))
        contagem = _plural(g["pendencias"], "pendência", "pendências")
        if g["itens"]:
            # Somas por pendência (o mesmo item ou documento pode ser contado mais de uma vez), como no arquivo do Fiscal.
            contagem += "; itens (soma): %d; documentos (soma): %d" % (g["itens"], g["documentos"])
        linhas.append("   " + contagem)
        if len(g["perguntas"]) == 1:
            linhas.append("   Pergunta: %s" % g["perguntas"][0])
        else:
            linhas.append("   Perguntas:")
            linhas.extend("   - %s" % p for p in g["perguntas"])
        if g["exemplos"]:
            linhas.append("   Exemplos: %s" % "; ".join(g["exemplos"]))
        resto = len(g["ids"]) - MAX_IDS_NO_TEXTO
        linhas.append("   ids: %s%s" % (", ".join(g["ids"][:MAX_IDS_NO_TEXTO]),
                                         " e mais %d (use --json)" % resto if resto > 0 else ""))
    return "\n".join(linhas)


# ------------------------------------------------------------------- resumo

def _contagem(dicionario, ordem=()):
    """'ICMS 5, IPI 4': na ordem dada, depois o resto em ordem alfabética."""
    chaves = sorted(dicionario, key=lambda k: (ordem.index(k) if k in ordem else len(ordem), str(k)))
    return ", ".join("%s %s" % (k, dicionario[k]) for k in chaves)


def _aviso_de_geracao_bloqueada(verificacoes):
    falhas = verificacoes.get("falhas") or []
    linhas = ["ATENÇÃO: a planilha não foi gravada. As verificações do gerador falharam (código 4); só os "
              "arquivos de apoio de geracao/ foram gravados, para diagnóstico.",
              "Motivos (verificacoes.falhas):"]
    linhas.extend("  - %s" % f for f in falhas[:MAX_FALHAS_NO_AVISO])
    if len(falhas) > MAX_FALHAS_NO_AVISO:
        linhas.append("  - (mais %d em resumo.json)" % (len(falhas) - MAX_FALHAS_NO_AVISO))
    if not falhas:
        linhas.append("  (o resumo não traz o motivo)")
    linhas.append("Corrija a causa e rode motor/gerar.py de novo, com --substituir. Não trate este resultado "
                  "como planilha entregue.")
    return linhas


def _periodo_do_escopo(escopo):
    periodo = escopo.get("periodo")
    if not periodo:
        return "sem datas"
    return "%s a %s (%s)" % (periodo.get("inicio"), periodo.get("fim"),
                             _plural(len(escopo.get("meses") or []), "mês", "meses"))


def texto_resumo(geracao: dict) -> str:
    """Resumo da geração para leitura. Começa pelo aviso quando a planilha não foi gravada."""
    resumo = geracao["resumo"]
    escopo = resumo.get("escopo") or {}
    contagens = resumo.get("contagens") or {}
    verificacoes = resumo.get("verificacoes") or {}
    bloqueada = verificacoes.get("ok") is False
    linhas = []
    if bloqueada:
        linhas.extend(_aviso_de_geracao_bloqueada(verificacoes))
        linhas.append("")

    linhas.append("Geração em %s" % geracao["pasta"])
    linhas.append("")
    linhas.append("Escopo")
    linhas.append("  CNPJ da filial: %s" % (escopo.get("cnpj_filial") or "não informado"))
    linhas.append("  UF da filial: %s" % (escopo.get("uf_filial") or "não determinada"))
    codigo = escopo.get("codigo_filial") or "não informado (parâmetro filiais)"
    linhas.append("  Código da filial no ERP: %s" % codigo)
    linhas.append("  Período: %s" % _periodo_do_escopo(escopo))
    linhas.append("  XMLs lidos: %s" % ("não informado" if escopo.get("xmls") is None else escopo["xmls"]))
    linhas.append("  Itens: %s" % escopo.get("itens", 0))
    por_grupo = escopo.get("por_grupo") or {}
    for nome in sorted(por_grupo):
        g = por_grupo[nome]
        linhas.append("    %s: %d item(ns) em %d documento(s)" % (nome, g.get("itens", 0), g.get("documentos", 0)))
    linhas.append("  DIFAL e FCPCMP: %s" % ("não gerados (--sem-difal)" if escopo.get("sem_difal") else "incluídos"))

    linhas.append("")
    linhas.append("Linhas geradas")
    por_aba = contagens.get("linhas") or {}
    for aba, nome, tributos, sentidos, ordem in (
            ("jornada", "Jornada Unificada", "jornada_por_tributo", "jornada_por_sentido", gerar.ORDEM_TRIBUTOS),
            ("regras_ncm", "Regras por NCM", "ncm_por_tributo", "ncm_por_sentido", gerar.ORDEM_TRIBUTOS_NCM)):
        detalhe = _contagem(contagens.get(tributos) or {}, ordem)
        linhas.append("  %s: %d%s" % (nome, por_aba.get(aba, 0), " (%s)" % detalhe if detalhe else ""))
        por_sentido = _contagem(contagens.get(sentidos) or {})
        if por_sentido:
            linhas.append("    por sentido: %s" % por_sentido)
        if aba == "regras_ncm" and contagens.get("ncm_com_validar"):
            linhas.append("    com VALIDAR na descrição: %d (cada uma tem a sua pendência)"
                          % contagens["ncm_com_validar"])

    por_tipo = collections.Counter(p["tipo"] for p in geracao["pendencias"])
    linhas.append("")
    linhas.append("Pendências: %d" % len(geracao["pendencias"]))
    for tipo in sorted(por_tipo):
        linhas.append("  %s: %d" % (tipo, por_tipo[tipo]))
    por_estado = contagens.get("celulas_por_estado") or {}
    if por_estado:
        linhas.append("Células por estado: %s (O observado no XML, S sugerido, P pendente do Fiscal)"
                      % _contagem(por_estado, ("O", "S", "P")))

    linhas.append("")
    avisos = collections.defaultdict(list)
    for aviso in resumo.get("avisos") or []:
        avisos[aviso.get("tipo") or "?"].append(aviso)
    if avisos:
        linhas.append("Avisos: %d" % sum(len(v) for v in avisos.values()))
        for tipo in sorted(avisos):
            mensagem = next((a["mensagem"] for a in avisos[tipo] if a.get("mensagem")), "")
            linhas.append("  %s (%d)%s" % (tipo, len(avisos[tipo]), ": %s" % mensagem if mensagem else ""))
    else:
        linhas.append("Avisos: nenhum")

    linhas.append("")
    if bloqueada:
        linhas.append("Verificações: FALHARAM (motivos no início)")
    elif verificacoes.get("ok") is True:
        linhas.append("Verificações: todas passaram")
    else:
        linhas.append("Verificações: o resumo não informa")
    auto = verificacoes.get("autoconferencia") or {}
    for nome in CHECAGENS_DA_AUTOCONFERENCIA:
        if auto.get(nome):
            linhas.append("  autoconferência, %s: %s" % (nome, json.dumps(auto[nome], ensure_ascii=False,
                                                                           sort_keys=True)))

    linhas.append("")
    linhas.append("Arquivos em %s/" % PASTA_DA_GERACAO)
    nomes = sorted(os.listdir(geracao["pasta"])) if os.path.isdir(geracao["pasta"]) else []
    for nome in nomes:
        marca = "/" if os.path.isdir(os.path.join(geracao["pasta"], nome)) else ""
        linhas.append("  %s%s" % (nome, marca))
    if not bloqueada and not any(n.endswith(gerar.SUFIXO_XLSX) for n in nomes):
        linhas.append("  ATENÇÃO: não há planilha .xlsx nesta pasta.")
    return "\n".join(linhas)


# ------------------------------------------------------------------- estado

def _valor_para_texto(valor, limite=MAX_VALOR_NO_TEXTO):
    if valor is None or valor == "":
        return "(vazio)"
    texto = valor if isinstance(valor, str) else json.dumps(valor, ensure_ascii=False, sort_keys=True)
    if len(texto) > limite:
        return "%s... (%d caracteres; --json traz o valor inteiro)" % (texto[:limite], len(texto))
    return texto


def _descricao_da_linha(linha_id, linha):
    if not linha:
        return linha_id
    partes = [linha.get("aba") or ""]
    if linha.get("linha_planilha"):
        partes.append("linha %s da planilha" % linha["linha_planilha"])
    partes.append("%s %s" % (linha.get("tributo") or "", linha.get("sentido") or ""))
    if linha.get("cfop"):
        partes.append("CFOP %s" % linha["cfop"])
    if linha.get("ncm"):
        partes.append("NCM %s" % linha["ncm"])
    evidencia = linha.get("evidencia") or {}
    if "itens" in evidencia:
        partes.append("%d item(ns) em %d documento(s)" % (evidencia["itens"], evidencia.get("documentos", 0)))
    return "%s: %s" % (linha_id, ", ".join(p.strip() for p in partes if p.strip()))


def _texto_do_registro(registro, linha, detalhado):
    """Um registro de estado.jsonl. Compacto (uma linha, mais a pergunta se P) ou com todos os campos."""
    estado = registro.get("estado")
    valor = _valor_para_texto(registro.get("valor"), MAX_VALOR_NO_TEXTO if detalhado else 80)
    cabecalho = registro.get("cabecalho") or ""
    if not detalhado:
        linhas = ["  %s  [%s] %s  %s  %s  regra %s" % (registro.get("celula"), registro.get("coluna"), cabecalho,
                                                         estado, valor, registro.get("regra"))]
        if estado == "P" and registro.get("pergunta"):
            linhas.append("      Pergunta: %s" % registro["pergunta"])
        return linhas
    linhas = ["%s!%s (coluna %s%s)" % (registro.get("aba"), registro.get("celula"), registro.get("coluna"),
                                        ", %s" % cabecalho if cabecalho else "")]
    if registro.get("linha_id"):
        linhas.append("  linha: %s" % _descricao_da_linha(registro["linha_id"], linha))
    else:
        linhas.append("  linha: nenhuma (registro global: a coluna inteira)")
    linhas.append("  estado: %s (%s)" % (estado, SIGNIFICADO_DO_ESTADO.get(estado, "desconhecido")))
    linhas.append("  valor: %s (tipo %s)" % (valor, registro.get("tipo")))
    linhas.append("  origem: %s; regra: %s" % (registro.get("origem"), registro.get("regra")))
    for rotulo, campo in (("justificativa", "justificativa"), ("alerta", "alerta"), ("pergunta", "pergunta"),
                          ("sugestão", "sugestao")):
        if registro.get(campo):
            linhas.append("  %s: %s" % (rotulo, registro[campo]))
    if estado == "P":
        linhas.append("  pendência: %s (id %s)" % (registro.get("pendencia") or "CAMPO_FISCAL",
                                                   id_da_pendencia_de_celula(registro)))
    evidencia = registro.get("evidencia") or {}
    if evidencia:
        linhas.append("  evidência: %s item(ns) em %s documento(s); exemplos: %s" % (
            evidencia.get("itens"), evidencia.get("documentos"), "; ".join(evidencia.get("exemplos") or []) or "-"))
        if evidencia.get("valores_observados") is not None:
            linhas.append("  valores observados: %s" % _valor_para_texto(evidencia["valores_observados"]))
    return linhas


def texto_estado(registros, linha_id=None, linha=None):
    """Texto de `consultar.py estado`. Com linha_id, um resumo da linha e um registro por célula."""
    if linha_id is None:
        return "\n\n".join("\n".join(_texto_do_registro(r, linha, True)) for r in registros)
    por_estado = collections.Counter(r.get("estado") for r in registros)
    linhas = ["Linha %s" % _descricao_da_linha(linha_id, linha),
              "Células (%d): %s" % (len(registros), _contagem(por_estado, ("O", "S", "P"))),
              "Legenda: O observado no XML, S sugerido pelo método, P pendente do Fiscal. Detalhe de uma "
              "célula: consultar.py estado <exec> --celula <aba>!<célula>"]
    for registro in registros:
        linhas.extend(_texto_do_registro(registro, linha, False))
    return "\n".join(linhas)


# -------------------------------------------------------------------- itens

def _comando_localizar(pasta_execucao, ref):
    partes = [COMANDO_PYTHON, "-I", _aspas(os.path.join(MOTOR, "localizar.py")), _aspas("<zip-ou-pasta-de-xml>"),
              _aspas(ref)]
    inventario = os.path.join(os.path.abspath(pasta_execucao), "inventario.json")
    if os.path.isfile(inventario):
        partes += ["--inventario", _aspas(inventario)]
    return " ".join(partes)


def _origem_do_lote(pasta_execucao):
    """Nome e tipo da origem que a extração guardou em inventario.json; None se não houver."""
    try:
        origem = comum.ler_json(os.path.join(pasta_execucao, "inventario.json")).get("origem")
    except (OSError, ValueError, AttributeError):
        return None
    return origem if isinstance(origem, dict) and origem.get("nome") else None


def detalhar_pendencia(geracao, pendencia, pasta_execucao):
    """A pendência com a célula (quando há) e, para cada exemplo, o comando que o abre no lote."""
    registro = geracao["celulas"].get(pendencia["id"]) or {}
    dados = dict(pendencia)
    dados.update({"celula": registro.get("celula") or "", "coluna": registro.get("coluna") or "",
                  "cabecalho": registro.get("cabecalho") or "",
                  "valores_observados": (registro.get("evidencia") or {}).get("valores_observados")})
    exemplos = [{"ref": ref, "comando": _comando_localizar(pasta_execucao, ref)}
                for ref in _exemplos_do_tsv(pendencia)]
    return {"pendencia": dados, "exemplos": exemplos}


def texto_itens(geracao, detalhe, pasta_execucao):
    p = detalhe["pendencia"]
    onde = [p["tipo"], p["aba"]]
    if p["celula"]:
        onde.append("célula %s" % p["celula"])
    linhas = ["Pendência %s (%s)" % (p["id"], ", ".join(onde)), "Pergunta: %s" % p["pergunta"]]
    if p["sugestao"]:
        linhas.append("Sugestão do motor: %s" % p["sugestao"])
    if p["valores_observados"] is not None:
        linhas.append("Valores observados: %s" % _valor_para_texto(p["valores_observados"]))
    for id_ in (p["linha_id"].split(",") if p["linha_id"] else []):
        linhas.append("Linha %s" % _descricao_da_linha(id_, geracao["linhas"].get(id_)))
    if p["itens"]:
        linhas.append("Itens: %d em %d documento(s)" % (p["itens"], p["documentos"]))
    if not detalhe["exemplos"]:
        linhas.append("Esta pendência vem sem item de exemplo: ela não nasce de itens do lote.")
        return "\n".join(linhas)
    origem = _origem_do_lote(pasta_execucao)
    if origem:
        linhas.append("Lote da extração: %s (%s). Troque <zip-ou-pasta-de-xml> pelo caminho dele."
                      % (origem["nome"], origem.get("tipo") or "origem"))
    else:
        linhas.append("Troque <zip-ou-pasta-de-xml> pelo caminho do ZIP ou da pasta de XMLs do lote.")
    linhas.append("Para abrir cada exemplo (acrescente --xml ao comando para ver o trecho <det> do XML):")
    for exemplo in detalhe["exemplos"]:
        linhas.append("  %s" % exemplo["ref"])
        linhas.append("    %s" % exemplo["comando"])
    return "\n".join(linhas)


# ------------------------------------------------------------------- fiscal

def _texto_valido(valor):
    return isinstance(valor, str) and bool(valor.strip())


def carregar_perguntas(caminho: str = PERGUNTAS_PADRAO) -> dict:
    """Lê a tabela de perguntas ao Fiscal e confere o formato; levanta TabelaDePerguntas se não servir.

    Formato (motor/dados/perguntas.json): {"versao": 1, "tipos": {"<TIPO>": {"titulo", "pergunta", "impacto"}},
    "campo_fiscal": {"<COLUNA>": {"titulo", "pergunta"}}}. Todo texto é obrigatório e não pode ser vazio.
    A chave de campo_fiscal é a letra da coluna da Jornada Unificada ("AG") ou, para as outras abas, o nome
    da aba, "!" e a letra ("regras_ncm!D"): a mesma letra tem outro sentido em cada aba. "campo_fiscal" pode
    faltar ou vir vazio (a coluna sem texto usa a pergunta do motor). Chaves a mais são ignoradas.
    """
    try:
        dados = comum.ler_json(caminho)
    except (OSError, ValueError) as erro:
        raise TabelaDePerguntas("Não consegui ler a tabela de perguntas %s (%s)." % (caminho, erro)) from None
    if not isinstance(dados, dict) or not isinstance(dados.get("tipos"), dict) \
            or not isinstance(dados.setdefault("campo_fiscal", {}), dict):
        raise TabelaDePerguntas('A tabela de perguntas %s precisa de "tipos" (um texto por tipo de pendência) e, '
                                'se houver, "campo_fiscal" (um texto por coluna), os dois como objetos.' % caminho)
    for secao, campos in (("tipos", ("titulo", "pergunta", "impacto")), ("campo_fiscal", ("titulo", "pergunta"))):
        for chave, entrada in dados[secao].items():
            if not isinstance(entrada, dict) or not all(_texto_valido(entrada.get(c)) for c in campos):
                raise TabelaDePerguntas('Na tabela de perguntas %s, "%s" de "%s" precisa de %s, todos com texto.' % (
                    caminho, chave, secao, ", ".join(campos)))
    return dados


def _ordem_aba(aba):
    ordem = list(NOMES_DAS_ABAS)
    return (ordem.index(aba) if aba in ordem else len(ordem), aba)


def _nome_da_aba(aba):
    return NOMES_DAS_ABAS.get(aba, aba)


def _celula(texto):
    """Texto numa célula de tabela markdown: numa linha só e com a barra vertical protegida."""
    return " ".join(str(texto).split()).replace("|", "\\|")


def _tabela(cabecalhos, linhas):
    saida = ["| " + " | ".join(cabecalhos) + " |", "| " + " | ".join("---" for _ in cabecalhos) + " |"]
    saida.extend("| " + " | ".join(_celula(c) for c in linha) + " |" for linha in linhas)
    return saida


def _exemplo(ref, produtos):
    """A referência do item com o código do produto e a NCM, quando a tabela de produtos os tem."""
    item = (produtos or {}).get(ref)
    if item is None:
        return "`%s`" % ref
    return "`%s`: produto %s, NCM %s" % (ref, item.get("cProd") or "-", item.get("NCM") or "-")


def _exemplos(grupo, produtos):
    return "; ".join(_exemplo(ref, produtos) for ref in grupo["exemplos"])


def _quantidade(grupos):
    """Pendências do conjunto e, quando há itens, as somas de itens e documentos (por pendência)."""
    texto = _plural(sum(g["pendencias"] for g in grupos), "pendência", "pendências")
    itens = sum(g["itens"] for g in grupos)
    if itens:
        texto += "; itens (soma por pendência): %d; documentos (soma por pendência): %d" % (
            itens, sum(g["documentos"] for g in grupos))
    return texto


def _grupos_do_tipo(geracao, tipo):
    """(aba, grupo) do tipo. Agrupa aba por aba: a mesma letra de coluna tem outro sentido em cada aba."""
    do_tipo = [p for p in geracao["pendencias"] if p["tipo"] == tipo]
    saida = []
    for aba in sorted({p["aba"] for p in do_tipo}, key=_ordem_aba):
        parcial = dict(geracao, pendencias=[p for p in do_tipo if p["aba"] == aba])
        saida.extend((aba, g) for g in agrupar_pendencias(parcial))
    return saida


def _rotulo_da_coluna(coluna, cabecalho):
    if not coluna:
        return ""
    return "%s (`%s`)" % (coluna, cabecalho) if cabecalho else coluna


def _tabela_de_grupos(grupos, produtos):
    """Tabela dos grupos do tipo (aba, tributo, coluna, itens, documentos, exemplos); só as colunas que dizem algo."""
    com_aba = len({aba for aba, _ in grupos}) > 1
    com_tributo = any(g["tributo"] for _, g in grupos)
    com_coluna = any(g["coluna"] for _, g in grupos)
    com_itens = any(g["itens"] for _, g in grupos)
    com_exemplos = any(g["exemplos"] for _, g in grupos)
    if not (com_tributo or com_coluna or com_itens or com_exemplos):
        return []  # uma pergunta só, para o lote inteiro: não há o que tabular
    cabecalhos = (["Aba"] if com_aba else []) + (["Tributo"] if com_tributo else []) \
        + (["Coluna"] if com_coluna else []) + ["Pendências"] \
        + (["Itens (soma)", "Documentos (soma)"] if com_itens else []) + (["Exemplos"] if com_exemplos else [])
    linhas = []
    for aba, g in grupos:
        linha = ([_nome_da_aba(aba)] if com_aba else []) + ([g["tributo"] or "-"] if com_tributo else []) \
            + ([_rotulo_da_coluna(g["coluna"], g["cabecalho"]) or "-"] if com_coluna else []) + [g["pendencias"]]
        if com_itens:
            linha += [g["itens"] or "-", g["documentos"] or "-"]
        if com_exemplos:
            linha.append(_exemplos(g, produtos) or "-")
        linhas.append(linha)
    return _tabela(cabecalhos, linhas)


def _texto_da_coluna(perguntas, aba, coluna):
    """A entrada de campo_fiscal da coluna: "<aba>!<coluna>" primeiro e, só na Jornada, a letra sozinha."""
    campos = perguntas.get("campo_fiscal") or {}
    entrada = campos.get("%s!%s" % (aba, coluna))
    if entrada is None and aba == "jornada":
        entrada = campos.get(coluna)
    return entrada


def _chaves_das_linhas(geracao, grupo, campo, por_id):
    """Os valores distintos de `campo` ("cfop" ou "ncm") das linhas que as pendências do grupo citam (todas as de
    linha_id, não só a primeira), em ordem. `por_id` é {id da pendência: pendência}."""
    valores = set()
    for id_ in grupo["ids"]:
        for linha_id in (por_id[id_]["linha_id"] or "").split(","):
            valor = (geracao["linhas"].get(linha_id.strip()) or {}).get(campo)
            if valor not in (None, ""):
                valores.add(str(valor))
    return sorted(valores)


def _lista_curta(valores):
    """Os valores separados por vírgula, no máximo MAX_CHAVES_NA_TABELA, e "e mais N" com o que ficou de fora."""
    if not valores:
        return "-"
    texto = ", ".join(valores[:MAX_CHAVES_NA_TABELA])
    resto = len(valores) - MAX_CHAVES_NA_TABELA
    return texto + (" e mais %d" % resto if resto > 0 else "")


def _blocos_de_campo_fiscal(geracao, grupos, perguntas, produtos):
    """Linhas do bloco CAMPO_FISCAL: uma subseção por coluna (com tabela por tributo) e, no fim, a tabela das
    colunas que o método deixa em branco por desenho (pendência global: vale para a planilha inteira).

    A tabela da subseção traz, antes dos exemplos, os CFOPs (Jornada Unificada) ou as NCMs (Regras por NCM) das
    linhas do grupo, que é o que as perguntas "de cada CFOP" e "de cada NCM" pedem ao Fiscal; sem nenhum valor
    nas linhas do grupo, a coluna não aparece."""
    por_id = {p["id"]: p for p in geracao["pendencias"]}
    escopo_de = {i: p["escopo"] for i, p in por_id.items()}
    globais, por_coluna = [], {}
    for aba, g in grupos:
        if all(escopo_de.get(i) == "global" for i in g["ids"]):
            globais.append((aba, g))
        else:
            por_coluna.setdefault((aba, g["coluna"]), []).append(g)
    linhas = []
    for (aba, coluna), gs in sorted(por_coluna.items(), key=lambda x: (_ordem_aba(x[0][0]), _ordem_coluna(x[0][1]))):
        entrada = _texto_da_coluna(perguntas, aba, coluna)
        cabecalho = " / ".join(sorted({g["cabecalho"] for g in gs if g["cabecalho"]}))
        titulo = "%s, %s" % (_nome_da_aba(aba), "coluna " + _rotulo_da_coluna(coluna, cabecalho) if coluna
                             else "sem coluna")
        linhas += ["", "### %s%s" % (titulo, ": " + entrada["titulo"] if entrada else "")]
        if entrada:
            linhas += ["", "**Pergunta:** %s" % entrada["pergunta"]]
        else:
            motor = []
            for g in gs:
                motor.extend(p for p in g["perguntas"] if p not in motor)
            linhas += [""] + (["**Pergunta (texto do motor):** %s" % motor[0]] if len(motor) == 1 else
                              ["**Perguntas (texto do motor):**", ""] + ["- %s" % p for p in motor]
                              if motor else ["**Pergunta (texto do motor):** o motor não registrou texto."])
        linhas.append("")
        rotulo_da_chave, campo_da_chave = CHAVE_DA_LINHA_POR_ABA.get(aba, (None, None))
        chaves = [_chaves_das_linhas(geracao, g, campo_da_chave, por_id) if campo_da_chave else [] for g in gs]
        com_chaves = any(chaves)
        linhas += _tabela(
            ["Tributo", "Pendências", "Itens (soma)", "Documentos (soma)"] + ([rotulo_da_chave] if com_chaves else [])
            + ["Exemplos"],
            [[g["tributo"] or "-", g["pendencias"], g["itens"] or "-", g["documentos"] or "-"]
             + ([_lista_curta(c)] if com_chaves else []) + [_exemplos(g, produtos) or "-"]
             for g, c in zip(gs, chaves)])
    if globais:
        linhas += ["", "### Colunas que o método deixa em branco por desenho", "",
                   "Valem para a planilha inteira, não para uma linha. O XML não informa estes campos e o método "
                   "não os preenche.", ""]
        linhas_da_tabela = []
        for aba, g in sorted(globais, key=lambda x: (_ordem_aba(x[0]), _ordem_coluna(x[1]["coluna"]))):
            entrada = _texto_da_coluna(perguntas, aba, g["coluna"])
            linhas_da_tabela.append([_nome_da_aba(aba), _rotulo_da_coluna(g["coluna"], g["cabecalho"]) or "-",
                                     entrada["titulo"] if entrada else "-",
                                     entrada["pergunta"] if entrada else
                                     " ".join(g["perguntas"]) + " (texto do motor)"])
        linhas += _tabela(["Aba", "Coluna", "Assunto", "Pergunta"], linhas_da_tabela)
    return linhas


def _casos_do_motor(geracao, tipo):
    """Linhas com as perguntas do motor do tipo, uma por pergunta distinta, quando elas trazem o caso: o tipo está
    em TIPOS_COM_CASO ou as pendências dele têm mais de uma pergunta. Ordem alfabética; no máximo MAX_CASOS."""
    contagem = collections.Counter(" ".join(p["pergunta"].split()) for p in geracao["pendencias"]
                                   if p["tipo"] == tipo and p["pergunta"].strip())
    if not contagem or (tipo not in TIPOS_COM_CASO and len(contagem) < 2):
        return []
    casos = sorted(contagem.items())
    linhas = ["", "**Casos levantados pelo motor**, uma pergunta por linha:", ""]
    for pergunta, quantas in casos[:MAX_CASOS]:
        linhas.append("- %s%s" % (pergunta, " (%s)" % _plural(quantas, "pendência", "pendências") if quantas > 1
                                  else ""))
    if len(casos) > MAX_CASOS:
        # O arquivo vai ao Fiscal, que não roda o motor: o rodapé aponta só para o arquivo que o analista tem.
        linhas += ["", "E mais %s em `geracao/pendencias.tsv`." % _plural(len(casos) - MAX_CASOS, "caso", "casos")]
    return linhas


def _tipos_do_lote(geracao):
    """Os tipos de pendência do lote, na ordem de TIPOS_DE_PENDENCIA (os desconhecidos, em ordem alfabética, depois),
    e a quantidade de pendências de cada um."""
    por_tipo = collections.Counter(p["tipo"] for p in geracao["pendencias"])
    ordem = [t for t in TIPOS_DE_PENDENCIA if t in por_tipo]
    ordem += sorted(t for t in por_tipo if t not in TIPOS_DE_PENDENCIA)
    return ordem, por_tipo


def refs_dos_exemplos(geracao: dict) -> set:
    """As referências de item (Znnnn / nItem) que os exemplos de pendencias-para-o-fiscal.md vão mostrar."""
    ordem, _ = _tipos_do_lote(geracao)
    return {ref for tipo in ordem for _, grupo in _grupos_do_tipo(geracao, tipo) for ref in grupo["exemplos"]}


def carregar_exemplos(pasta_execucao: str, refs) -> dict:
    """Código do produto e NCM de cada referência de `refs`, lidos de <pasta_execucao>/itens.jsonl numa passada só,
    que para quando acha todas. Devolve {ref: {"cProd": ..., "NCM": ...}}. Sem referência a buscar, não abre o
    arquivo. Levanta ExecucaoIncompleta se o itens.jsonl falta, não pode ser lido ou não tem alguma referência
    (a extração mudou depois da geração)."""
    faltam, achados = set(refs), {}
    if not faltam:
        return achados
    caminho = os.path.join(pasta_execucao, "itens.jsonl")
    if not os.path.isfile(caminho):
        raise ExecucaoIncompleta("Falta %s: os exemplos do arquivo do Fiscal mostram o produto e a NCM de cada "
                                 "item, que vêm dele. Ele nasce de motor/extrair.py, na pasta de execução."
                                 % caminho)
    try:
        with contextlib.closing(comum.ler_itens(pasta_execucao)) as itens:
            for item in itens:
                if isinstance(item, dict) and item.get("ref") in faltam:
                    achados[item["ref"]] = {"cProd": item.get("cProd"), "NCM": item.get("NCM")}
                    faltam.discard(item["ref"])
                    if not faltam:
                        break
    except (OSError, ValueError) as erro:
        raise ExecucaoIncompleta(_ilegivel(caminho, erro)) from None
    if faltam:
        lista = sorted(faltam)
        citadas = ", ".join('"%s"' % r for r in lista[:3])
        if len(lista) > 3:
            citadas += " e mais %d" % (len(lista) - 3)
        raise ExecucaoIncompleta("Os exemplos de pendencias.tsv citam %s, que não está em %s: a extração mudou "
                                 "depois da geração. Rode motor/extrair.py e motor/gerar.py de novo (com "
                                 "--substituir)." % (citadas, caminho))
    return achados


def _cliente(geracao):
    """O nome do cliente, que só consta no nome da planilha gravada em geracao/; None quando não há."""
    pasta = geracao.get("pasta")
    nomes = sorted(os.listdir(pasta)) if pasta and os.path.isdir(pasta) else []
    for nome in nomes:
        if nome.endswith(gerar.SUFIXO_XLSX) and not nome.startswith(("~$", ".")):
            cliente = nome[:-len(gerar.SUFIXO_XLSX)].strip()
            if cliente and cliente != "(Cliente)":
                return cliente
    return None


def _escopo_do_fiscal(geracao):
    escopo = (geracao["resumo"].get("escopo") or {})
    por_aba = ((geracao["resumo"].get("contagens") or {}).get("linhas") or {})
    codigo = escopo.get("codigo_filial") or "não informado"
    xmls = "não informado" if escopo.get("xmls") is None else escopo["xmls"]
    linhas = ["## Escopo", "",
              "- Cliente: %s" % (_cliente(geracao) or "não informado"),
              "- CNPJ da filial: %s" % (escopo.get("cnpj_filial") or "não informado"),
              "- UF da filial: %s" % (escopo.get("uf_filial") or "não determinada"),
              "- Código da filial no ERP: %s" % codigo,
              "- Período: %s" % _periodo_do_escopo(escopo),
              "- XMLs lidos: %s" % xmls,
              "- Itens: %s" % escopo.get("itens", 0),
              "- DIFAL e FCPCMP: %s" % ("não gerados (--sem-difal)" if escopo.get("sem_difal") else "incluídos")]
    if por_aba:
        linhas.append("- Linhas na planilha: %s" % "; ".join(
            "%s %s" % (_nome_da_aba(aba), por_aba[aba]) for aba in sorted(por_aba, key=_ordem_aba)))
    return linhas


COMO_LER = (
    "- Cada célula da planilha de mapeamento tem um estado: O (observado no XML), S (sugerido pelo método, a "
    "confirmar) ou P (pendente do Fiscal). Este arquivo reúne o que ficou P e as perguntas que não são de uma "
    "célula, como as de uma operação ou do lote inteiro.",
    "- As perguntas vêm agrupadas por assunto. Dentro de cada assunto, as tabelas separam por tributo e, quando "
    "cabe, por coluna da planilha.",
    "- Itens e documentos são somas feitas pendência a pendência: o mesmo item pode entrar em mais de uma linha "
    "(um item com ICMS e IPI conta nos dois) e o mesmo documento pode ser contado mais de uma vez. Não os use "
    "como total do lote.",
    "- Exemplos: o documento do lote e o número do item, como `Z0001 / 3` (posição do arquivo no ZIP e item) ou, "
    "quando o lote é uma pasta, o caminho do arquivo e o item, seguidos do código do produto e da NCM desse item.",
    "- Onde o motor levantou uma pergunta diferente para cada caso (operação, NCM, UF, produtos), as perguntas "
    "vêm listadas sob a tabela, como o motor as escreveu.",
    "- Nas tabelas das colunas da planilha, a coluna CFOPs (Jornada Unificada) ou NCMs (Regras por NCM) lista os "
    "valores distintos das linhas daquele tributo, em ordem, até %d; o que passa disso vem como \"e mais N\"." %
    MAX_CHAVES_NA_TABELA,
    "- A planilha `.xlsx` e o arquivo `pendencias.tsv`, ambos na pasta `geracao/`, são os arquivos oficiais. Este "
    "texto é um resumo gerado por `motor/consultar.py` e não deve ser editado à mão.",
)


def texto_fiscal(geracao: dict, perguntas: dict, produtos: dict | None = None) -> str:
    """O conteúdo de pendencias-para-o-fiscal.md, terminado em quebra de linha. Mesma geração, mesma tabela de
    perguntas e mesmos produtos, mesmo texto: não leva data nem hora.

    Um bloco por tipo de pendência que o lote tem, na ordem de TIPOS_DE_PENDENCIA (tipo desconhecido, que tenha
    texto na tabela, vem depois). Levanta TabelaDePerguntas, nomeando o tipo, se a tabela não tem texto para um
    tipo que o lote tem. Não decide nada: o texto de cada pergunta vem da tabela ou do motor (campo_fiscal e os
    casos listados sob o tipo).

    `produtos` é o que carregar_exemplos devolve ({ref: {"cProd", "NCM"}}): cada exemplo sai com o código do
    produto e a NCM. Sem ele, ou sem a referência nele, o exemplo sai só com a referência.
    """
    tipos = perguntas["tipos"]
    ordem, por_tipo = _tipos_do_lote(geracao)
    sem_texto = [t for t in ordem if t not in tipos]
    if sem_texto:
        raise TabelaDePerguntas('A tabela de perguntas não tem texto para o tipo de pendência %s. Acrescente-o em '
                                '"tipos" (padrão: motor/dados/perguntas.json).' % ", ".join(sem_texto))

    linhas = ["# Pendências para o Fiscal", "",
              "Perguntas do mapeamento do Configurador de Tributos que o método não decide sozinho: só o Fiscal do "
              "cliente pode respondê-las.", ""]
    linhas += _escopo_do_fiscal(geracao)
    linhas += ["", "## Como ler", ""] + list(COMO_LER)
    linhas += ["", "## Resumo das pendências", ""]
    if not ordem:
        linhas.append("Não há pendências neste lote: o motor não deixou nenhuma pergunta para o Fiscal.")
        return "\n".join(linhas) + "\n"
    linhas.append("Total: %s em %s." % (_plural(len(geracao["pendencias"]), "pendência", "pendências"),
                                        _plural(len(ordem), "assunto", "assuntos")))
    linhas.append("")
    linhas += _tabela(["Seção", "Assunto", "Tipo no pendencias.tsv", "Pendências"],
                      [[numero, tipos[t]["titulo"], "`%s`" % t, por_tipo[t]] for numero, t in enumerate(ordem, 1)])
    ausentes = len(TIPOS_DE_PENDENCIA) - sum(1 for t in TIPOS_DE_PENDENCIA if t in por_tipo)
    if ausentes:
        linhas += ["", "Neste lote não há pendências dos outros %d tipos que o método prevê." % ausentes]

    for numero, tipo in enumerate(ordem, 1):
        entrada = tipos[tipo]
        grupos = _grupos_do_tipo(geracao, tipo)
        abas = sorted({aba for aba, _ in grupos}, key=_ordem_aba)
        linhas += ["", "## %d. %s" % (numero, entrada["titulo"]), "",
                   "Tipo no pendencias.tsv: `%s`. Aba: %s." % (tipo, " e ".join(_nome_da_aba(a) for a in abas)), "",
                   "**Pergunta:** %s" % entrada["pergunta"], "",
                   "**O que a resposta muda na planilha:** %s" % entrada["impacto"], "",
                   "**Quantidade:** %s." % _quantidade([g for _, g in grupos])]
        if tipo == "CAMPO_FISCAL":
            linhas += _blocos_de_campo_fiscal(geracao, grupos, perguntas, produtos)
        else:
            tabela = _tabela_de_grupos(grupos, produtos)
            if tabela:
                linhas += [""] + tabela
            linhas += _casos_do_motor(geracao, tipo)
    return "\n".join(linhas) + "\n"


# ------------------------------------------------------------------ revisão

# Os códigos da revisão de planilha pronta. A classificação (erro, ajuste a verificar ou não conferido) está em
# classificar_revisao; aqui ficam, por código, a aba a que ele se refere (as linhas citadas são dela), a unidade da
# quantidade e o texto da descrição. A ordem é a do arquivo: erros, ajustes, não conferido.
CODIGOS_DA_REVISAO = {
    "SEM_LINHA": {
        "aba": "jornada", "unidade": ("item", "itens"),
        "descricao": "Item de emissão própria que traz o tributo e não cabe em nenhuma linha da Jornada Unificada: "
                     "falta a linha, ou a que existe não cobre o item."},
    "MAIS_DE_UMA_LINHA": {
        "aba": "jornada", "unidade": ("item", "itens"),
        "descricao": "Item que cabe em mais de uma linha da Jornada Unificada: as linhas se sobrepõem."},
    "ALIQUOTA_DIVERGENTE": {
        "aba": "jornada", "unidade": ("linha", "linhas"),
        "descricao": "Linha da Jornada Unificada cuja alíquota difere da dos itens do lote que cabem nela."},
    "NCM_CONFLITO": {
        "aba": "regras_ncm", "unidade": ("chave", "chaves"),
        "descricao": "Chave de Regras por NCM (sentido, NCM, UFs e origem) com mais de uma alíquota de ICMS."},
    "NCM_REPETIDA": {
        "aba": "regras_ncm", "unidade": ("linha", "linhas"),
        "descricao": "Linha de Regras por NCM repetida: mesma chave e mesma alíquota de ICMS de outra linha."},
    "NCM_FALTANDO": {
        "aba": "regras_ncm", "unidade": ("combinação", "combinações"),
        "descricao": "Combinação de NCM, UFs, origem e alíquota de ICMS que o lote traz e Regras por NCM não tem."},
    "LINHA_SEM_ITEM": {
        "aba": "jornada", "unidade": ("linha", "linhas"),
        "descricao": "Linha da Jornada Unificada sem nenhum item do lote que caiba nela. Pode ser regra de uma "
                     "operação que o lote não cobre, ou linha a mais. Linha de NFC-e cai sempre aqui, porque a "
                     "conferência não olha NFC-e."},
    "LINHA_COM_VALIDAR": {
        "aba": "jornada", "unidade": ("linha", "linhas"),
        "descricao": "Linha da Jornada Unificada com a palavra VALIDAR em alguma coluna: o preenchimento ainda "
                     "espera validação."},
    "NCM_SEM_EVIDENCIA": {
        "aba": "regras_ncm", "unidade": ("linha", "linhas"),
        "descricao": "Linha de Regras por NCM sem nenhum item do lote com a mesma chave e a mesma alíquota de ICMS."},
    "NCM_SO_FORA_DO_RECORTE": {
        "aba": "regras_ncm", "unidade": ("linha", "linhas"),
        "descricao": "Linha de Regras por NCM cuja combinação o lote só traz fora do recorte (NFC-e, NCM zerada ou "
                     "devolução de emissão própria)."},
    "SEM_LEITURA": {
        "aba": "jornada", "unidade": ("linha", "linhas"),
        "descricao": "Tributo que o XML do lote não permite ler: as linhas dele na Jornada Unificada não foram "
                     "conferidas."},
    "ENTRADA_CFOP_INTERNO": {
        "aba": "jornada", "unidade": ("linha", "linhas"),
        "descricao": "Linha de ENTRADA da Jornada Unificada cujo CFOP o lote não tem em nota de emissão própria. O "
                     "CFOP de entrada de uma nota de terceiros é interno do cliente e não vem no XML da nota: a "
                     "conferência não tem item para confrontar e não verificou a linha. Confirme o CFOP com o "
                     "Fiscal."},
    "CST_PENDENTE": {
        "aba": "jornada", "unidade": ("linha", "linhas"),
        "descricao": "Linha da Jornada Unificada cujo CST não é um número de 2 ou 3 dígitos (em branco, VALIDAR ou "
                     "outro texto): a conferência não a verificou. Defina o CST na planilha e rode a revisão de "
                     "novo."},
    "NCM_SO_ICMS": {
        "aba": "regras_ncm", "unidade": ("linha", "linhas"),
        "descricao": "A aba Regras por NCM só é conferida para o ICMS: as linhas dos outros tributos não foram "
                     "conferidas."},
    "NFCE_FORA_DO_UNIVERSO": {
        "aba": "jornada", "unidade": ("item", "itens"),
        "descricao": "A NFC-e e as notas de terceiros não entram na conferência dos itens: item delas sem linha na "
                     "planilha não aparece como erro. A quantidade é a de itens do lote que ficaram de fora."},
}

# Onde achar o detalhe de cada código em conferencia/: (arquivo, campo). "ICMS" e "outros" quando o ICMS e os demais
# tributos têm arquivos diferentes (o ICMS vem de jornada.json e sem_linha.json, os outros de tributos.json e
# vinculos_tributos.jsonl); "*" quando vale para todos.
DETALHE_DOS_CODIGOS = {
    "SEM_LINHA": {
        "ICMS": ("sem_linha.json", "`sem_linha`: um registro por item; `linhas_do_cfop` diz por que cada linha do CFOP "
                                   "não serviu. O resumo por grupo está em `comparacao.json`, "
                                   "`jornada.sem_linha_por_grupo`."),
        "outros": ("vinculos_tributos.jsonl", "os itens com `linhas.<TRIBUTO>` vazia. O resumo por grupo está em "
                                              "`comparacao.json`, `tributos.<TRIBUTO>.sem_linha_por_grupo`.")},
    "MAIS_DE_UMA_LINHA": {
        "ICMS": ("sem_linha.json", "`mais_de_uma_linha`: um registro por item, com o `ref` e as `linhas` em que "
                                   "ele cabe."),
        "outros": ("vinculos_tributos.jsonl", "os itens com mais de um número em `linhas.<TRIBUTO>`.")},
    "ALIQUOTA_DIVERGENTE": {
        "ICMS": ("jornada.json", "o registro da linha; o campo `aliquota` traz `esperada`, `iguais`, `diferentes` e "
                                 "`observadas`. Resumo em `comparacao.json`, "
                                 "`jornada.linhas_com_aliquota_divergente`."),
        "outros": ("tributos.json", "na chave `<TRIBUTO>`, o registro da linha; o campo `aliquota` traz `esperada`, "
                                    "`iguais`, `diferentes` e `observadas`. Resumo em `comparacao.json`, "
                                    "`tributos.<TRIBUTO>.linhas_com_aliquota_divergente`.")},
    "NCM_CONFLITO": {
        "*": ("ncm.json", "os registros com `conflito_de_aliquota` verdadeiro; `aliquotas_da_chave` traz as alíquotas. "
                          "Resumo em `comparacao.json`, `ncm.chaves_com_mais_de_uma_aliquota`.")},
    "NCM_REPETIDA": {"*": ("ncm.json", "os registros com `linha_repetida` verdadeiro.")},
    "NCM_FALTANDO": {
        "*": ("extras.json", "os registros cujo `contexto` inclui `NO_RECORTE` (combinação do lote que a planilha não "
                             "tem, com a chave toda preenchida).")},
    "LINHA_SEM_ITEM": {
        "ICMS": ("jornada.json", "os registros com `classe` igual a \"Sem item compatível no filtro\"; "
                                 "`motivos_de_nao_casar` diz por que os itens do CFOP não serviram."),
        "outros": ("tributos.json", "na chave `<TRIBUTO>`, os registros com `classe` igual a \"Sem item compatível no "
                                    "filtro\"; `motivos_de_nao_casar` diz por que os itens do CFOP não serviram.")},
    "LINHA_COM_VALIDAR": {
        "ICMS": ("jornada.json", "os registros com `colunas_com_validar` não vazio (as colunas com a palavra "
                                 "VALIDAR)."),
        "outros": ("tributos.json", "na chave `<TRIBUTO>`, os registros com `colunas_com_validar` não vazio (as "
                                    "colunas com a palavra VALIDAR).")},
    "NCM_SEM_EVIDENCIA": {"*": ("ncm.json", "os registros com `situacao` igual a `SEM_EVIDENCIA`.")},
    "NCM_SO_FORA_DO_RECORTE": {
        "*": ("ncm.json", "os registros com `situacao` igual a `SO_FORA_DO_RECORTE`; `fora_do_recorte` diz em que "
                          "contexto o lote traz a combinação.")},
    "SEM_LEITURA": {"*": ("comparacao.json", "`tributos.<TRIBUTO>`: `classe` e `numeros_das_linhas`.")},
    "ENTRADA_CFOP_INTERNO": {
        "ICMS": ("jornada.json", "os registros com `classe` igual a \"CFOP interno a confirmar\" "
                                 "(`itens_proprios_no_cfop` é 0). A conta está em `comparacao.json`, "
                                 "`jornada.por_classe`."),
        "outros": ("tributos.json", "na chave `<TRIBUTO>`, os registros com `classe` igual a \"CFOP interno a "
                                    "confirmar\" (`itens_proprios_no_cfop` é 0). A conta está em `comparacao.json`, "
                                    "`tributos.<TRIBUTO>.por_classe`.")},
    "CST_PENDENTE": {
        "ICMS": ("jornada.json", "os registros com `classe` igual a \"CST e perfis pendentes\" (veja o campo `cst`). A "
                                 "conta está em `comparacao.json`, `jornada.por_classe`."),
        "outros": ("tributos.json", "na chave `<TRIBUTO>`, os registros com `classe` igual a \"CST e perfis "
                                    "pendentes\" (veja o campo `cst`). A conta está em `comparacao.json`, "
                                    "`tributos.<TRIBUTO>.por_classe`.")},
    "NCM_SO_ICMS": {
        "*": ("comparacao.json", "`planilha.regras_ncm_por_tributo`: as linhas de Regras por NCM por tributo; só as "
                                 "de ICMS têm conferência (`ncm.json`).")},
    "NFCE_FORA_DO_UNIVERSO": {
        "*": ("comparacao.json", "`lote.itens` e `lote.itens_de_emissao_propria`: a diferença é o que a conferência "
                                 "não olha.")},
}


def _lista(valores):
    """'a', 'a e b', 'a, b e c'."""
    textos = [str(v) for v in valores]
    return textos[0] if len(textos) == 1 else ", ".join(textos[:-1]) + " e " + textos[-1] if textos else ""


def _ou_traco(valor):
    return "-" if valor is None or valor == "" else valor


def _ordem_do_tributo(tributo):
    ordem = gerar.ORDEM_TRIBUTOS
    return (ordem.index(tributo) if tributo in ordem else len(ordem), tributo)


def _tributos_lidos(comparacao):
    """[(tributo, resumo)] dos tributos que o XML permite ler, na ordem do gerar.py. O ICMS vem de
    comparacao["jornada"]; o ICMS de comparacao["tributos"] repete o mesmo resumo e fica de fora, para não contar
    duas vezes. Os tributos sem leitura (classe SEM_LEITURA) não entram: são o "não conferido"."""
    lidos = []
    if isinstance(comparacao.get("jornada"), dict):
        lidos.append(("ICMS", comparacao["jornada"]))
    outros = {t: r for t, r in (comparacao.get("tributos") or {}).items()
              if t != "ICMS" and isinstance(r, dict) and r.get("classe") != conferir.SEM_LEITURA}
    lidos.extend((t, outros[t]) for t in sorted(outros, key=_ordem_do_tributo))
    return lidos


def _tributos_sem_leitura(comparacao):
    sem = {t: r for t, r in (comparacao.get("tributos") or {}).items()
           if isinstance(r, dict) and r.get("classe") == conferir.SEM_LEITURA}
    return [(t, sem[t]) for t in sorted(sem, key=_ordem_do_tributo)]


# As classes de triar_jornada que o conferir.py deixa de fora de linhas_sem_item e que a revisão diz que não conferiu:
# (código, classe em por_classe). Os totais vêm de por_classe; os números de linha, dos registros de jornada.json
# (ICMS) e tributos.json, que trazem a classe de cada linha.
CLASSES_NAO_VERIFICADAS = (("ENTRADA_CFOP_INTERNO", "CFOP interno a confirmar"),
                           ("CST_PENDENTE", "CST e perfis pendentes"))


def _total_da_classe(resumo, classe):
    total = ((resumo.get("por_classe") or {}).get(classe) or {}).get("total")
    return total if isinstance(total, int) else 0


def _registros_da_conferencia(pasta_execucao, nome):
    """O conteúdo de conferencia/<nome>, ou None se faltar ou não puder ser lido (a revisão então só conta)."""
    try:
        return comum.ler_json(os.path.join(pasta_execucao, "conferencia", nome))
    except (OSError, ValueError):
        return None


def carregar_linhas_das_classes(pasta_execucao: str, comparacao: dict) -> dict:
    """{(tributo, classe): [linhas]} das linhas que a conferência deixou de verificar (CLASSES_NAO_VERIFICADAS), lidas
    de conferencia/jornada.json (ICMS) e conferencia/tributos.json (os demais). O comparacao.json só traz a conta.

    Só abre os arquivos se alguma conta for maior que zero. O que não puder ser lido ou não bater com a conta do
    resumo fica de fora: a revisão então mostra só a quantidade, sem falhar."""
    lidos = [(t, r) for t, r in _tributos_lidos(comparacao)
             if any(_total_da_classe(r, classe) for _, classe in CLASSES_NAO_VERIFICADAS)]
    jornada = _registros_da_conferencia(pasta_execucao, "jornada.json") if any(t == "ICMS" for t, _ in lidos) else None
    tributos = _registros_da_conferencia(pasta_execucao, "tributos.json") \
        if any(t != "ICMS" for t, _ in lidos) else None
    achadas = {}
    for tributo, resumo in lidos:
        registros = jornada if tributo == "ICMS" else tributos.get(tributo) if isinstance(tributos, dict) else None
        if not isinstance(registros, list):
            continue
        for _, classe in CLASSES_NAO_VERIFICADAS:
            linhas = sorted(r["linha"] for r in registros
                            if isinstance(r, dict) and r.get("classe") == classe and "linha" in r)
            if linhas and len(linhas) == _total_da_classe(resumo, classe):
                achadas[(tributo, classe)] = linhas
    return achadas


def _entrada(codigo, tributo, quantidade, linhas=(), exemplos=()):
    return {"codigo": codigo, "tributo": tributo, "descricao": CODIGOS_DA_REVISAO[codigo]["descricao"],
            "quantidade": quantidade, "linhas": list(linhas), "exemplos": list(exemplos)[:MAX_EXEMPLOS_REVISAO]}


def _exemplo_do_grupo_sem_linha(grupo):
    partes = [str(grupo["sentido"])] if grupo.get("sentido") else []
    for rotulo, campo in (("CFOP", "CFOP"), ("CST", "CST"), ("cClassTrib", "cClassTrib"), ("cBenef", "cBenef"),
                          ("redução", "pRedBC"), ("alíquota", "aliquota")):
        if grupo.get(campo):
            partes.append("%s %s" % (rotulo, grupo[campo]))
    texto = "%s: %s" % (", ".join(partes) or "sem CFOP", _plural(grupo.get("itens", 0), "item", "itens"))
    if grupo.get("exemplos"):
        texto += " (ex.: %s)" % "; ".join(grupo["exemplos"])
    return texto


def _exemplo_da_divergencia(d):
    observadas = sorted((d.get("observadas") or {}).items(), key=lambda x: (-x[1], x[0]))
    return "linha %s, CFOP %s, CST %s: esperada %s; %s com outra alíquota; observadas: %s" % (
        d.get("linha"), _ou_traco(d.get("cfop")), _ou_traco(d.get("cst")), _ou_traco(d.get("esperada")),
        _plural(d.get("diferentes", 0), "item", "itens"), ", ".join("%s (%d)" % (a, n) for a, n in observadas) or "-")


def _exemplo_do_conflito(c):
    return "NCM %s, %s, %s para %s, origem %s: alíquotas %s (linhas %s)" % (
        _ou_traco(c.get("ncm")), _ou_traco(c.get("sentido")), _ou_traco(c.get("uf_origem")),
        _ou_traco(c.get("uf_destino")), _ou_traco(c.get("orig")), _lista(c.get("aliquotas") or []) or "-",
        _lista(c.get("linhas") or []) or "-")


def classificar_revisao(comparacao: dict, linhas_das_classes: dict | None = None) -> dict:
    """Separa os achados de comparacao.json (o que motor/conferir.py grava) em erros, ajustes a verificar e o que
    não foi conferido. Usa a leitura ampla; a leitura estrita (resumo["leitura_estrita"]) não entra.

    Devolve {"erros": [...], "ajustes": [...], "nao_conferido": [...]}. Cada entrada é um dict com codigo (as chaves
    de CODIGOS_DA_REVISAO), tributo ("" quando não é de um tributo), descricao, quantidade (int, na unidade do
    código), linhas (números de linha da aba do código, em ordem) e exemplos (até MAX_EXEMPLOS_REVISAO textos).
    Dentro de cada lista, na ordem dos códigos de CODIGOS_DA_REVISAO e, em cada código, dos tributos do gerar.py.

    ENTRADA_CFOP_INTERNO e CST_PENDENTE (linhas que o conferir.py não verifica e que não entram em linhas_sem_item)
    saem em nao_conferido, uma entrada por tributo com total maior que zero em por_classe. O comparacao.json só traz a
    conta; os números de linha vêm de linhas_das_classes ({(tributo, classe): [linhas]}, de
    carregar_linhas_das_classes), quando houver.

    O ICMS vem de comparacao["jornada"]; os outros tributos, de comparacao["tributos"]. Tolera chaves que faltam
    (uma comparação mais enxuta não dá erro nem achado). As duas entradas fixas do "não conferido" (a aba NCM só
    vale para ICMS; a NFC-e fica fora) vêm sempre.
    """
    lidos = _tributos_lidos(comparacao)
    ncm = comparacao.get("ncm") or {}
    erros, ajustes, nao_conferido = [], [], []

    for tributo, r in lidos:
        grupos = sorted(r.get("sem_linha_por_grupo") or [], key=lambda g: -g.get("itens", 0))
        if grupos:
            erros.append(_entrada("SEM_LINHA", tributo, sum(g.get("itens", 0) for g in grupos),
                                  exemplos=[_exemplo_do_grupo_sem_linha(g) for g in grupos]))
    for tributo, r in lidos:
        if (r.get("itens_com_mais_de_uma_linha") or 0) > 0:
            erros.append(_entrada("MAIS_DE_UMA_LINHA", tributo, r["itens_com_mais_de_uma_linha"]))
    for tributo, r in lidos:
        divergentes = sorted(r.get("linhas_com_aliquota_divergente") or [], key=lambda d: d.get("linha"))
        if divergentes:
            erros.append(_entrada("ALIQUOTA_DIVERGENTE", tributo, len(divergentes), [d["linha"] for d in divergentes],
                                  [_exemplo_da_divergencia(d) for d in divergentes]))
    conflitos = ncm.get("chaves_com_mais_de_uma_aliquota") or []
    if conflitos:
        erros.append(_entrada("NCM_CONFLITO", "ICMS", len(conflitos),
                              sorted({n for c in conflitos for n in c.get("linhas") or []}),
                              [_exemplo_do_conflito(c) for c in conflitos]))
    if ncm.get("linhas_repetidas"):
        erros.append(_entrada("NCM_REPETIDA", "ICMS", len(ncm["linhas_repetidas"]), sorted(ncm["linhas_repetidas"])))
    if (ncm.get("no_recorte_e_fora_da_planilha") or 0) > 0:
        erros.append(_entrada("NCM_FALTANDO", "ICMS", ncm["no_recorte_e_fora_da_planilha"]))

    for codigo, campo in (("LINHA_SEM_ITEM", "linhas_sem_item"), ("LINHA_COM_VALIDAR", "linhas_com_validar")):
        for tributo, r in lidos:
            if r.get(campo):
                ajustes.append(_entrada(codigo, tributo, len(r[campo]), sorted(r[campo])))
    for codigo, campo in (("NCM_SEM_EVIDENCIA", "linhas_sem_evidencia"),
                          ("NCM_SO_FORA_DO_RECORTE", "linhas_so_fora_do_recorte")):
        if ncm.get(campo):
            ajustes.append(_entrada(codigo, "ICMS", len(ncm[campo]), sorted(ncm[campo])))

    for tributo, r in _tributos_sem_leitura(comparacao):
        numeros = sorted(r.get("numeros_das_linhas") or [])
        nao_conferido.append(_entrada("SEM_LEITURA", tributo, r.get("linhas", len(numeros)), numeros))
    for codigo, classe in CLASSES_NAO_VERIFICADAS:
        for tributo, r in lidos:
            if _total_da_classe(r, classe) > 0:
                nao_conferido.append(_entrada(codigo, tributo, _total_da_classe(r, classe),
                                              (linhas_das_classes or {}).get((tributo, classe), ())))
    por_tributo = (comparacao.get("planilha") or {}).get("regras_ncm_por_tributo") or {}
    fora = {t: n for t, n in por_tributo.items() if t != "ICMS"}
    ordem_ncm = gerar.ORDEM_TRIBUTOS_NCM
    nao_conferido.append(_entrada(
        "NCM_SO_ICMS", "", sum(fora.values()),
        exemplos=["%s: %s" % (t, _plural(fora[t], "linha", "linhas"))
                  for t in sorted(fora, key=lambda t: (ordem_ncm.index(t) if t in ordem_ncm else len(ordem_ncm), t))]))
    lote = comparacao.get("lote") or {}
    nao_conferido.append(_entrada(
        "NFCE_FORA_DO_UNIVERSO", "", max(0, (lote.get("itens") or 0) - (lote.get("itens_de_emissao_propria") or 0))))

    ordem = list(CODIGOS_DA_REVISAO)
    for lista in (erros, ajustes, nao_conferido):
        lista.sort(key=lambda e: ordem.index(e["codigo"]))  # estável: a ordem dos tributos se mantém
    return {"erros": erros, "ajustes": ajustes, "nao_conferido": nao_conferido}


# As seções de revisao.md depois do escopo: chave da classificação, nome na tabela do resultado, título da seção,
# introdução e o texto para quando não há nada.
SECOES_DA_REVISAO = (
    ("erros", "Erros", "Erros",
     "Item do lote que a planilha não cobre ou cobre errado, e chave de Regras por NCM que se contradiz. Corrija na "
     "planilha.",
     "Nenhum erro na leitura ampla."),
    ("ajustes", "Ajustes a verificar", "Ajustes a verificar",
     "Linha da planilha que o lote não confirma, ou que ainda espera validação. Não é necessariamente erro: "
     "confira caso a caso.",
     "Nenhum ajuste a verificar."),
    ("nao_conferido", "Não conferido", "O que não foi conferido",
     "O que esta revisão não olha. Não conclua que está certo.",
     "Nada ficou sem conferência."),
)


def _codigos_na_ordem(entradas):
    return [c for c in CODIGOS_DA_REVISAO if any(e["codigo"] == c for e in entradas)]


def _linhas_no_texto(linhas):
    if not linhas:
        return "-"
    texto = ", ".join(str(n) for n in linhas[:MAX_LINHAS_NO_TEXTO])
    resto = len(linhas) - MAX_LINHAS_NO_TEXTO
    return texto + (" e mais %d" % resto if resto > 0 else "")


def _blocos_da_revisao(entradas):
    """Um bloco por código: a descrição uma vez só e uma tabela com uma linha por tributo."""
    linhas = []
    for codigo in _codigos_na_ordem(entradas):
        do_codigo = [e for e in entradas if e["codigo"] == codigo]
        meta = CODIGOS_DA_REVISAO[codigo]
        com_tributo = any(e["tributo"] for e in do_codigo)
        com_linhas = any(e["linhas"] for e in do_codigo)
        com_exemplos = any(e["exemplos"] for e in do_codigo)
        cabecalhos = (["Tributo"] if com_tributo else []) + ["Quantidade"] \
            + (["Linhas (%s)" % _nome_da_aba(meta["aba"])] if com_linhas else []) \
            + (["Exemplos"] if com_exemplos else [])
        tabela = []
        for e in do_codigo:
            tabela.append(([e["tributo"] or "-"] if com_tributo else []) + [_plural(e["quantidade"], *meta["unidade"])]
                          + ([_linhas_no_texto(e["linhas"])] if com_linhas else [])
                          + (["; ".join(e["exemplos"]) or "-"] if com_exemplos else []))
        linhas += ["", "### `%s`" % codigo, "", do_codigo[0]["descricao"], ""] + _tabela(cabecalhos, tabela)
    return linhas


def _escopo_da_revisao(comparacao):
    planilha = comparacao.get("planilha") or {}
    lote = comparacao.get("lote") or {}
    linhas = ["## Escopo", ""]
    for aba, registros, por_tributo, ordem in (
            ("jornada", "jornada_registros", "jornada_por_tributo", gerar.ORDEM_TRIBUTOS),
            ("regras_ncm", "regras_ncm_registros", "regras_ncm_por_tributo", gerar.ORDEM_TRIBUTOS_NCM)):
        if registros in planilha:
            detalhe = _contagem(planilha.get(por_tributo) or {}, ordem)
            linhas.append("- %s: %s%s" % (_nome_da_aba(aba), _plural(planilha[registros], "linha", "linhas"),
                                          " (%s)" % detalhe if detalhe else ""))
    if "itens" in lote:
        linhas.append("- Lote: %s, %d de emissão própria (NF-e de saída e de entrada), os que a conferência "
                      "confronta com a Jornada Unificada." % (_plural(lote["itens"], "item", "itens"),
                                                              lote.get("itens_de_emissao_propria") or 0))
    linhas.append("- Leitura: leitura ampla do perfil de produto e da redução. A leitura estrita aparece no fim, só "
                  "como informação.")
    return linhas


def _estrita_da_revisao(comparacao):
    """Linhas da seção da leitura estrita: os tributos em que ela dá número diferente da ampla."""
    diferentes = []
    for tributo, r in _tributos_lidos(comparacao):
        estrita = r.get("leitura_estrita")
        if not isinstance(estrita, dict):
            continue
        ampla = (r.get("itens_sem_linha") or 0, r.get("itens_com_mais_de_uma_linha") or 0)
        rigida = (estrita.get("itens_sem_linha", ampla[0]), estrita.get("itens_com_mais_de_uma_linha", ampla[1]))
        if ampla != rigida:
            diferentes.append([tributo, ampla[0], rigida[0], ampla[1], rigida[1]])
    linhas = ["## Leitura estrita (só informação)", "",
              "A leitura estrita lê o perfil de produto e a redução com mais rigor: o \"exceto\" sem lista exclui os "
              "NCMs das linhas irmãs, a lista de produtos restringe e a redução do item tem de ser igual à da linha. "
              "Estes números não entram na classificação acima.", ""]
    if not diferentes:
        return linhas + ["As duas leituras dão o mesmo resultado em todos os tributos conferidos."]
    return linhas + _tabela(["Tributo", "Itens sem linha, ampla", "Itens sem linha, estrita",
                             "Itens em mais de uma linha, ampla", "Itens em mais de uma linha, estrita"], diferentes)


def _como_achar_o_detalhe(classificacao):
    entradas = classificacao["erros"] + classificacao["ajustes"] + classificacao["nao_conferido"]
    linhas = ["## Como achar o detalhe", "",
              "Os arquivos estão em `conferencia/`, na pasta desta revisão. Só entram os códigos que apareceram "
              "acima.", ""]
    tabela = []
    for codigo in _codigos_na_ordem(entradas):
        do_codigo = [e for e in entradas if e["codigo"] == codigo]
        variantes = DETALHE_DOS_CODIGOS[codigo]
        if "*" in variantes:
            arquivo, campo = variantes["*"]
            tabela.append(["`%s`" % codigo, "`%s`" % arquivo, campo])
            continue
        for variante, de_quem in (("ICMS", [e["tributo"] for e in do_codigo if e["tributo"] == "ICMS"]),
                                  ("outros", [e["tributo"] for e in do_codigo if e["tributo"] != "ICMS"])):
            if de_quem:
                arquivo, campo = variantes[variante]
                tabela.append(["`%s`, %s" % (codigo, _lista(de_quem)), "`%s`" % arquivo, campo])
    return linhas + _tabela(["Código", "Arquivo", "Onde olhar"], tabela)


def texto_revisao(classificacao: dict, comparacao: dict) -> str:
    """O conteúdo de revisao.md, terminado em quebra de linha: escopo, resultado, erros, ajustes, o que não foi
    conferido, a leitura estrita (informação) e onde achar o detalhe de cada código. Mesma comparação, mesmo texto:
    não leva data nem hora."""
    linhas = ["# Revisão da planilha", "",
              "O que a conferência do lote contra a planilha preenchida achou (`motor/conferir.py`). A planilha não "
              "foi alterada: este texto só diz o que não bate. Quem decide o que está certo é o Fiscal do cliente. "
              "Gerado por `motor/consultar.py revisao`; não edite à mão.", ""]
    linhas += _escopo_da_revisao(comparacao)
    linhas += ["", "## Resultado", ""]
    linhas += _tabela(["Classe", "Quantidade", "Códigos"], [
        [nome, len(classificacao[chave]),
         ", ".join("`%s`" % c for c in _codigos_na_ordem(classificacao[chave])) or "-"]
        for chave, nome, _, _, _ in SECOES_DA_REVISAO])
    linhas += ["", "A quantidade conta um código em um tributo: o mesmo código em dois tributos conta duas vezes."]
    for chave, _, titulo, introducao, vazio in SECOES_DA_REVISAO:
        linhas += ["", "## %s" % titulo, ""]
        if classificacao[chave]:
            linhas.append(introducao)
            linhas += _blocos_da_revisao(classificacao[chave])
        else:
            linhas.append(vazio)
    linhas += [""] + _estrita_da_revisao(comparacao)
    linhas += [""] + _como_achar_o_detalhe(classificacao)
    return "\n".join(linhas) + "\n"


def _falta_a_conferencia(pasta_execucao, caminho):
    if not os.path.isfile(os.path.join(pasta_execucao, "itens.jsonl")):
        return ("Falta %s: a extração ainda não foi feita nesta pasta de execução. Rode motor/extrair.py, depois "
                "motor/planilha.py com a planilha a revisar e motor/conferir.py." % caminho)
    if not os.path.isfile(os.path.join(pasta_execucao, "planilha", "jornada.json")):
        return ("Falta %s: a planilha ainda não foi lida e a conferência não rodou. Rode motor/planilha.py "
                "<planilha.xlsx> <exec>/planilha e depois motor/conferir.py <exec>." % caminho)
    return "Falta %s. Rode motor/conferir.py <exec> para produzi-lo." % caminho


def carregar_comparacao(pasta_execucao: str) -> dict:
    """Lê <pasta_execucao>/conferencia/comparacao.json. Levanta ExecucaoIncompleta, com o script que o produz, se a
    pasta ou o arquivo não existe, se não pode ser lido ou se não tem o formato que motor/conferir.py grava."""
    caminho = os.path.join(pasta_execucao, "conferencia", "comparacao.json")
    if not os.path.isdir(pasta_execucao):
        raise ExecucaoIncompleta("A pasta de execução %s não existe. Ela nasce de motor/extrair.py; depois rode "
                                 "motor/planilha.py com a planilha a revisar e motor/conferir.py." % pasta_execucao)
    if not os.path.isfile(caminho):
        raise ExecucaoIncompleta(_falta_a_conferencia(pasta_execucao, caminho))
    try:
        dados = comum.ler_json(caminho)
    except (OSError, ValueError) as erro:
        raise ExecucaoIncompleta("Não consegui ler %s (%s). Rode motor/conferir.py de novo para refazê-lo."
                                 % (caminho, erro)) from None
    if not isinstance(dados, dict) or not all(isinstance(dados.get(k), dict) for k in ("jornada", "tributos", "ncm")):
        raise ExecucaoIncompleta("%s tem um formato inesperado (faltam jornada, tributos ou ncm). Rode "
                                 "motor/conferir.py de novo para refazê-lo." % caminho)
    return dados


def _resumo_da_revisao(classificacao, caminho):
    """O resumo curto que `revisao` mostra: uma linha por classe e uma por código; a última linha é o caminho."""
    linhas = ["Revisão da planilha (leitura ampla)"]
    for chave, titulo, unidade in (("erros", "Erros", ("achado", "achados")),
                                   ("ajustes", "Ajustes a verificar", ("achado", "achados")),
                                   ("nao_conferido", "Não conferido", ("ponto", "pontos"))):
        entradas = classificacao[chave]
        linhas.append("%s: %s" % (titulo, _plural(len(entradas), *unidade) if entradas else "nenhum"))
        for codigo in _codigos_na_ordem(entradas):
            do_codigo = [e for e in entradas if e["codigo"] == codigo]
            texto = "  %s: %s" % (codigo, _plural(sum(e["quantidade"] for e in do_codigo),
                                                 *CODIGOS_DA_REVISAO[codigo]["unidade"]))
            if len(do_codigo) > 1:
                texto += " (%s)" % ", ".join("%s %d" % (e["tributo"], e["quantidade"]) for e in do_codigo)
            elif do_codigo[0]["tributo"]:
                texto += " (%s)" % do_codigo[0]["tributo"]
            linhas.append(texto)
    linhas.append("Detalhe: %s" % caminho)
    return "\n".join(linhas)


# ----------------------------------------------------------------- comandos

def _json(objeto):
    return json.dumps(objeto, ensure_ascii=False, sort_keys=True, indent=2)


def _erro(mensagem):
    print("Erro: %s" % mensagem, file=sys.stderr)
    return USO


def comando_resumo(args):
    print(texto_resumo(carregar_geracao(args.execucao, args.saida)))
    return OK


def comando_pendencias(args):
    geracao = carregar_geracao(args.execucao, args.saida)
    filtros = {"tipo": args.tipo, "tributo": args.tributo, "coluna": args.coluna, "cfop": args.cfop}
    todos = agrupar_pendencias(geracao, **filtros)
    grupos = todos[:args.limite] if args.limite else todos
    if args.json:
        print(_json({"filtros": filtros, "total_de_grupos": len(todos),
                     "total_de_pendencias": sum(g["pendencias"] for g in todos), "grupos": grupos}))
    else:
        print(texto_pendencias(grupos, len(todos), sum(g["pendencias"] for g in todos), filtros))
    return OK


def comando_estado(args):
    geracao = carregar_geracao(args.execucao, args.saida)
    if args.celula:
        aba, separador, celula = args.celula.partition("!")
        if not separador or not aba.strip() or not celula.strip():
            return _erro('--celula pede <aba>!<célula>, por exemplo jornada!K12 ou regras_ncm!D5 (recebi "%s")'
                         % args.celula)
        registros = [r for r in ler_estado(geracao["pasta"])
                     if str(r.get("aba")).casefold() == aba.strip().casefold()
                     and str(r.get("celula")).upper() == celula.strip().upper()]
        if not registros:
            return _erro('não há registro para a célula "%s" em estado.jsonl. A aba é jornada ou regras_ncm.'
                         % args.celula)
        linha = geracao["linhas"].get(registros[0].get("linha_id") or "")
        if args.json:
            print(_json({"linha": linha, "registros": registros}))
        else:
            print(texto_estado(registros, None, linha))
        return OK
    registros = [r for r in ler_estado(geracao["pasta"]) if r.get("linha_id") == args.linha]
    linha = geracao["linhas"].get(args.linha)
    if not registros and linha is None:
        return _erro('não há a linha "%s" em linhas.json nem em estado.jsonl. Os ids começam com L (Jornada) '
                     'ou N (Regras por NCM).' % args.linha)
    if args.json:
        print(_json({"linha": linha, "registros": registros}))
    else:
        print(texto_estado(registros, args.linha, linha))
    return OK


def comando_itens(args):
    geracao = carregar_geracao(args.execucao, args.saida)
    pendencia = next((p for p in geracao["pendencias"] if p["id"] == args.pendencia), None)
    if pendencia is None:
        return _erro('não há a pendência "%s" em pendencias.tsv. Os ids saem de `consultar.py pendencias '
                     '<exec> --json`.' % args.pendencia)
    detalhe = detalhar_pendencia(geracao, pendencia, args.execucao)
    if args.json:
        print(_json(detalhe))
    else:
        print(texto_itens(geracao, detalhe, args.execucao))
    return OK


def comando_fiscal(args):
    geracao = carregar_geracao(args.execucao, args.saida)
    verificacoes = geracao["resumo"].get("verificacoes") or {}
    if verificacoes.get("ok") is False:
        return _erro("não gravei %s: a geração parou nas verificações.\n%s" % (
            ARQUIVO_DO_FISCAL, "\n".join(_aviso_de_geracao_bloqueada(verificacoes))))
    perguntas = carregar_perguntas(args.perguntas)
    produtos = carregar_exemplos(args.execucao, refs_dos_exemplos(geracao))
    texto = texto_fiscal(geracao, perguntas, produtos)
    caminho = os.path.abspath(os.path.join(args.execucao, ARQUIVO_DO_FISCAL))
    with open(caminho, "w", encoding="utf-8", newline="\n") as arq:
        arq.write(texto)
    print(caminho)
    return OK


def comando_revisao(args):
    comparacao = carregar_comparacao(args.execucao)
    classificacao = classificar_revisao(comparacao, carregar_linhas_das_classes(args.execucao, comparacao))
    caminho = os.path.abspath(os.path.join(args.execucao, ARQUIVO_DA_REVISAO))
    with open(caminho, "w", encoding="utf-8", newline="\n") as arq:
        arq.write(texto_revisao(classificacao, comparacao))
    print(_resumo_da_revisao(classificacao, caminho))
    return OK


def _limite(texto):
    try:
        valor = int(texto)
    except ValueError:
        valor = -1
    if valor < 0:
        raise argparse.ArgumentTypeError("esperava um número inteiro, 0 ou maior (0 mostra todos)")
    return valor


def _montar_parser():
    base = argparse.ArgumentParser(add_help=False)
    base.add_argument("execucao", help="pasta de execução (a que contém geracao/)")
    base.add_argument("--saida", help="pasta da geração; padrão: <execucao>/geracao")

    parser = argparse.ArgumentParser(prog="consultar.py", description="Consulta as saídas de motor/gerar.py.")
    comandos = parser.add_subparsers(dest="comando", metavar="comando", required=True)

    p = comandos.add_parser("resumo", parents=[base], help="escopo, linhas, pendências, avisos e verificações")
    p.set_defaults(executar=comando_resumo)

    p = comandos.add_parser("pendencias", parents=[base], help="pendências agrupadas por tipo, coluna e tributo")
    p.add_argument("--tipo", help="tipo da pendência, como CAMPO_FISCAL")
    p.add_argument("--tributo", help="tributo da linha, como ICMS")
    p.add_argument("--coluna", help="coluna da planilha, como AM")
    p.add_argument("--cfop", help="CFOP da linha, como 5102")
    p.add_argument("--limite", type=_limite, default=20, help="grupos mostrados; 0 mostra todos (padrão 20)")
    p.add_argument("--json", action="store_true", help="saída em JSON")
    p.set_defaults(executar=comando_pendencias)

    p = comandos.add_parser("estado", parents=[base], help="registros de estado.jsonl de uma célula ou linha")
    alvo = p.add_mutually_exclusive_group(required=True)
    alvo.add_argument("--celula", help="<aba>!<célula>, como jornada!K12")
    alvo.add_argument("--linha", help="id de uma linha de linhas.json")
    p.add_argument("--json", action="store_true", help="saída em JSON")
    p.set_defaults(executar=comando_estado)

    p = comandos.add_parser("itens", parents=[base], help="itens de exemplo de uma pendência")
    p.add_argument("--pendencia", required=True, help="id de uma pendência de pendencias.tsv")
    p.add_argument("--json", action="store_true", help="saída em JSON")
    p.set_defaults(executar=comando_itens)

    p = comandos.add_parser("fiscal", parents=[base], help="grava pendencias-para-o-fiscal.md na pasta de execução")
    p.add_argument("--perguntas", default=PERGUNTAS_PADRAO,
                   help="tabela de perguntas ao Fiscal (padrão: motor/dados/perguntas.json)")
    p.set_defaults(executar=comando_fiscal)

    p = comandos.add_parser("revisao", help="grava revisao.md na pasta de execução, a partir de "
                                            "conferencia/comparacao.json")
    p.add_argument("execucao", help="pasta de execução da revisão (a que contém conferencia/)")
    p.set_defaults(executar=comando_revisao)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _montar_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as saida:  # o argparse sai por exceção: devolve o código em vez de encerrar
        return saida.code if isinstance(saida.code, int) else USO
    try:
        return args.executar(args)
    except (ExecucaoIncompleta, TabelaDePerguntas) as erro:
        return _erro(erro)
    except OSError as erro:
        return _erro("não consegui ler ou gravar os arquivos: %s" % erro)


if __name__ == "__main__":
    # O modo isolado (-I) ignora PYTHONUTF8 e PYTHONIOENCODING; no Windows a saída viria em cp1252.
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8")
    sys.exit(main())

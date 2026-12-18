---
titulo: Índice — método
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes: []
tags: [indice, metodo]
---


# Índice — método

Como a equipe lê documentos fiscais, separa cenários e propõe valores para o Configurador de Tributos. Nenhuma nota desta pasta contém dado de cliente.

## Ordem de leitura

| # | Nota | Para quê |
| --- | --- | --- |
| 1 | [[metodo-de-analise]] | Visão geral do método, do lote à pergunta ao Fiscal. |
| 2 | [[prompt-analista-fiscal]] | O prompt em uso pela equipe e o que ele exige das ferramentas. |
| 3 | [[leitura-do-xml]] | Critérios de inclusão, sentido, percurso, referência do item, ausência não é zero. |
| 4 | [[estados-da-evidencia]] | Observado, sugerido, pendente do Fiscal e a marca VALIDAR. |
| 5 | [[criterios-de-cenario]] | Quando abrir uma linha nova. |
| 6 | [[mapa-tributario-por-cenario]] | O mapa de 28 colunas e de onde vem cada coluna. |
| 7 | [[reconstrucao-de-aliquotas-por-ncm]] | Conferência da aba Regras por NCM. |
| 8 | [[triagem-da-jornada]] | Conferência da Jornada Unificada, por tributo. |
| 9 | [[memoria-de-calculo]] | Base com e sem IPI e conferência do imposto. |
| 10 | [[retrospectiva-temporal]] | Quanto o histórico antecipa o período seguinte. |
| 11 | [[validacao-independente]] | Como validar fora do lote que orientou o método. |

## Do método ao motor

| Nota | Script | Saída |
| --- | --- | --- |
| [[leitura-do-xml]] | `motor/extrair.py`, `motor/localizar.py` | `itens.jsonl`, `inventario.json`, `resumo.json`, `cte.jsonl` |
| [[dicionario-jornada-unificada]] | `motor/planilha.py` | `planilha/*.json` |
| [[reconstrucao-de-aliquotas-por-ncm]], [[triagem-da-jornada]], [[memoria-de-calculo]] | `motor/conferir.py` | `conferencia/*` |
| [[retrospectiva-temporal]] | `motor/retrospectiva.py` | `retrospectiva.json` |
| [[criterios-de-cenario]], [[mapa-tributario-por-cenario]] | `motor/mapa.py` | `mapa/*` |

## Fontes

- Método da equipe, consolidado em dezembro de 2026.

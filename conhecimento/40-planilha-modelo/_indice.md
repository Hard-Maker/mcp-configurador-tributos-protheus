---
titulo: Índice — planilha modelo
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Planilha: docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx, lida com motor/planilha.py"
tags: [planilha-modelo, indice]
---

# Índice — planilha modelo

Notas sobre a planilha "Mapeamento Configurador de Tributos" em branco: o que ela contém, o que cada coluna significa e o que um gerador automático precisa preservar. Nenhuma nota desta pasta traz dado de cliente.

## Notas

| Nota | Assunto |
| --- | --- |
| [[estrutura-da-planilha-modelo]] | Abas, grupos de colunas, cabeçalhos, formatos, validações, fórmulas e nomes definidos |
| [[dicionario-jornada-unificada]] | As 46 colunas da aba Jornada Unificada (B a AU) |
| [[dicionario-regras-por-ncm]] | As 12 colunas da aba Regras por NCM (A a L) |
| [[listas-de-dominio]] | As 24 tabelas da aba Listas, com os valores |
| [[cuidados-para-gerar-a-planilha]] | O que preservar ao gerar a planilha e as armadilhas encontradas |

Por onde começar: a estrutura, depois o dicionário da aba que interessa. Quem vai escrever na planilha lê os cuidados antes.

## Arquivos do projeto ligados a esta pasta

| Arquivo | Para que serve |
| --- | --- |
| `docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx` | Modelo em branco analisado |
| `motor/planilha.py` | Leitor da planilha; grava `layout.json`, `jornada.json`, `regras_ncm.json`, `listas.json`, `csts.json` e `iss.json` |
| `motor/testes/test_planilha.py` | Testes do leitor com planilha sintética |
| `motor/dados/campos.json` | Dicionário das 58 colunas, legível por máquina |

## Tabelas do ERP citadas

| Tabela | Onde aparece | Observação |
| --- | --- | --- |
| `CJ1` | [[estrutura-da-planilha-modelo]], aba csts | Os cabeçalhos da aba são `CJ1_CST`, `CJ1_CODCAB` e `CJ1_DESCR`. A ligação com a tabela é dedução pelo nome dos campos `[inferência]` |

As tabelas das regras de base, alíquota, escrituração, financeira e de perfis ainda não estão ligadas às colunas da planilha; isso cabe às notas de rotina, na seção "Relação com a planilha modelo".

## Lacunas

- Não há modelo de origem TOTVS para comparar. O exemplar analisado mostra sinais de ter sido derivado de uma planilha preenchida; ver "A validar" em [[estrutura-da-planilha-modelo]].
- A interpretação das colunas é critério de trabalho do projeto, ainda não conferida com o fonte do ERP nem com documentação da TOTVS.
- Não se sabe quais listas reproduzem opções fixas do ERP e quais são cadastro de cada projeto; ver [[listas-de-dominio]].
- Falta a correspondência coluna da planilha → campo do Configurador de Tributos ([[fisa170]] e rotinas de regra).
- A aba ISS - Alíquota por Município não tem dicionário próprio; está descrita só em [[estrutura-da-planilha-modelo]].
- Não existe gerador da planilha; os cuidados descritos ainda não foram testados na escrita.
- O destino do hiperlink do cabeçalho N5 da Jornada não foi aberto.

## Fontes

- Planilha: `docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx`, lida com `motor/planilha.py`.

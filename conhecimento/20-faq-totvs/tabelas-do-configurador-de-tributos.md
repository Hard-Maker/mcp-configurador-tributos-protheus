---
titulo: Quais tabelas fazem parte do Configurador de Tributos
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56892052734355 — Quais tabelas fazem parte do Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892052734355 (atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: artigo 56891783939091 — Compartilhamento das tabelas do Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891783939091 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56893767667219 — Importação da Tabela de Indicador de Operação (IndOp) — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893767667219 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, tabelas, dicionario]
---

# Quais tabelas fazem parte do Configurador de Tributos

## Pergunta

Quais são as tabelas do Configurador de Tributos e o que cada uma guarda?

## Resposta curta

O artigo da Central lista 46 tabelas principais, das famílias F20 a F2N e CIN a CJL: perfis, regras de base, alíquota e cálculo, tributos calculados, apuração, regras por NCM, ISS por município, CST, escrituração, guias, mensagens e ajustes de lançamento `[FAQ]`. As regras financeiras usam outra família (FKK, FKL, FK0, FOI, FOJ, FOK e demais FO) `[FAQ]`.

## Detalhes

### Lista do artigo (versão citada: a partir da 12.1.2210)

| Tabela | Descrição no artigo |
|---|---|
| F20 | Perfis Tributários |
| F21 | Perfil Tributário Orig./Dest. |
| F22 | Perfil Trib. de Participante |
| F23 | Perfil Tributário de Operação |
| F24 | Perfil Tributário de Produto |
| F25 | Perfil Produto x Origem |
| F26 | Perfil Tipo de Operação |
| F27 | Regra de Base de Cálculo |
| F28 | Regra de Alíquota |
| F29 | Unidade de Referência Fiscal |
| F2A | Valores da URF |
| F2B | Regra Tributária |
| F2C | Tributos De/Para |
| F2D | Tributos Genéricos Calculados |
| F2E | Cadastro de Tributo |
| F2F | Títulos de Tributos x NF |
| F2G | Regra de Apuração |
| F2H | Apuração Tributo Genérico |
| F2I | Saldos Apuração Trib. Genérico |
| F2J | Resumo Apuração por Regra |
| F2K | Resumo Analítico Trib. Gen. |
| F2L | Títulos Apuração Trib. Gen. |
| F2M | Ajustes Apuração Trib. Gen. |
| F2N | Regras de Título da Apuração |
| CIN | Cadastro de Fórmulas |
| CIO | Código de Serviço Municipal do perfil de operações |
| CIQ | Tabela Progressiva |
| CIR | Itens Tabela Progressiva |
| CIS | Cabeçalho da Regra de NCM |
| CIT | Tributo x Regra |
| CIU | Regra Adicional de Tributo por NCM |
| CIV | Regra por Dependentes |
| CIX | Cabeçalho da Regra de ISS |
| CIY | Alíquota de ISS por Município |
| CJ0 | CST - Cabeçalho |
| CJ1 | CST - Item |
| CJ2 | Regra Escrituração |
| CJ3 | Escrituração por item |
| CJ4 | Regra para Guia de Recolhimento |
| CJ5 | Regra de Código de Receita |
| CJ6 | Código de Receita por Estado |
| CJ7 | Mod. Documento Código Receita |
| CJ8 | Cadastro de Mensagem |
| CJ9 | Cabeçalho Regra de Ajuste de Lançamento |
| CJA | Itens - Regra de Ajuste de Lançamento |
| CJL | Controle de Mensagens Decodificadas |

Todas as linhas vêm da lista do artigo `[FAQ]`. O artigo apresenta a lista como as principais tabelas, não como relação completa `[FAQ]`.

### Tabelas citadas em outros artigos e ausentes da lista

- CI1: códigos de indicadores de operação (IndOp), usados pelo campo `CJ2_INDOP` `[FAQ]`.
- FKK: regra financeira; FK0: títulos gerados de impostos; FOI, FOJ e FOK: vínculo da regra financeira com natureza (SED), cliente (SA1) e fornecedor (SA2); FOO, FOU, FOT, FOS e FKV: demais tabelas das regras financeiras `[FAQ]`.

### Para a planilha

| Bloco da aba "Jornada Unificada" | Tabela provável |
|---|---|
| Regra de cálculo (linha principal) | F2B `[inferência]` |
| Base e redução de base | F27 `[inferência]` |
| Alíquota fixa, redução de alíquota | F28 `[inferência]` |
| Escrituração (CST, incidência, cClassTrib, IndOp) | CJ2 `[inferência]` |
| Perfis de origem/destino, participante, operação, produto | F20 a F26 `[inferência]` |

| Aba "Regras por NCM" | Tabela provável |
|---|---|
| NCM, tributo, alíquota, MVA, pauta, majoração, UFs, origem | CIS, CIT e CIU `[inferência]` |

As correspondências são deduzidas dos nomes das tabelas e dos campos citados nos artigos (`F27_VALORI`, `F28_ALIQ`, `CJ2_CST`, `F24_CDPROD`); a correspondência campo a campo precisa vir da leitura do fonte.

## Quando não se aplica

- O artigo não traz campos, chaves nem índices.
- Antes de compartilhar qualquer dessas tabelas, o artigo pede análise da base; ver [[compartilhamento-de-tabelas-entre-filiais]].

## Fontes

- Central de Atendimento TOTVS, artigo 56892052734355 — "Quais tabelas fazem parte do Configurador de Tributos?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892052734355 — atualizado em 2026-12-05, acesso em 2026-12-17. Versão anterior: artigo 56521000910355.
- Central de Atendimento TOTVS, artigo 56891783939091 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891783939091 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56893767667219 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893767667219 — atualizado em 2026-12-09, acesso em 2026-12-17.

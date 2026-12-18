---
titulo: FISA177 — Consulta do cabeçalho de regras do Configurador (tabela CIN)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA177.PRW :: FISA177 (linha ~20)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA177.PRW :: MenuDef (linha ~46)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA177.PRW :: ViewDef (linha ~96)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA177.PRW :: X177TIPO (linha ~134)"
tags: [configurador-tributos, formula, consulta]
---

# FISA177 — Consulta do cabeçalho de regras do Configurador (tabela CIN)

## Para que serve

Apesar de estar na pasta de apuração, não participa da apuração. É uma **tela somente de consulta** da tabela `CIN`, descrita no fonte como "Cabeçalho Regra Conf Tributos". O fonte declara que a tabela é manipulada apenas pelo sistema. `[código]`

Também fornece a função `X177TIPO`, que devolve a lista de opções do campo de tipo de regra da `CIN`. `[código]`

A `CIN` está ligada às regras com fórmula do Configurador. `[inferência]` — a tabela tem o campo `CIN_FNPI`, e o [[fisa170]] só habilita os cadastros da chamada "onda 2" quando a `CIN` existe junto com a função `FisExecNPI`. O conteúdo e a gravação da tabela pertencem ao motor de fórmulas (pasta `Formula/`) e às regras de cálculo ([[fisa160]]), fora desta nota.

## Como acessar

- Função `FISA177()`: browse sobre `CIN` com uma única opção, "Visualizar". `[código]`
- Não foi encontrado nó da árvore do [[fisa170]] que chame esta rotina. `[código]` — busca por `FISA177` nos fontes da pasta do Configurador sem ocorrências fora do próprio fonte.
- Modelo publicado como REST (`PUBLISH MODEL REST NAME FISA177`). `[código]`

## Tabelas e campos

Tabela `CIN` — chave primária do modelo: `CIN_FILIAL + CIN_CODIGO + CIN_ALTERA + CIN_ID`. Campos retirados da tela: `CIN_ID`, `CIN_IREGRA`, `CIN_FNPI`, `CIN_ALTERA`, `CIN_CONSUL`. Os demais campos vêm do dicionário e não são citados no fonte. `[código]`

## Valores de domínio

Lista devolvida por `X177TIPO` (o comentário do fonte a associa ao campo `CIN_TPREGRA`): `[código]`

| Valor | Significado |
|---|---|
| `0` | Valor Origem |
| `1` | Regra Base de Cálculo |
| `2` | Regra Alíquota |
| `4` | URF |
| `6` | Base do Tributo |
| `7` | Alíquota do Tributo |
| `8` | Valor do Tributo |
| `9` | Índices de Cálculo |
| `11` | Alíquota da Tabela Progressiva |
| `12` | Dedução da Tabela Progressiva |

## Relação com a planilha modelo

Nenhuma. `[inferência]` — é tela de consulta de tabela interna.

## A validar

- Nome exato do campo que usa `X177TIPO` como lista de opções (o comentário diz `CIN_TPREGRA`; a amarração fica no dicionário).
- Significado dos campos ocultos (`CIN_IREGRA`, `CIN_FNPI`, `CIN_CONSUL`) — documentar junto do motor de fórmulas.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA177.PRW` — `FISA177` (linha ~20), `MenuDef` (linha ~46), `ModelDef` (linha ~64), `ViewDef` (linha ~96), `X177TIPO` (linha ~134).

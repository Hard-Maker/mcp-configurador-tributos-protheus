---
titulo: FISA160K — Acertos fiscais dos tributos genéricos
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FISA160K.prw :: FISA160K (linha ~18)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FISA160K.prw :: ModelDef (linha ~73)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FISA160K.prw :: ViewDef (linha ~145)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW (linha ~241)"
tags: [configurador-tributos, motor-de-calculo, acertos-fiscais, cj3, livro-fiscal]
---

# FISA160K — Acertos fiscais dos tributos genéricos

## Para que serve

Permite consultar e ajustar manualmente a **escrituração dos tributos genéricos** (`CJ3`) de documentos já escriturados, a partir do livro fiscal. [código]
É também a forma mais direta de ver, por documento e item, quais tributos foram calculados pelo Configurador e com que CST e valores de livro. [inferência: a tela relaciona `SF3` → `SFT` → `CJ3`]

## Como acessar

- Consta na lista de rotinas do Configurador de Tributos (`FISA170`) com o título "Acertos Fiscais dos Tributos Genéricos". [código]
- Função chamada: `FISA160K()`. [código]
- Exige a tabela `CJ3` no dicionário; sem ela a rotina avisa que o dicionário está desatualizado e não abre. [código]
- Operações disponíveis: visualizar e alterar. Não há inclusão nem exclusão. [código]

## Tabelas e campos

| Alias | Papel na rotina | Observação |
|---|---|---|
| `SF3` | lista principal (livro fiscal, cabeçalho) | só registros não cancelados (`F3_DTCANC` vazio) que tenham item com tributo genérico |
| `SFT` | grade de itens do livro | somente leitura; item ligado por tipo de movimento, cliente/fornecedor, loja, série, nota e `FT_IDENTF3` |
| `CJ3` | grade de tributos genéricos do item | ligada por `CJ3_IDTGEN` = `FT_IDTRIB`; pode ficar vazia |

Todas as linhas: [código].

- Filtro da lista: existe item `SFT` do documento com `FT_IDTRIB` preenchido e `FT_DTCANC` vazio. [código]
- O tipo de movimento do item é deduzido do CFOP do livro: CFOP iniciado por dígito menor que 5 é entrada; os demais, saída. [código]
- Campos de `CJ3` ocultos na tela: `CJ3_IDESCR`, `CJ3_IDRESC`, `CJ3_IDTGEN`, `CJ3_IDF2D`, `CJ3_DTEXCL`. Os primeiros campos mostrados são `CJ3_TRIB`, `CJ3_CSTCAB` e `CJ3_CST`. [código]

## Regras e validações

- A grade de itens (`SFT`) não aceita inclusão, exclusão nem alteração. [código]
- A grade de tributos (`CJ3`) não aceita inclusão nem exclusão de linhas; aceita alteração dos campos exibidos. [código]
- `CJ3_TRIB` (código da regra de tributo) não é editável. [código]
- Uma linha só pode ser editada se `CJ3_TRIB` estiver preenchido. [código]

## Relação com a planilha modelo

- Não alimenta a planilha. Serve para conferência: depois de lançar um documento de teste, os valores de CST, tributado, isento, outros e diferido de cada linha da planilha aparecem aqui por item. [inferência: conteúdo de `CJ3` descrito em [[escrituracao-diferimento-e-parcela-reduzida]]]

## Pontos de atenção

- O ajuste altera somente `CJ3`. Não localizei, na rotina, recálculo do tributo nem atualização de `F2D`, `SFT`, `SF3` ou dos itens do documento. [código]
- Como só lista documentos com `FT_IDTRIB` preenchido, documento calculado inteiramente pela TES não aparece. [código]
- Ajuste manual pode ser perdido em reprocessamento dos livros, que regrava `CJ3`. [inferência: o reprocessamento chama a gravação de `CJ3` a partir do cálculo; ver [[fluxo-de-calculo-e-gravacao]]]

## A validar

- Caminho exato no menu e na árvore do `FISA170`.
- Se existe validação de dicionário (X3) nos campos de valor de `CJ3` que impeça valores incoerentes.
- Efeito do ajuste sobre a apuração (lê `CJ3`?) — apuração está fora do escopo desta pasta.

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Formula/FISA160K.prw :: FISA160K (linha ~18), MenuDef, ModelDef (linha ~73), ViewDef (linha ~145), FSA160KPV (linha ~242).
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW (linha ~241) — inclusão da rotina na lista do Configurador.

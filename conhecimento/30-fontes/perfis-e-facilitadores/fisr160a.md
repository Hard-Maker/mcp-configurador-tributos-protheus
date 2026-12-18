---
titulo: FISR160A — Relatório de conferência da escrituração dos tributos
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR160A.PRW :: FISR160A (linha ~18)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR160A.PRW :: ReportDef (linha ~57)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR160A.PRW :: ReportPrint (linha ~191)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR160A.PRW :: ChkPerg (linha ~298)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR160.PRW :: FSR160OpNf (linha ~292)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR160.PRW :: FSR160CF (linha ~357)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: MontaTree (linha ~457)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: FSA170FUNC (linha ~840)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: x174Rotinas (linha ~280)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW :: x173GetFil (linha ~537)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.taxconfigurator.taxoperandintegrator.class.tlpp :: ChargePropertyTax (linha ~246)"
tags: [configurador-tributos, relatorio, conferencia, escrituracao, documento-fiscal]
---

# FISR160A — Relatório de conferência da escrituração dos tributos

## Para que serve

Lista os documentos fiscais com os valores de escrituração dos tributos do Configurador, agrupados por regra tributária e por tipo de operação da nota, em cinco colunas de valor: tributado, isento, outros, diferido e majorado. [código]

Tem dois modos, escolhidos na pergunta `MV_PAR05`: analítico, com uma linha por item de documento, e sintético, com uma linha por documento. [código]

Na conferência de uma parametrização, ele mostra em qual coluna de escrituração caiu o valor de cada documento sob cada regra, o que permite validar o efeito da regra de escrituração ([[fisa160j]]) ligada à regra tributária. [inferência: as colunas vêm da tabela de escrituração `CJ3` e a quebra é por regra]

Ele mostra o resultado, não o cadastro: não lê os perfis (`F20` e tabelas de itens), nem o cadastro da regra de escrituração, nem base, alíquota ou valor calculado do tributo. [código] Para base, alíquota e valor, ver [[fisr160]].

O comentário de cabeçalho do fonte repete o texto do `FISR160` ("tributos genéricos calculados nos documentos fiscais"), mas a consulta parte da tabela `CJ3` e o título do relatório fala em escrituração. [código]

## Como acessar

- Função `FISR160A()`, construída com TReport. [código]
- No [[fisa170]], pasta da árvore rotulada pela constante `STR0070` (comentário no fonte: "Relatórios"), nó de identificador `082`, rotulado pela constante `STR0078`. [código]
- O texto de `STR0078` não está claro no fonte: na linha ~457 o comentário ao lado repete "Relatório dos Tributos Genéricos por Documento Fiscal", e na linha ~280 o comentário da mesma constante traz "Relatório de Conferência de Apuração". [código]
- A mudança de nó na árvore executa `FChgTree`, que chama `FSA170FUNC`; para o nó `082` essa função chama `FISR160A()` diretamente e devolve fonte e alias vazios, sem montar browse. [código]
- Em todos os fontes de `Livros Fiscais/`, a única chamada a `FISR160A()` é essa do `FISA170.PRW`. [código]
- Sequência da execução: abre o grupo de perguntas `FISR160A`, valida as datas em `ChkPerg` e abre a tela de impressão do TReport. Não há a chamada a `DlgRelVer` que existe no [[fisr160]]. [código]
- A impressão é em paisagem e a página de parâmetros fica oculta. [código]

## Tabelas e campos

### Tabelas lidas

| Alias | Papel na consulta | Campos usados | Origem |
|---|---|---|---|
| `CJ3` | Tabela base: valores de escrituração do tributo | `CJ3_FILIAL`, `CJ3_IDTGEN`, `CJ3_IDF2D`, `CJ3_TRIB`, `CJ3_DTEXCL`, `CJ3_VLTRIB`, `CJ3_VLISEN`, `CJ3_VLOUTR`, `CJ3_VLDIFE`, `CJ3_VLMAJO` | [código] para os campos; [inferência] para o papel, deduzido dos títulos das colunas e do título do relatório |
| `SFT` | Item do livro fiscal, ligado por `FT_IDTRIB = CJ3_IDTGEN` | `FT_FILIAL`, `FT_IDTRIB`, `FT_ENTRADA`, `FT_DTCANC`, `FT_NFISCAL`, `FT_SERIE`, `FT_CLIEFOR`, `FT_LOJA`, `FT_EMISSAO`, `FT_TIPOMOV`, `FT_TIPO`, `FT_ITEM` (só no analítico) | [código] |
| `F2D` | Tributo calculado, ligado por `F2D_ID = CJ3_IDF2D`; serve de ponte até a regra | `F2D_FILIAL`, `F2D_ID`, `F2D_IDCAD` | [código] |
| `F2B` | Regra tributária ([[fisa160]]), ligada por `F2B_ID = F2D_IDCAD` | `F2B_FILIAL`, `F2B_REGRA`, `F2B_DESC`, `F2B_TRIB` | [código] |
| `F2E` | Cadastro de tributos; só entra na consulta quando a pergunta de tributo está preenchida | `F2E_TRIB` | [código] |
| `SA1` e `SA2` | Cliente e fornecedor, para razão social e CGC (função `FSR160CF`, do `FISR160.PRW`) | `A1_NOME`, `A1_CGC`, `A1_PESSOA`, `A2_NOME`, `A2_CGC`, `A2_TIPO` | [código] |
| `SM0` | Filiais a processar | `M0_CODIGO`, `M0_CODFIL`, `M0_CGC` | [código] |

### Seções e colunas

Os títulos vêm de constantes `STRnnnn` do arquivo `FISR160.CH`, compartilhado com o [[fisr160]] e não disponível. Os textos entre aspas são os que aparecem no comentário ao lado de cada constante no fonte. [código]

**Seção 1**, título `STR0003` ("Regra de Cálculo"): uma linha por combinação de regra, tipo de movimento e tipo de nota. [código]

| Título (comentário) | Campo | Observação |
|---|---|---|
| "Filial" | `FT_FILIAL` | No [[fisr160]] a mesma coluna imprime `F2B_FILIAL` |
| "Operação NF" | `FT_TIPOMOV` | Texto devolvido por `FSR160OpNf`, com a mesma tradução descrita em [[fisr160]] |
| "Regra do Tributo" | `F2B_REGRA` | |
| "Descrição da Regra" | `F2B_DESC` | |

**Seção 2**, título `STR0037` ("Tributos por Documentos Fiscais"). [código]

| Título (comentário) | Campo | Observação |
|---|---|---|
| "Número NF" | `FT_NFISCAL` | |
| "Série NF" | `FT_SERIE` | |
| "Cod. Participante" | `FT_CLIEFOR` | |
| "Loja Participante" | `FT_LOJA` | |
| "Razão Social" | calculado | `A1_NOME` ou `A2_NOME`, por `FSR160CF` |
| "CGC" | calculado | `A1_CGC` ou `A2_CGC` com máscara, por `FSR160CF` |
| "Item NF" | `FT_ITEM` | Só existe no modo analítico |
| "Data" | `FT_EMISSAO` | |
| "Tributado" | `CJ3_VLTRIB` | Soma do grupo |
| "Isento" | `CJ3_VLISEN` | Soma do grupo |
| "Outros" | `CJ3_VLOUTR` | Soma do grupo |
| "Diferido" | `CJ3_VLDIFE` | Soma do grupo |
| "Majorado" | `CJ3_VLMAJO` | Soma do grupo |

### Agrupamento, quebra, totais e ordenação

- A consulta agrega os cinco valores com soma, agrupando por `CJ3_FILIAL`, `F2B_TRIB`, `CJ3_TRIB`, `F2B_FILIAL`, `F2B_REGRA`, `F2B_DESC`, `FT_FILIAL`, `FT_NFISCAL`, `FT_SERIE`, `FT_CLIEFOR`, `FT_LOJA`, `FT_EMISSAO`, `FT_TIPOMOV` e `FT_TIPO`; no analítico, também por `FT_ITEM`. [código]
- Quebra pela chave `FT_FILIAL + F2B_REGRA + FT_TIPOMOV + FT_TIPO`, com o texto das constantes `STR0018` e `STR0017` ("Total da Regra por Operação NF"). [código]
- Totalizadores na quebra: soma de cada uma das cinco colunas de valor, todas com o título `STR0019` ("Valor "). Não há total geral do relatório. [código]
- A seção 1 está configurada com quebra de página. [código]
- Ordenação: `CJ3_FILIAL`, `F2B_TRIB`, `CJ3_TRIB`, `FT_TIPOMOV`, `FT_TIPO`, `FT_EMISSAO`, `FT_NFISCAL`; no analítico, também `FT_ITEM`. [código]
- Título do relatório: constante `STR0043` (comentário: "Relatório de conferência da escrituração dos Tributos"), seguida de " - " e do texto fixo "Analítico" ou "Sintético". [código]

## Regras e validações

### Perguntas (grupo `FISR160A` do `SX1`)

| Pergunta | Uso no fonte | Origem |
|---|---|---|
| `MV_PAR01` | Data inicial. Obrigatória (`STR0020`, "Obrigatório informar data inicial") | [código] |
| `MV_PAR02` | Data final. Obrigatória (`STR0021`, "Obrigatório informar data final") e não pode ser menor que a inicial (`STR0023`, "Data final não poderá ser inferior a data inicial") | [código] |
| `MV_PAR03` | Seleção de filiais. Quando vale 1, `x173GetFil` abre a tela de seleção de filiais (`MatFilCalc`); com qualquer outro valor, processa só a filial logada | [código] |
| `MV_PAR04` | Código do tributo. Preenchido, restringe a consulta a `F2E_TRIB` igual ao valor informado; vazio, lista as regras de todos os tributos | [código] |
| `MV_PAR05` | Modo. Quando vale 1, analítico: inclui a coluna "Item NF" e agrupa por item. Com qualquer outro valor, o título sai como "Sintético" e a consulta agrupa por documento | [código] |

Os textos das perguntas ficam no dicionário `SX1` e não estão no fonte. [código]

### Filtros e junções

- Período: `FT_ENTRADA` entre a data inicial e a data final. [código]
- Documentos cancelados ficam de fora: exige `FT_DTCANC` vazio. [código]
- Escrituração marcada como excluída fica de fora: exige `CJ3_DTEXCL` vazio. [código]
- Filial: a consulta roda uma vez para cada filial selecionada, trocando a filial corrente, e filtra `CJ3_FILIAL`, `FT_FILIAL`, `F2D_FILIAL`, `F2B_FILIAL` e `F2E_FILIAL` pelo retorno de `xFilial` de cada tabela na filial da vez. [código]
- Registros excluídos logicamente (`D_E_L_E_T_`) são ignorados em `CJ3`, `SFT`, `F2D`, `F2B` e `F2E`. [código]
- Todas as junções são internas: a linha só aparece se existirem `SFT`, `F2D` e `F2B` correspondentes (e `F2E`, quando o tributo é informado). [código]
- Não há filtro por regra, CFOP, participante, produto, CST ou situação da regra. [código]

## Valores de domínio

| Item | Valores tratados no fonte | Origem |
|---|---|---|
| `MV_PAR05` | 1 = analítico; 2 = sintético, valor testado para definir a largura da célula de preenchimento da seção 1 | [código] |
| `MV_PAR03` | 1 = selecionar filiais; outro valor = filial logada | [código] |
| "Operação NF" | Mesma tabela de textos por `FT_TIPOMOV` e `FT_TIPO` documentada em [[fisr160]] | [código] |

## Relação com a planilha modelo

Nenhuma coluna da planilha alimenta este relatório; ele só lê tabelas. [código]

A correspondência abaixo foi deduzida da descrição da planilha (uma linha por regra, com filial, regra, entrada/saída, CFOP, tributo, regra de cálculo, regra financeira, escrituração e quatro perfis) e das colunas do relatório. [inferência]

| Coluna da planilha | Onde conferir no relatório |
|---|---|
| Filial | "Filial" da seção 1 (`FT_FILIAL`) e as filiais escolhidas na pergunta `MV_PAR03` |
| Regra | "Regra do Tributo" (`F2B_REGRA`) e "Descrição da Regra" (`F2B_DESC`) |
| Entrada/saída | "Operação NF" da seção 1 |
| Tributo | Pergunta `MV_PAR04`; o tributo não é coluna |
| Escrituração | Colunas "Tributado", "Isento", "Outros", "Diferido" e "Majorado": o valor deve cair na coluna prevista pela regra de escrituração da linha. O código da regra de escrituração e o CST não são impressos |
| CFOP | Não aparece; ver [[fisr160]] |
| Regra de cálculo | Não aparece; ver [[fisr160]] |
| Regra financeira | Não aparece |
| Perfis de origem/destino, participante, operação e produto | Não aparecem |

## Pontos de atenção

- O período filtra `FT_ENTRADA`, mas a coluna "Data" imprime `FT_EMISSAO`. [código]
- O relatório não verifica se a tabela `CJ3` existe no dicionário antes de consultar. [código] No [[fisa170]], o cadastro de regra de escrituração só é aberto depois de testar a existência da tabela `CJ2`, o que indica que as tabelas de escrituração dependem de atualização de dicionário. [inferência: teste `AliasIndic("CJ2")` em `FISA170.PRW :: FSA170FUNC`, linha ~747]
- A classe `TaxOperandIntegrator` associa à `CJ3` outras propriedades de escrituração, como CST, valor não tributado, percentuais de redução e de diferimento, base e alíquota originais. [código] Nada disso sai no relatório, que imprime só os cinco valores listados. [código]
- A regra é ligada por `F2B_ID = F2D_IDCAD`, sem filtro por `F2B_ALTERA`. [código] O relatório mostra, portanto, o registro de regra gravado no cálculo do item. [inferência: a junção é pelo identificador do registro, não pelo código da regra]
- O filtro de exclusão olha só `CJ3_DTEXCL`; `F2D_DTEXCL` não é testado. [código]
- No sintético, os itens de um mesmo documento são somados em uma linha por regra. [código] Para localizar o item que levou o valor a uma coluna inesperada é preciso o analítico. [inferência: só o analítico agrupa por `FT_ITEM`]
- O total existe só por regra e operação dentro de cada filial; não há total por tributo nem geral. [código]
- Basta posicionar no nó `082` da árvore do [[fisa170]] para a execução começar. [código]

## A validar

- Texto que aparece na árvore para o nó `082` (constante `STR0078`), já que os dois comentários do `FISA170.PRW` se contradizem.
- Textos e opções das perguntas do grupo `FISR160A` no `SX1`, em especial os valores possíveis de `MV_PAR03` e `MV_PAR05`.
- Conteúdo de `CJ3_TRIB`. Ele entra na ordenação e no agrupamento, mas a quebra usa `F2B_REGRA`; se `CJ3_TRIB` não guardar o código da regra, a mesma regra pode sair em mais de um bloco, cada um com seu total parcial.
- O que acontece ao executar o relatório em ambiente sem a tabela `CJ3` no dicionário.
- Significado exato de cada coluna de valor (em especial "Outros" e "Majorado") na regra de escrituração; o fonte traz só o título.
- Se existe item de menu próprio para `FISR160A` fora da árvore do [[fisa170]].
- Em nota de beneficiamento (`FT_TIPO` = `B`), se a razão social e o CGC impressos por `FSR160CF` correspondem ao participante real do documento (mesma dúvida registrada em [[fisr160]]).

## Fontes

- `Livros Fiscais/Configurador de Tributos/Relatorios/FISR160A.PRW` :: `FISR160A` (linha ~18), `ReportDef` (linha ~57), `ReportPrint` (linha ~191), `ChkPerg` (linha ~298).
- `Livros Fiscais/Configurador de Tributos/Relatorios/FISR160.PRW` :: `FSR160OpNf` (linha ~292), `FSR160CF` (linha ~357), funções usadas pelas colunas "Operação NF", "Razão Social" e "CGC".
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW` :: `x174Rotinas` (linha ~280), `MontaTree` (linha ~457), `FChgTree` (linha ~509), `FSA170FUNC` (linhas ~747 e ~840).
- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW` :: `x173GetFil` (linha ~537).
- `Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.taxconfigurator.taxoperandintegrator.class.tlpp` :: `ChargePropertyTax` (linhas ~264 a ~281), mapa de propriedades de escrituração associadas à `CJ3`.

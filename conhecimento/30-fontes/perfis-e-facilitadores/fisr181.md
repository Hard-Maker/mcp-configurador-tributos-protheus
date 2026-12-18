---
titulo: "FISR181 — Relatório de conferência do estorno de crédito de ICMS"
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR181.prw :: FISR181 (linha ~21)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR181.prw :: ReportDef (linha ~43)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR181.prw :: ReportPrint (linha ~229)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR181.prw :: FISR181FIL (linha ~348)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: MontaTree (linha ~458)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: FSA170FUNC (linha ~847)"
tags: [relatorio, estorno, icms, CJM, CDA, conferencia]
---

# FISR181 — Relatório de conferência do estorno de crédito de ICMS

## Para que serve

Lista, por nota fiscal de saída, o ICMS a estornar calculado a partir da última entrada do produto. [código]

O cabeçalho do fonte descreve os dois casos cobertos: [código]

- produtos com estrutura (tabela `SG1`) cujas regras usam o operando `VLR_ICMS_ULT_AQUI_ESTRUTURA`;
- produtos de revenda cujas regras usam os operandos `QUANTIDADE_ULT_AQUI`, `ICMS_ULT_AQUI`, `BASE_ICMS_ULT_AQUI` e `ALQ_ICMS_ULT_AQUI`.

É relatório de conferência: só lê dados já gravados em `CJM`; não calcula nem grava nada. [código]

O que são os operandos de "última aquisição" e como entram na fórmula está fora desta pasta; ver [[fisa160]]. [código]

## Como acessar

- Função `FISR181()`, sem parâmetros. [código]
- No Configurador de Tributos ([[fisa170]]), é o nó `083` da árvore, com o rótulo "Relatório de Conferência Estorno ICMS". [código]
- Abre o grupo de perguntas `FISR181`; confirmado, mostra a tela padrão de impressão. [código]
- O título do relatório é "Relatorio de Conferência Estorno de Credito ICMS"; a impressão é em paisagem. [código]

## Tabelas e campos

| Tabela | Campo | Significado no relatório |
| --- | --- | --- |
| `CJM` | `CJM_FILIAL`, `CJM_PERIOD` | Filial e período (ano/mês). [código] |
| `CJM` | `CJM_DOCSAI`, `CJM_SERSAI`, `CJM_DTSAI` | Nota fiscal de saída, série e data de emissão. [código] |
| `CJM` | `CJM_CLIFOR`, `CJM_LOJA` | Cliente e loja da saída. [código] |
| `CJM` | `CJM_PRDFIM`, `CJM_ITEFIM`, `CJM_QTDSAI` | Produto vendido, item da nota e quantidade. [código] |
| `CJM` | `CJM_DOCORI`, `CJM_SERORI`, `CJM_DTORIG`, `CJM_LOTORI` | Nota da última entrada, série, data de entrada e lote. [código] |
| `CJM` | `CJM_FORNEC`, `CJM_LOJAEN` | Fornecedor e loja da última entrada. [código] |
| `CJM` | `CJM_PRDORI` | Produto da última entrada. [código] |
| `CJM` | `CJM_PRDINT`, `CJM_PRCOMP` | Produto intermediário e componente da estrutura. [código] |
| `CJM` | `CJM_UM` | Unidade de medida. [código] |
| `CJM` | `CJM_ICMUNT`, `CJM_QTESTR`, `CJM_ICMEST` | ICMS unitário, quantidade a estornar e valor do ICMS estornado. [código] |
| `CDA` | `CDA_CODLAN` | Código de lançamento ligado à nota de saída; quando não há, o relatório mostra "SEM LCTO". [código] |
| `SB1` | `B1_DESC` | Descrição do produto vendido. [código] |

`SA1`, `SA2` e `SB1` ficam posicionadas para que o usuário acrescente colunas dessas tabelas na personalização do relatório. [código]

## Regras e validações

### Perguntas (grupo `FISR181`)

| Ordem | Conteúdo | Efeito |
| --- | --- | --- |
| 1 e 2 | Data de / até | Filtra pela data de emissão da saída (`CJM_DTSAI`). [código] |
| 3 e 4 | Documento e série iniciais | Limite inferior de `CJM_DOCSAI` e `CJM_SERSAI`. [código] |
| 5 e 6 | Documento e série finais | Limite superior de `CJM_DOCSAI` e `CJM_SERSAI`. [código] |
| 7 | Seleciona filiais | Verdadeiro abre a seleção de filiais; falso usa a filial corrente. [código] |
| 8 | Opção | `1` só linhas com componente (`CJM_PRCOMP` preenchido); `2` só linhas sem componente; outro valor traz as duas. [código] |
| 9 | Ordem | `1` por nota de saída, `2` por produto, `3` por nota de entrada. [código] |
| 10 e 11 | Produto de / até | Faixa de `CJM_PRDFIM`. [código] |

Os textos das perguntas ficam no dicionário, não no fonte. [código]

### Montagem

- A ordem escolhida muda o agrupamento e a quebra: por nota de saída + item, por produto vendido, ou por nota de entrada + fornecedor. Em todas há o total "Valor total do Estorno" (soma de `CJM_ICMEST`). [código]
- Com a opção `2`, as colunas de estrutura (quantidade de estorno, produto intermediário, componente e, na ordem 1, produto da última entrada) não são impressas. [código]
- O relatório é emitido filial a filial; em cada uma, lê `CJM` da filial. [código]
- Sem filial selecionada, mostra "Nenhuma filial foi selecionada, o processamento não será realizado.". [código]

## Valores de domínio

| Item | Valor | Significado |
| --- | --- | --- |
| Opção (pergunta 8) | `1` | Produtos com estrutura. [inferência] (o filtro exige componente preenchido) |
| Opção (pergunta 8) | `2` | Produtos de revenda, sem estrutura. [inferência] (o filtro exige componente vazio) |
| Ordem (pergunta 9) | `1`, `2`, `3` | Nota de saída, produto, nota de entrada. [código] |
| `CDA_CODLAN` exibido | `SEM LCTO` | Não há lançamento em `CDA` para a nota de saída. [código] |

## Relação com a planilha modelo

Sem relação direta com as colunas de perfil. Serve para conferir o resultado de regras de estorno de crédito de ICMS depois de cadastradas e movimentadas. [código]

## Pontos de atenção

- O vínculo com `CDA` é feito só por número e série da nota de saída. [código] Notas de clientes diferentes com mesmo número e série, ou notas com mais de um lançamento, podem repetir linhas. [inferência] (a junção não usa cliente, loja nem item)
- O relatório depende de `CJM` estar gravada; ele não reprocessa o estorno. [código]

## A validar

- Qual rotina grava `CJM` e em que momento (apuração ou emissão da nota); está fora desta pasta.
- Textos e valores padrão das perguntas `FISR181` no dicionário.
- Significado exato de `CJM_PRDINT` e `CJM_PRCOMP` na explosão da estrutura.

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR181.prw :: FISR181 (linha ~21)
- Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR181.prw :: ReportDef (linha ~43)
- Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR181.prw :: ReportPrint (linha ~229)
- Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR181.prw :: FISR181FIL (linha ~348)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: MontaTree (linha ~458)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: FSA170FUNC (linha ~847)

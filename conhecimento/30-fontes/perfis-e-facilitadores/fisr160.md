---
titulo: FISR160 — Relatório dos tributos genéricos por documento fiscal
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR160.PRW :: FISR160 (linha ~18)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR160.PRW :: ReportDef (linha ~68)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR160.PRW :: ReportPrint (linha ~186)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR160.PRW :: ChkPerg (linha ~265)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR160.PRW :: FSR160OpNf (linha ~292)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR160.PRW :: FSR160CF (linha ~357)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: MontaTree (linha ~456)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: FChgTree (linha ~509)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: FSA170FUNC (linha ~833)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW :: x173GetFil (linha ~537)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175Query (linha ~190)"
tags: [configurador-tributos, relatorio, conferencia, tributo-generico, documento-fiscal]
---

# FISR160 — Relatório dos tributos genéricos por documento fiscal

## Para que serve

Lista, item a item, os documentos fiscais que têm tributo do Configurador calculado, agrupados por regra tributária e por tipo de operação da nota, com base de cálculo, alíquota e valor de cada item. [código]

O cabeçalho do fonte o descreve como relatório de simples conferência: entra todo documento com tributo genérico calculado, sem considerar se o tributo foi recolhido antes ou retido na fonte. [código]

Na conferência de uma parametrização, ele responde à pergunta "em quais documentos a regra X foi aplicada, e com que base, alíquota e valor". [inferência: é o que a quebra por regra e as colunas da seção de itens permitem ver]

Ele mostra o resultado do cálculo, não o cadastro. A consulta não lê os perfis (`F20` e tabelas de itens) nem as regras de base, alíquota, escrituração ou financeira ligadas à regra; da `F2B` saem apenas filial, código, descrição e tributo. [código]

## Como acessar

- Função `FISR160()`, construída com TReport (`TReport`, `TRSection`, `TRCell`, `TRBreak`, `TRFunction`). [código]
- No [[fisa170]], pasta da árvore rotulada pela constante `STR0070` (comentário no fonte: "Relatórios"), nó de identificador `081`, rotulado pela constante `STR0042` (comentário: "Relatório dos Tributos Genéricos por Documento Fiscal"). [código]
- A mudança de nó na árvore executa `FChgTree`, que chama `FSA170FUNC`; para o nó `081` essa função chama `FISR160()` diretamente e devolve fonte e alias vazios, de modo que nenhum browse é montado no painel da direita. [código]
- Em todos os fontes de `Livros Fiscais/`, a única chamada a `FISR160()` é essa do `FISA170.PRW`. [código]
- Sequência da execução: (1) quando não é execução sem interface e a função `DlgRelVer` existe no repositório, ela é chamada com o nome da rotina, o texto "Relatorio Lancamentos fiscais" e um endereço do TDN; (2) abre o grupo de perguntas `FISR160`; (3) valida as datas em `ChkPerg`; (4) abre a tela de impressão do TReport. [código]
- A impressão é em paisagem e a página de parâmetros fica oculta. [código]

## Tabelas e campos

### Tabelas lidas

| Alias | Papel na consulta | Campos usados | Origem |
|---|---|---|---|
| `F2D` | Tabela base: tributo calculado por item de documento | `F2D_FILIAL`, `F2D_IDREL`, `F2D_IDCAD`, `F2D_TRIB`, `F2D_BASE`, `F2D_BASQTD`, `F2D_ALIQ`, `F2D_VALOR` | [código] para os campos; [inferência] para o papel, deduzido do cabeçalho do fonte e das colunas de base, alíquota e valor |
| `SFT` | Item do livro fiscal, ligado por `FT_IDTRIB = F2D_IDREL` | `FT_FILIAL`, `FT_IDTRIB`, `FT_ENTRADA`, `FT_DTCANC`, `FT_NFISCAL`, `FT_SERIE`, `FT_CLIEFOR`, `FT_LOJA`, `FT_EMISSAO`, `FT_ITEM`, `FT_CFOP`, `FT_TIPOMOV`, `FT_TIPO`, `FT_PRODUTO` | [código] |
| `SB1` | Produto do item, ligado por `B1_COD = FT_PRODUTO` | `B1_UM` | [código] |
| `F2B` | Regra tributária ([[fisa160]]), ligada por `F2B_ID = F2D_IDCAD` | `F2B_FILIAL`, `F2B_REGRA`, `F2B_DESC`, `F2B_TRIB` | [código] |
| `F2E` | Cadastro de tributos; só entra na consulta quando a pergunta de tributo está preenchida | `F2E_TRIB` | [código] |
| `SA1` e `SA2` | Cliente e fornecedor, para razão social e CGC | `A1_NOME`, `A1_CGC`, `A1_PESSOA`, `A2_NOME`, `A2_CGC`, `A2_TIPO` | [código] |
| `SM0` | Filiais a processar | `M0_CODIGO`, `M0_CODFIL`, `M0_CGC` | [código] |

### Seções e colunas

Os títulos das colunas vêm de constantes `STRnnnn` do arquivo `FISR160.CH`, que não está disponível. Os textos entre aspas abaixo são os que aparecem no comentário ao lado de cada constante no fonte. [código]

**Seção 1**, título `STR0003` ("Regra de Cálculo"): uma linha por combinação de regra, tipo de movimento e tipo de nota. [código]

| Título (comentário) | Campo | Observação |
|---|---|---|
| "Filial" | `F2B_FILIAL` | |
| "Operação NF" | `FT_TIPOMOV` | O valor impresso é o texto devolvido por `FSR160OpNf` (ver Valores de domínio) |
| "Regra do Tributo" | `F2B_REGRA` | |
| "Descrição da Regra" | `F2B_DESC` | |

**Seção 2**, título `STR0037` ("Tributos por Documentos Fiscais"): uma linha por item de documento. [código]

| Título (comentário) | Campo | Observação |
|---|---|---|
| "Número NF" | `FT_NFISCAL` | |
| "Série NF" | `FT_SERIE` | |
| "Cod. Participante" | `FT_CLIEFOR` | |
| "Loja Participante" | `FT_LOJA` | |
| "Razão Social" | calculado | `A1_NOME` ou `A2_NOME`, escolhido por `FSR160CF` |
| "CGC" | calculado | `A1_CGC` ou `A2_CGC`, com máscara de CPF ou CNPJ, por `FSR160CF` |
| "Data" | `FT_EMISSAO` | |
| "Item NF" | `FT_ITEM` | |
| "CFOP" | `FT_CFOP` | |
| "Unidade de Medida" | `B1_UM` | |
| "Base de Cálculo - Quantidade" | `F2D_BASQTD` | |
| "Base Cálculo Tributo" | `F2D_BASE` | |
| "Alíquota Tributo" | `F2D_ALIQ` | |
| "Valor Tributo" | `F2D_VALOR` | |

### Quebra, total e ordenação

- Quebra pela chave `F2B_FILIAL + F2B_REGRA + FT_TIPOMOV + FT_TIPO`, com o texto das constantes `STR0018` e `STR0017` ("Total da Regra por Operação NF"). [código]
- Único totalizador: soma de `F2D_VALOR` na quebra, com título `STR0019` ("Valor "). Os indicadores de total por seção, por página e geral estão desligados, portanto não há total geral do relatório. [código]
- A seção 1 está configurada com quebra de página. [código]
- Ordenação da consulta: `F2D_FILIAL`, `F2D_TRIB`, `FT_TIPOMOV`, `FT_TIPO`, `FT_EMISSAO`, `FT_NFISCAL`, `FT_ITEM`. [código]
- Título do relatório: concatenação de `STR0002`, do conteúdo de `MV_PAR04` e de `STR0001`; os comentários ao lado trazem os textos " por Documento Fiscal" e "Listagem do Tributo ". [código] A leitura esperada é "Listagem do Tributo <código> por Documento Fiscal". [inferência: ordem da concatenação e sentido dos dois textos]

## Regras e validações

### Perguntas (grupo `FISR160` do `SX1`)

| Pergunta | Uso no fonte | Origem |
|---|---|---|
| `MV_PAR01` | Data inicial. Obrigatória; se vazia, a mensagem é a da constante `STR0020` ("Obrigatório informar data inicial") e o relatório não é gerado | [código] |
| `MV_PAR02` | Data final. Obrigatória (`STR0021`, "Obrigatório informar data final") e não pode ser menor que a inicial (`STR0023`, "Data final não poderá ser inferior a data inicial") | [código] |
| `MV_PAR03` | Seleção de filiais. Quando vale 1, `x173GetFil` abre a tela de seleção de filiais (`MatFilCalc`); com qualquer outro valor, processa só a filial logada | [código] |
| `MV_PAR04` | Código do tributo. Preenchido, restringe a consulta a `F2E_TRIB` igual ao valor informado (comparação exata) e entra no título; vazio, lista as regras de todos os tributos | [código] |

Os textos das perguntas ficam no dicionário `SX1` e não estão no fonte. [código]

### Filtros e junções

- Período: `FT_ENTRADA` entre a data inicial e a data final. [código]
- Documentos cancelados ficam de fora: exige `FT_DTCANC` vazio. [código]
- Filial: a consulta roda uma vez para cada filial selecionada, trocando a filial corrente, e filtra `F2D_FILIAL`, `FT_FILIAL`, `B1_FILIAL`, `F2B_FILIAL` e `F2E_FILIAL` pelo retorno de `xFilial` de cada tabela na filial da vez. [código]
- Só são consideradas filiais da empresa corrente, casadas por código e CGC. Se a tela de seleção voltar sem filial marcada, `x173GetFil` avisa que o processamento não será realizado e nada é listado. [código]
- Registros excluídos logicamente (`D_E_L_E_T_`) são ignorados em `F2D`, `SFT`, `SB1`, `F2B` e `F2E`. [código]
- Todas as junções são internas: o item só aparece se existir o registro correspondente em `SFT`, `SB1` e `F2B` (e em `F2E`, quando o tributo é informado). [código]
- Não há filtro por regra, CFOP, participante, produto, vigência ou situação da regra. [código]

## Valores de domínio

Texto da coluna "Operação NF", montado por `FSR160OpNf` a partir de `FT_TIPOMOV` e `FT_TIPO` (textos conforme os comentários das constantes `STR0024` a `STR0036`): [código]

| `FT_TIPO` | `FT_TIPOMOV` = `E` | `FT_TIPOMOV` = `S` |
|---|---|---|
| vazio | "Entrada Normal" | "Saída Normal" |
| `S` | "Serviço Tomado" | "Serviço Prestado" |
| `D` | "Devolução de Venda" | "Devolução de Compra" |
| `L` | "Entrada - " + "Nota em Lote" | "Saída - " + "Nota em Lote" |
| `B` | "Entrada - " + "Beneficiamento" | "Saída - " + "Beneficiamento" |
| `P` | "Entrada - " + "Compl. IPI" | "Saída - " + "Compl. IPI" |
| `I` | "Entrada - " + "Compl. ICMS" | "Saída - " + "Compl. ICMS" |
| `C` | "Entrada - " + "Complemento" | "Saída - " + "Complemento" |
| outro | "Entrada - " + o próprio código | "Saída - " + o próprio código |

Cadastro usado para "Razão Social" e "CGC" em `FSR160CF`: [código]

- Fornecedor (`SA2`): entrada com `FT_TIPO` vazio, `S`, `L`, `B`, `P`, `I` ou `C`; e saída com `FT_TIPO` = `D`.
- Cliente (`SA1`): saída com `FT_TIPO` vazio, `S`, `L`, `B`, `P`, `I` ou `C`; e entrada com `FT_TIPO` = `D`.
- Máscara de CPF quando `A2_TIPO` ou `A1_PESSOA` é `F`; nos demais casos, máscara de CNPJ.

## Relação com a planilha modelo

Nenhuma coluna da planilha alimenta este relatório; ele só lê tabelas e serve para conferir o efeito das linhas já cadastradas. [código]

A correspondência abaixo foi deduzida da descrição da planilha (uma linha por regra, com filial, regra, entrada/saída, CFOP, tributo, regra de cálculo, regra financeira, escrituração e quatro perfis) e das colunas do relatório. [inferência]

| Coluna da planilha | Onde conferir no relatório |
|---|---|
| Filial | "Filial" da seção 1 (`F2B_FILIAL`) e as filiais escolhidas na pergunta `MV_PAR03` |
| Regra | "Regra do Tributo" (`F2B_REGRA`) e "Descrição da Regra" (`F2B_DESC`) |
| Entrada/saída | "Operação NF" da seção 1 |
| CFOP | "CFOP" de cada item (`FT_CFOP`): os CFOPs listados sob a regra devem ser os previstos para ela |
| Tributo | Pergunta `MV_PAR04` e título do relatório; o tributo não é coluna |
| Regra de cálculo | Só o resultado: `F2D_BASQTD`, `F2D_BASE`, `F2D_ALIQ` e `F2D_VALOR` de cada item; o código das regras de base e de alíquota não é impresso |
| Regra financeira | Não aparece |
| Escrituração | Não aparece; ver [[fisr160a]] |
| Perfis de origem/destino, participante, operação e produto | Não aparecem. O enquadramento é conferido de forma indireta: o documento que deveria se enquadrar tem de estar listado sob a regra, e o que não deveria não pode estar |

Roteiro de conferência: informar o período dos documentos de teste e o tributo; localizar o bloco da regra e da operação; conferir CFOP, base, alíquota e valor de cada item; usar o total da quebra para comparar com o valor esperado da regra no período. [inferência: uso direto das colunas e da quebra descritas acima]

## Pontos de atenção

- O período filtra `FT_ENTRADA`, mas a coluna "Data" imprime `FT_EMISSAO`; um documento pode aparecer com data fora do intervalo informado. [código]
- O relatório não filtra `F2D_DTEXCL`. A consulta da apuração (`FISA175.PRW :: x175Query`, linha ~202) exige `F2D_DTEXCL` vazio. [código] Por isso o relatório pode listar registros que a apuração desconsidera. [inferência: diferença entre os dois filtros]
- A regra é ligada por `F2B_ID = F2D_IDCAD`, sem filtro por `F2B_ALTERA`; a apuração liga por `F2B_REGRA = F2D_TRIB` e, quando o campo existe, exclui `F2B_ALTERA` igual a `1`. [código] O relatório mostra, portanto, o registro de regra gravado no cálculo do item, e os totais podem não coincidir com os da apuração. [inferência: diferença entre as duas junções]
- Item cujo produto não é encontrado na `SB1` da filial some do relatório, porque a junção é interna. [código]
- A ordenação usa `F2D_TRIB` e a quebra usa `F2B_REGRA`. [código] Na apuração, `F2D_TRIB` é comparado com `F2B_REGRA`, o que indica que o campo guarda o código da regra e que ordenação e quebra andam juntas. [inferência: junção `F2B_REGRA = F2D_TRIB` em `FISA175.PRW :: x175Query`, linha ~197]
- O total existe só por regra e operação dentro de cada filial; não há total por tributo, por filial nem geral. [código]
- O tributo não é coluna. Com `MV_PAR04` vazio, regras de tributos diferentes saem no mesmo relatório, identificadas apenas pelo código da regra. [código]
- Basta posicionar no nó `081` da árvore do [[fisa170]] para a execução começar. [código]

## A validar

- Textos e opções das perguntas do grupo `FISR160` no `SX1`, em especial os valores possíveis de `MV_PAR03` além de 1.
- O que a função `DlgRelVer` exibe antes das perguntas; ela não está definida neste fonte.
- Se existe item de menu próprio para `FISR160` fora da árvore do [[fisa170]]; os arquivos de menu não fazem parte dos fontes lidos.
- Em nota de beneficiamento (`FT_TIPO` = `B`), `FSR160CF` busca fornecedor na entrada e cliente na saída; confirmar se a razão social e o CGC impressos correspondem ao participante real desses documentos.
- Se `F2D_TRIB` sempre coincide com o `F2B_REGRA` do registro apontado por `F2D_IDCAD`; se não coincidir, a mesma regra pode sair em mais de um bloco, cada um com seu total parcial.
- Em que situações há `F2D` com `F2D_DTEXCL` preenchido para documento não cancelado, e se esses registros de fato aparecem no relatório.
- Texto exato do título e das colunas na tela, já que o `FISR160.CH` não foi lido.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Relatorios/FISR160.PRW` :: `FISR160` (linha ~18), `ReportDef` (linha ~68), `ReportPrint` (linha ~186), `ChkPerg` (linha ~265), `FSR160OpNf` (linha ~292), `FSR160CF` (linha ~357).
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW` :: `MontaTree` (linha ~456), `FChgTree` (linha ~509), `FBrowseMon` (linha ~535), `FSA170FUNC` (linha ~833).
- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW` :: `x173GetFil` (linha ~537).
- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW` :: `x175Query` (linhas ~190 a ~207), usada apenas para comparar os filtros do relatório com os da apuração.
- Endereço citado no próprio fonte (`FISR160`, linha ~25) e não consultado nesta revisão: https://tdn.totvs.com/pages/viewpage.action?pageId=821580859

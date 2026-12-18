---
titulo: FISR161 — Relatório de conferência de apuração
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR161.PRW :: FISR161 (linha ~12)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR161.PRW :: ReportDef (linha ~66)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/FISR161.PRW :: ReportPrint (linha ~169)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW :: MenuDef (linha ~65)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: MontaTree (linha ~447)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: FSA170FUNC (linha ~818)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175Processa (linha ~96)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175Query (linha ~190)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175RegrAp (linha ~355)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175ResApu (linha ~436)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175GrvF2J (linha ~647)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175GrvF2K (linha ~696)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA174.PRW :: x174Ajuste (linha ~551)"
tags: [configurador-tributos, relatorio, conferencia, apuracao]
---

# FISR161 — Relatório de conferência de apuração

## Para que serve

Imprime o conteúdo de uma apuração de tributo do Configurador já processada: débitos e créditos por regra tributária, ajustes, saldos credores e o resumo com os totais. [código]

Trabalha sobre uma única apuração, a que estiver posicionada no browse da rotina de apuração ([[fisa173]]). [código]

Na conferência de uma parametrização, ele mostra quais regras entraram na apuração do tributo, se cada uma entrou como débito ou como crédito e com que valor. [inferência: a seção 1 lista regra, tipo de movimento e valores gravados pela apuração]

Ele não mostra documentos, itens, CFOP, base ou alíquota, nem perfis ou qualquer outro dado do cadastro da regra além de código e descrição. [código] Para chegar ao documento, ver [[fisr160]].

## Como acessar

- Função `FISR161()`, construída com TReport. [código]
- É uma opção do menu da rotina `FISA173` ([[fisa173]]), com título na constante `STR0041` (comentário no fonte: "Relatório de Conferência de Apuração"). A opção só é incluída quando a função `FISR161` existe no repositório. [código]
- A `FISA173` é o nó `063` da árvore do [[fisa170]], rotulado pela constante `STR0018` (comentário: "Apuração dos Tributos Genéricos"), com browse sobre a tabela `F2H`. [código]
- O relatório não tem nó próprio na pasta "Relatórios" da árvore; o `FISR161.PRW` aparece no `FISA170.PRW` apenas na lista de fontes exibida pelo botão de relação de rotinas (`x174Rotinas`, linha ~279). [código]
- Em todos os fontes de `Livros Fiscais/`, a única chamada a `FISR161()` é a do menu da `FISA173`. [código]
- Não há grupo de perguntas: o TReport é criado sem grupo do `SX1`. [código]
- Se a `F2H` não estiver posicionada em um registro, a rotina mostra a mensagem da constante `STR0001` ("Nenhuma apuração foi selecionada. O relatório não será gerado.") e encerra. [código]
- A impressão é em paisagem e a página de parâmetros fica oculta. [código]

## Tabelas e campos

### Tabelas lidas

| Alias | Papel no relatório | Campos usados | Origem |
|---|---|---|---|
| `F2H` | Cabeçalho da apuração (tributo e período); o registro posicionado define o que será impresso | `F2H_ID`, `F2H_TRIB`, `F2H_DTINI`, `F2H_DTFIN` | [código] |
| `F2J` | Apuração por regra de tributo e tipo de movimento | `F2J_FILIAL`, `F2J_IDAPUR`, `F2J_RTRIB`, `F2J_TIPO`, `F2J_VLTRIB`, `F2J_VLDEV` | [código]; a descrição do papel vem do comentário em `FISA175.PRW :: x175Processa` (linha ~153) |
| `F2B` | Regra tributária ([[fisa160]]), ligada por `F2B_ID = F2J_RTRIB` | `F2B_FILIAL`, `F2B_REGRA`, `F2B_DESC` | [código] |
| `F2K` | Resumo da apuração por tributo | `F2K_FILIAL`, `F2K_IDAPUR`, `F2K_ID` e os doze campos de valor listados na seção 4 | [código]; a descrição do papel vem do comentário em `FISA175.PRW :: x175Processa` (linha ~154) |
| `F2M` | Ajustes da apuração, ligados ao resumo por `F2M_IDRAPU = F2K_ID` | `F2M_FILIAL`, `F2M_IDRAPU`, `F2M_TPAJUS`, `F2M_DESCRI`, `F2M_VALOR` | [código] |
| `F2I` | Saldos da apuração | `F2I_FILIAL`, `F2I_IDAPUR`, `F2I_TPSLD`, `F2I_DTORI`, `F2I_SLDINI`, `F2I_SLDUTI`, `F2I_SLDFIN` | [código] |

### Seções e colunas

Os títulos vêm de constantes `STRnnnn` do arquivo `FISR161.CH`, que não está disponível. Os textos entre aspas são os que aparecem no comentário ao lado de cada constante no fonte. [código]

**Seção 1**, título `STR0005` ("Débitos e Créditos"). [código]

- Cabeçalho do grupo: `F2J_TIPO` ("Tipo de Movimento").
- Linhas: `F2B_REGRA` ("Regra"), `F2B_DESC` ("Descrição"), `F2J_VLTRIB` ("Valor Tributado"), `F2J_VLDEV` ("Devoluções/Estornos").
- Quebra por `F2J_TIPO`, com texto `STR0011` ("Totais") e soma de `F2J_VLTRIB` e de `F2J_VLDEV`.
- Ordenação: `F2J_TIPO`, `F2B_REGRA`.

**Seção 2**, título `STR0012` ("Ajustes"). [código]

- Cabeçalho do grupo: `F2M_TPAJUS` ("Tipo de Ajuste").
- Linhas: `F2M_DESCRI` ("Descrição"), `F2M_VALOR` ("Valor").
- Quebra por `F2M_TPAJUS`, com texto `STR0015` ("Total") e soma de `F2M_VALOR`.
- Ordenação: `F2M_TPAJUS`, `F2M_DESCRI`.

**Seção 3**, título `STR0016` ("Saldos"). [código]

- Cabeçalho do grupo: `F2I_TPSLD` ("Tipo de Saldo").
- Linhas: `F2I_DTORI` ("Data de Origem"), `F2I_SLDINI` ("Saldo Inicial"), `F2I_SLDUTI` ("Saldo Utilizado"), `F2I_SLDFIN` ("Saldo Final").
- Quebra por `F2I_TPSLD`, com texto `STR0015` ("Total") e soma apenas de `F2I_SLDFIN`.
- Ordenação: `F2I_DTORI`.

**Seção 4**, título `STR0022` ("Resumo"), precedida do texto da constante `STR0023` ("Resumo de Apuração"). Tem duas colunas, "Descrição" e "Valor", e doze linhas fixas, nesta ordem: [código]

| Linha (comentário da constante) | Campo |
|---|---|
| "Débitos por Saída" | `F2K_OPTRIB` |
| "Estornos de Crédito" | `F2K_ESTCRD` |
| "Ajustes de Débito" | `F2K_AJUDEB` |
| "Total de Débitos" | `F2K_TOTDEB` |
| "Saldo Credor Transportado do Período Anterior" | `F2K_SLDANT` |
| "Saldo Credor do Período Anterior Utilizado" | `F2K_SLDUTI` |
| "Créditos por Entrada" | `F2K_OPCRED` |
| "Estornos de Débito" | `F2K_ESTDEB` |
| "Ajustes de Crédito" | `F2K_AJUCRD` |
| "Total de Créditos" | `F2K_TOTCRD` |
| "Saldo Devedor" | `F2K_SLDDEV` |
| "Saldo Credor a Transportar Para o Próximo Período" | `F2K_SLDATU` |

Outros pontos de formato: [código]

- As quatro seções estão configuradas com quebra de página.
- Os totais das seções 1 a 3 e os valores da seção 4 usam a máscara `@E 999,999,999.99`.
- Título do relatório: concatenação de `STR0004`, do conteúdo de `F2H_TRIB`, de `STR0002`, da data `F2H_DTINI`, de `STR0003` e da data `F2H_DTFIN`; os comentários ao lado trazem " de ", " a " e "Relatório de Conferência de Apuração - ".

A leitura esperada do título é "Relatório de Conferência de Apuração - <tributo> de <data inicial> a <data final>". [inferência: ordem da concatenação e sentido dos três textos]

## Regras e validações

- A apuração impressa é a do registro posicionado na `F2H`; o identificador `F2H_ID` é usado em todas as consultas. [código]
- Seção 1: `F2J_IDAPUR` igual ao identificador da apuração, com junção interna à `F2B`. [código]
- Seção 2: ajustes da `F2M` cujo `F2M_IDRAPU` aponta para um registro da `F2K` da apuração. [código]
- Seção 3: `F2I_IDAPUR` igual ao identificador da apuração e `F2I_TPSLD` igual a `1`; o comentário no fonte diz "Saldos Credores somente". [código]
- Seção 4: registro da `F2K` com `F2K_IDAPUR` igual ao identificador da apuração. A seção só é impressa se a consulta devolver registro, e imprime os valores do primeiro registro devolvido, sem percorrer os demais. [código]
- Filial: todas as consultas filtram pela filial logada, usando o retorno de `xFilial` de cada tabela (`F2J`, `F2B`, `F2M`, `F2K`, `F2I`). [código]
- Registros excluídos logicamente (`D_E_L_E_T_`) são ignorados em todas as tabelas consultadas. [código]
- Não há filtro por situação da apuração (`F2H_STATUS`), por regra ou por tipo de movimento. [código]

## Valores de domínio

| Campo | Código | Significado | Origem |
|---|---|---|---|
| `F2J_TIPO` | `1` | Débito | [código] `FISA175.PRW :: x175RegrAp` (linha ~371) |
| `F2J_TIPO` | `2` | Crédito | [código] `FISA175.PRW :: x175RegrAp` (linha ~373) |
| `F2M_TPAJUS` | `1` | Ajuste somado ao total de ajustes de débito (`F2K_AJUDEB`); a tela de ajustes o descreve como "Débitos" | [código] `FISA175.PRW :: x175ResApu` (linha ~519) e `FISA174.PRW :: x174Ajuste` (linha ~566) |
| `F2M_TPAJUS` | `2` | Ajuste somado ao total de ajustes de crédito (`F2K_AJUCRD`); a tela de ajustes o descreve como "Créditos" | [código] `FISA175.PRW :: x175ResApu` (linha ~522) e `FISA174.PRW :: x174Ajuste` (linha ~563) |
| `F2I_TPSLD` | `1` | Saldo credor | [código] comentário em `FISR161.PRW :: ReportPrint` (linha ~230) |

Como a apuração preenche os valores da seção 1: quando o documento é de devolução (`FT_TIPO` = `D`), o valor do tributo vai para `F2J_VLDEV`; nos demais casos, para `F2J_VLTRIB`. [código]

## Relação com a planilha modelo

Nenhuma coluna da planilha alimenta este relatório; ele só lê tabelas da apuração. [código]

A correspondência abaixo foi deduzida da descrição da planilha (uma linha por regra, com filial, regra, entrada/saída, CFOP, tributo, regra de cálculo, regra financeira, escrituração e quatro perfis) e das colunas do relatório. [inferência]

| Coluna da planilha | Onde conferir no relatório |
|---|---|
| Regra | "Regra" e "Descrição" da seção 1 (`F2B_REGRA`, `F2B_DESC`) |
| Tributo | Título do relatório (`F2H_TRIB`) |
| Entrada/saída | De forma indireta, pelo "Tipo de Movimento" (`F2J_TIPO`, débito ou crédito) em que a regra aparece |
| Filial, CFOP, regra de cálculo, regra financeira, escrituração e perfis | Não aparecem |

Só entram na apuração as regras tributárias com regra de apuração vinculada (`F2B_RAPUR`, ligada à tabela `F2G`) e que a regra de apuração classifique como débito ou crédito. [código] Uma regra da planilha que não tenha regra de apuração não aparece neste relatório, mesmo calculando normalmente. [inferência: junção com `F2G` e teste de tipo vazio em `FISA175.PRW :: x175Query` (linha ~199) e `x175Processa` (linha ~119)]

## Pontos de atenção

- O relatório depende do posicionamento do browse da [[fisa173]]; não há como informar tributo, período ou filial. [código]
- Na seção 1 a regra é ligada por `F2B_ID = F2J_RTRIB`, sem filtro por `F2B_ALTERA`; a consulta equivalente da própria apuração exclui, quando o campo existe, `F2B_ALTERA` igual a `1`. [código]
- A seção 3 lista só saldos credores (`F2I_TPSLD` = `1`) e totaliza só o saldo final. [código]
- A seção 4 imprime um único registro da `F2K`. [código] A gravação do resumo procura um registro da apuração antes de incluir, o que indica um resumo por apuração. [inferência: busca por `F2K_FILIAL + F2K_IDAPUR` em `FISA175.PRW :: x175GrvF2K`, linha ~703]
- Não há total geral juntando débitos e créditos na seção 1; o confronto entre eles está só no resumo da seção 4. [código]
- Cada seção começa em página nova, mesmo quando não tem linhas a imprimir nas anteriores. [inferência: as quatro seções têm quebra de página ativada]

## A validar

- Em apuração que consolida várias filiais, a `F2J` é gravada dentro do laço de filiais (`FISA175.PRW :: x175Processa`, linhas ~96 a ~146) e o relatório filtra `F2J_FILIAL` pela filial logada. Confirmar, conforme o compartilhamento das tabelas, se a seção 1 mostra os débitos e créditos de todas as filiais ou só os da filial logada.
- Como `F2J_TIPO`, `F2M_TPAJUS` e `F2I_TPSLD` são impressos (código ou descrição do campo no dicionário).
- Texto exato do título, das seções e das colunas na tela, já que o `FISR161.CH` não foi lido.
- Se a opção aparece no menu da [[fisa173]] para qualquer situação da apuração (`F2H_STATUS`) e que nível de acesso ela exige; no fonte ela está cadastrada com operação 4.
- Se existe item de menu próprio para `FISR161` fora da [[fisa173]].
- Se pode existir mais de um registro de `F2K` para a mesma apuração; nesse caso a seção 4 mostraria só o primeiro.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Relatorios/FISR161.PRW` :: `FISR161` (linha ~12), `ReportDef` (linha ~66), `ReportPrint` (linha ~169).
- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW` :: `FISA173` (linha ~21), `MenuDef` (linhas ~64 e ~65).
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW` :: `x174Rotinas` (linha ~279), `MontaTree` (linha ~447), `FSA170FUNC` (linha ~818).
- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW` :: `x175Processa` (linhas ~96 a ~160), `x175Query` (linhas ~190 a ~232), `x175RegrAp` (linha ~355), `x175ResApu` (linhas ~436 a ~586), `x175GrvF2J` (linha ~647), `x175GrvF2K` (linha ~696).
- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA174.PRW` :: `x174Ajuste` (linha ~551).

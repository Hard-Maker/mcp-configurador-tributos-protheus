---
titulo: FISA162 — Regra de Alíquota (F28)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: MenuDef (linha ~56)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: ModelDef (linha ~79)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: VldCod (linha ~337)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: C162CBOX (linha ~377)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: ValidModel (linha ~427)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: FSA162Grava (linha ~540)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: GravaF28 (linha ~639)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: RetOperOri (linha ~713)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: Fsa162Form (linha ~751)"
tags: [configurador-tributos, fisa162, aliquota, f28, formula, ncm, pauta]
---

# FISA162 — Regra de Alíquota (F28)

## Para que serve

- Cadastra a regra que define de onde vem a alíquota do tributo: de um imposto legado, de um valor digitado, de uma URF, de uma tabela progressiva, do cadastro por NCM ou de uma fórmula. `[código]`
- Grava a regra na `F28` e a fórmula na `CIN` (tipo `2`, prefixo `A:`). `[código]`
- A regra é usada pela regra tributária no campo `F2B_RALIQ` (ver [[fisa160]]). `[código]`

## Como acessar

- [[fisa170]] → Regras Fiscais → Regras de Cálculo → "Regra de Alíquota" (nó 042), que chama `FISA162()`. `[código]`
- O browse mostra só as versões ativas (`F28_ALTERA == '2'`). `[código]`
- Menu: Visualizar, Incluir, Alterar, Excluir, Copiar e "Histórico de Alterações". `[código]`

## Tabelas e campos

### `F28` — regra de alíquota

| Campo | Significado | Quando fica habilitado |
|-------|-------------|------------------------|
| `F28_CODIGO` | Código da regra | Só na inclusão `[código]` |
| `F28_DESC` | Descrição | Sempre `[código]` |
| `F28_VALORI` | Origem da alíquota | Sempre; ver domínio `[código]` |
| `F28_TPALIQ` | Tipo da alíquota | Origem `04`, `06` ou `07` `[código]` |
| `F28_ALIQ` | Alíquota informada | Origem `04` `[código]` |
| `F28_URF`, `F28_DSURF` | Código e descrição da URF | Origem `05` `[código]` |
| `F28_UFRPER` | Percentual da URF | Origem `05`; valor inicial 100 `[código]` |
| `F28_REDALI` | % Redução de Alíquota | De 0 a 100; só se o campo existir `[código]` |
| `F28_REDADC` | % Redução Adicional de Alíquota | De 0 a 100; só se o campo existir `[código]` |
| `F28_ID` | Identificador único | Chave usada pela `CIN` e pela `F2D` `[código]` |
| `F28_ALTERA`, `F28_DTALT`, `F28_HRALT` | Controle de versão | `2` ativa, `1` histórica `[código]` |
| `F28_CHVMD5` | Hash da regra | Só se o campo existir `[código]` |

### `CIN` — fórmula da alíquota

- Um registro por versão da regra, com `CIN_TREGRA` = `2`, `CIN_IREGRA` = `F28_ID` e código `A:` + `F28_CODIGO`. `[código]`

## Regras e validações

### Código (`VldCod`)

- Bloqueia código que já exista como versão ativa. `[código]`
- Não aceita `*`, `/`, `-`, `+`, `(`, `)` nem espaço no meio do código. `[código]`

### Montagem automática da fórmula (`Fsa162Form`)

| Origem | Fórmula montada |
|--------|-----------------|
| `01`, `02`, `03` | `O:` + operando do imposto legado (`ALQ_ICMS`, `ALQ_CREDPRESU`, `ALQ_ICMSST`) `[código]` |
| `04` com alíquota maior que zero | O próprio número, com vírgula decimal `[código]` |
| `04` com alíquota zero e `F28_TPALIQ` = `1` | `O:ZERO` `[código]` |
| `05` | `U:` + código da URF, multiplicado por `F28_UFRPER` dividido por 100 `[código]` |
| `06` | Fórmula digitada no construtor `[código]` |
| `07` | `I:ALIQ_TAB_PROGRESSIVA` `[código]` |
| `08` | `I:ALIQ_NCM` `[código]` |
| `09` | `I:PAUTA` `[código]` |

Quando `F28_REDALI` é maior que zero, a origem é multiplicada por `I:PERC_REDUCAO_ALIQ`; quando `F28_REDADC` é maior que zero, também por `I:PERC_REDUCAO_ADC`. O conjunto fica entre parênteses. `[código]`

### Ao gravar (`ValidModel`)

- Origem `05` exige `F28_UFRPER` diferente de zero e `F28_URF` preenchido. `[código]`
- Origem `04`, `06` ou `07` exige `F28_TPALIQ`: "Por Favor, Informe o Tipo da Aliquota". `[código]`
- Origem `04` com `F28_ALIQ` igual a zero só é aceita quando `F28_TPALIQ` = `1`; nos demais casos, "Por Favor, Informe o Valor da Aliquota". `[código]`
- Origem `04` com `F28_ALIQ` negativa é bloqueada. `[código]`
- Origem `06`, `08` ou `09` com percentual de redução preenchido e fórmula sem o operando de redução: a rotina zera o percentual sozinha. `[código]`
- Origem `06`, `08` ou `09` com o operando de redução na fórmula e percentual zerado: bloqueia com "Por favor, informe percentual de redução da alíquota" ou "...redução adicional da aliquota". `[código]`
- A sintaxe da fórmula é verificada; erro bloqueia a gravação. `[código]`

### Tipo de alíquota forçado na gravação (`FSA162Grava`)

- Origem `08` (Alíquota do NCM) grava `F28_TPALIQ` = `1`; origem `09` (Pauta do NCM) grava `F28_TPALIQ` = `2`. Isso só ocorre quando o campo `F28_REDALI` existe no ambiente. `[código]`

### Versão

- Toda alteração gera nova versão: o registro atual vira histórico (`F28_ALTERA` = `1`, com data e hora) e um novo registro é incluído com novo `F28_ID`. `[código]`

### Exclusão

- Bloqueada quando o `F28_ID` já consta na `F2D`: "Esta regra já foi utilizada na gravação dos tributos genéricos e não poderá ser excluída!". `[código]`

## Valores de domínio

### `F28_VALORI` — origem da alíquota

| Código | Opção | Operando |
|--------|-------|----------|
| `01` | Alíquota do ICMS | `ALQ_ICMS` |
| `02` | Alíquota do Crédito Presumido | `ALQ_CREDPRESU` |
| `03` | Alíquota do ICMS-ST | `ALQ_ICMSST` |
| `04` | Alíquota Informada Manualmente | número digitado ou `ZERO` |
| `05` | Unidade de Referência Fiscal (URF) | código da URF ([[fisa167]]) |
| `06` | Fórmula Manual | (digitada) |
| `07` | Tabela Progressiva | `ALIQ_TAB_PROGRESSIVA` ([[fisa160a]]) |
| `08` | Alíquota do NCM | `ALIQ_NCM` ([[fisa160b]]) |
| `09` | Pauta do NCM | `PAUTA` ([[fisa160b]]) |

Lista definida em `C162CBOX` e `RetOperOri`. `[código]`

### `F28_TPALIQ` — tipo da alíquota

| Código | Significado |
|--------|-------------|
| `1` | Alíquota em percentual `[código]` |
| `2` | Pauta `[código]` |

Os dois significados foram lidos nos comentários de `ValidModel` e `FSA162Grava`; o texto do combo está no dicionário. `[código]`

## Relação com a planilha modelo

| Conteúdo da coluna ALIQUOTA | Como cadastrar | Origem |
|-----------------------------|----------------|--------|
| Valor fixo (por exemplo 12) | `F28_VALORI` = `04`, `F28_TPALIQ` = `1`, `F28_ALIQ` = valor | `[código]` |
| "ZERO" | `F28_VALORI` = `04`, `F28_TPALIQ` = `1`, `F28_ALIQ` = 0; a fórmula recebe `O:ZERO` | `[código]` |
| "REGRA NCM" | `F28_VALORI` = `08`; a alíquota vem do cadastro por NCM ([[fisa160b]]) | `[inferência]` — o fonte define a opção "Alíquota do NCM" com o índice `ALIQ_NCM`; a ligação com o texto "REGRA NCM" da planilha é dedução pelo nome |

| Coluna da planilha | Campo | Valores aceitos |
|--------------------|-------|-----------------|
| REDUCAO ALQ | `F28_REDALI` (e `F28_REDADC` para a redução adicional) | 0 a 100 `[código]` |
| PAUTA (aba Regras por NCM) | `F28_VALORI` = `09` na regra de alíquota e valor em `CIU_VLPAUT` | `[código]` |

Ver também [[aliquota-ncm-mva-pauta-majoracao]].

## Pontos de atenção

- Alíquota zero só é aceita com tipo percentual (`F28_TPALIQ` = `1`). Pauta zero é bloqueada. `[código]`
- As opções `07`, `08` e `09` ficam fora da carga de operandos primários: entram na fórmula como índices de cálculo (`I:`), não como valores de origem (`O:`). `[código]`
- Alterar uma regra de alíquota troca o `F28_ID`; a regra tributária continua apontando pelo código. `[inferência]` — deduzido de a `F2B` gravar o código em `F2B_RALIQ`.
- Com origem `06`, `08` ou `09`, o percentual de redução é zerado sem aviso se a fórmula não tiver o operando correspondente. `[código]`

## A validar

- Texto exato do combo de `F28_TPALIQ` no dicionário.
- Como o motor converte `F28_REDALI` e `F28_REDADC` nos índices `PERC_REDUCAO_ALIQ` e `PERC_REDUCAO_ADC`. Ver [[fiscompfor]].
- Se as origens `01`, `02` e `03` continuam válidas quando o imposto legado não é calculado pela TES.
- Obrigatoriedade dos campos (dicionário).

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: MenuDef (linha ~56)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: ModelDef (linha ~79)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: VldCod (linha ~337)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: C162CBOX (linha ~377)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: ValidModel (linha ~427)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: FSA162Grava (linha ~540)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: GravaF28 (linha ~639)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: RetOperOri (linha ~713)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: Fsa162Form (linha ~751)

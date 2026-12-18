---
titulo: FISA322 — Cadastro de regra de IPM
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA322.PRW :: FISA322 (linha ~15)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA322.PRW :: ModelDef (linha ~45)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA322.PRW :: ViewDef (linha ~80)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA322.PRW :: VldFisa322 (linha ~152)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA324.PRW :: Fisa324CMU (linha ~1141)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA324.PRW :: Fisa324SIM (linha ~1235)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: nó 047 (linha ~776)"
tags: [configurador-tributos, ipm, sped-fiscal, registro-1400]
---

# FISA322 — Cadastro de regra de IPM

## Para que serve

IPM é o **Índice de Participação dos Municípios**; a apuração feita pelo Configurador alimenta o registro 1400 do SPED Fiscal. `[código]` — cabeçalho de `FISA324Apu` ("Apuração do Índice de Participação dos Municípios (IPM) — Utilizado no 1400 do SPED Fiscal"). O que se apura é o valor adicionado por município. `[inferência]` — o campo de valor da apuração chama-se `CKH_VLRADC` e é levado ao campo VALOR do registro 1400.

No Configurador, esse valor é calculado como um **tributo genérico**: cria-se uma regra de cálculo ([[fisa160]]) cujo valor (`F2D_VALOR`) é o que será apurado, e esta rotina amarra essa regra a uma UF e a um **código de item do IPM** (chamado de código DIPAM no fonte; tabela `CLN`), dizendo a qual município o valor será atribuído. A apuração é feita em [[fisa325]]. `[código]`

## Como acessar

- Árvore do [[fisa170]]: Regras Fiscais → Regra de IPM → **Cadastro de Regra de IPM** (nó `047`, alias `CKD`). O nó só aparece se a tabela `CKD` existir no dicionário e a função `FISA322` estiver compilada. `[código]`
- Função: `FISA322()`, browse MVC com menu padrão. `[código]`

## Tabelas e campos

`CKD` — cabeçalho da regra de IPM ("Cadastro Código e Vigência"): `[código]`

| Campo | Significado |
|---|---|
| `CKD_FILIAL` | Filial |
| `CKD_ID` | Identificador interno; liga as tabelas filhas |
| `CKD_CODREG` | Código da regra de IPM |
| `CKD_DESCR` | Descrição |
| `CKD_VIGINI` | Início de vigência |
| `CKD_VIGFIM` | Fim de vigência (vazio = em aberto) |

`CKE` — "Amarração UFs x Código IPM" (grade, filha de `CKD` por `CKE_ID = CKD_ID`): `[código]`

| Campo | Significado |
|---|---|
| `CKE_UF` | UF |
| `CKE_CODIPM` | Código do item do IPM (DIPAM); a periodicidade vem da tabela `CLN` |
| `CKE_DSCIPM` | Descrição do código |
| `CKE_CONSMU` | "Operação Município": a qual município atribuir o valor (ver Valores de domínio) |
| `CKE_REGCAL` | Código da regra de cálculo do Configurador (`F2B_REGRA`) cujo valor será apurado |
| `CKE_CONVLS` | Gera valor simbólico quando não houver movimento (ver Valores de domínio) |

Linha única por `CKE_UF + CKE_CODIPM + CKE_REGCAL`. `[código]`

`CKF` — "Rateio do Código IPM x Municípios" (grade, filha de `CKE` por `CKF_IDIPM = CKD_ID`, `CKF_UF = CKE_UF`, `CKF_CODIPM = CKE_CODIPM`): `[código]`

| Campo | Significado |
|---|---|
| `CKF_CODMUN` | Código do município (validado na tabela `CC2` para a UF da linha) |
| `CKF_DESCMU` | Nome do município (gatilho a partir de `CC2_MUN`) |
| `CKF_RATEIO` | Percentual de rateio |

Linha única por `CKF_CODMUN`. As duas grades são opcionais. `[código]`

## Regras e validações

Validação do modelo na inclusão e na alteração (`VldFisa322`): `[código]`

1. **Vigência sem sobreposição**: não pode haver outro cadastro `CKD` na filial cuja vigência contenha a data inicial ou a data final informada, nem dois cadastros com vigência final em aberto. Mensagem: "Intervalo de vigência já informada em outro cadastro." A verificação é feita contra todos os registros da filial, qualquer que seja o código.
2. **Rateio de 100%**: para as linhas com `CKE_CONSMU = 5` (rateio), a soma de `CKF_RATEIO` dos municípios da chave UF + código IPM deve ser exatamente 100.
3. **Mesma operação por chave**: se uma chave UF + código IPM usa rateio em uma linha, todas as linhas da mesma chave (outras regras de cálculo) também devem usar rateio.

Validação de campo: `CKF_CODMUN` deve existir em `CC2` para a UF da linha `CKE` (`Fisa322Mun`). `[código]`

## Valores de domínio

`CKE_CONSMU` — conforme o comentário e o tratamento de `Fisa324CMU`: `[código]`

| Valor | Significado | De onde sai o município na apuração |
|---|---|---|
| `1` | Município de origem | Saída: `F2_UFORIG`/`F2_CMUNOR`; entrada: `F1_UFORITR`/`F1_MUORITR`; com integração TMS e saída, região de origem do documento de transporte (`DT6_CDRORI`) |
| `2` | Município de destino | Saída: `F2_UFDEST`/`F2_CMUNDE`; entrada: `F1_UFDESTR`/`F1_MUDESTR`; com TMS e saída, região de cálculo (`DT6_CDRCAL`) |
| `3` | Município do participante | Município do cadastro do cliente ou do fornecedor da nota (`A1_COD_MUN`/`A2_COD_MUN`), conforme tipo da nota |
| `4` | Município do contribuinte | Município da filial centralizadora (`M0_CODMUN`) |
| `5` | Rateio | Valor atribuído ao contribuinte e depois distribuído pelos percentuais de `CKF` |

`CKE_CONVLS`: `1` = sim, grava o valor simbólico de R$ 0,01 no município do contribuinte quando a chave UF + código IPM não teve nenhum valor apurado. `[código]` Os demais valores do combo estão no dicionário.

## Relação com a planilha modelo

Nenhuma coluna da planilha "Mapeamento Configurador de Tributos" trata de IPM. Se o cliente apurar o IPM pelo Configurador, a regra de cálculo do valor adicionado é mais uma regra de tributo (com sua regra de apuração, ver [[fisa169]]) e este cadastro é um passo adicional, fora da planilha. `[inferência]` — o cadastro referencia a regra por `CKE_REGCAL` e a apuração lê `F2G_ENTRAD`/`F2G_SAIDA` da regra.

## Pontos de atenção

- A regra de cálculo usada em `CKE_REGCAL` precisa ter regra de apuração (`F2B_RAPUR`) com ação para o tipo de movimento; sem isso o movimento é ignorado na apuração do IPM. `[código]` — `Fisa324CRD` devolve vazio quando `F2G_ENTRAD`/`F2G_SAIDA` não é `2` nem `3`.
- Só pode existir uma regra de IPM vigente por filial em cada intervalo de datas; todas as UFs e códigos devem estar dentro dela. `[código]`
- Rotina datada de agosto de 2025 no fonte (versão indicada: 12.1.2410). `[código]`

## A validar

- Em `VldFisa322`, a chamada de `Help` com a mensagem de rateio e a de operação de município aparece logo depois de cada validação, sem condição. Presume-se que a mensagem só seja exibida quando a validação falha. `[inferência]` — no MVC a mensagem registrada só interrompe a gravação quando a validação devolve falso; conferir em ambiente.
- Cadastro que mantém a tabela `CLN` (códigos do IPM por UF, com `CLN_TIPO` mensal/anual): não está nos fontes do escopo; o SPED Fiscal a descreve como "Índice de Participação dos Municípios".
- Rótulos completos dos combos `CKE_CONSMU` e `CKE_CONVLS` no dicionário.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA322.PRW` — `FISA322` (linha ~15), `ModelDef` (linha ~45), `ViewDef` (linha ~80), `VldFisa322` (linha ~152), `VldVigen` (linha ~197), `VldRateio` (linha ~298), `Fisa322Mun` (linha ~367), `Fisa322CC2` (linha ~381), `VldOpMun` (linha ~406).
- `Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA324.PRW` — cabeçalho de `FISA324Apu` (linha ~26), `Fisa324CRD` (linha ~783), `Fisa324CMU` (linha ~1141), `Fisa324SIM` (linha ~1235).
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW` — condição `lIpm` (linha ~372), nós `047` e `064` (linhas ~429 e ~448).
- `Livros Fiscais/SPEDXFUN.PRW` — abertura da tabela `CLN` (linha ~3768).

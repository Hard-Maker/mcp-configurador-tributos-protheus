---
titulo: FISA325 — Apuração de IPM (FISA325, FISA323, FISA324)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA325.PRW :: MenuDef (linha ~47)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA325.PRW :: FSA325PROC (linha ~155)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA323.PRW :: x323WEstru (linha ~215)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA323.PRW :: Fisa323CKG (linha ~547)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA324.PRW :: FISA324Apu (linha ~42)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA324.PRW :: Fisa324F2D (linha ~524)"
  - "Fonte: Livros Fiscais/SPEDFISCAL.PRW :: Reg1400Cfg (linha ~25095)"
tags: [configurador-tributos, ipm, apuracao, sped-fiscal, registro-1400]
---

# FISA325 — Apuração de IPM

## Para que serve

Apura, por período, o valor do IPM (Índice de Participação dos Municípios) por UF, código de item do IPM e município, a partir dos valores calculados pelas regras do Configurador amarradas em [[fisa322]]. O resultado é lido pelo SPED Fiscal para gerar o registro 1400. `[código]`

Três fontes formam o processo: `[código]`

- `FISA325` — browse das apurações, menu e tela de resultado.
- `FISA323` — assistente de parâmetros e criação/limpeza do cabeçalho da apuração.
- `FISA324` — processamento (`FISA324Apu`), inclusive em segundo plano.

## Como acessar

- Árvore do [[fisa170]]: Regras Fiscais → Apuração → **Apuração de IPM** (nó `064`, alias `CKG`); só aparece com a tabela `CKD` no dicionário e a função `FISA322` compilada. `[código]`
- Menu: Processar (`FSA325PROC`), Visualizar (`FSA325VIS`), Excluir (`FSA325EXC`). `[código]`
- Na tela de visualização há o botão "Relatório", que abre o relatório Smart View `fiscal.sv.fis.ipm.dg.bra` (exige Smart View configurado). `[código]`

## Tabelas e campos

| Alias | Conteúdo | Campos citados no fonte |
|---|---|---|
| `CKG` | Cabeçalho da apuração de IPM | `CKG_FILIAL`, `CKG_ID`, `CKG_DTINI`, `CKG_DTFIM`, `CKG_CONAPU` |
| `CKH` | Resultado por UF + código IPM + município | `CKH_FILIAL`, `CKH_IDAPUR`, `CKH_UF`, `CKH_DIPAM`, `CKH_DSCDIP`, `CKH_CODMUN`, `CKH_MUNICI` (código IBGE + nome), `CKH_VLRADC` (valor), `CKH_TIPO` |
| `CKI` | Detalhe por item de documento considerado | `CKI_IDDETA` (ID da apuração), `CKI_IDUNIQ`, `CKI_UFDOC`, `CKI_CODIPM`, `CKI_FILDOC`, `CKI_CODMUN`, `CKI_REGAPU`, `CKI_CODTRI`, `CKI_NF`, `CKI_SERIE`, `CKI_TPMOV`, `CKI_ITEM`, `CKI_DTENT`, `CKI_DTEMIS`, `CKI_UFNOTA`, `CKI_UFPART`, `CKI_MUNPAR`, `CKI_UFORIG`, `CKI_MUNORI`, `CKI_UFDEST`, `CKI_MUNDES`, `CKI_VLCONT`, `CKI_VLTOT`, `CKI_BSECAL`, `CKI_ALIQ`, `CKI_VLTRIB`, `CKI_CLIENT`, `CKI_FORNEC`, `CKI_CODCLI`, `CKI_CODFOR`, `CKI_LOJA`, `CKI_REGCAL` |

`[código]`

Tabelas lidas: `CKD`/`CKE`/`CKF` ([[fisa322]]), `CLN` (periodicidade do código IPM), `F2D` (tributo calculado), `SFT` (livro por item), `F2B` (regra de cálculo), `F2G` (regra de apuração, [[fisa169]]), `SF1`/`SF2` (UF e município de origem e destino), `SA1`/`SA2` (município do participante), `CC2` (municípios) e, com integração TMS, `DT6`/`DUY`. `[código]`

## Regras e validações

**Assistente** (`FISA323`): data inicial e final obrigatórias, final maior ou igual à inicial, ao menos um tributo marcado. A lista de tributos traz os tributos das regras de cálculo amarradas em `CKE`. `[código]`

**Cabeçalho** (`Fisa323CKG`): `[código]`

- Uma apuração por filial centralizadora + data inicial + data final.
- Se já existe e não está em andamento, pergunta se reprocessa; confirmando, apaga os registros de `CKH` e `CKI` da apuração (exclusão física) e reaproveita o cabeçalho.
- Se existe e está em andamento (`CKG_CONAPU = 1`), avisa e não processa.

**Processamento** (`FISA324Apu`): `[código]`

1. Seleciona as linhas `CKE` da regra de IPM vigente no período (`CKD_VIGINI` menor ou igual à data inicial e `CKD_VIGFIM` vazio ou maior ou igual à data final) cujas regras de cálculo pertençam aos tributos selecionados.
2. Para cada linha, verifica na `CLN` se o código IPM é mensal ou anual (`CLN_TIPO = 2` é anual; vazio ou outro valor é mensal) e só processa se coincidir com o "Tipo de Período" do assistente.
3. Processa apenas as filiais cuja UF é igual a `CKE_UF`.
4. Lê os itens com tributo calculado pela regra `CKE_REGCAL` (`F2D` ligado a `SFT` por `FT_IDTRIB = F2D_IDREL`), com `FT_ENTRADA` no período e **com ICMS no livro** (`FT_BASEICM`, `FT_ISENICM` ou `FT_OUTRICM` maior que zero). A regra de cálculo precisa estar vigente no período e não ser versão alterada (`F2B_ALTERA` diferente de `1`).
5. Determina o município pelo campo `CKE_CONSMU` (ver [[fisa322]]). O item só é considerado se a UF desse município for a da filial, exceto nas opções `4` (contribuinte) e `5` (rateio).
6. Define débito ou crédito pela regra de apuração da regra de cálculo: `F2G_ENTRAD` para entradas e `F2G_SAIDA` para saídas (`2` debita, `3` credita, demais ignora). Não há tratamento de devolução. Crédito entra com sinal negativo.
7. Acumula o valor do tributo (`F2D_VALOR`) por UF + código IPM + município; no rateio, acumula por UF + código IPM e distribui pelos percentuais de `CKF`. Total negativo é gravado em valor absoluto com `CKH_TIPO = 2`.
8. Grava o detalhe de cada item considerado em `CKI`.
9. Valor simbólico: para linhas com `CKE_CONVLS = 1`, se não houver nenhum registro em `CKH` para a UF + código IPM, grava R$ 0,01 de débito no município do contribuinte.
10. Sem nada gravado, devolve a mensagem de que o período não possui registros a apurar; sem regra de IPM vigente, a de que os cadastros do código IPM não foram localizados.

**Execução**: se o SmartSchedule estiver habilitado e em execução, a apuração é agendada para rodar em segundo plano (`Fisa324SCH`) e o término é avisado pelo Event Viewer; caso contrário roda na hora. `[código]`

**Visualizar e Excluir** só são permitidos com a apuração concluída (`CKG_CONAPU = 2`). `[código]`

**SPED Fiscal** (`Reg1400Cfg`): gera uma linha do registro 1400 para cada `CKH` da apuração com `CKH_UF` igual à UF do contribuinte, `CKH_TIPO = 1` e valor maior que zero: código do item = `CKH_DIPAM`; município = código IBGE da UF + `CKH_CODMUN`; valor = `CKH_VLRADC`. `[código]`

## Valores de domínio

| Campo ou parâmetro | Valor | Significado |
|---|---|---|
| `CKG_CONAPU` | `1` | Apuração em andamento |
| | `2` | Apuração concluída |
| `CKH_TIPO` | `1` | Débito |
| | `2` | Crédito |
| Seleciona Filiais | `1` / `2` | Sim / Não (padrão `2`) |
| Agrupa CNPJ + IE | `1` / `2` | Sim / Não (padrão `2`) |
| Tipo de Período | `1` / `2` | Mensal / Anual (padrão `2`) |

`[código]`

## Relação com a planilha modelo

Nenhuma coluna da planilha alimenta a apuração de IPM. Ver [[fisa322]]. `[inferência]` — a rotina só lê os cadastros de IPM e as regras já existentes.

## Pontos de atenção

- Linhas de crédito (`CKH_TIPO = 2`) **não vão** para o registro 1400: o SPED só lê o tipo `1`. `[código]`
- Item sem base, isento ou outras de ICMS no livro fiscal não entra na apuração do IPM, mesmo que a regra do Configurador tenha calculado valor. `[código]`
- O valor apurado é o **valor** da regra (`F2D_VALOR`), não a base: a regra de cálculo deve ser desenhada para que seu valor seja o montante a informar. `[código]`
- A apuração fica gravada na filial que estava selecionada ao abrir o assistente (centralizadora). `[código]`

## A validar

- No fim de `FISA324Apu`, a gravação dos acumulados por município (`aDados`) está no ramo `ElseIf` do bloco que grava o último rateio pendente. Se a última chave UF + código IPM processada for de rateio com valores, os acumulados das chaves sem rateio poderiam não ser gravados. `[inferência]` — leitura das linhas ~359 a ~369; confirmar em ambiente com cadastro misto.
- Como o SPED Fiscal obtém o ID da apuração de IPM a usar (`cIDApu1400`) e em que condição prefere o Configurador ao cálculo legado do registro 1400 — fora do escopo lido.
- Efeito prático do parâmetro "Agrupa CNPJ + IE" (é repassado à seleção de filiais `MatFilCalc`).

## Fontes

- `Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA325.PRW` — `FISA325` (linha ~24), `MenuDef` (linha ~47), `ModelDef` (linha ~70), `ViewDef` (linha ~107), `FSA325PROC` (linha ~155), `FSA325VIS` (linha ~210), `FSA325EXC` (linha ~228), `x325GetFil` (linha ~246), `ReportSV` (linha ~305), `SSchedEnab` (linha ~354), `ApurIpm` (linha ~384), `ApurIpmSch` (linha ~430).
- `Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA323.PRW` — `x323WEstru` (linha ~215), `x323GetPar` (linha ~281), `x323WTRB` (linha ~382), `x323WValid` (linha ~487), `Fisa323CKG` (linha ~547).
- `Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA324.PRW` — `FISA324Apu` (linha ~42), `Fisa324CKD` (linha ~437), `Fisa324F2D` (linha ~524), `Fisa324CRD` (linha ~783), `Fisa324CKH` (linha ~818), `Fisa324RAT` (linha ~967), `Fisa324CKI` (linha ~1025), `Fisa324CMU` (linha ~1141), `Fisa324SIM` (linha ~1235), `Fisa324SCH` (linha ~1343).
- `Livros Fiscais/SPEDFISCAL.PRW` — `Reg1400Cfg` (linha ~25095).
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW` — nó `064` (linha ~824).

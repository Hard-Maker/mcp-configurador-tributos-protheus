---
titulo: FisCompFor — Componente de fórmulas das regras (tela, validação e gravação na CIN)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: xFisFormul (linha ~37)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: xForCheck (linha ~309)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: GravaCIN (linha ~432)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: xFisTpForm (linha ~526)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: FormOperPri (linha ~1232)"
tags: [configurador-tributos, motor-de-calculo, formula, cin, operandos]
---

# FisCompFor — Componente de fórmulas das regras

## Para que serve

É o componente de tela e de gravação das fórmulas: o painel com o seletor de operandos e os botões de operação que aparece nos cadastros de regra de base, regra de alíquota e regra de tributo, mais as funções que validam a fórmula e a gravam na tabela `CIN`. [código]
Também carrega na `CIN` os operandos de sistema (valores de origem `O:` e índices `I:`). [código]

## Como acessar

Não tem menu próprio. É embutido nos cadastros: [código]

| Cadastro | Fórmula | Tipo na `CIN` | Campo-código da regra |
|---|---|---|---|
| Regra de base ([[fisa161]]) | base de cálculo | `1` | `F27_CODIGO` |
| Regra de alíquota ([[fisa162]]) | alíquota | `2` | `F28_CODIGO` |
| Regra de tributo ([[fisa160]]) | valor, isento e outros | `8` (e `11`, `12`) | `F2B_REGRA` |

Função de entrada: `xFisFormul`. [código]

## Tabelas e campos

Tabela `CIN` (fórmulas e operandos):

| Campo | Significado |
|---|---|
| `CIN_ID` | identificador único da versão |
| `CIN_CODIGO` | nome do operando: prefixo + código da regra |
| `CIN_DESCR` | descrição |
| `CIN_TREGRA` | tipo do operando (ver "Valores de domínio") |
| `CIN_REGRA`, `CIN_IREGRA` | código e ID da regra dona da fórmula |
| `CIN_FORMUL` | fórmula digitada (elementos separados por espaço) |
| `CIN_FNPI`, `CIN_FNPI_M` | fórmula convertida para execução (o memo existe a partir da 12.1.2410) |
| `CIN_ALTERA` | `0` vigente; `1` versão antiga |
| `CIN_FILTRO`, `CIN_CONSUL`, `CIN_TRIB` | campos de apoio da tela (filtro, operando escolhido, tributo) |
| `CIN_ORITRB` | origem do valor: própria operação ou nota referenciada |

Todas as linhas: [código].

## Regras e validações

- **Montagem**: cada clique acrescenta um elemento à fórmula, separado por espaço. Há botões para `+`, `-`, `*`, `/`, `(`, `)`, adicionar operando, editar a fórmula como texto, limpar, desfazer e validar. [código]
- **Operando por ID de tributo**: com o filtro "ID do Tributo", a tela monta `T:<tipo>:<ID>` (tipos: base, alíquota, valor, isento, outros, diferido). [código]
- **Valor manual**: constante numérica, decimal com vírgula. [código]
- **Origem "nota referenciada"**: o operando recebe o prefixo `ORI:`. [código]
- **Restrição**: `I:DED_DEPENDENTES` e `I:DED_TAB_PROGRESSIVA` só podem ser usados depois de uma subtração. [código]
- **Validação ao confirmar** (`xForCheck`), nesta ordem: caracteres e parênteses; conversão; retirada do prefixo `ORI:`; existência de cada operando na `CIN` em versão vigente; sintaxe; dependência circular. Detalhes e mensagens em [[gramatica-de-formulas]]. [código]
- **Gravação** (`GravaCIN`): cria nova versão com `CIN_CODIGO` = prefixo + código da regra e grava a fórmula digitada e a convertida. [código]
- **Carga de operandos de sistema** (`FORMCARG`): inclui na `CIN` os operandos `O:` (lista de `FormOperPri`, que soma as opções de origem de base de [[fisa161]] e de alíquota de [[fisa162]]) e `I:` (lista de `FIndicesCalc`). [código]
- **Consulta de inconsistências**: há funções que localizam regras sem fórmula ou com fórmula inconsistente (`PesqCIN`, `PesqIncCIN`). [código]

## Valores de domínio

Tipo do operando (`CIN_TREGRA`) e prefixo: [código]

| Tipo | Prefixo | Significado |
|---|---|---|
| `0` | `O:` | valor de origem (operando primário) |
| `1` | `B:` | regra de base de cálculo |
| `2` | `A:` | regra de alíquota |
| `3` | `V:` | (prefixo previsto; uso não localizado) |
| `4` | `U:` | URF |
| `6` | `BAS:` | base de cálculo do tributo |
| `7` | `ALQ:` | alíquota do tributo |
| `8` | `VAL:` | valor do tributo |
| `9` | `I:` | índice de cálculo |
| `10` | `MAIOR` | função maior |
| `11` | `ISE:` | valor isento do tributo |
| `12` | `OUT:` | valor outros do tributo |
| `13` | `DIF:` | valor diferido do tributo |
| `14` | `MENOR` | função menor |

Filtro do seletor de operandos (`CIN_FILTRO`): `01` Valores de Origem; `02` Regra Base de Cálculo; `03` Regra de Alíquota; `04` Regras de URF; `05` Regras de Tributo; `06` Índices de Cálculo; `07` ID do Tributo (TOTVS_ID); `ZZ` Valor Manual; `Z1` Regras em teste (quando existe `F2B_STATUS`). [código]

Origem do tributo (`CIN_ORITRB`): `01` Própria operação; `02` Nota fiscal referenciada como origem. [código]

A lista completa de operandos `O:` e `I:` está em [[operandos-de-formula]].

## Relação com a planilha modelo

- A memória de base e a fórmula de cada linha da planilha são digitadas (ou montadas) neste componente, dentro dos cadastros de regra de base, de alíquota e de tributo. [inferência: é o único ponto de entrada de fórmulas localizado]
- Para referenciar outro tributo (por exemplo `VAL:IPI`), a regra referenciada precisa existir antes, pois a validação exige o operando na `CIN`. Isso define a ordem de cadastro: primeiro as regras citadas, depois as que citam. [código]

## Pontos de atenção

- O nome do operando de tributo usa o **código da regra**; renomear ou recriar a regra com outro código quebra as fórmulas que a citam. [inferência: `CIN_CODIGO` é prefixo + código da regra e a validação busca por esse nome]
- Operandos `T:` não passam pela verificação de existência na `CIN`; um ID sem regra enquadrada no item vale zero na execução. [código]
- A validação de teste do botão "Validar" trata operandos como zero; o número mostrado não representa o cálculo real. [código]

## A validar

- Texto de ajuda dos prefixos exibido na tela (`HelpPrx`) versus comportamento real do prefixo `V:`.
- Tela e regras do filtro `Z1` (regras em teste).
- Detalhe das consultas padrão usadas no seletor (`FISSXB`).

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: xFisFormul (linha ~37), xForBtnAct (linha ~142), xForCheck (linha ~309), GravaCIN (linha ~432), xFisTpForm (linha ~526), xFisFDep (linha ~823), xFisSintaxe (linha ~921), FORMCARG (linha ~1123), FormOperPri (linha ~1232), FIndicesCalc (linha ~1343), xFisTPCIN (linha ~1558), XFISTREGRA (linha ~1605), xForTOpt (linha ~1717), HelpPrx (linha ~1814), FsOriTrb (linha ~2004), xPrefDef (linha ~2049).
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW (linhas ~785–813), FISA161.PRW (linha ~289), FISA162.PRW (linha ~295) — chamadas de `xFisFormul`.

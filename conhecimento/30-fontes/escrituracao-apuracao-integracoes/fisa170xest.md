---
titulo: FISA170xEST e FISA160xEST — Regra de custo (integração do Configurador com Estoque/Custos)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Entradas/Gestão de Estoque/FISA170xEST.PRW :: FISA170EST (linha ~24)"
  - "Fonte: Entradas/Gestão de Estoque/FISA160xEST.PRW :: EstViewDef (linha ~21)"
  - "Fonte: Entradas/Gestão de Estoque/FISA160xEST.PRW :: ESTGravF2B (linha ~50)"
  - "Fonte: Entradas/Gestão de Estoque/backoffice.stock.calculationcost.tlpp :: HasRulesCust (linha ~18)"
  - "Fonte: Entradas/Gestão de Estoque/backoffice.stock.calculationcost.tlpp :: EntryCostCalculator:loadTribGen (linha ~106)"
  - "Fonte: Entradas/Gestão de Estoque/backoffice.stock.calculationcost.tlpp :: OperacaoCustoTributo (linha ~595)"
  - "Fonte: Entradas/Gestão de Estoque/MATA041.prw :: ModelDef (linha ~46) e MATA041Inf (linha ~110)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: HasCustEst (linha ~1138)"
tags: [configurador-tributos, estoque, custo, regra-de-custo]
---

# FISA170xEST e FISA160xEST — Regra de custo

## Para que serve

São dois fontes pequenos, do módulo de Estoque/Custos, que "penduram" a **regra de custo** no Configurador de Tributos: `[código]`

- `FISA170xEST.PRW` (função `FISA170EST`) acrescenta à árvore do [[fisa170]] a pasta "Regras Estoque/Custos" com o item "Regra de Custo".
- `FISA160xEST.PRW` (funções `EstViewDef` e `ESTGravF2B`) acrescenta à regra de cálculo ([[fisa160]]) os campos `F2B_RCUSTO` e `F2B_DCUSTO` e grava `F2B_RCUSTO`.

Com isso, cada regra de cálculo do Configurador pode apontar para uma regra de custo, que diz ao cálculo do **custo de entrada** o que fazer com o valor daquele tributo. O cadastro da regra de custo é a rotina `MATA041` (tabela `D4H`), e quem usa a informação é a classe `EntryCostCalculator`, do Estoque. `[código]`

## Como acessar

- Árvore do [[fisa170]]: pasta **Regras Estoque/Custos** (posição `300`) → **Regra de Custo** (posição `301`), que abre `MATA041` sobre a tabela `D4H`. O fonte de `MATA041` diz que a rotina é executada a partir do Configurador e não tem execução isolada. `[código]`
- Na regra de cálculo ([[fisa160]]): campos "Custo" (`F2B_RCUSTO`) e "Desc. Custo" (`F2B_DCUSTO`), posicionados no grupo de regras da tela. `[código]`
- Tudo isso só aparece quando `HasCustEst()` devolve verdadeiro (ver Regras e validações). `[código]`

## Tabelas e campos

| Alias | Campo | Significado |
|---|---|---|
| `F2B` | `F2B_RCUSTO` | Código da regra de custo vinculada à regra de cálculo (`D4H_REGRA`) `[código]` |
| `F2B` | `F2B_DCUSTO` | Descrição da regra de custo (exibição) `[código]` |
| `D4H` | `D4H_REGRA` | Código da regra de custo; índice 1 é `D4H_FILIAL + D4H_REGRA` `[código]` |
| `D4H` | `D4H_OPERA` | Operação: o que o custo faz com o valor do tributo (ver Valores de domínio) `[código]` |

`D4H` é mantida por `MATA041` (cadastro MVC simples, modelo publicado como REST); os demais campos da tabela vêm do dicionário. `[código]`

## Regras e validações

**Quando a funcionalidade existe** (`HasRulesCust`, consultada por `HasCustEst`): `[código]`

- release do repositório posterior à 12.1.2310, ou posterior à 12.1.2210 com o parâmetro `MV_MATA041` igual a 1;
- tributos genéricos ativos no documento de entrada (`ChkTrbGen("SD1", "D1_IDTRIB")`);
- classe `TCIWritten` do integrador do Configurador presente;
- funções `EstViewDef`, `ESTGravF2B`, `FISA170EST` e `MATA041Inf` compiladas;
- tabela `D4H` e campo `F2B_RCUSTO` no dicionário.

**Como o custo usa a regra** (`EntryCostCalculator`, chamada pelo cálculo de custo do documento de entrada): para cada tributo do Configurador calculado no item, lê o valor, o identificador TOTVS do tributo, a ação sobre o total da nota definida na **regra de escrituração** do tributo e a operação da regra de custo (`D4H_OPERA` da regra apontada por `F2B_RCUSTO`). `[código]`

- Operação vazia ou `0`: o tributo **não** é tratado pelo custo via Configurador. `[código]`
- Operação `2`: o tributo é marcado como "credita custo = S"; qualquer outro valor não vazio, como "N". `[código]`
- A ação sobre o total da nota muda a conta: com ação `2` ou `3` (o tributo está embutido no valor da mercadoria e é subtraído do total) o valor é sempre considerado; com `1`, `4`, `7`, `8` (tributo separado do valor da mercadoria) ou `5`, `6` (tributo somado ao valor da mercadoria), só é considerado quando a operação da regra de custo é `2`. `[código]`
- Regra de cálculo sem regra de escrituração: assume ação `1` (sem ação). `[código]`
- Havendo mais de uma regra para o mesmo identificador TOTVS de tributo, vale a primeira encontrada; tributos sem identificador TOTVS são todos considerados. `[código]` — comentário da classe.

`ESTGravF2B` apenas copia o valor informado em tela para `F2B_RCUSTO`; não há validação nesses dois fontes. `[código]`

## Valores de domínio

`D4H_OPERA` — o que os fontes lidos mostram: `[código]`

| Valor | Efeito no custo |
|---|---|
| vazio ou `0` | Tributo não participa do custo pelo Configurador |
| `2` | Tributo marcado como "credita custo = S" |
| outro valor | Tributo tratado pelo Configurador com "credita custo = N" |

Os rótulos do combo estão no dicionário (ver A validar). "Credita custo" significa que o tributo é recuperável e por isso é retirado do custo de entrada. `[inferência]` — nome do indicador e comentários da classe ("somar ou subtrair no custo do produto"); o efeito final no custo médio não foi lido.

Ação sobre o total da nota (campo `CJ2_STOTNF` da regra de escrituração, lido como `acao_tot_nf`): `1` sem ação; `2` subtrai somente do total da nota; `3` subtrai do total da nota e da duplicata; `4` subtrai somente do total da duplicata; `5` soma somente no total da nota; `6` soma no total da nota e da duplicata; `7` soma somente no total da duplicata; `8` gross up no total da duplicata; `9` soma no total e não soma nas despesas acessórias. `[código]` — lista de opções em `FISA160J.PRW :: x160JTotDp` (linha ~1314), consultada só para os rótulos; o valor `9` não aparece no tratamento do custo lido.

## Relação com a planilha modelo

| Coluna da planilha | Relação |
|---|---|
| Total NF/Duplicata | É a "ação sobre o total da nota" da regra de escrituração. Além de afetar total e duplicata, ela define se o custo de entrada entende o tributo como embutido, separado ou somado ao valor da mercadoria. `[inferência]` — a classe lê `acao_tot_nf` de `regras_escrituracao`; o campo e os rótulos estão em [[fisa160j]]. |
| (sem coluna) | A regra de custo (`F2B_RCUSTO`) não tem coluna na planilha. Para tributos de entrada recuperáveis (crédito), a decisão "credita custo" precisa ser registrada à parte. `[inferência]` — não há coluna de custo entre as citadas no projeto. |

## Pontos de atenção

- Uma linha de **entrada** da planilha com direito a crédito tem dois efeitos distintos no ERP: crédito na apuração (regra de apuração, [[regra-de-apuracao]]) e exclusão do tributo do custo (regra de custo). São cadastros independentes; preencher um não preenche o outro. `[código]`
- Sem regra de custo na regra de cálculo, o custo de entrada não trata o tributo pelo Configurador. `[código]`
- ICMS ST (ID `000056`) e antecipação de ICMS (ID `000039`) têm tratamento próprio na compatibilização do valor de custo. `[código]`

## A validar

- Rótulos do combo `D4H_OPERA` e demais campos de `D4H` (dicionário).
- Tratamento do valor `9` da ação sobre o total da nota no cálculo do custo (não aparece nas listas lidas em `EntryCostCalculator`).
- Onde exatamente o custo médio e as transferências entre filiais consomem o resultado (`MATA103xEst`, `mata190`): os fontes foram apenas localizados, não lidos a fundo.

## Fontes

- `Entradas/Gestão de Estoque/FISA170xEST.PRW` — `FISA170EST` (linha ~24).
- `Entradas/Gestão de Estoque/FISA160xEST.PRW` — `EstViewDef` (linha ~21), `ESTGravF2B` (linha ~50).
- `Entradas/Gestão de Estoque/backoffice.stock.calculationcost.tlpp` — `HasRulesCust` (linha ~18), classe `EntryCostCalculator` (linha ~84), `loadTribGen` (linha ~106), `compatibleTaxValue` (linha ~361), `getSumTaxes` (linha ~453), `CalculationNFETrbGen` (linha ~502), `OperacaoCustoTributo` (linha ~595) — consultado para entender o uso.
- `Entradas/Gestão de Estoque/MATA041.prw` — `ModelDef` (linha ~46), `MATA041Inf` (linha ~110) — consultado para entender o cadastro.
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW` — chamada de `FISA170EST` (linha ~476), nó `301` (linha ~924), `HasCustEst` (linha ~1138).
- `Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW` — chamadas de `ESTViewDef` (linha ~498) e `ESTGravF2B` (linha ~1505).
- `Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW` — `x160JTotDp` (linha ~1314), consultada apenas para os rótulos da ação sobre o total da nota.

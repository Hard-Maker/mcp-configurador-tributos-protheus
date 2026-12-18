---
titulo: Escrituração no motor — incidência, diferimento, parcela reduzida e total da nota
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisLivroTG (linha ~7637)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisCalcDifer (linha ~12039)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisSumTG (linha ~7864)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisGrvCJ3 (linha ~2115)"
  - "Fonte: Livros Fiscais/IMPXFIS.prw :: RetLFLeg (linha ~12498)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: FSA160JINC (linha ~1470)"
tags: [configurador-tributos, motor-de-calculo, escrituracao, diferimento, parcela-reduzida, cst, livro-fiscal]
---

# Escrituração no motor — incidência, diferimento, parcela reduzida e total da nota

## Resumo

Depois de calcular o valor de cada regra de tributo, o motor aplica a **regra de escrituração** ligada a ela (`F2B_CODESC` → `CJ2`) e distribui os valores nas colunas do livro do tributo genérico (`CJ3`): tributado, isento, outros, diferido e majorado, além de CST, base original e percentuais. [código]
A incidência (`CJ2_INCIDE`) decide quais colunas recebem valor; o diferimento (`CJ2_PERDIF`) preenche a coluna "diferido" **sem reduzir o valor do tributo**; a parcela reduzida da base vai para isento ou outros conforme `CJ2_IREDBS`. [código]
A mesma regra de escrituração diz se o tributo soma ou subtrai no total da nota e da duplicata (`CJ2_STOTNF`). [código]

## Como funciona

### Quando a escrituração é executada

- Imediatamente após o cálculo do valor de cada regra (dentro da execução da fórmula) e novamente ao final do cálculo do item, para todas as regras, se a tabela `CJ2` existir. [código]
- Se a regra de tributo não tem regra de escrituração, ou a incidência está vazia, nenhuma coluna do livro é preenchida e não há registro em `CJ3` para ela. [código]

### Incidência (`CJ2_INCIDE`)

| Código | Opção | Colunas preenchidas |
|---|---|---|
| `1` | Tributado | tributado |
| `2` | Isento | isento |
| `3` | Outros | outros |
| `4` | Tributado e Isento | tributado e isento |
| `5` | Tributado e Outros | tributado e outros |
| `6` | Isento e Outros | isento e outros |
| `7` | Tributado, Isento e Outros | as três |
| `8` | Integração | valores recebidos de fora (integração), não calculados aqui |

Todas as linhas: [código].

Valores gravados em cada coluna:

- **Tributado** (`CJ3_VLTRIB`): o valor calculado do tributo. [código]
- **Isento** (`CJ3_VLISEN`): o resultado da fórmula de isento da regra de tributo (`CIN` tipo `11`); se não houver fórmula, a **base de cálculo** do tributo. [código]
- **Outros** (`CJ3_VLOUTR`): o resultado da fórmula de outros (`CIN` tipo `12`); se não houver fórmula, a **base de cálculo** do tributo. [código]
- **Não tributado** (`CJ3_VLNTRI`): sempre zero nesta função (marcado no fonte como pendente). [código]
- **Majorado** (`CJ3_VLMAJO`): valor tributado do tributo de majoração apontado pela regra, quando a incidência inclui tributado. [código]

### Diferimento (`CJ2_PERDIF`)

- Percentual igual a 100: a coluna diferido (`CJ3_VLDIFE`) recebe o valor calculado do tributo. [código]
- Percentual entre 0 e 100: diferido = base × alíquota × percentual, calculado sobre o valor cheio do tributo (sem o arredondamento intermediário). Em alteração manual do valor, o diferido passa a ser o valor editado × percentual. [código]
- O percentual vai para `CJ3_PEDIFE`. [código]
- **O motor não subtrai o diferido do valor do tributo.** Para o valor do tributo sair líquido do diferimento parcial, a fórmula de valor precisa conter `I:PERC_DIFERIMENTO` (fator 1 − percentual/100). Esse operando devolve 1 quando o diferimento é de 100% e zero quando a regra de escrituração não tem percentual. [código] Na fórmula montada pela tela, o cadastro acrescenta essa multiplicação sozinho quando a escrituração vinculada tem percentual (`FISA160.PRW`, montagem da fórmula e `RetPercDif`); o cuidado manual vale para fórmula escrita à mão ou gravada por fora da tela. [código] Ver [[fisa160]].
- No reprocessamento, percentual e valor diferido não são recalculados: são lidos do que já está gravado. [código]

### Parcela reduzida (`CJ2_IREDBS`)

- Só existe quando a regra de base tem percentual de redução (`F27_REDBAS` > 0). [código]
- Parcela reduzida = base original (fórmula de base executada sem o fator de redução) − base de cálculo. [código]
- Destino: `1` soma a parcela na coluna **isento**; `2` soma na coluna **outros**; campo vazio equivale a `2` (outros). [código]
- O percentual de redução vai para `CJ3_PEREDU` e a base original para `CJ3_BASORI`. [código]

### CST e demais dados

- CST (`CJ2_CST`) e tabela de CST (`CJ2_CSTCAB`) são copiados para `CJ3_CST` e `CJ3_CSTCAB`; para tributos com correspondente legado, o CST também vai para o campo de CST do item (ver [[configurador-x-tes-legado]]). [código]
- Código de classificação tributária (`CJ2_CCT` → `CJ3_CCT`), número do livro (`CJ2_NLIVRO` → `CJ3_NLIVRO`) e indicador de operação (`CJ2_INDOP` → `CJ3_INDOP`) são copiados quando os campos existem. [código]
- Em devolução, CST, incidência, incidência da parcela reduzida e total da nota têm campos próprios (ver [[devolucao-cst-e-escrituracao]]). [código]

### Total da nota e duplicata (`CJ2_STOTNF`)

| Código | Opção | Efeito no item |
|---|---|---|
| `1` | Sem ação | nenhum |
| `2` | Subtrai somente do total da nota | total − valor |
| `3` | Subtrai do total da nota e da duplicata | total − valor; duplicata − valor |
| `4` | Subtrai somente do total da duplicata | duplicata − valor |
| `5` | Soma somente no total da nota | total + valor |
| `6` | Soma no total da nota e da duplicata | total + valor; duplicata + valor |
| `7` | Soma somente no total da duplicata | duplicata + valor |
| `8` | Gross up no total da duplicata | duplicata ÷ (1 − alíquota/100) |
| `9` | Soma no total e não soma nas despesas acessórias | total + valor |

Todas as linhas: [código]. Os efeitos na duplicata só ocorrem se a TES gera duplicata; total e duplicata nunca ficam negativos. [código]
Quando alguma regra altera total ou duplicata, o motor refaz os tributos que dependem dessas referências. [código]

### Coluna do livro legado

Para tributos com correspondente legado, a coluna do livro tradicional vem da incidência: `1`, `4`, `5`, `7` → tributado; `2`, `6` → isento; `3` → outros. Se há redução de base e incidência da parcela reduzida informada, ela prevalece (`1` → isento, `2` → outros). Fora desses casos vale a coluna da TES. [código]

### Gravação (`CJ3`)

Um registro por regra de tributo com regra de escrituração: `CJ3_TRIB` (código da regra), `CJ3_IDF2D` (liga ao `F2D`), `CJ3_IDRESC` (ID da versão da regra de escrituração usada), `CJ3_IDTGEN` (ID do item, igual a `FT_IDTRIB`), mais as colunas e percentuais citados acima, `CJ3_PAUTA`, `CJ3_MVA`, `CJ3_AUXMVA`, `CJ3_AUXMAJ`, `CJ3_ALIQTR`, `CJ3_PREDAL`, `CJ3_ALIQOR`, `CJ3_REDADC`. [código]

## O que pode, o que deve e o que não pode

- **Deve**: incidência isento ou outros sem fórmula própria grava a **base** na coluna, não o valor do tributo; se a obrigação exigir outro número, cadastrar a fórmula de isento ou de outros na regra de tributo. [código]
- **Deve**: diferimento parcial exige as duas coisas — percentual em `CJ2_PERDIF` e `I:PERC_DIFERIMENTO` na fórmula de valor — para que o valor do tributo saia líquido e a coluna diferido seja preenchida. [código]
- **Deve**: redução de base exige definir o destino da parcela reduzida; em branco, vai para outros. [código]
- **Pode**: usar incidências combinadas (`4` a `7`) para preencher mais de uma coluna. [código]
- **Não pode**: usar `I:PERC_DIFERIMENTO` em regra cuja escrituração não tem percentual de diferimento: o fator é zero e o tributo zera. [código]
- **Não pode**: esperar registro em `CJ3` (e, portanto, escrituração do tributo genérico) de regra sem regra de escrituração. [código]

## Relação com a planilha modelo

| Coluna da planilha (escrituração) | Campo | Uso no motor |
|---|---|---|
| CST | `CJ2_CST` (+ `CJ2_CSTCAB`) | CST gravado em `CJ3_CST` e no CST legado do item |
| Incidência no livro | `CJ2_INCIDE` | colunas tributado / isento / outros |
| Diferimento | `CJ2_PERDIF` | coluna diferido e fator `I:PERC_DIFERIMENTO` |
| Parcela reduzida | `CJ2_IREDBS` | parcela da redução em isento (`1`) ou outros (`2`) |
| CST de devolução | `CJ2_CSTDEV` | CST do tributo na nota de devolução |

Correspondência das colunas: [inferência: pelos nomes descritos da planilha e pelos campos lidos]; uso no motor: [código]. O cadastro da regra de escrituração está em [[fisa160j]].

## A validar

- Diferimento de 100% no ICMS: o motor mantém o valor cheio em `F2D_VALOR` e grava o mesmo valor em `CJ3_VLDIFE`; confirmar em base de teste como ficam o valor de ICMS do item e do livro legado nesse caso (a cópia para os campos legados de diferimento foi lida em `ICMSConf`, mas não o efeito final sobre o valor a recolher).
- Diferença prática entre as opções `5` e `9` de total da nota ("não soma nas despesas acessórias"): em `FisSumTG` as duas somam no total; o tratamento de despesas acessórias não foi localizado.
- Incidência `8` (integração): os valores vêm de fora por meio da classe de integração; confirmar o cenário de uso antes de mapear na planilha.
- Coluna "não tributado" (`CJ3_VLNTRI`): não localizei regra que a preencha no cálculo.

## Fontes

- Fonte: Livros Fiscais/CONFXFIS.prw :: ProcEscrTG (linha ~7582), FisLivroTG (linha ~7637).
- Fonte: Livros Fiscais/CONFXFIS.prw :: FisCalcDifer (linha ~12039), FisVlTrbAlt (linha ~12104).
- Fonte: Livros Fiscais/CONFXFIS.prw :: ValOperPri (linha ~4749; `I:PERC_DIFERIMENTO` em ~5389).
- Fonte: Livros Fiscais/CONFXFIS.prw :: FisSumTG (linha ~7864), ChkTgTot (linha ~7925), xRefTotLf (linha ~7954).
- Fonte: Livros Fiscais/CONFXFIS.prw :: FisGrvCJ3 (linha ~2115), AddTrbGen (linha ~1202; regra de escrituração em ~1505–1519).
- Fonte: Livros Fiscais/IMPXFIS.prw :: RetLFLeg (linha ~12498).
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: x160JTotDp (linha ~1314), FSA160JINC (linha ~1470) — listas de opções de total da nota e de incidência.

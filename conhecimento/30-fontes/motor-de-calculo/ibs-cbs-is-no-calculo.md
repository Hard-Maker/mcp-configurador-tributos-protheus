---
titulo: IBS, CBS e IS no motor de cálculo
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/matxdef.ch (linhas ~3129–3204)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: fisTribIVA (linha ~3056)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: GetValMerc (linha ~12230)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisDevEnqIBSCBS (linha ~11591)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: xFisExecNPI (linha ~3743)"
  - "Fonte: Livros Fiscais/matxfis.prx :: xRecReforma (linha ~15573)"
tags: [configurador-tributos, motor-de-calculo, ibs, cbs, is, reforma-tributaria, cclasstrib]
---

# IBS, CBS e IS no motor de cálculo

## Resumo

IBS, CBS e IS são calculados pelo mesmo motor e pelas mesmas fórmulas dos demais tributos do Configurador; o que os identifica é o ID TOTVS do tributo (`F2E_IDTRIB` de `000060` em diante). [código]
Os tratamentos específicos lidos são poucos: IBS e CBS com incidência tributada são gravados e escriturados mesmo com valor zero; o valor da mercadoria usado na base de IBS/CBS ignora o desconto de Zona Franca; IBS/CBS são recalculados depois dos tributos legados; a devolução tem regra própria de CST. [código]
A classificação tributária (cClassTrib) e o CST saem da regra de escrituração — **não** são critério de escolha da regra. [código]

## Como funciona

### IDs de tributo da reforma

| ID | Constante no fonte |
|---|---|
| `000060` | `TRIB_ID_IBS_EST` (IBS estadual) |
| `000061` | `TRIB_ID_IBS_MUN` (IBS municipal) |
| `000062` | `TRIB_ID_CBS_FED` (CBS) |
| `000063` | `TRIB_ID_IS_FED` (Imposto Seletivo) |
| `000064`, `000065`, `000066` | `TRIB_ID_IBS_EST_REG`, `TRIB_ID_IBS_MUN_REG`, `TRIB_ID_CBS_REG` |
| `000067`, `000068` | `TRIB_ID_IBS_CRED_PRES`, `TRIB_ID_CBS_CRED_PRES` (crédito presumido) |
| `000069`, `000070` | `TRIB_ID_IBS_MONO`, `TRIB_ID_CBS_MONO` (monofásico) |
| `000073` a `000076` | `TRIB_ID_IBS_MRT`, `TRIB_ID_CBS_MRT`, `TRIB_ID_IBS_MRA`, `TRIB_ID_CBS_MRA` |

Todas as linhas: [código]. Esses IDs não estão na lista de tributos com cálculo legado, portanto só existem por regra do Configurador. [inferência: ausência em `ListTrbLeg`]

### Enquadramento e fórmulas

- Mesmo enquadramento pelos quatro perfis, filial e vigência (ver [[enquadramento-de-regras]]); mesmas fórmulas e operandos (ver [[operandos-de-formula]]). [código]
- O fonte registra, em comentário, que a classificação tributária não é parâmetro de filtro do motor: a regra é escolhida pelos perfis e a classificação é consequência da regra de escrituração ligada a ela. [código]
- Uma operação que exija classificação diferente precisa, portanto, de outra regra de tributo (com outro conjunto de perfis) ligada a outra regra de escrituração. [inferência: decorre do item anterior]

### CST e classificação tributária (cClassTrib)

- CST: `CJ2_CST` com a tabela de CST `CJ2_CSTCAB`, gravados em `CJ3_CST`/`CJ3_CSTCAB`. [código]
- Classificação tributária: `CJ2_CCT`, gravada em `CJ3_CCT` (campos disponíveis a partir da 12.1.2510). [código]
- Indicador de operação: `CJ2_INDOP` → `CJ3_INDOP`. [código]
- Dados adicionais da regra de escrituração (tabelas `CK2`/`CK3`/`CK4`) são anexados ao item ao final do cálculo. [código]

### Gravação obrigatória com valor zero

IBS estadual, IBS municipal e CBS cuja regra de escrituração tenha incidência tributada (`CJ2_INCIDE` = `1`, `4`, `5` ou `7`) são gravados em `F2D` e tratados como calculados mesmo com base e valor zero. O fonte justifica pela LC 214/2025, art. 12, e pela NT 2025.002-RTC (campo de base de cálculo), e marca o trecho como ajuste temporário. [código]
Para os demais tributos (inclusive IS), valor zero só é gravado com o operando `O:ZERO`. [código]

### Base de cálculo

- `O:VAL_MERCADORIA`, quando o tributo em cálculo é IBS estadual, IBS municipal ou CBS, devolve o valor da mercadoria **somado ao desconto de Zona Franca** (`IT_DESCZF`), para que a desoneração legada do ICMS não reduza a base de IBS/CBS. [código]
- Tributos legados na base de IBS/CBS: depois que o motor sincroniza os tributos legados, ele recalcula base, alíquota e valor de IBS estadual, IBS municipal e CBS (`xRecReforma`), para que a base enxergue os valores finais de ICMS, PIS, COFINS etc. Isso não ocorre em documentos que espelham a origem nem em itens de integração. [código]
- A exclusão ou inclusão de outros tributos na base é feita na fórmula, com operandos `O:` (valor legado) ou `VAL:`/`T:VAL:` (valor de regra do Configurador). [código]

### Redução, diferimento e crédito presumido

- **Redução de alíquota**: percentual na regra de alíquota (`F28_REDALI`) e operando `I:PERC_REDUCAO_ALIQ` na fórmula de alíquota; o motor guarda a alíquota original e o percentual (`CJ3_ALIQOR`, `CJ3_PREDAL`). [código]
- **Redução adicional** (compra governamental, NT 2025.002): `F28_REDADC` e operando `I:PERC_REDUCAO_ADC`; o motor apura também a alíquota de referência sem a redução adicional e grava o percentual em `CJ3_REDADC`. [código]
- **Redução de base**: mesmo mecanismo geral (`F27_REDBAS`, `I:PERC_REDUCAO_BASE`, base original em `CJ3_BASORI`). [código]
- **Diferimento**: mesmo mecanismo geral (`CJ2_PERDIF`, coluna diferido, `I:PERC_DIFERIMENTO`); ver [[escrituracao-diferimento-e-parcela-reduzida]]. [código]
- **Crédito presumido**: existem IDs próprios (`000067` IBS, `000068` CBS). Não localizei tratamento específico no motor: são calculados como qualquer regra, com fórmula própria. [código]

### Devolução

- A devolução com item de origem repete o CST gravado na nota original quando a regra de escrituração tem classificação tributária. [código]
- Devolução de nota original sem IBS/CBS: o motor enquadra apenas regras com CST + classificação `410031` para emitir IBS/CBS zerados (ver [[devolucao-cst-e-escrituracao]]). [código]

### Livro e integração

- A presença de IBS, CBS ou IS com regra de escrituração força a geração do livro fiscal do documento (IDs `000060` a `000070`). [código]
- Valores de IBS/CBS recebidos de integração entram pelos operandos `O:BASE_INTEGRACAO`, `O:ALIQUOTA_INTEGRACAO` e `O:VALOR_INTEGRACAO` e pela incidência `8` (integração). [código]

## O que pode, o que deve e o que não pode

- **Deve**: toda regra de IBS/CBS/IS precisa de regra de escrituração com CST e classificação tributária; sem ela não há `CJ3` e o documento fica sem esses dados. [código]
- **Deve**: operações com tratamento diferente (classificação, redução, diferimento) pedem regras separadas com perfis que não se sobreponham. [inferência: não há prioridade entre regras; ver [[enquadramento-de-regras]]]
- **Pode**: regra de IBS/CBS tributada com alíquota zero; ela é gravada e escriturada mesmo sem `O:ZERO`. [código]
- **Não pode**: usar a classificação tributária como filtro de enquadramento. [código]
- **Não pode**: esperar cálculo de IBS/CBS/IS pela TES. [inferência: não há tributo legado correspondente]

## Relação com a planilha modelo

- Linhas de IBS, CBS e IS da "Jornada Unificada" seguem as mesmas colunas dos demais tributos; a coluna de CST corresponde a `CJ2_CST` e a classificação tributária a `CJ2_CCT`. [inferência: correspondência pelos nomes descritos]
- Redução de alíquota da planilha → `F28_REDALI` + `I:PERC_REDUCAO_ALIQ`; diferimento → `CJ2_PERDIF`. [código]
- Crédito presumido de IBS/CBS exige linha própria (tributo com ID `000067`/`000068`). [inferência: IDs distintos sem tratamento automático localizado]

## A validar

- Significado funcional dos IDs `000064` a `000066` (sufixo `REG`) e `000073` a `000076` (`MRT`, `MRA`): só li os nomes das constantes.
- Tratamento do IS: não localizei regra específica no motor além do ID.
- Onde é gravada a alíquota de referência da compra governamental (apurada em memória junto com a redução adicional).
- Fontes de integração da reforma não lidos: `Livros Fiscais/backoffice.fiscal.taxconfiguratoridentifier.tlpp` e `Livros Fiscais/backoffice.fiscal.taxconfiguratorintegration.tciclass.tlpp`.
- O critério de gravação com valor zero está marcado no fonte como temporário; reconfirmar a cada atualização.

## Fontes

- Fonte: Livros Fiscais/matxdef.ch (linhas ~3129–3204) — constantes `TRIB_ID_*`.
- Fonte: Livros Fiscais/CONFXFIS.prw :: fisTribIVA (linha ~3056), FisTGVldVal (linha ~3105), FisGrvTrbGen (linha ~2012).
- Fonte: Livros Fiscais/CONFXFIS.prw :: GetValMerc (linha ~12230), ValOperPri (linha ~4749; reduções em ~5339–5385).
- Fonte: Livros Fiscais/CONFXFIS.prw :: xFisExecNPI (linha ~3743; redução de alíquota em ~3957–4000).
- Fonte: Livros Fiscais/CONFXFIS.prw :: AddTrbGen (linha ~1202), FisGrvCJ3 (linha ~2115), FisDevEnqIBSCBS (linha ~11591; comentário de cabeçalho em ~11553–11575).
- Fonte: Livros Fiscais/matxfis.prx :: xRecReforma (linha ~15573).
- Fonte: Livros Fiscais/IMPXFIS.prw :: lCfgGeraLivro (linha ~13670).
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.taxconfigurator.taxoperandintegrator.class.tlpp :: ProcessItemTaxJson.

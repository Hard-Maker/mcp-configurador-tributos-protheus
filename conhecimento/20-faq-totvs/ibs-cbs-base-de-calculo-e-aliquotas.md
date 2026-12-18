---
titulo: IBS e CBS — base de cálculo, alíquotas e IBS/CBS na base do ICMS
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56857315409299 — Como configurar o cálculo do CBS/IBS no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56857315409299 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 58580537245971 — Operandos de alíquota de IBS e CBS na regra de base — https://centraldeatendimento.totvs.com/hc/pt-br/articles/58580537245971 (atualizado em 2026-12-14, acesso em 2026-12-17)"
  - "FAQ: artigo 58395892061971 — IBS e CBS na base do ICMS no cenário híbrido — https://centraldeatendimento.totvs.com/hc/pt-br/articles/58395892061971 (atualizado em 2026-12-14, acesso em 2026-12-17)"
  - "FAQ: artigo 56520938233875 — Difal EC/87 base dupla com IBS/CBS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520938233875 (atualizado em 2026-10-17, acesso em 2026-12-17)"
  - "FAQ: artigo 56893547750419 — Como calcular FECP nas operações com ICMS no FISA170 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893547750419 (atualizado em 2026-12-04, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, reforma-tributaria, ibs, cbs, base-de-calculo, formula]
---

# IBS e CBS — base de cálculo, alíquotas e IBS/CBS na base do ICMS

## Pergunta

Como escrever a base de cálculo de IBS e CBS no Configurador, quais alíquotas os exemplos usam e como incluir IBS e CBS na base do ICMS?

## Resposta curta

A base é uma regra com valor de origem "11 - Fórmula Manual": soma de mercadoria e acessórios menos desconto e tributos excluídos (PIS, COFINS, ICMS e outros) `[FAQ]`. No 100% Configurador os tributos excluídos entram como `VAL:` da regra de cada um; no híbrido, como operandos `O:VAL_...` do legado `[FAQ]`. As alíquotas de teste são CBS 0,9% e IBS 0,1%, informadas manualmente `[FAQ]`. Para somar IBS e CBS na base do ICMS no híbrido, cria-se uma regra de ICMS no Configurador com os operandos `T:ALQ:` `[FAQ]`.

## Detalhes

### Cenário 100% Configurador (artigo 56857315409299)

| Cadastro | Valor |
|---|---|
| Tributos | CBSFED (ID 000062) e IBSEST (ID 000060) `[FAQ]` |
| Perfis | Genéricos (todos os produtos, participantes, CFOPs e UFs) `[FAQ]` |
| Regra de base | "11 - Fórmula Manual": `( O:VAL_MERCADORIA + O:FRETE + O:SEGURO + O:DESPESAS ) - ( O:DESCONTO + VAL:P00002 + VAL:C00001 + VAL:I00001 )` `[FAQ]` |
| Regra de alíquota | "04 - Alíquota Informada Manualmente": CBS 0,9% e IBS 0,1% `[FAQ]` |

- Os códigos após `VAL:` são os das regras de cálculo de PIS, COFINS e ICMS do exemplo; ICMS, PIS e COFINS precisam estar configurados antes `[FAQ]`.
- Exemplo: 1.000,00 − (14,52 + 66,88 + 120,00) = 798,60 `[FAQ]`.
- A composição da base deve ser validada com as áreas fiscal e contábil `[FAQ]`.
- Versão citada: a partir da 12.1.2310 `[FAQ]`.

### Variações de fórmula encontradas

| Onde | Fórmula |
|---|---|
| Carga automática (híbrido) | `( O:VAL_MERCADORIA + O:FRETE + O:SEGURO + O:DESPESAS + O:VAL_II ) - ( O:DESCONTO + O:VAL_PS2 + O:VAL_CF2 + O:VAL_ICMS + O:VAL_DIFAL + O:VAL_FECP + O:VAL_FCPDIF + O:VAL_ISS )` `[FAQ]` |
| Exemplos de ST, FECP e serviços | `( O:VAL_MERCADORIA + O:FRETE + O:SEGURO + O:DESPESAS + O:VAL_II ) - ( O:DESCONTO + O:VAL_PS2 + O:VAL_CF2 + O:VAL_ICM_TRIBUTADO + O:VAL_DIFAL + O:VAL_FECP + O:VAL_FCPDIF + O:VAL_ISS_TRIBUTADO + O:VAL_IPI_TRIBUTADO )` `[FAQ]` |
| DIFAL base dupla, 100% Configurador | `( O:VAL_MERCADORIA − VAL:` ICMS `− VAL:` DIFAL `− VAL:` PIS `− VAL:` COFINS `)` `[FAQ]` |

Conferência do exemplo com DIFAL: 1.000,00 − 120,00 − 73,17 − 14,52 − 66,88 = 725,43; CBS 6,53; IBS 0,73 `[FAQ]`.

### Operandos de alíquota de IBS e CBS (artigo 58580537245971)

- Os operandos `T:ALQ:000060` e `T:ALQ:000062` trazem a alíquota de IBS e de CBS da própria operação para dentro de uma fórmula `[FAQ]`.
- Caminho: regra de base com valor de origem 11; no detalhamento, Tipo de Regra = "05 - ID de Tributo"; Referência = "01 - Própria operação"; Id = 000060; Valor do Tributo = "7 - Alíquota"; sinal de mais; Id = 000062 `[FAQ]`.
- Versão citada: a partir da 12.1.2510 `[FAQ]`.

### IBS e CBS na base do ICMS, cenário híbrido (artigo 58395892061971)

Não é possível fazer só pela TES; o ICMS passa a ter uma regra no Configurador `[FAQ]`.

| Cadastro | Código | Conteúdo |
|---|---|---|
| Regra de alíquota | ALQTES | Valor de origem 06 (fórmula manual); tipo 1 - Percentual; fórmula `O:ALIQ_ICMS` `[FAQ]` |
| Regra de base | BASICM | Valor de origem 11; fórmula abaixo `[FAQ]` |
| Regra de cálculo | CLCICM | Tributo ICMS; início 01/01/2027; status "2 - Aprovado" `[FAQ]` |
| TES | — | `F4_ICM` = S `[FAQ]` |

Fórmula da base BASICM, como publicada:

`( O:BASE_ICMS * ( 100 + T:ALQ:000060 + T:ALIQ:000062 ) ) / ( 100 + ( ( A:ALQTES * ( T:ALQ:000060 + T:ALIQ:000062 ) ) / 100 ) )` `[FAQ]`

- Conferência: MATA410 > Outras Ações > Planilha, aba Nota Fiscal `[FAQ]`.
- O artigo cita a issue DSERFISI-19077 e pacotes para as releases 2310, 2410, 2510 e 2610 `[FAQ]`.

### Para a planilha

- A coluna "fórmula" das linhas de IBS e CBS deve registrar qual família de operandos foi usada (`O:VAL_...` ou `VAL:` mais código de regra), porque ela indica o cenário do ambiente `[inferência]` — deduzido das variações acima.
- A coluna "alíquota" de IBS e CBS é fixa nos exemplos de 2026 (0,10 e 0,90); "REGRA NCM" não aparece em nenhum exemplo de IBS e CBS `[inferência]`.

## Quando não se aplica

- Na fórmula BASICM o artigo alterna `T:ALQ:` e `T:ALIQ:`; o artigo de operandos usa só `T:ALQ:`. A grafia aceita deve ser confirmada no fonte antes de montar fórmula automaticamente.
- A data de início 01/01/2027 da regra CLCICM é a do exemplo; o artigo não discute a base legal.
- Redução de alíquota de IBS e CBS está em [[reducao-de-aliquota]]; IBS municipal em [[ibs-cbs-em-servicos-indop-e-ibs-municipal]].
- Não foi localizado artigo sobre alíquota de IBS por UF ou município de destino, nem sobre alíquotas definitivas depois de 2026.

## Fontes

- Central de Atendimento TOTVS, artigo 56857315409299 — "Como configurar o cálculo do CBS/IBS no Configurador de Tributos" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56857315409299 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 58580537245971 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/58580537245971 — atualizado em 2026-12-14, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 58395892061971 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/58395892061971 — atualizado em 2026-12-14, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigos 56520938233875 (atualizado em 2026-10-17), 56893547750419 (2026-12-04), 56892853818131 (2026-12-04), 56893894198675 (2026-12-04) e 56892015642387 (2026-12-09) — variações de fórmula — acesso em 2026-12-17.

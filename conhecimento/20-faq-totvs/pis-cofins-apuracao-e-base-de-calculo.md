---
titulo: PIS e COFINS — apuração, alíquota zero e ajustes na base de cálculo
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56864781171219 — Como calcular PIS e COFINS apuração no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56864781171219 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56892016161171 — PIS e COFINS com alíquota zero no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892016161171 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56867297813523 — Como deduzir o ICMS da base de PIS e COFINS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867297813523 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56867297967379 — IPI na base de PIS e COFINS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867297967379 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56867285371667 — ICMS ST na base de PIS e COFINS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867285371667 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, pis, cofins, base-de-calculo, formula]
---

# PIS e COFINS — apuração, alíquota zero e ajustes na base de cálculo

## Pergunta

Como parametrizar PIS e COFINS de apuração no Configurador, como tratar alíquota zero e como somar ou deduzir outros tributos (ICMS, IPI, ICMS-ST) da base?

## Resposta curta

PIS e COFINS de apuração são dois tributos com regras de cálculo próprias ("PIS Apuração" e "COFINS Apuração") `[FAQ]`. Somar ou deduzir outro tributo é feito na regra de base com valor de origem "11 - Fórmula Manual", usando o operando `VAL:` da regra de cálculo do outro tributo `[FAQ]`. Isso só funciona se o outro tributo também for calculado pelo Configurador `[FAQ]`. Alíquota zero é regra de alíquota com fórmula manual `O:ZERO` e CST adequado na escrituração `[FAQ]`.

## Detalhes

### Cadastros básicos (artigo 56864781171219)

1. Perfil de produto e perfil de participante `[FAQ]`.
2. Regra de base de cálculo `[FAQ]`.
3. Regra de alíquota `[FAQ]`.
4. Regra de escrituração `[FAQ]`.
5. Regra de cálculo "PIS Apuração" e regra de cálculo "COFINS Apuração" `[FAQ]`.

Exemplo: base de 1.000,00 resulta em PIS 16,50 e COFINS 76,00 (1,65% e 7,6%) `[FAQ]`.

### Deduzir o ICMS da base (artigo 56867297813523)

1. Regra de base com Valor de Origem = "11 - Fórmula Manual" `[FAQ]`.
2. Editar Fórmula: incluir `O:VAL_MERCADORIA` `[FAQ]`.
3. Incluir o sinal de menos `[FAQ]`.
4. Tipo de Regra = "05 - Regra de Tributo"; filtrar pela regra de cálculo do ICMS e selecionar o valor (`VAL`) `[FAQ]`.

- Sem dedução, o valor de origem é "01 - Valor da Mercadoria" `[FAQ]`.
- ICMS, PIS e COFINS precisam estar todos no Configurador para a dedução funcionar `[FAQ]`. Ver [[configurador-e-legado-prioridade-e-conflito]].

### Fórmulas de base vistas nos exemplos

| Situação | Fórmula |
|---|---|
| Dedução do ICMS | `( O:VAL_MERCADORIA − VAL:` regra do ICMS `)` `[FAQ]` |
| Com acessórios e dedução do ICMS | `( O:VAL_MERCADORIA + O:DESPESAS + O:FRETE - O:DESCONTO ) - VAL:` regra do ICMS `[FAQ]` |
| IPI na base | Mesma técnica, com sinal de mais e `VAL:` da regra do IPI `[FAQ]` |
| ICMS-ST | Mesma técnica com a regra do ICMS-ST `[FAQ]` |

Conferência numérica do exemplo com ICMS de 12%: base 1.000,00 − 120,00 = 880,00; PIS 14,52; COFINS 66,88 `[FAQ]`.

### Alíquota zero (artigo 56892016161171)

| Cadastro | Valor |
|---|---|
| Regra de alíquota, Valor de Origem | "06 - Fórmula Manual" `[FAQ]` |
| Detalhamento, Tipo de Regra | "01 - Valor de Origem" `[FAQ]` |
| Detalhamento, Consulta da Regra | `O:ZERO` `[FAQ]` |
| Regra de escrituração, CST de saída | 04 ou 06 `[FAQ]` |
| Regra de escrituração, CST de entrada | 73 `[FAQ]` |

### Alíquota e CST nos demais exemplos

- Alíquotas de PIS (1,65%) e COFINS (7,6%) cadastradas na regra por NCM, com alíquota `I:ALIQ_NCM` `[FAQ]`.
- CST 01 na saída tributada `[FAQ]`.
- No modo híbrido (PIS e COFINS pela TES), os operandos `O:VAL_PS2` e `O:VAL_CF2` levam os valores do legado para a base de IBS e CBS `[FAQ]`. Ver [[ibs-cbs-carga-automatica]].

### Para a planilha

- A coluna "fórmula" da aba "Jornada Unificada" é o lugar das bases compostas; a referência a outro tributo usa o código da regra de cálculo daquele tributo, que só existe depois de criada `[inferência]` — deduzido do operando `VAL:` seguido do código da regra.
- Por isso a ordem de criação importa: primeiro ICMS (e IPI, ICMS-ST), depois PIS e COFINS, depois IBS e CBS `[inferência]` — deduzido das dependências entre fórmulas.

## Quando não se aplica

- O artigo 56867285371667 tem título de "soma" do ICMS-ST na base, mas o passo descrito usa o sinal de menos; confirmar a intenção antes de usar.
- As telas do artigo de apuração estão em imagem; não há em texto os CST nem a incidência da escrituração.
- Foram localizados e não lidos: dedução do ICMS monofásico (56892015988627), dedução do ICMS diferido (56892605433363) e PIS e COFINS de autopeças (56891856209043).
- PIS e COFINS retidos são outro assunto; ver [[retencoes-na-nota-pcc-inss-irrf]].

## Fontes

- Central de Atendimento TOTVS, artigo 56864781171219 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56864781171219 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56521023435667.
- Central de Atendimento TOTVS, artigo 56892016161171 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892016161171 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56521006633491.
- Central de Atendimento TOTVS, artigo 56867297813523 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867297813523 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56520994928659.
- Central de Atendimento TOTVS, artigo 56867297967379 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867297967379 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56521023880083.
- Central de Atendimento TOTVS, artigo 56867285371667 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867285371667 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56521023832851.
- Exemplos numéricos: artigos 56520938233875 (atualizado em 2026-10-17), 56893547750419 (2026-12-04), 56892853818131 (2026-12-04) e 56891913405971 (2026-12-04), acesso em 2026-12-17.

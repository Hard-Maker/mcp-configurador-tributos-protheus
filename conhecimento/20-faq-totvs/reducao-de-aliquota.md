---
titulo: Redução de alíquota (campo F28_REDALI)
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56521002910867 — Campo Redução de Alíquota (F28_REDALI) no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56521002910867 (atualizado em 2026-10-17, acesso em 2026-12-17)"
  - "FAQ: artigo 56891908151315 — Como calcular IBS e CBS com redução de alíquota — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891908151315 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56893277038355 — CBS/IBS Regular cClasstrib 200022 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893277038355 (atualizado em 2026-12-04, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, aliquota, reducao-aliquota, f28, ibs, cbs]
---

# Redução de alíquota (campo F28_REDALI)

## Pergunta

Como aplicar uma redução percentual sobre a alíquota de um tributo, em vez de reduzir a base?

## Resposta curta

A regra de alíquota tem o campo "% Redução de Alíquota" (`F28_REDALI`), que define o percentual de redução aplicado sobre a alíquota original `[FAQ]`. Alíquota efetiva = alíquota nominal × (1 − redução) `[FAQ]`. O campo depende de expedição contínua aplicada `[FAQ]`. É o mecanismo usado para IBS e CBS com redução (exemplo: redução de 60%) `[FAQ]`.

## Detalhes

### Definição

- Help do campo: "% Redução de Alíquota" — define o percentual de redução a ser aplicado sobre a alíquota original `[FAQ]`.
- Serve para benefícios fiscais, incentivos regionais ou adequações legais `[FAQ]`.
- Disponível a partir da aplicação da expedição contínua indicada no artigo `[FAQ]`.

### Exemplo de ICMS

| Dado | Valor |
|---|---|
| Valor do produto | 1.000,00 `[FAQ]` |
| Alíquota original | 18% `[FAQ]` |
| Redução de alíquota | 33,33% `[FAQ]` |
| Alíquota efetiva | 18% × (1 − 33,33%) = 12% `[FAQ]` |
| ICMS | 1.000,00 × 12% = 120,00 (sem redução seria 180,00) `[FAQ]` |

### IBS e CBS com redução de alíquota

- Primeiro configura-se um dos cenários (100% Configurador ou híbrido); depois cria-se a regra de alíquota de IBS e de CBS com a redução `[FAQ]`.
- Exemplos com redução de 60%: 0,10% passa a 0,04%; 0,90% passa a 0,36% `[FAQ]`.
- As informações são gravadas em CJ3 e F2D `[FAQ]`.
- No XML do exemplo de tributação regular aparece `pRedAliq` 100.0000 com `pAliqEfet` 0 `[FAQ]`. A relação entre `F28_REDALI` e a tag `pRedAliq` é provável, mas não está afirmada em texto `[inferência]` — deduzido da coincidência de conceito entre o campo e a tag.

### Para a planilha

- A coluna "redução de alíquota" da aba "Jornada Unificada" corresponde a `F28_REDALI`, em percentual de redução (33,33 significa reduzir um terço) `[inferência]` — deduzido do help do campo e do exemplo.
- Redução de base e redução de alíquota são colunas e campos distintos; o mesmo benefício não deve ser lançado nas duas `[inferência]`.

## Quando não se aplica

- O texto do artigo diz que a redução "permite" base reduzida proporcionalmente, mas o exemplo aplica a redução sobre a alíquota; a forma de cálculo deve ser confirmada no fonte.
- O artigo 56521002910867 existe só na versão de 2026-10-17 e a tela do campo está em imagem.
- Os detalhes da regra de alíquota de IBS e CBS com redução estão só em imagem.

## Fontes

- Central de Atendimento TOTVS, artigo 56521002910867 — "Campo Redução de Alíquota (F28_REDALI) no Configurador de Tributos" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56521002910867 — atualizado em 2026-10-17, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56891908151315 — "Como calcular IBS e CBS com redução de alíquota?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891908151315 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56893277038355 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893277038355 — atualizado em 2026-12-04, acesso em 2026-12-17.

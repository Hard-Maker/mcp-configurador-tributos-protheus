---
titulo: Retenções na nota — PIS, COFINS e CSLL retidos, INSS, IRRF e FUNRURAL
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56521004189843 — Como calcular PIS, COFINS e CSLL retenção no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56521004189843 (atualizado em 2026-10-17, acesso em 2026-12-17)"
  - "FAQ: artigo 56892029293203 — Como calcular INSS no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892029293203 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56892559419795 — Siglas de PIS e COFINS na regra financeira e na regra fiscal de retenção — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892559419795 (atualizado em 2026-12-05, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, retencao, pcc, inss, irrf, funrural]
---

# Retenções na nota — PIS, COFINS e CSLL retidos, INSS, IRRF e FUNRURAL

## Pergunta

Como parametrizar tributos retidos no Configurador e por que a retenção calculada na nota não vira título?

## Resposta curta

Cada retenção é um tributo com perfis, regra de base, regra de alíquota e regra de cálculo `[FAQ]`. O cálculo na nota não gera título por si só: é preciso uma regra financeira vinculada à regra de cálculo `[FAQ]`. Para PIS e COFINS retidos, a regra fiscal usa os tributos `PISRET` e `COFRET` (`F2B_TRIB`), e a regra financeira usa as siglas exatas `PIS` e `COF` `[FAQ]`.

## Detalhes

### PIS, COFINS e CSLL retidos (artigo 56521004189843)

- Cadastros: perfis, regra de base, regra de alíquota e regra de cálculo para cada um dos três tributos `[FAQ]`.
- Exemplo: base de 1.000,00 resulta em PIS 6,50, COFINS 30,00 e CSLL 10,00 `[FAQ]`.
- Para gerar título, vincular regra financeira `[FAQ]`.

### INSS (artigo 56892029293203)

- Mesma sequência de cadastros `[FAQ]`.
- Exemplo: base de 1.000,00 resulta em INSS de 110,00 `[FAQ]`.
- Para gerar título, vincular regra financeira `[FAQ]`.

### Siglas e vínculo com o ID TOTVS (artigo 56892559419795)

| Onde | O que usar |
|---|---|
| Regra financeira | Siglas exatas `PIS` e `COF` `[FAQ]` |
| Regra fiscal de retenção, campo `F2B_TRIB` | `PISRET` e `COFRET`, vinculados ao ID TOTVS `[FAQ]` |

Ver [[id-totvs-e-cadastro-de-tributos]].

### Ligação com o Financeiro

- Os impostos só chegam ao Financeiro quando a regra financeira está vinculada à regra de cálculo do documento fiscal `[FAQ]`.
- Fornecedor e natureza não precisam ter os impostos parametrizados no cadastro quando se usa o Configurador `[FAQ]`.

Ver [[regra-financeira-vinculo-com-a-regra-fiscal]].

### Para a planilha

- As colunas "regra financeira", "regra de título" e "regra de retenção" da aba "Jornada Unificada" são obrigatórias, na prática, em toda linha de tributo retido que deva gerar título `[inferência]` — deduzido da exigência de regra financeira vinculada.
- Tributo de apuração e tributo retido são linhas distintas (PIS e `PISRET`, COFINS e `COFRET`) `[inferência]` — deduzido dos códigos de tributo diferentes.

## Quando não se aplica

- O artigo de PIS, COFINS e CSLL retidos existe só na versão de 2026-10-17 e tem as telas em imagem; não há em texto a regra de escrituração nem os limites de valor mínimo e de cumulatividade.
- IRRF (56867404004499) e FUNRURAL com INSS, GILRAT e SENAR (56890987930899) foram apenas localizados; não há fato extraído desses artigos.
- Foi localizado e não lido: devolução com FUNRURAL gerando NCC incorreta, que cita o campo `CJ2_DSTONF` (56521428349459).
- Regras de dedução, tabela progressiva, cumulatividade e fato gerador (caixa ou competência) estão em artigos de SIGAFIN localizados e não lidos.

## Fontes

- Central de Atendimento TOTVS, artigo 56521004189843 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56521004189843 — atualizado em 2026-10-17, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892029293203 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892029293203 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56520986518675.
- Central de Atendimento TOTVS, artigo 56892559419795 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892559419795 — atualizado em 2026-12-05, acesso em 2026-12-17. Versão anterior: artigo 56521404435347.
- Central de Atendimento TOTVS, artigo 56892071950611 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892071950611 — atualizado em 2026-12-09, acesso em 2026-12-17.

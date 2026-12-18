---
titulo: ICMS com redução de base — cálculo, parcela reduzida no livro e cBenef
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56891913405971 — Como configurar a redução de base do ICMS no FISA170 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891913405971 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56891828628499 — Tratativa do Campo Incidência da Regra de Escrituração sobre operação de redução — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891828628499 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56864938406291 — Como configurar o cBenef de redução de base no FISA170 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56864938406291 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56892031392915 — Documento de entrada com redução de base para consumo — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892031392915 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, icms, reducao-base, escrituracao, cbenef]
---

# ICMS com redução de base — cálculo, parcela reduzida no livro e cBenef

## Pergunta

Como configurar a redução de base de cálculo do ICMS, para onde vai a parcela reduzida no livro fiscal e como gerar o código de benefício (cBenef)?

## Resposta curta

A redução é feita na regra de base de cálculo; a alíquota segue normal (por NCM ou manual) `[FAQ]`. Na regra de escrituração, o campo Incidência Parcela Reduzida (`CJ2_IREDBS`) decide se a parcela reduzida vai para Isento (1) ou Outros (2); em branco, vai para Outros `[FAQ]`. O cBenef é gerado por cadastro de mensagem mais regra de ajuste de lançamento, e depende do código estar ativo na FISA156 `[FAQ]`.

## Detalhes

### Exemplo de cálculo (artigo 56891913405971)

Redução de 60%, ICMS 17%, PIS 1,65%, COFINS 7,6%, `MV_ESTADO` = SC, cliente em SC `[FAQ]`.

| Passo | Conta |
|---|---|
| Base do ICMS | 1.000,00 × 60% = 400,00 `[FAQ]` |
| ICMS | 400,00 × 17% = 68,00 `[FAQ]` |
| Base de PIS e COFINS | 1.000,00 − 68,00 = 932,00 `[FAQ]` |
| PIS | 932,00 × 1,65% = 15,38 `[FAQ]` |
| COFINS | 932,00 × 7,6% = 70,83 `[FAQ]` |

No texto do artigo, "redução de 60%" resulta em base de 400,00, isto é, 40% do valor. A forma de digitar o percentual no campo (percentual reduzido ou percentual que permanece) não está em texto e precisa ser confirmada no fonte.

### Cadastros

- Regra por NCM com três linhas (ICMS 17%, PIS 1,65%, COF 7,6%), todas de SC para SC e origem "*" `[FAQ]`.
- Regra de alíquota: `I:ALIQ_NCM` `[FAQ]`.
- Regras de base, de escrituração e de cálculo de ICMS, PIS e COFINS: em imagem; os perfis são os mesmos para os três tributos `[FAQ]`.
- Com os IDs TOTVS padrão, a gravação cai nos mesmos campos da TES em SD2, SF2, SF3 e SFT `[FAQ]`.

### Parcela reduzida no livro (artigo 56891828628499)

- O campo Incidência da regra de escrituração recebe o mesmo tratamento do campo Livro Fiscal da TES `[FAQ]`.
- A regra de escrituração alimenta SFT e SF3 `[FAQ]`.
- `CJ2_IREDBS` (Incidência Parcela Reduzida): 1 = Isento; 2 = Outros `[FAQ]`.
- Campo vazio em operação com redução: a parcela reduzida é gravada em Outros `[FAQ]`.

| Incidência | Incidência Parcela Reduzida | Combinação citada |
|---|---|---|
| Tributado | em branco ou outros | Parcela reduzida em Outros `[FAQ]` |
| Tributado | Isento | Parcela reduzida em Isento `[FAQ]` |
| Tributado e Outros | Isento | Exemplo 3 do artigo `[FAQ]` |
| Tributado, Isento e Outros | Isento | Exemplo 4: a coluna isento soma a base e a parcela reduzida `[FAQ]` |

### cBenef na redução de base (artigo 56864938406291)

- O código (exemplo: SC820003) pode ser digitado ou importado pela função `U_IMPSPED` (tabela 5.2) `[FAQ]`.
- Na rotina FISA156, o registro do código não pode ter data fim; com data fim o cBenef não é aplicado `[FAQ]`.
- No Configurador: cadastro de mensagem e regra de ajuste de lançamento (tabela 5.2) `[FAQ]`.
- Os dados são gravados na tabela CDV `[FAQ]`.

### Para a planilha

| Coluna da "Jornada Unificada" | Origem |
|---|---|
| Redução de base | Regra de base de cálculo `[FAQ]` |
| Parcela reduzida | `CJ2_IREDBS`: Isento ou Outros `[FAQ]` |
| Incidência no livro | Campo Incidência da regra de escrituração `[FAQ]` |

## Quando não se aplica

- A redução de alíquota é outro mecanismo; ver [[reducao-de-aliquota]].
- O exemplo numérico da coluna "ICMS isento" no artigo 56891828628499 tem soma incoerente (350,00 + 350,00 = 1.000,00); os valores de gravação estão só em imagem.
- As telas de regra de base (onde o percentual é digitado) estão só em imagem.

## Fontes

- Central de Atendimento TOTVS, artigo 56891913405971 — "Como configurar a redução de base do ICMS no fisa170?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891913405971 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56520938335635.
- Central de Atendimento TOTVS, artigo 56891828628499 — "Tratativa do Campo Incidência da Regra de Escrituração sobre operação de redução" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891828628499 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56520991816339.
- Central de Atendimento TOTVS, artigo 56864938406291 — "Como configurar o cBenef de redução de base no Fisa170?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56864938406291 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56520947220499.
- Central de Atendimento TOTVS, artigo 56892031392915 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892031392915 — atualizado em 2026-12-09, acesso em 2026-12-17.

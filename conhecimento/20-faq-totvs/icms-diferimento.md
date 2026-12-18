---
titulo: ICMS diferido — parcial (CST 51) e total (CST 53)
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 57811137807635 — Como configurar o Diferimento parcial do ICMS no FISA170 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/57811137807635 (atualizado em 2026-11-22, acesso em 2026-12-17)"
  - "FAQ: artigo 56867276552467 — Como calcular ICMS diferido 100% com CST 53 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867276552467 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, icms, diferimento, escrituracao]
---

# ICMS diferido — parcial (CST 51) e total (CST 53)

## Pergunta

Como parametrizar o diferimento do ICMS no Configurador de Tributos?

## Resposta curta

O diferimento é informado na regra de escrituração, no campo de percentual do diferimento, junto com a incidência e o CST `[FAQ]`. Base e alíquota são cadastradas como num ICMS normal `[FAQ]`. No exemplo de diferimento parcial: incidência tributado, percentual de diferimento 29,41% e CST 51 `[FAQ]`.

## Detalhes

### Diferimento parcial (artigo 57811137807635, exemplo de SP)

| Cadastro | Valor |
|---|---|
| Parâmetros | `MV_ESTADO` = SP; `MV_RNDSOBR` = `.T.` `[FAQ]` |
| TES | CFOP 5102; gera duplicata = sim `[FAQ]` |
| Regra de base | `O:VAL_MERCADORIA - O:DESCONTO + O:FRETE + O:SEGURO + O:DESPESAS` `[FAQ]` |
| Regra de alíquota | Informada manualmente, 18% `[FAQ]` |
| Regra de escrituração | Incidência = Tributado; Percentual do Diferimento = 29,41%; CST = 51 `[FAQ]` |
| IBS e CBS da mesma operação | cClassTrib 515001 `[FAQ]` |
| Gravação | Livro fiscal e CJ3 `[FAQ]` |

Contas do artigo: 1.000,00 × 18% = 180,00; o artigo apresenta 127,06 como resultado do diferimento de 29,41% `[FAQ]`. Como 180,00 × 29,41% = 52,94 e 180,00 − 52,94 = 127,06, o valor 127,06 corresponde ao ICMS que permanece devido, e não à parcela diferida `[inferência]` — deduzido da aritmética; o rótulo do artigo ("ICMS diferido") parece trocado.

- O artigo pede que o grupo de campos numéricos siga as casas decimais do valor unitário `[FAQ]`. Ver [[casas-decimais-e-arredondamento]].

### Diferimento de 100% com CST 53 (artigo 56867276552467, exemplo da PB)

| Cadastro | Valor |
|---|---|
| Parâmetro | `MV_ESTADO` = PB; cliente na PB `[FAQ]` |
| Produto | Álcool; o NCM precisa estar cadastrado na tabela SYD `[FAQ]` |
| TES | Calcula ICMS = não; Livro fiscal ICMS = outros; CFOP 5652; CST 53 `[FAQ]` |
| Dados do teste | Quantidade 10; valor unitário 2,78; total 27,80; base do ICMS 10; alíquota 1,22; ICMS 0,12 `[FAQ]` |

- O sistema usa a TES para compor o CFOP `[FAQ]`.
- No teste, a base (10) é a quantidade e a alíquota (1,22) resulta em 0,12, o que indica cálculo por unidade de medida (combustível) `[inferência]` — deduzido dos números; o artigo não explica.

### Para a planilha

- A coluna "diferimento" da aba "Jornada Unificada" corresponde ao percentual de diferimento da regra de escrituração `[inferência]` — deduzido do campo citado no exemplo parcial.
- CST 51 aparece no diferimento parcial e CST 53 no exemplo de combustível com diferimento total `[FAQ]`.

## Quando não se aplica

- O nome técnico do campo de percentual de diferimento (CJ2) não aparece em texto.
- Todas as telas de perfis e regras do exemplo de CST 53 estão em imagem.
- Foram localizados e não lidos em detalhe: "ICMS diferido parcial CST 53" (56863160397715), "cBenef ICMS Diferido 100% forma híbrida" (57811851161619), "Como descontar o ICMS diferido da base do PIS/COFINS" (56892605433363) e "NF de importação do Paraná com ICMS diferido" (56893817923347).

## Fontes

- Central de Atendimento TOTVS, artigo 57811137807635 — "Como configurar o Diferimento parcial do ICMS no FISA170?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/57811137807635 — atualizado em 2026-11-22, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56867276552467 — "Como calcular ICMS diferido 100% com CST 53?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867276552467 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56520989806611.

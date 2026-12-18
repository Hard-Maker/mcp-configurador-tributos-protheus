---
titulo: Como parametrizar o IPI
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56892036843411 — Como calcular IPI no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892036843411 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56893547750419 — Como calcular FECP nas operações com ICMS no FISA170 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893547750419 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56863648448659 — Diferencial de alíquotas base dupla sem deduzir o ICMS próprio — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863648448659 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56865052996243 — Venda com o mesmo CFOP para fins diferentes — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56865052996243 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, ipi, parametrizacao]
---

# Como parametrizar o IPI

## Pergunta

Quais cadastros são necessários para calcular o IPI pelo Configurador e como ele entra na base de outros tributos?

## Resposta curta

Tributo de IPI, quatro perfis, regra de base (por exemplo, valor da mercadoria), regra de alíquota (manual ou pela regra por NCM), regra de escrituração e regra de cálculo `[FAQ]`. O CFOP do perfil de operação tem de ser o da TES, e o cálculo do Configurador prevalece sobre a TES `[FAQ]`. Nos exemplos, o IPI soma no total da nota e na duplicata `[FAQ]`.

## Detalhes

### Passos do artigo principal

1. Cadastro do produto e do tributo de IPI `[FAQ]`.
2. Perfil de produto e perfil de operação; o perfil de operação deve ter o mesmo CFOP da TES, senão o cálculo não aparece `[FAQ]`.
3. Perfil de participante com o cliente ou fornecedor da operação `[FAQ]`.
4. Regra de base de cálculo conforme o valor que compõe a base (exemplo: valor da mercadoria) `[FAQ]`.
5. Regra de alíquota: cadastrada na própria regra ou na regra por NCM, aba de alíquota por tributo `[FAQ]`.
6. Regra de escrituração `[FAQ]`.
7. Regra de Cálculo - Documento Fiscal; para levar o valor à coluna "Outros", editar a fórmula na aba Outros do detalhamento da fórmula de cálculo `[FAQ]`.
8. TES do exemplo com CFOP 5102 `[FAQ]`.
9. Gravação: CD2, SF3 e SFT conforme a configuração `[FAQ]`.

### Valores usados em exemplos

| Cadastro | Valor |
|---|---|
| Regra de base | `O:VAL_MERCADORIA` `[FAQ]`; ou mercadoria + frete `[FAQ]` |
| Regra de alíquota | `I:ALIQ_NCM` `[FAQ]` |
| Regra por NCM | Origem UF para todas as UFs (exemplos: "RJ para **", "SP para Todos"), com origem do produto `[FAQ]` |
| Escrituração (saída tributada) | Incidência = tributado; total NF = 6; CST 50 `[FAQ]` |
| Escrituração (entrada para consumo) | Livro = outros; soma no total da NF e na duplicata `[FAQ]` |

- O valor "total NF = 6" aparece assim no artigo, sem a descrição da opção `[FAQ]`. Pelo contexto do outro exemplo (IPI soma no total e na duplicata), é provável que 6 seja essa opção `[inferência]` — a lista de opções do campo precisa vir do fonte.

### IPI na base de outros tributos

- ICMS com IPI na base (venda para consumo): regra de base específica "ICMS + IPI na base" `[FAQ]`. Ver [[tes-inteligente-e-mesmo-cfop-para-fins-diferentes]].
- PIS e COFINS com IPI na base: fórmula manual somando `VAL:` da regra de IPI `[FAQ]`. Ver [[pis-cofins-apuracao-e-base-de-calculo]].
- A base de IBS e CBS da carga automática subtrai `O:VAL_IPI_TRIBUTADO` em uma das versões da fórmula `[FAQ]`. Ver [[ibs-cbs-base-de-calculo-e-aliquotas]].

### Para a planilha

- A alíquota de IPI pertence à aba "Regras por NCM" (uma linha por NCM e origem), com a coluna de alíquota da "Jornada Unificada" como "REGRA NCM" `[inferência]` — deduzido do uso de `I:ALIQ_NCM` nos exemplos.

## Quando não se aplica

- Quase todas as telas do artigo principal estão em imagem, inclusive a fórmula da aba Outros.
- O artigo não cita CST de IPI; os CST acima vêm de outros exemplos.
- Não foi localizado artigo sobre IPI de devolução, IPI por pauta ou IPI de estabelecimento equiparado a industrial.

## Fontes

- Central de Atendimento TOTVS, artigo 56892036843411 — "Como calcular IPI no Configurador de Tributos?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892036843411 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56520952802707.
- Central de Atendimento TOTVS, artigos 56893547750419 (atualizado em 2026-12-04), 56863648448659 (2026-12-04) e 56865052996243 (2026-12-09) — exemplos com IPI — acesso em 2026-12-17.

---
titulo: Por que a regra de cálculo não calcula o tributo na nota
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "FAQ: Como garantir o cálculo correto do tributo na nota fiscal utilizando a Regra de Cálculo — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892136462483 (artigo 56892136462483, atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: Como calcular IPI no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892036843411 (artigo 56892036843411, atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: Como calcular o ICMS próprio em operações de entrada e saída — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892013122835 (artigo 56892013122835, atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: Como confirmar se os impostos estão sendo gerados pelo Configurador de Tributos ou TES — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892171078163 (artigo 56892171078163, atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: Como utilizar uma alíquota de ISS por Município — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56865038860307 (artigo 56865038860307, atualizado em 2026-12-04, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, diagnostico, perfis, regra-tributaria]
---

# Por que a regra de cálculo não calcula o tributo na nota

## Pergunta

A regra foi cadastrada no Configurador de Tributos, mas o tributo não aparece (ou aparece o cálculo do legado) no pedido de venda ou no documento de entrada. O que conferir?

## Resposta curta

A regra só é aplicada se estiver aprovada e se os dados da nota se enquadrarem nos quatro perfis vinculados a ela: origem/destino, participante, operação e produto `[FAQ]`. O erro mais citado nos artigos é o CFOP do perfil de operação diferente do CFOP da TES usada no documento `[FAQ]`. Sem enquadramento, o sistema cai nos cadastros tradicionais (legado) `[FAQ]`.

## Detalhes

### Lista de conferência

| Ordem | O que conferir | O que o artigo exige |
|---|---|---|
| 1 | Status da regra | Só a regra aprovada calcula em nota real; em teste, o cálculo aparece apenas no Simulador `[FAQ]`. Ver [[status-e-vigencia-da-regra-de-calculo]]. |
| 2 | Perfil de origem/destino | Define a UF de origem e a de destino da nota `[FAQ]`. |
| 3 | Perfil de participante | Precisa conter o cliente ou fornecedor do documento `[FAQ]`. |
| 4 | Perfil de operação — CFOP | O CFOP do perfil tem de ser o mesmo CFOP da TES `[FAQ]`. Se for diferente, o cálculo não aparece no documento `[FAQ]`. |
| 5 | Perfil de operação — tipo de operação | Informar somente quando for preciso restringir; caso contrário, manter "TODOS" `[FAQ]`. |
| 6 | Perfil de operação — código de serviço | Se o produto tem código de serviço em `B1_CODISS`, o mesmo código precisa estar no perfil de operação `[FAQ]`. |
| 7 | Perfil de produto | Precisa conter todos os produtos que terão o cálculo `[FAQ]`. |

### Regras de apoio citadas em outros artigos

- No cálculo pelo Configurador, a única validação feita dentro do cadastro de TES (MATA080) é o CFOP `[FAQ]`.
- O cálculo do Configurador se sobrepõe ao da TES, mesmo que os campos de cálculo da TES estejam habilitados `[FAQ]`.
- Para ISS com alíquota por município, o pedido de venda precisa ter `C5_ESTPRES` e `C5_MUNPRES` preenchidos; sem eles o sistema não aplica a alíquota do município `[FAQ]`. Ver [[iss-e-aliquota-por-municipio]].
- As regras de IBS e CBS criadas pela carga automática nascem em teste e com vigência de 2026; enquanto não forem aprovadas e a vigência não cobrir a data do documento, não calculam `[FAQ]`. Ver [[ibs-cbs-carga-automatica]].
- O orçamento de vendas (MATA415) não passa pela validação do Configurador `[FAQ]`. Ver [[onde-o-configurador-atua-menu-e-rotinas]].

### Recomendação do artigo

- Validar os perfis antes de aprovar a regra, porque qualquer perfil configurado de forma incorreta impede o cálculo `[FAQ]`.

### Para a planilha

- Cada linha da aba "Jornada Unificada" precisa de quatro perfis coerentes entre si e de um CFOP que exista na TES da operação; uma linha sem um dos perfis não produz regra aplicável `[inferência]` — deduzido da exigência de enquadramento simultâneo nos quatro perfis.

## Quando não se aplica

- Os artigos não tratam de regra que calcula valor errado (apenas de regra que não é aplicada).
- Não foi localizado artigo que explique o tributo calculado em dobro (legado e Configurador ao mesmo tempo). Ver [[configurador-e-legado-prioridade-e-conflito]].
- Os artigos divergem sobre o código numérico do status aprovado; ver a nota de status.

## Fontes

- Central de Atendimento TOTVS, artigo 56892136462483 — "Como garantir o cálculo correto do tributo na nota fiscal utilizando a Regra de Cálculo no Configurador de Tributos?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892136462483 — atualizado em 2026-12-05, acesso em 2026-12-17. Versão anterior: artigo 56520985963155.
- Central de Atendimento TOTVS, artigo 56892036843411 — "Como calcular IPI no Configurador de Tributos?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892036843411 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892013122835 — "Como calcular o ICMS próprio em operações de entrada e saída?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892013122835 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892171078163 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892171078163 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56865038860307 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56865038860307 — atualizado em 2026-12-04, acesso em 2026-12-17.

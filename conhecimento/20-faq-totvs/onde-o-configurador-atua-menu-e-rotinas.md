---
titulo: Onde o Configurador atua — menu, rotinas atendidas e o que fica de fora
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "FAQ: Como incluir o Configurador de Tributos no menu — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892097833491 (artigo 56892097833491, atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: Configurador de Tributos (FISA170) no Orçamento de Vendas (MATA415) — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56862814384915 (artigo 56862814384915, atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: Integração do Importador XML com o Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893953126163 (artigo 56893953126163, atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: Configurador de Tributos (CFGTRIB) na Importação — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863071981971 (artigo 56863071981971, atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: Como desativar mensagens de alerta da Reforma Tributária no Protheus — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56894168960275 (artigo 56894168960275, atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, menu, rotinas, suporte]
---

# Onde o Configurador atua — menu, rotinas atendidas e o que fica de fora

## Pergunta

Onde fica o Configurador de Tributos no menu, em quais rotinas o cálculo dele é aplicado e onde ele não é aplicado?

## Resposta curta

O caminho é Livros Fiscais > Atualizações > Facilitadores > Configurador de Tributos `[FAQ]`. O cálculo atende os documentos de saída (MATA460) e de entrada (MATA103) e, no Faturamento, é validado no pedido de venda (MATA410); o orçamento de vendas (MATA415) não passa pelo Configurador `[FAQ]`.

## Detalhes

### Menu

- Caminho: Módulo Livros Fiscais > Atualizações > Facilitadores > Configurador de Tributos `[FAQ]`.
- Se a opção não aparecer, é preciso atualizar o menu, escolhendo o módulo Livros Fiscais na configuração `[FAQ]`.

### Rotinas em que o cálculo é aplicado, segundo os artigos

| Rotina | O que o artigo afirma |
|---|---|
| MATA460 (documento de saída) | Atendida pelo Configurador `[FAQ]` |
| MATA103 (documento de entrada) | Atendida pelo Configurador `[FAQ]` |
| MATA410 (pedido de venda) | É onde a validação acontece no Faturamento `[FAQ]` |
| COMXCOL (monitor do Importador XML) | Carrega os impostos das regras ao informar o CFOP de entrada ou a TES `[FAQ]`. Ver [[importador-xml-e-documento-de-entrada]]. |
| SIGAEIC (importação) | Os tributos já calculados pelo EIC entram no Configurador por operandos de integração `[FAQ]`. Ver [[importacao-sigaeic-operandos-de-integracao]]. |
| SIGAGFE (frete embarcador) | Usa o simulador pelo programa `CALLCONFIG` `[FAQ]`. Ver [[simulador-e-log-para-investigar-calculo]]. |

### O que fica de fora

- O orçamento de vendas (MATA415) não realiza a validação do Configurador `[FAQ]`.
- O artigo não oferece alternativa para simular os tributos no orçamento `[FAQ]`.

### Alerta da reforma tributária

- A mensagem de alerta sobre a reforma tributária exibida no Protheus não pode ser desativada; a TOTVS informa que a manterá ativa por mais algum tempo `[FAQ]`.

## Quando não se aplica

- A lista de rotinas acima reúne o que os artigos lidos afirmam; não é uma lista oficial completa de rotinas integradas.
- Existe um segundo artigo, do Financeiro, que cita o Configurador no menu do módulo Financeiro (artigo 56892669552787); ele foi localizado na busca, mas não foi lido em detalhe.
- Foram localizados artigos sobre TMS (56892521375891) e sobre a reforma no SIGAGFE (56892409227539) que não foram lidos em detalhe.

## Fontes

- Central de Atendimento TOTVS, artigo 56892097833491 — "Como incluir o Configurador de Tributos no menu?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892097833491 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56521007747219.
- Central de Atendimento TOTVS, artigo 56862814384915 — "Configurador de Tributos (FISA170) no Orçamento de Vendas (MATA415)" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56862814384915 — atualizado em 2026-12-05, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56893953126163 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893953126163 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56863071981971 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863071981971 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56894168960275 — "Como desativar mensagens de alerta da Reforma Tributária no Protheus?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56894168960275 — atualizado em 2026-12-09, acesso em 2026-12-17.

---
titulo: Operandos de integração — receber base, alíquota e valor já calculados
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "TDN: CFGTRIB - Operandos de Integração — https://tdn.totvs.com/pages/releaseview.action?pageId=932351237 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: MATA920 - Documentos Fiscais de Saída — https://tdn.totvs.com/pages/releaseview.action?pageId=702352726 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: MATA116 - Programa de digitação de Nota Fiscal de conhecimento de Frete - Rotina Automática — https://tdn.totvs.com/pages/releaseview.action?pageId=6085187 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: F1 da integração Protheus x PDV OMNI — https://tdn.totvs.com/pages/releaseview.action?pageId=861568709 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, integracao, operandos, execauto]
---

# Operandos de integração — receber base, alíquota e valor já calculados

## Resumo

Os operandos de integração permitem que o Configurador receba e grave valores de tributo calculados fora dele (por outro sistema, por uma integração ou já presentes nos campos do documento), em vez de recalculá-los. São três: `O:BASE_INTEGRACAO`, `O:ALIQUOTA_INTEGRACAO` e `O:VALOR_INTEGRACAO`. Só funcionam em tributos legados, isto é, com ID TOTVS amarrado, e devem ser o único conteúdo da fórmula. São relevantes para lançar documentos a partir de XML preservando os valores destacados.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

- Os operandos foram criados dentro do Configurador para que valores informados externamente alimentem o cálculo. `[TDN]`
- O tributo precisa ter ID TOTVS (`F2C_CODIGO`), porque os valores precisam de uma origem válida: valor calculado antes pelo TES ou vindo dos campos de imposto de `SD1`/`SD2`. `[TDN]`
- Configuração: as regras de base e de alíquota usam Valor Origem "11 - Fórmula Manual" e o operando é colocado na fórmula: `O:BASE_INTEGRACAO` na regra de base, `O:ALIQUOTA_INTEGRACAO` na regra de alíquota e `O:VALOR_INTEGRACAO` na regra de cálculo. `[TDN]`
- Para a integração funcionar, o operando precisa estar configurado nas três regras: base, alíquota e cálculo. `[TDN]`
- Na integração por rotina automática de documentos de saída (`MATA920`, via `MSExecAuto`), os novos tributos são gravados nas tabelas `F2D` e `CJ3`. `[TDN]`
- Na rotina automática de conhecimento de frete (`MATA116`), os valores devem ser enviados como totalizadores, isto é, valor total do imposto para o documento, e não por item; o sistema os distribui entre os itens. `[TDN]`
- Os valores enviados só são gravados quando o Configurador usa os operandos de integração; caso contrário, o tributo é calculado pelas regras do Configurador. `[TDN]`
- A documentação de integração (`MATA920`) lista entre os campos trafegados: MVA, índice auxiliar do MVA, pauta, percentual de majoração, índice auxiliar da majoração e alíquota por regra de NCM. `[TDN]`

## O que pode, o que deve e o que não pode

- Deve: usar tributo com ID TOTVS. `[TDN]`
- Deve: configurar o operando nas três regras (base, alíquota e cálculo). `[TDN]`
- Não pode: combinar o operando de integração com outros cálculos na mesma fórmula; o uso é exclusivo. `[TDN]`
- Não pode: usar em tributo genérico (sem ID TOTVS); os operandos só funcionam em tributos legados. `[TDN]`
- Atenção: a integração de vendas do PDV acusa erro informando que o tributo não possui operando de integração quando a venda chega sem essa configuração. `[TDN]`

## Relação com a planilha modelo

- Quando o objetivo é escriturar exatamente os valores do XML (entrada de terceiros, por exemplo), a linha da "Jornada Unificada" pode ter BASE DE CALCULO, ALIQUOTA e fórmula preenchidas com os operandos de integração em vez de uma regra de cálculo própria. `[inferência]` — deduzido da finalidade declarada dos operandos; o TDN não trata da planilha.
- Essa saída não serve para IBS, CBS ou outro tributo sem ID TOTVS, se o cadastro do cliente os tiver como genéricos. `[inferência]` — deduzido da exigência de ID TOTVS; conferir o ID dos tributos da reforma em [[cadastro-de-tributos-e-id-totvs]].

## A validar

- Sintaxe exata da fórmula de `O:VALOR_INTEGRACAO` na regra de cálculo e se há exemplo para documentos de saída (o trecho cita exemplo apenas para entrada).
- Como os valores chegam em lançamento manual (`MATA103`) e em importação de XML, além das rotinas automáticas citadas.
- Quais IDs TOTVS aceitam os operandos e se os tributos da reforma têm ID que os habilite.
- Critério de rateio dos totalizadores entre os itens.

## Fontes

- TDN: CFGTRIB - Operandos de Integração — https://tdn.totvs.com/pages/releaseview.action?pageId=932351237 (acesso em 2026-12-17, via trechos de busca)
- TDN: MATA920 - Documentos Fiscais de Saída — https://tdn.totvs.com/pages/releaseview.action?pageId=702352726 (acesso em 2026-12-17, via trechos de busca)
- TDN: MATA116 - Programa de digitação de Nota Fiscal de conhecimento de Frete - Rotina Automática — https://tdn.totvs.com/pages/releaseview.action?pageId=6085187 (acesso em 2026-12-17, via trechos de busca)
- TDN: F1 da integração Protheus x PDV OMNI — https://tdn.totvs.com/pages/releaseview.action?pageId=861568709 (acesso em 2026-12-17, via trechos de busca)

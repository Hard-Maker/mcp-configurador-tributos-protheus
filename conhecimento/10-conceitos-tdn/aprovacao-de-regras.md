---
titulo: Status e aprovação de regras tributárias
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Simulador Comparativo — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Simulador+Comparativo (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CLASSTRIB - Classificação Tributária by Systax — https://tdn.totvs.com/pages/releaseview.action?pageId=727362166 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Release 12.1.2410 - Expedição em Outubro/2024 — https://tdn.totvs.com/pages/releaseview.action?pageId=836052340 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, status, aprovacao, homologacao]
---

# Status e aprovação de regras tributárias

## Resumo

A partir da versão 12.1.2510, as regras tributárias têm um campo de status com dois valores: 1 - Em teste e 2 - Aprovada. As regras criadas pela carga automática de CBS/IBS nascem em teste. O status é o que permite parametrizar e simular sem afetar a operação: o Simulador Comparativo deixa escolher se as regras em teste entram na simulação. O TDN tem uma página própria, "CFGTRIB - Mecanismo de aprovação de regra", cujo conteúdo não foi obtido.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

- A partir da versão 12.1.2510, as regras tributárias passam a ter o campo "status", que define se a regra está 1 - Em teste ou 2 - Aprovada. `[TDN]`
- Na regra de cálculo, o campo é `F2B_STATUS`; as regras da carga automática de CBS/IBS são gravadas com 1 - Em Teste. `[TDN]`
- No Simulador Comparativo, quando o ambiente tem o mecanismo de aprovação de regras, aparece a opção "Regras em teste", para o usuário decidir se a simulação considera as regras em fase de teste. `[TDN]`
- Na integração com a Classificação Tributária by Systax, as regras recebidas são validadas e precisam ser aprovadas para valer em produção; a aprovação pode ser manual, regra a regra, ou automática, e a regra aprovada é integrada ao Configurador e aparece no cadastro Regra de Cálculo - Documento Fiscal. `[TDN]`
- Ainda nessa integração, uma regra aprovada indevidamente e não usada em documento fiscal pode ser estornada, voltando a pendente. `[TDN]`

## O que pode, o que deve e o que não pode

- Deve: aprovar as regras da carga de CBS/IBS para que deixem de estar em teste. `[inferência]` — deduzido de a carga gravar status 1 - Em Teste; o efeito do status em nota real não foi lido no TDN.
- Pode: simular com ou sem as regras em teste. `[TDN]`
- Pode: estornar regra da Systax aprovada por engano, desde que não usada em documento fiscal. `[TDN]`

## Relação com a planilha modelo

- Coluna STATUS da "Jornada Unificada": correspondência provável com `F2B_STATUS`, cujos valores são 1 - Em teste e 2 - Aprovada. `[inferência]` — o campo está documentado; a ligação com a coluna é dedução pelo nome.
- Fluxo sugerido para a ferramenta: gravar as regras como "Em teste", validar pelo Simulador Comparativo com a opção "Regras em teste" e só então aprovar. `[inferência]` — composição dos recursos descritos nas páginas do status e do simulador.

## A validar

- Conteúdo da página "CFGTRIB - Mecanismo de aprovação de regra": como se aprova (ação de menu, em lote ou individual), quem pode aprovar e como a aprovação é registrada.
- Efeito do status no cálculo real: material de terceiros afirma que a regra só vale em nota real depois de aprovada e que regra aprovada não volta para teste; não confirmado no TDN.
- Se as regras de base, de alíquota e de escrituração também têm status, ou só a regra de cálculo.
- Status com que nasce uma regra incluída manualmente na 12.1.2510.
- Se regra em teste é considerada no Simulador de Operações.

## Fontes

- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Simulador Comparativo — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Simulador+Comparativo (acesso em 2026-12-17, via trechos de busca)
- TDN: CLASSTRIB - Classificação Tributária by Systax — https://tdn.totvs.com/pages/releaseview.action?pageId=727362166 (acesso em 2026-12-17, via trechos de busca)
- TDN: Release 12.1.2410 - Expedição em Outubro/2024 — https://tdn.totvs.com/pages/releaseview.action?pageId=836052340 (acesso em 2026-12-17, via trechos de busca)

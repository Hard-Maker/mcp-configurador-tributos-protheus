---
titulo: Regra de base de cálculo (FISA161)
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cadastro de Regras de Cálculo no Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/releaseview.action?pageId=887731155 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Regra por NCM - Margem de Valor Agregado e Alíquota do Tributo — https://tdn.totvs.com/pages/releaseview.action?pageId=942052674 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo de ICMS ST — https://tdn.totvs.com.br/pages/releaseview.action?pageId=754953443 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - ICMS Desonerado deduzido do Total do Documento Fiscal — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+ICMS+Desonerado+deduzido+do+Total+do+Documento+Fiscal (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo Difal Base Simples — https://tdn.totvs.com/pages/releaseview.action?pageId=749048526 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, base-de-calculo, reducao-de-base, fisa161]
---

# Regra de base de cálculo (FISA161)

## Resumo

A Regra de Base de Cálculo (rotina `FISA161`, tabela `F27`) define de que valor parte a base do tributo, o que é somado ou subtraído dela e se há redução. O ponto de partida é o campo Valor Origem; sobre ele agem as adições e deduções (desconto, frete, seguro, despesas, ICMS desonerado, ICMS retido) e a redução de base, com ordem configurável. Quando nenhuma opção fixa atende, usa-se a opção 11 - Fórmula Manual.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Valor Origem

Campo que informa qual valor será usado como base de cálculo. `[TDN]`

| Código | Opção |
|---|---|
| 1 | Valor da Mercadoria `[TDN]` |
| 2 | Quantidade `[TDN]` |
| 3 | Valor Contábil `[TDN]` |
| 4 | Valor do Crédito `[TDN]` |
| 5 | Base de ICMS `[TDN]` |
| 6 | Base Original do ICMS `[TDN]` |
| 7 | Valor do ICMS `[TDN]` |
| 8 | Valor do Frete `[TDN]` |
| 9 | Valor da Duplicata `[TDN]` |
| 10 | Valor total do Item `[TDN]` |
| 11 | Fórmula Manual `[TDN]` |

- Páginas mais antigas listam só as opções 1 a 4; as mais recentes acrescentam as demais. A lista varia conforme a versão da página. `[TDN]`
- O campo Unidade só é habilitado quando o Valor Origem é 2 - Quantidade. `[TDN]`

### Adições e deduções

- Seção em que se definem as adições e subtrações aplicadas sobre o valor de origem escolhido. `[TDN]`
- A página de boas práticas lista como itens dessa seção: desconto, frete, seguro, despesas e a aplicação do ICMS Desonerado e/ou do ICMS Retido na base. `[TDN]`
- Cada item tem a própria ação na base:

| Campo | Opções |
|---|---|
| Desconto | 1 - Sem Ação; 2 - Subtrai; 3 - Soma `[TDN]` |
| Seguro | 1 - Sem Ação; 2 - Subtrai; 3 - Soma `[TDN]` |
| Despesas | 1 - Sem Ação; 2 - Subtrai; 3 - Soma `[TDN]` |
| ICMS Desonerado | 1 - Sem Ação; 2 - Subtrai; 3 - Soma `[TDN]` |

### Redução de base

- Informa-se o percentual de redução e a ordem em relação às adições e deduções. `[TDN]`

| Código | Ordem |
|---|---|
| 1 | Reduz antes das adições/deduções `[TDN]` |
| 2 | Reduz depois das adições/deduções `[TDN]` |

- Exemplo da documentação: cenário de ICMS desonerado com redução de base de cálculo de 60%. `[TDN]`

### Fórmula manual

- Ao escolher 11 - Fórmula Manual, é obrigatório definir a fórmula na aba "Detalhamento da Fórmula do Cálculo". `[TDN]`
- A fórmula pode usar os operandos de valor de origem, outras regras de base, a regra de alíquota, a URF e regras de tributos já cadastradas. `[TDN]`
- A rotina tem uma aba que mostra a fórmula de cálculo que o Protheus irá interpretar. `[TDN]`
- Exemplo: base do ICMS-ST como valor da mercadoria multiplicado pelo percentual de MVA, usando o operando `I:MVA` da Regra por NCM. `[TDN]` Ver [[regra-por-ncm]].
- Exemplo: a Fórmula Manual é usada para calcular o estorno de crédito de ICMS. `[TDN]`
- Os índices de cálculo da Regra por NCM (percentual de majoração e MVA) podem ser usados na base de cálculo. `[TDN]`

### Base auxiliar

- A regra de cálculo aceita uma base de cálculo auxiliar para cenários de pauta, em que duas bases são calculadas e a maior é utilizada. `[TDN]`

### Documento referenciado

- Na fórmula da regra de base existe o campo de referência do tributo (`CIN_ORITRB`), que define se o cálculo usa dados do próprio documento ou do documento de origem referenciado. `[TDN]` Ver [[devolucao-e-documento-referenciado]].

## O que pode, o que deve e o que não pode

- Deve: informar o Valor Origem, que é o ponto de partida da base. `[TDN]`
- Deve: informar a ordem da redução (antes ou depois das adições/deduções) quando houver percentual de redução. `[TDN]`
- Pode: reutilizar na fórmula manual outras regras de base, a regra de alíquota e regras de tributos já cadastradas. `[TDN]`
- Não pode: usar o campo Unidade com Valor Origem diferente de 2 - Quantidade; o campo fica desabilitado. `[TDN]`
- Não pode: misturar operando de integração com outros cálculos na fórmula da base. `[TDN]` Ver [[operandos-de-integracao]].

## Relação com a planilha modelo

- Coluna BASE DE CALCULO: corresponde ao Valor Origem da regra de base (`F27`), mais as ações de adição e dedução. `[inferência]` — deduzido do nome da coluna e da função do campo.
- Coluna REDUCAO BC: corresponde ao percentual de redução de base; a planilha não tem coluna para a ordem (antes ou depois das adições/deduções), que a ferramenta precisará perguntar ou assumir. `[inferência]` — a ordem existe no ERP e não na lista de colunas.
- Coluna "fórmula da memória de cálculo": corresponde à aba de fórmula da regra, obrigatória quando o Valor Origem é 11. `[inferência]`
- Coluna MVA da aba "Regras por NCM": entra na base por fórmula manual com o operando `I:MVA`. `[TDN]`

## A validar

- Nomes técnicos dos campos de `F27` (valor origem, unidade, desconto, frete, seguro, despesas, ICMS desonerado, ICMS retido, percentual e ordem da redução).
- Opções do campo Frete e do campo ICMS Retido: os trechos só confirmaram as opções de Desconto, Seguro, Despesas e ICMS Desonerado.
- Lista de Valor Origem vigente na 12.1.2510: as páginas divergem entre 4 e 11 opções; conferir no fonte ou no dicionário.
- Nome do campo e funcionamento exato da base auxiliar.

## Fontes

- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cadastro de Regras de Cálculo no Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/releaseview.action?pageId=887731155 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Regra por NCM - Margem de Valor Agregado e Alíquota do Tributo — https://tdn.totvs.com/pages/releaseview.action?pageId=942052674 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo de ICMS ST — https://tdn.totvs.com.br/pages/releaseview.action?pageId=754953443 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - ICMS Desonerado deduzido do Total do Documento Fiscal — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+ICMS+Desonerado+deduzido+do+Total+do+Documento+Fiscal (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo Difal Base Simples — https://tdn.totvs.com/pages/releaseview.action?pageId=749048526 (acesso em 2026-12-17, via trechos de busca)

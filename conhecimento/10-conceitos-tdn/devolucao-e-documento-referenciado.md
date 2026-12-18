---
titulo: Devolução e documento referenciado no Configurador
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Guia para adequações à Reforma Tributária - Escritórios de Advocacia — https://tdn.totvs.com/pages/releaseview.action?pageId=928942962 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - CIDE (Contribuição de Intervenção no Domínio Econômico) — https://tdn.totvs.com/pages/releaseview.action?pageId=862600973 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, devolucao, documento-referenciado, cst]
---

# Devolução e documento referenciado no Configurador

## Resumo

Quando um documento referencia outro (devolução de compra ou de venda, por exemplo), o Configurador pode calcular com os dados do documento de origem em vez dos dados do próprio documento. Isso é controlado nas fórmulas das regras pelo campo de referência do tributo (`CIN_ORITRB`). Na devolução de documento originalmente calculado pelo Configurador, os perfis não são aplicados para determinar os tributos. A regra de escrituração tem um CST específico para devolução.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

- As fórmulas da regra de base, da regra de alíquota e da regra de cálculo têm o campo de referência do tributo (`CIN_ORITRB`), que define se o cálculo usa dados do próprio documento ou do documento de origem referenciado. `[TDN]`
- Essa configuração deve ser feita antes de gerar cálculos de tributos pelo Configurador. `[TDN]`
- Devolução cujo documento original foi calculado pelo Configurador não aplica os perfis para determinar os tributos calculados. `[TDN]`
- A devolução de entrada gera o documento de saída correspondente, e a devolução de saída gera o de entrada. `[TDN]`
- A página menciona que a versão da regra é atualizada para refletir os parâmetros atuais de base, alíquota e escrituração. `[TDN]`
- A regra de escrituração tem o campo "CST Devol.", com o CST a usar em caso de devolução. `[TDN]`
- Na apuração, as devoluções têm as opções sem ação, débito ou crédito, a serem vinculadas à regra de cálculo de documentos. `[TDN]`
- No fluxo descrito, a regra de apuração deve estar definida e as apurações geradas pelo Configurador antes de testar o fluxo de pedido de venda. `[TDN]`

## O que pode, o que deve e o que não pode

- Deve: configurar a referência de tributo (`CIN_ORITRB`) nas fórmulas antes de lançar documentos que dependam do documento de origem. `[TDN]`
- Deve: informar o CST de devolução na regra de escrituração quando ele difere do CST da operação original. `[inferência]` — deduzido da existência do campo "CST Devol."; a obrigatoriedade não foi lida.
- Não pode: contar com o enquadramento por perfis na devolução de documento calculado pelo Configurador; os tributos vêm do documento de origem. `[TDN]`

## Relação com a planilha modelo

- Coluna "CST de devolução": campo "CST Devol." da regra de escrituração. `[TDN]`
- Coluna "Incidência na devolução": correspondência provável com a opção de devolução na apuração (sem ação, débito, crédito). `[inferência]` — os valores são da mesma natureza, mas o campo não foi identificado.
- Para CFOPs de devolução, a ferramenta não precisa, em princípio, criar linhas com perfis próprios quando o documento de origem já foi calculado pelo Configurador; precisa garantir CST de devolução e tratamento na apuração. `[inferência]` — deduzido de os perfis não serem aplicados nesse caso; devolução de documento calculado pelo legado segue outra lógica, não lida.

## A validar

- Valores aceitos por `CIN_ORITRB` e em que tela o campo aparece.
- Comportamento da devolução quando o documento de origem foi calculado pelo TES (legado) ou não existe no sistema (devolução recebida de terceiro, só com XML).
- O que significa a "versão" da regra citada na página e como ela é atualizada.
- Campo exato e cadastro da opção de devolução na apuração.
- Tratamento de complemento e de retorno de remessa, que também referenciam documento.

## Fontes

- TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)
- TDN: Guia para adequações à Reforma Tributária - Escritórios de Advocacia — https://tdn.totvs.com/pages/releaseview.action?pageId=928942962 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - CIDE (Contribuição de Intervenção no Domínio Econômico) — https://tdn.totvs.com/pages/releaseview.action?pageId=862600973 (acesso em 2026-12-17, via trechos de busca)

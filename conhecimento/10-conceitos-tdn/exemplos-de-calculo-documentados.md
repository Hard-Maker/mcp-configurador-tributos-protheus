---
titulo: Exemplos de cálculo documentados no TDN
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "TDN: CFGTRIB - Cálculos no Configurador de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=676039354 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Outros Cálculos no Configurador de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=899211948 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Operações de Serviço - Cálculos no Configurador de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=899211533 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo de ICMS ST — https://tdn.totvs.com.br/pages/releaseview.action?pageId=754953443 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo Difal Base Simples — https://tdn.totvs.com/pages/releaseview.action?pageId=749048526 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo de Difal com base dupla para contribuinte — https://tdn.totvs.com/pages/releaseview.action?pageId=717702574 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - ICMS-MS - Diferencial de Alíquotas - Operações entre contribuintes e não contribuintes — https://tdn.totvs.com/pages/releaseview.action?pageId=795100716 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo de ICMS Monofásico Lei Complementar 192/2022 — https://tdn.totvs.com/pages/releaseview.action?pageId=765332384 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo de ICMS Monofásico com mais de uma incidência de escrituração — https://tdn.totvs.com/pages/releaseview.action?pageId=889121120 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - ICMS Desonerado deduzido do Total do Documento Fiscal — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+ICMS+Desonerado+deduzido+do+Total+do+Documento+Fiscal (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo de Impostos Retidos na Fonte em Prestações de Serviços — https://tdn.totvs.com/pages/releaseview.action?pageId=758506302 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo de Pis e Cofins Importação com exclusão do ISS na Base de Cálculo — https://tdn.totvs.com/pages/releaseview.action?pageId=759927819 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - CIDE (Contribuição de Intervenção no Domínio Econômico) — https://tdn.totvs.com/pages/releaseview.action?pageId=862600973 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - FACS e FETHAB — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+FACS+e+FETHAB (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Complemento de Imposto no Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Complemento+de+Imposto+no+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Frete Pauta considerado nos registros C195 e C197 — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Frete+Pauta+considerado+nos+registros+C195+e+C197 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Código de Serviço ISS por Perfil de Operação (ambiente de homologação do TDN) — https://tdn-homolog.totvs.com/pages/releaseview.action?pageId=883676152 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, exemplos, icms-st, difal, retencoes, monofasico]
---

# Exemplos de cálculo documentados no TDN

## Resumo

O TDN mantém, sob a página "CFGTRIB - Cálculos no Configurador de Tributos" e suas irmãs ("Outros Cálculos" e "Operações de Serviço"), páginas de exemplo que mostram como montar as regras para cenários específicos. Esta nota é um índice dessas páginas, com o que cada uma demonstra segundo os trechos lidos. Serve para a ferramenta apontar ao analista o exemplo oficial mais próximo do cenário encontrado nos XMLs. Nenhuma dessas páginas foi lida inteira.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Páginas de índice

- "CFGTRIB - Cálculos no Configurador de Tributos" agrupa temas como ICMS com IPI na base, crédito presumido de ICMS, diferimento, PIS/COFINS com ISS na base em serviços de transporte, código de serviço de ISS por perfil de operação, IPI de comércio não atacadista, complemento de imposto e MVA/alíquota por NCM. `[TDN]`
- Existem as páginas "CFGTRIB - Outros Cálculos no Configurador de Tributos" e "CFGTRIB - Operações de Serviço - Cálculos no Configurador de Tributos". `[TDN]`

### Exemplos e o que demonstram

| Página | O que demonstra, segundo os trechos |
|---|---|
| Cálculo de ICMS ST | Base por fórmula manual: valor da mercadoria vezes o MVA, com o operando `I:MVA` `[TDN]` |
| Regra por NCM - MVA e Alíquota do Tributo | Cadastro de MVA, pauta, majoração e alíquota por NCM; MVA distinto por origem do produto e por CEST `[TDN]` |
| Difal Base Simples | Regra de base para o diferencial de alíquotas `[TDN]` |
| Difal com base dupla para contribuinte | Alíquota obtida de regra de alíquota cadastrada antes `[TDN]` |
| ICMS-MS - Diferencial de Alíquotas | Difal entre contribuintes e não contribuintes; cita a tabela `CJM` de controle de estorno de ICMS `[TDN]` |
| ICMS Monofásico LC 192/2022 | Alíquota por unidade de medida com ajuste de decimais de `F28_ALIQ`; fórmula manual de alíquota (0,9456 × 0,6667 = 0,6304); diferimento de 33,33% com CST 53 `[TDN]` |
| ICMS Monofásico com mais de uma incidência | Mais de uma incidência de escrituração para o mesmo tributo; lista as opções 6 a 8 do Total da Nota `[TDN]` |
| ICMS Desonerado deduzido do Total do Documento | Ação do ICMS desonerado na base e no total; cenário com redução de base de 60% `[TDN]` |
| Impostos Retidos na Fonte em Prestações de Serviços | INSS, IRRF, ISS, PIS, COFINS e CSLL retidos; regra de base comum; regra financeira para gerar os títulos; total da NF igual a serviços menos retenções `[TDN]` |
| PIS e COFINS Importação com exclusão do ISS na base | Base de PIS/COFINS na importação de serviço; registra que não há carga inicial de perfis `[TDN]` |
| CIDE | Tributo genérico de contribuição; registra que não há carga inicial de regras de cálculo `[TDN]` |
| FACS e FETHAB | Fundos estaduais calculados como tributos genéricos `[TDN]` |
| Complemento de Imposto | Operando `O:VAL_MERCADORIA` na regra de cálculo, para o valor digitado ser tratado como imposto `[TDN]` |
| Frete Pauta nos registros C195 e C197 | Ajuste de lançamento e EFD para frete com pauta `[TDN]` |
| Código de Serviço ISS por Perfil de Operação | Código de serviço na aba própria do perfil de operação; exemplos de lançamento de nota `[TDN]` |

- O exemplo de retenções tem cerca de dois anos; os procedimentos podem ser anteriores à versão atual. `[TDN]`

## O que pode, o que deve e o que não pode

- Deve: conferir a versão de cada página de exemplo antes de reproduzi-la, pois foram escritas para releases diferentes (há menções a 12.1.22.10 e 12.1.33). `[TDN]`
- Pode: usar os exemplos como modelo de montagem das regras de base, alíquota, escrituração e financeira de cada cenário. `[inferência]` — é a finalidade evidente das páginas.

## Relação com a planilha modelo

- Cada exemplo corresponde a um padrão de preenchimento de linha da "Jornada Unificada": por exemplo, ICMS-ST pede BASE DE CALCULO por fórmula com MVA e uma linha na aba "Regras por NCM"; retenção em serviço pede o bloco de regra financeira e de título preenchido. `[inferência]` — associação entre o que cada página demonstra e as colunas da planilha.

## A validar

- Conteúdo completo de cada página (passo a passo, valores de campo e resultado esperado); aqui há só o tema de cada uma.
- Lista completa das páginas filhas das três páginas de índice.
- Existência de exemplos para ICMS próprio simples, IPI, PIS/COFINS de mercadoria, FECP isolado e ISS próprio, que não apareceram como páginas dedicadas.
- Título exato da página traduzida aqui como "IPI de comércio não atacadista".

## Fontes

- TDN: CFGTRIB - Cálculos no Configurador de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=676039354 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Outros Cálculos no Configurador de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=899211948 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Operações de Serviço - Cálculos no Configurador de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=899211533 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo de ICMS ST — https://tdn.totvs.com.br/pages/releaseview.action?pageId=754953443 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo Difal Base Simples — https://tdn.totvs.com/pages/releaseview.action?pageId=749048526 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo de Difal com base dupla para contribuinte — https://tdn.totvs.com/pages/releaseview.action?pageId=717702574 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - ICMS-MS - Diferencial de Alíquotas - Operações entre contribuintes e não contribuintes — https://tdn.totvs.com/pages/releaseview.action?pageId=795100716 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo de ICMS Monofásico Lei Complementar 192/2022 — https://tdn.totvs.com/pages/releaseview.action?pageId=765332384 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo de ICMS Monofásico com mais de uma incidência de escrituração — https://tdn.totvs.com/pages/releaseview.action?pageId=889121120 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - ICMS Desonerado deduzido do Total do Documento Fiscal — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+ICMS+Desonerado+deduzido+do+Total+do+Documento+Fiscal (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo de Impostos Retidos na Fonte em Prestações de Serviços — https://tdn.totvs.com/pages/releaseview.action?pageId=758506302 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo de Pis e Cofins Importação com exclusão do ISS na Base de Cálculo — https://tdn.totvs.com/pages/releaseview.action?pageId=759927819 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - CIDE (Contribuição de Intervenção no Domínio Econômico) — https://tdn.totvs.com/pages/releaseview.action?pageId=862600973 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - FACS e FETHAB — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+FACS+e+FETHAB (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Complemento de Imposto no Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Complemento+de+Imposto+no+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Frete Pauta considerado nos registros C195 e C197 — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Frete+Pauta+considerado+nos+registros+C195+e+C197 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Código de Serviço ISS por Perfil de Operação (ambiente de homologação do TDN) — https://tdn-homolog.totvs.com/pages/releaseview.action?pageId=883676152 (acesso em 2026-12-17, via trechos de busca)

---
titulo: Regra de alíquota (FISA162)
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cadastro de Regras de Cálculo no Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/releaseview.action?pageId=887731155 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Guia para adequações à Reforma Tributária - Escritórios de Advocacia — https://tdn.totvs.com/pages/releaseview.action?pageId=928942962 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo de ICMS Monofásico Lei Complementar 192/2022 — https://tdn.totvs.com/pages/releaseview.action?pageId=765332384 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo de Difal com base dupla para contribuinte — https://tdn.totvs.com/pages/releaseview.action?pageId=717702574 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Regra por NCM - Margem de Valor Agregado e Alíquota do Tributo — https://tdn.totvs.com/pages/releaseview.action?pageId=942052674 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Perguntas e Respostas - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Perguntas+e+Respostas+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, aliquota, urf, tabela-progressiva, fisa162]
---

# Regra de alíquota (FISA162)

## Resumo

A Regra de Alíquota (rotina `FISA162`, tabela `F28`) define de onde vem a alíquota do tributo e se ela é um percentual ou um valor fixo por unidade de medida. A origem pode ser uma alíquota do legado (ICMS, crédito presumido, ICMS-ST), um valor digitado, uma Unidade de Referência Fiscal, uma fórmula manual ou uma tabela progressiva. Nos trechos lidos, a alíquota por NCM ou por UF não aparece como opção direta do campo: ela entra por fórmula manual com o índice `I:ALIQ_NCM`, alimentado pela Regra por NCM.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Valor Origem (preenchimento obrigatório)

| Código | Opção |
|---|---|
| 1 | Alíquota do ICMS `[TDN]` |
| 2 | Alíquota do crédito presumido `[TDN]` |
| 3 | Alíquota do ICMS-ST `[TDN]` |
| 4 | Alíquota Informada Manualmente `[TDN]` |
| 5 | Unidade de Referência Fiscal (URF) `[TDN]` |
| 6 | Fórmula Manual `[TDN]` |
| 7 | Tabela Progressiva `[TDN]` |

- A lista com sete opções vem das páginas de Documento Referenciado e do guia de Reforma Tributária; um trecho do guia lista apenas as opções 1 a 5. `[TDN]`
- A página de boas práticas sugere escolher uma das opções 04, 05 ou 06 para não depender do cadastro de TES. `[TDN]`

### Tipo de alíquota

| Campo | Código | Significado |
|---|---|---|
| `F28_TPALIQ` | 1 - Percentual | A alíquota é um percentual aplicado sobre a base `[TDN]` |
| `F28_TPALIQ` | 2 - Unidade de Medida | A alíquota é um valor fixo aplicado no cálculo do tributo `[TDN]` |

- O valor fica no campo padrão `F28_ALIQ`. `[TDN]`
- Para alíquotas com muitas casas decimais (caso do ICMS monofásico por unidade de medida), a documentação pede ajuste de tamanho e decimal de `F28_ALIQ` pelo SIGACFG. `[TDN]`
- A página principal traz um campo de percentual de redução da alíquota. `[TDN]`

### Unidade de Referência Fiscal

- A URF é cadastrada com a respectiva cotação mês a mês; cabeçalho na tabela `F29` e valores na `F2A`. `[TDN]`
- O campo Código URF só é habilitado quando o Valor Origem é 5. `[TDN]`
- O campo Perc. URF recebe o percentual da URF que será utilizado. `[TDN]`
- A URF também pode ser tratada dentro de uma fórmula, em qualquer cadastro ou na própria alíquota, sem selecionar o Valor Origem 05. `[TDN]`

### Fórmula manual e alíquota por NCM

- Quando a alíquota vem de uma Regra por NCM, usa-se o índice `I:ALIQ_NCM` na fórmula manual. `[TDN]`
- Passo a passo citado: em "Consulta de Regras", selecionar a opção `I:ALIQ_NCM` (Alíquota do NCM), clicar em Adicionar, depois Validar e Confirmar. `[TDN]`
- As boas práticas recomendam esse índice para mercadorias; ele exige uma Regra de NCM atrelada para ser aplicado. `[TDN]` Ver [[regra-por-ncm]].
- Exemplo (ICMS monofásico): fórmula manual que multiplica uma alíquota já cadastrada por um percentual, 0,9456 × 0,6667 = 0,6304. `[TDN]`
- Exemplo (Difal): a alíquota é obtida de uma regra de alíquota cadastrada anteriormente. `[TDN]`
- A rotina tem uma aba com a fórmula de cálculo que o Protheus irá interpretar. `[TDN]`

### Tabela progressiva e dependentes

- A regra de tabela progressiva é mantida pela rotina `FISA160A`, com cabeçalho na tabela `CIQ` e itens na `CIR`. `[TDN]`
- A regra por dependentes é mantida pela rotina `FISA160C`, tabela `CIV`. `[TDN]`
- Na regra de cálculo, a dedução por dependentes é informada em `F2B_DEDDEP` e a dedução da tabela progressiva em `F2B_DEDPRO`. `[TDN]`

### Majoração

- Não há, nos trechos lidos, regra de majoração dentro da `F28`. O percentual de majoração vem do cadastro de Regra por NCM e pode ser usado como índice na base de cálculo. `[TDN]`
- O resultado do cálculo guarda a alíquota majorada no campo `F2D_ALQMAJ`. `[TDN]`

### ISS

- Para ISS, a combinação de código de serviço com tributo e alíquota padrão tem comportamento semelhante ao do parâmetro `MV_ALIQISS`. `[TDN]`

## O que pode, o que deve e o que não pode

- Deve: preencher o Valor Origem; é obrigatório. `[TDN]`
- Deve: preencher a Unidade de Referência Fiscal quando o Valor Origem for 05 - URF. `[TDN]`
- Deve: ter uma Regra por NCM atrelada ao usar `I:ALIQ_NCM`; sem ela o índice não é aplicado. `[TDN]`
- Pode: definir alíquota em valor fixo por unidade (tipo 2 - Unidade de Medida). `[TDN]` O uso natural é com base em quantidade (Valor Origem 2 da regra de base), como no exemplo do ICMS monofásico por litro. `[inferência]` — deduzido do exemplo de 1.000 litros com alíquota 0,9456.
- Não pode: misturar operando de integração (`O:ALIQUOTA_INTEGRACAO`) com outros cálculos na fórmula da alíquota. `[TDN]` Ver [[operandos-de-integracao]].

## Relação com a planilha modelo

| Coluna (Jornada Unificada) | Como se traduz na regra de alíquota |
|---|---|
| ALIQUOTA = valor fixo | Valor Origem 4 - Alíquota Informada Manualmente, com o valor em `F28_ALIQ` `[inferência]` — deduzido das opções do campo |
| ALIQUOTA = "REGRA NCM" | Valor Origem 6 - Fórmula Manual com o índice `I:ALIQ_NCM`, mais uma linha na aba "Regras por NCM" `[inferência]` — deduzido da orientação do TDN sobre `I:ALIQ_NCM` |
| ALIQUOTA = "ZERO" | Não documentado nos trechos lidos; ver A validar |
| REDUCAO ALQ | Campo de percentual de redução da alíquota `[inferência]` — o TDN cita o campo, sem nome técnico |
| MAJORACAO | Não fica na regra de alíquota; vem da Regra por NCM `[TDN]` |

- Exemplos de alíquota das regras de CBS e IBS na página principal: regras `TA0001` e `TA0002` com alíquotas de 0,90 e 0,10. `[TDN]`

## A validar

- Nome técnico do campo de percentual de redução da alíquota e dos campos Código URF e Perc. URF.
- Como representar alíquota zero: se com Valor Origem 4 e valor 0, ou de outra forma, e que efeito tem na escrituração.
- Lista de Valor Origem vigente na 12.1.2510 (um trecho mostra 5 opções, outros 7).
- Funcionamento da tabela progressiva (faixas, parcela a deduzir) e sua ligação com a regra de alíquota: só rotinas, tabelas e campos de amarração foram obtidos.
- Se existe opção direta de alíquota por UF fora da Regra por NCM.

## Fontes

- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cadastro de Regras de Cálculo no Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/releaseview.action?pageId=887731155 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)
- TDN: Guia para adequações à Reforma Tributária - Escritórios de Advocacia — https://tdn.totvs.com/pages/releaseview.action?pageId=928942962 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo de ICMS Monofásico Lei Complementar 192/2022 — https://tdn.totvs.com/pages/releaseview.action?pageId=765332384 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo de Difal com base dupla para contribuinte — https://tdn.totvs.com/pages/releaseview.action?pageId=717702574 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Regra por NCM - Margem de Valor Agregado e Alíquota do Tributo — https://tdn.totvs.com/pages/releaseview.action?pageId=942052674 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Perguntas e Respostas - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Perguntas+e+Respostas+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)

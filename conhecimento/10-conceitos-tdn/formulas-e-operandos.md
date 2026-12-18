---
titulo: Fórmulas e operandos do Configurador de Tributos
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cadastro de Regras de Cálculo no Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/releaseview.action?pageId=887731155 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Operandos de Integração — https://tdn.totvs.com/pages/releaseview.action?pageId=932351237 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Complemento de Imposto no Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Complemento+de+Imposto+no+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Regra por NCM - Margem de Valor Agregado e Alíquota do Tributo — https://tdn.totvs.com/pages/releaseview.action?pageId=942052674 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo de ICMS Monofásico Lei Complementar 192/2022 — https://tdn.totvs.com/pages/releaseview.action?pageId=765332384 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, formulas, operandos, memoria-de-calculo]
---

# Fórmulas e operandos do Configurador de Tributos

## Resumo

As regras de base, de alíquota e de cálculo têm cada uma uma aba que mostra a fórmula que o Protheus irá interpretar; as fórmulas ficam no cadastro de fórmulas (tabela `CIN`). Nas opções de "fórmula manual", o analista monta a expressão com operandos identificados por prefixo: `O:` para valores de origem do documento, `T:` para valores de tributos identificados por ID TOTVS e `I:` para índices da Regra por NCM. Não foi obtida a lista completa de operandos nem a sintaxe formal.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Onde a fórmula aparece

- Nos cadastros de Regra de Base de Cálculo (`FISA161`), Regra de Alíquota (`FISA162`) e Regra de Cálculo - Documentos Fiscais (`FISA160`) há uma aba com a fórmula do cálculo que o Protheus irá interpretar. `[TDN]`
- A tabela `CIN` é o cadastro de fórmulas. `[TDN]`
- Na regra de base, a opção 11 - Fórmula Manual obriga a definir a fórmula na aba "Detalhamento da Fórmula do Cálculo". `[TDN]`
- Na regra de alíquota, a opção de fórmula manual é a 6. `[TDN]`

### O que uma fórmula manual pode usar

- Operandos de valor de origem, outras regras de base, a regra de alíquota, a URF e regras de tributos já cadastradas. `[TDN]`
- A URF pode ser tratada na fórmula de qualquer cadastro, inclusive da alíquota, sem escolher o Valor Origem 05. `[TDN]`

### Operandos citados nos trechos lidos

| Operando | Significado | Onde é usado |
|---|---|---|
| `O:VAL_MERCADORIA` | Valor da mercadoria do item `[TDN]` | Regra de cálculo de complemento de imposto, para que o valor digitado seja tratado como valor do tributo `[TDN]` |
| `O:BASE_INTEGRACAO` | Base recebida de integração `[TDN]` | Fórmula da regra de base `[TDN]` |
| `O:ALIQUOTA_INTEGRACAO` | Alíquota recebida de integração `[TDN]` | Fórmula da regra de alíquota `[TDN]` |
| `O:VALOR_INTEGRACAO` | Valor do tributo recebido de integração `[TDN]` | Fórmula da regra de cálculo `[TDN]` |
| `T:BAS:000021` | Base do tributo de ID TOTVS `000021` (ICMS) `[TDN]` | Fórmulas que dependem de outro tributo `[TDN]` |
| `T:ALQ:000021` | Alíquota do tributo de ID TOTVS `000021` (ICMS) `[TDN]` | Fórmulas que dependem de outro tributo `[TDN]` |
| `I:MVA` | MVA da Regra por NCM `[TDN]` | Base do ICMS-ST `[TDN]` |
| `I:ALIQ_NCM` | Alíquota do NCM, da Regra por NCM `[TDN]` | Fórmula manual da regra de alíquota `[TDN]` |

- No exemplo de fórmula da página principal, o ID `000056` aparece como ICMS-ST e o `000022` como IPI. `[TDN]`

### Montagem na tela

- Passo a passo citado para a alíquota por NCM: em "Consulta de Regras", selecionar a opção desejada (por exemplo `I:ALIQ_NCM`), clicar em Adicionar, depois Validar e Confirmar. `[TDN]`

### Referência a documento de origem

- As fórmulas da regra de base, da regra de alíquota e da regra de cálculo têm o campo de referência do tributo (`CIN_ORITRB`), que define se o cálculo usa dados do próprio documento ou do documento de origem referenciado. `[TDN]` Ver [[devolucao-e-documento-referenciado]].

### Exemplos da documentação

- Base do ICMS-ST: valor da mercadoria multiplicado pelo percentual de MVA, com `I:MVA`. `[TDN]`
- Alíquota do ICMS monofásico: alíquota já cadastrada multiplicada por um percentual, 0,9456 × 0,6667 = 0,6304. `[TDN]`
- Estorno de crédito de ICMS: base por Fórmula Manual. `[TDN]`

## O que pode, o que deve e o que não pode

- Deve: validar a fórmula antes de confirmar (botões Validar e Confirmar). `[TDN]`
- Deve: ter a regra de NCM cadastrada para que os índices `I:` tenham valor. `[TDN]`
- Não pode: dentro da fórmula de um tributo com determinado ID TOTVS (exemplo `000021`), vincular variáveis que referenciem esse mesmo ID. `[TDN]`
- Não pode: combinar operandos de integração com outros cálculos; eles devem ser usados de forma exclusiva na fórmula. `[TDN]` Ver [[operandos-de-integracao]].

## Relação com a planilha modelo

- A coluna "fórmula da memória de cálculo" da "Jornada Unificada" deve ser escrita com os operandos do ERP (`O:`, `T:`, `I:`) para poder ser levada à aba de fórmula da regra. `[inferência]` — deduzido de a aba de fórmula ser o destino natural dessa coluna.
- Dependência entre linhas da planilha: uma fórmula com `T:BAS:` ou `T:ALQ:` de outro tributo exige que o tributo referenciado também esteja configurado, e a regra de dependência com o legado se aplica. `[inferência]` — deduzido da restrição de dependência descrita em [[convivencia-com-tes-e-calculo-legado]].

## A validar

- Lista completa de operandos por prefixo e existência de outros prefixos (para regras de base, de alíquota e de tributo já cadastradas).
- Operadores aceitos, uso de parênteses, funções (maior/menor, condicional) e limites de tamanho.
- Operandos de pauta e de majoração da Regra por NCM (os nomes não apareceram).
- Demais componentes do formato `T:` além de `BAS` e `ALQ` (por exemplo, valor do tributo).
- Estrutura da tabela `CIN` e como ela se liga a `F27`, `F28` e `F2B`.

## Fontes

- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cadastro de Regras de Cálculo no Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/releaseview.action?pageId=887731155 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Operandos de Integração — https://tdn.totvs.com/pages/releaseview.action?pageId=932351237 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Complemento de Imposto no Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Complemento+de+Imposto+no+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Regra por NCM - Margem de Valor Agregado e Alíquota do Tributo — https://tdn.totvs.com/pages/releaseview.action?pageId=942052674 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo de ICMS Monofásico Lei Complementar 192/2022 — https://tdn.totvs.com/pages/releaseview.action?pageId=765332384 (acesso em 2026-12-17, via trechos de busca)

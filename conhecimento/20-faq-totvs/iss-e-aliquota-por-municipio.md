---
titulo: ISS — cálculo e alíquota por município
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56892129961363 — Como calcular o ISS utilizando o Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892129961363 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56865038860307 — ISS com alíquota específica por município — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56865038860307 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56893894198675 — CBS/IBS em serviços no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893894198675 (atualizado em 2026-12-04, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, iss, servico, municipio]
---

# ISS — cálculo e alíquota por município

## Pergunta

Como parametrizar o ISS no Configurador e como fazer a alíquota variar conforme o município da prestação?

## Resposta curta

O ISS segue a sequência padrão (perfis, base, alíquota, escrituração, regra de cálculo), com um ponto próprio: o código de serviço do produto (`B1_CODISS`) tem de estar na aba Código de Serviço do perfil de operação, junto com o CFOP `[FAQ]`. Para alíquota por município usa-se a Regra de Código de Prestação de Serviço e uma regra de alíquota com o índice `I:ALQ_SERVICO`, com `MV_ISSXMUN` = `.T.` `[FAQ]`. O título só é gerado se houver regra financeira vinculada `[FAQ]`.

## Detalhes

### Cadastro básico (artigo 56892129961363)

- Cadastros em Regras Fiscais do FISA170: perfis, regra de base, regra de alíquota, regra de escrituração e regra de cálculo `[FAQ]`.
- O código de serviço fica em `B1_CODISS` e na aba Código de Serviço do perfil de operação, com o CFOP da operação `[FAQ]`.
- Exemplo: 1.000,00 de serviço resulta em ISS de 50,00 `[FAQ]`.
- Para o ISS gerar título, a regra de cálculo precisa de regra financeira vinculada `[FAQ]`. Ver [[regra-financeira-vinculo-com-a-regra-fiscal]].
- Versão citada: a partir da 12.1.2310 `[FAQ]`.

### Valores de campo de um exemplo de ISS (artigo 56893894198675)

| Campo | Valor |
|---|---|
| `F27_VALORI` (valor de origem da base) | 01 - Valor da Mercadoria `[FAQ]` |
| `F28_VALORI` (valor de origem da alíquota) | 04 - Informada Manualmente `[FAQ]` |
| `F28_TPALIQ` | 1 - Percentual `[FAQ]` |
| `F28_ALIQ` | 5,00 `[FAQ]` |
| `CJ2_INCIDE` | 1 - Tributado `[FAQ]` |
| `CJ2_STOTNF` | 1 - Sem Ação `[FAQ]` |
| `CJ2_CSTCAB` | 000004 - CST DO ISS `[FAQ]` |
| `CJ2_CST` | 01 `[FAQ]` |

### Alíquota específica por município (artigo 56865038860307)

1. `MV_ISSXMUN` = `.T.` `[FAQ]`.
2. Produto com `B1_MEPLES` = 2 - LES `[FAQ]`.
3. Regras Fiscais > Cadastros > Regra de Código de Prestação de Serviço: código de serviço, tributo ISS com alíquota padrão e a grade "Alíquota Específica por Município" (estado, código do município e alíquota) `[FAQ]`.
4. Regra de alíquota: Valor de Origem = "06 – Fórmula Manual"; tipo = Percentual `[FAQ]`.
5. Detalhamento da fórmula: Tipo de Regra = "06 – Índices de Cálculo"; Consulta da Regra = `I:ALQ_SERVICO` `[FAQ]`.
6. No pedido de venda, informar `C5_ESTPRES` e `C5_MUNPRES` (estado e município da prestação) `[FAQ]`.

- O código de serviço aparece em três lugares e precisa ser o mesmo: produto, regra de código de prestação de serviço e perfil de operação `[FAQ]`.

### Para a planilha

- Em linha de ISS da aba "Jornada Unificada", o campo "total NF/duplicata" do exemplo é "Sem Ação" `[FAQ]`.
- Quando a alíquota varia por município, a coluna de alíquota não é um número fixo; o equivalente a "REGRA NCM" para serviço é o índice `I:ALQ_SERVICO` `[inferência]` — deduzido da analogia entre `I:ALIQ_NCM` e `I:ALQ_SERVICO`.
- A aba "Regras por NCM" não cobre serviço; a alíquota por município vive na regra de código de prestação de serviço (tabelas CIX, cabeçalho da regra de ISS, e CIY, alíquota de ISS por município) `[inferência]` — deduzido da descrição do cadastro e dos nomes das tabelas em [[tabelas-do-configurador-de-tributos]].

## Quando não se aplica

- As telas dos dois artigos de ISS estão em imagem.
- Retenção de ISS (ISS retido pelo tomador) e ISS a pagar no Financeiro estão em artigos de SIGAFIN localizados e não lidos.
- Foi localizado e não lido: consulta padrão do código de serviço (56520972644499).
- IBS e CBS em serviços estão em [[ibs-cbs-em-servicos-indop-e-ibs-municipal]].

## Fontes

- Central de Atendimento TOTVS, artigo 56892129961363 — "Como calcular o ISS utilizando o Configurador de Tributos?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892129961363 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56521003976467.
- Central de Atendimento TOTVS, artigo 56865038860307 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56865038860307 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56521023787539.
- Central de Atendimento TOTVS, artigo 56893894198675 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893894198675 — atualizado em 2026-12-04, acesso em 2026-12-17.

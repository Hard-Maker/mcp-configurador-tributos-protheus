---
titulo: Importação (SIGAEIC) — operandos de integração e incidência 8
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56863071981971 — Configurador de Tributos (CFGTRIB) na Importação — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863071981971 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56864400264083 — SIGAEIC - Regra de alíquota no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56864400264083 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56864533412243 — SIGAEIC - Regra de escrituração do ICMS no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56864533412243 (atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: artigo 56892479548563 — SIGAEIC - Cadastro de Perfis no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892479548563 (atualizado em 2026-11-23, acesso em 2026-12-17)"
  - "FAQ: artigo 56894078743059 — IBS/CBS de forma híbrida na NF de importação — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56894078743059 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, importacao, sigaeic, operandos-integracao, incidencia]
---

# Importação (SIGAEIC) — operandos de integração e incidência 8

## Pergunta

Como configurar os tributos da nota de importação para que o Configurador use os valores calculados pelo módulo de importação, em vez de recalcular?

## Resposta curta

Com operandos de integração: base `O:BASE_INTEGRACAO`, alíquota `O:ALIQUOTA_INTEGRACAO` e valor `O:VALOR_INTEGRACAO`, e regra de escrituração com incidência "8 - Integração" `[FAQ]`. Os tributos são criados com códigos próprios (EICIPI, EICICM, EICPIS, EICCOF) ligados aos IDs TOTVS correspondentes `[FAQ]`. O objetivo é não recalcular o que o SIGAEIC já apurou `[FAQ]`.

## Detalhes

### Tributos sugeridos (artigo 56863071981971)

| Tributo | ID TOTVS | Esfera |
|---|---|---|
| EICIPI | 000022 | Federal `[FAQ]` |
| EICICM | 000021 | Estadual `[FAQ]` |
| EICPIS | 000015 | — `[FAQ]` |
| EICCOF | 000016 | — `[FAQ]` |
| CBSFED | 000062 | — `[FAQ]` |
| IBSEST | 000060 | — `[FAQ]` |
| IBSMUN | 000061 | — `[FAQ]` |

### Perfis

| Perfil | Conteúdo |
|---|---|
| Produto | Aba "Origens dos Produtos" com "1 - ESTR. (IMPORTAÇÃO DIRETA)" `[FAQ]` |
| Participante | Tipo "1 - Fornecedor / Cliente" `[FAQ]` |
| Origem/destino | UF de origem "EX (Exterior)" `[FAQ]` |

### Regras

| Cadastro | Valor |
|---|---|
| Regra de base | Valor de origem "11 - Fórmula Manual"; tipo "01 - Valores de Origem"; `O:BASE_INTEGRACAO` `[FAQ]` |
| Regra de alíquota | Valor de origem "06 - Fórmula Manual"; `O:ALIQUOTA_INTEGRACAO`; usar "Validar Fórmula" (exemplo de código: EICICALI) `[FAQ]` |
| Regra de escrituração | Incidência "8 - Integração" (essencial); total da nota "Sem ação"; tabela de CST 000001 - CST DO ICMS no caso do ICMS `[FAQ]` |
| CST sugeridos | IPI 00, 49 ou 50; ICMS 00, 10 ou 20; PIS e COFINS 01 ou 02; CBS e IBS a definir `[FAQ]` |
| Regra de cálculo | Regra financeira em branco; na fórmula, "Desfazer Tudo" e informar `O:VALOR_INTEGRACAO` `[FAQ]` |

### Teste

- Gerar a pré-nota no SIGAEIC e classificar no MATA103 `[FAQ]`.
- II, IPI, ICMS, PIS e COFINS aparecem na aba Impostos; CBS e IBS aparecem na aba Tributos Genéricos `[FAQ]`.
- Versão citada: a partir da 12.1.2210 `[FAQ]`.

### Alternativa híbrida (artigo 56894078743059)

- ICMS, IPI, PIS e COFINS ficam na TES (`F4_ICM` = Sim, `F4_IPI` = Sim, `F4_CF` 3xxx, `F4_LFICM` e `F4_LFIPI` = Tributado, `F4_INCIDE` = Sim, `F4_AGREG` = I, `F4_PISCOF` = 3, `F4_PISCRED` = 1, `F4_AGRCOF` = C, `F4_AGRPIS` = P, `F4_INTBSIC` = 3, `F4_IPIFRET` = N) e `MV_EIC0064` = `.F.` `[FAQ]`.
- Só IBS e CBS vêm do Configurador, pela carga automática; a base usa `O:VAL_II` `[FAQ]`. Ver [[ibs-cbs-carga-automatica]].

### Para a planilha

- Linhas de importação da aba "Jornada Unificada" têm base, alíquota e fórmula fixas (os três operandos de integração) e incidência no livro "8 - Integração"; o que varia é o CST `[inferência]` — deduzido do padrão do artigo.
- A incidência 8 é um valor a mais na lista de incidências, além de tributado, isento e outros `[FAQ]`.
- A ferramenta não deve tentar reproduzir o cálculo do desembaraço a partir do XML da nota de importação: a fonte dos valores é o SIGAEIC `[inferência]`.

## Quando não se aplica

- Para CBS, o resumo do artigo específico localizado na busca recomenda incidência "1 - Tributado", e para IBS informa que a incidência 8 ainda não estava completa; esses artigos por tributo não foram lidos em detalhe.
- O Imposto de Importação (II) aparece no teste, mas não há tributo EIC sugerido para ele no quadro; o artigo não explica.
- Leituras indicadas e não feitas: TDN pageIds 1017443678, 932351237 e 941240555.

## Fontes

- Central de Atendimento TOTVS, artigo 56863071981971 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863071981971 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56864400264083 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56864400264083 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56864533412243 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56864533412243 — atualizado em 2026-12-05, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892479548563 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892479548563 — atualizado em 2026-11-23, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56894078743059 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56894078743059 — atualizado em 2026-12-09, acesso em 2026-12-17.

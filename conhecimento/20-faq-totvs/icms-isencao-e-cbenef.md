---
titulo: ICMS isento e geração do cBenef
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56892099092115 — Como configurar uma operação Isenta de ICMS no FISA170 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892099092115 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56863099996435 — Como gerar cBenef para operações Isentas no FISA170 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863099996435 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56892805100051 — cClasstrib 410 para operações isentas no FISA170 forma híbrida — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892805100051 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, icms, isencao, cbenef, escrituracao]
---

# ICMS isento e geração do cBenef

## Pergunta

Como parametrizar uma operação isenta de ICMS no Configurador e como levar o código de benefício fiscal (cBenef) para o XML?

## Resposta curta

Na isenção, base e alíquota são zeradas com o operando `O:ZERO`, a regra de escrituração recebe incidência Isento e CST 40, e a fórmula da aba "Isento" da regra de cálculo leva o valor da mercadoria para a coluna de isentos `[FAQ]`. O cBenef vem de um cadastro de mensagem ligado a uma regra de ajuste de lançamento, com o código previamente cadastrado na FISA156 `[FAQ]`.

## Detalhes

### Configuração da isenção com cBenef (artigo 56863099996435)

Cenário: `MV_ESTADO` = SP, cliente em SP, CFOP 5915, cBenef SP070090 `[FAQ]`.

| Cadastro | Valor |
|---|---|
| Tributo | ICMS `[FAQ]` |
| Regra de base | `O:ZERO` `[FAQ]` |
| Regra de alíquota | `O:ZERO` `[FAQ]` |
| Regra de escrituração | Incidência = Isento; CST = 40 `[FAQ]` |
| Regra de cálculo, aba "Detalhamento da fórmula de cálculo - Isento" | Base zerada + `O:VAL_MERCADORIA` `[FAQ]` |
| IBS e CBS da mesma operação (IBSEST, IBSMUN, CBSFED) | cClassTrib 410999 `[FAQ]` |
| cBenef | Código cadastrado na FISA156; cadastro de mensagem; regra de ajuste de lançamento `[FAQ]` |

- O XML de exemplo sai com `cBenef` SP070090 e CFOP 5915 `[FAQ]`.
- O artigo afirma que o exemplo vale para qualquer estado `[FAQ]`.

### Isenção simples (artigo 56892099092115)

- Cenário: `MV_ESTADO` = SP, cliente em MG, regra por NCM de SP para MG, origem 0, alíquota 12% `[FAQ]`.
- O produto precisa estar na SB1 com origem e NCM preenchidos `[FAQ]`.
- TES: gera duplicata = sim; CST = 40 `[FAQ]`.
- O resultado é conferido no pedido de venda e na gravação da SF3 `[FAQ]`.
- Versão citada: a partir da 12.1.2310 `[FAQ]`.

### Isenção no modo híbrido (artigo 56892805100051)

- ICMS, PIS e COFINS pela TES: CFOP 5915, calcula ICMS = não, livro fiscal ICMS = Isento, CST 40, CST de PIS e COFINS 06 `[FAQ]`.
- IBS e CBS pelo Configurador (CBSFED e IBSEST), com valores zerados; perfil de operação específico para 5915/6915 `[FAQ]`.
- O XML sai com CST 410 e cClassTrib 410004 no grupo de IBS e CBS `[FAQ]`. Ver [[ibs-cbs-exemplos-por-cclasstrib]].

### Para a planilha

| Coluna da "Jornada Unificada" | Preenchimento em isenção |
|---|---|
| Alíquota | "ZERO" corresponde ao operando `O:ZERO` `[inferência]` — deduzido da opção da planilha e do exemplo |
| Incidência no livro | Isento `[FAQ]` |
| CST | 40 (o exemplo de não creditamento cita também 41) `[FAQ]` |
| cClassTrib | 410999 ou 410004, conforme o exemplo `[FAQ]` |

## Quando não se aplica

- No artigo 56863099996435 a regra de escrituração usa CST 40, mas o XML de exemplo mostra CST 41; o artigo não explica a diferença.
- O cadastro de mensagem e a regra de ajuste de lançamento estão só em imagem. Ver [[codigos-de-ajuste-c195-c197-reflexo-e-credito-presumido]].
- Foram localizados e não lidos em detalhe: "cBenef operação isenta CST 41" (56891932369427) e "Remessa e retorno de beneficiamento" (56894176816659).

## Fontes

- Central de Atendimento TOTVS, artigo 56892099092115 — "Como Configurar uma operação Isenta de ICMS no Fisa170?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892099092115 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56520946512019.
- Central de Atendimento TOTVS, artigo 56863099996435 — "Como gerar cBenef para operações Isentas no FISA170?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863099996435 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56520971112083.
- Central de Atendimento TOTVS, artigo 56892805100051 — "Como configurar o cClasstrib 410 para operações Isentas no fisa170 forma Hibrida?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892805100051 — atualizado em 2026-12-09, acesso em 2026-12-17.

---
titulo: IBS e CBS — exemplos por cClassTrib (integral, Zona Franca, isenção, devolução, diferimento)
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56892076822675 — Venda com CBS e IBS de forma híbrida, cClassTrib 000001 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892076822675 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56893277038355 — CBS/IBS Regular cClasstrib 200022 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893277038355 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56892805100051 — cClasstrib 410 para operações isentas no FISA170 forma híbrida — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892805100051 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56863099996435 — Como gerar cBenef para operações Isentas no FISA170 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863099996435 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56863198470163 — Devolução em 2026 de nota de 2025 sem IBS e CBS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863198470163 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 57811137807635 — Como configurar o Diferimento parcial do ICMS no FISA170 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/57811137807635 (atualizado em 2026-11-22, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, reforma-tributaria, ibs, cbs, cclasstrib, cst, xml]
---

# IBS e CBS — exemplos por cClassTrib (integral, Zona Franca, isenção, devolução, diferimento)

## Pergunta

Que combinações de CST e cClassTrib de IBS e CBS a Central exemplifica, e como cada uma foi configurada?

## Resposta curta

Seis códigos aparecem em exemplos: 000001 (tributação integral), 200022 (Zona Franca, alíquota reduzida a zero), 410004 e 410999 (isenção), 410031 (devolução de nota de 2025) e 515001 (diferimento parcial) `[FAQ]`. Em todos, o código fica na regra de escrituração do tributo, e operações com tratamento próprio usam regra de cálculo com perfil de operação específico por CFOP `[FAQ]`.

## Detalhes

### Quadro dos exemplos

| cClassTrib | CST | Operação do exemplo | Cenário | Artigo |
|---|---|---|---|---|
| 000001 | 000 | Venda tributada, CFOP 5102 `[FAQ]` | Híbrido | 56892076822675 |
| 000001 | 000 | Venda com ICMS-ST; venda com DIFAL; importação `[FAQ]` | 100% e híbrido | 56892853818131, 56520938233875, 56894078743059 |
| 200022 | 200 | Venda para o AM `[FAQ]` | Híbrido | 56893277038355 |
| 410004 | 410 | Operação isenta de ICMS, CFOP 5915 `[FAQ]` | Híbrido | 56892805100051 |
| 410999 | 410 | Operação isenta de ICMS com cBenef, CFOP 5915 `[FAQ]` | 100% Configurador | 56863099996435 |
| 410031 | 410 | Devolução em 2026 de nota de 2025 `[FAQ]` | — | 56863198470163 |
| 515001 | — | Venda com ICMS diferido parcialmente `[FAQ]` | 100% Configurador | 57811137807635 |

### 000001 — tributação integral

- Regra de escrituração com cClassTrib 000001, criada manualmente depois da carga automática `[FAQ]`.
- XML: CST 000, cClassTrib 000001 `[FAQ]`.
- Contas dos exemplos em [[ibs-cbs-carga-automatica]].

### 200022 — venda para a Zona Franca (artigo 56893277038355)

- Tributos envolvidos: CBSREG, IBSERG e IBSMRG (tributação regular), além de CBSFED, IBSEST e IBSMUN `[FAQ]`.
- Regras de alíquota com valor de origem 04 (informada manualmente) `[FAQ]`.
- O artigo cita o parâmetro `MV_CSTGXML`, cujo conteúdo padrão já inclui o CST 200 `[FAQ]`.
- XML do grupo IBSCBS: CST 200, cClassTrib 200022, `pRedAliq` 100.0000, `pAliqEfet` 0; grupo gTribRegular com `CSTReg` 200 e `cClassTribReg` 200022; `vItem` 843.97 `[FAQ]`.
- ICMS, PIS e COFINS da nota vêm da TES. Ver [[icms-monofasico-desonerado-e-efetivo]].
- Versão citada: a partir da 12.1.2310 `[FAQ]`.

### 410004 — isenção no modo híbrido (artigo 56892805100051)

- TES: calcula ICMS = não; livro fiscal ICMS = Isento; CST 40; PIS e COFINS = ambos, com CST 06 `[FAQ]`.
- Configurador: tributos CBSFED e IBSEST; perfis de produto e participante TPP001; origem/destino 000002; perfil de operação com os CFOPs 5915 e 6915 `[FAQ]`.
- IBS e CBS saem zerados; XML com CST 410 e cClassTrib 410004 `[FAQ]`.

### 410999 — isenção no 100% Configurador (artigo 56863099996435)

- Regras de escrituração de IBSEST, IBSMUN e CBSFED com cClassTrib 410999 `[FAQ]`.
- ICMS com base e alíquota `O:ZERO`. Ver [[icms-isencao-e-cbenef]].

### 410031 — devolução em 2026 de nota de 2025 (artigo 56863198470163)

- A nota original não tinha IBS e CBS; a devolução está dispensada de informá-los `[FAQ]`.
- Se forem informados: cClassTrib 410031, CST 410 e valores zerados `[FAQ]`.
- Configuração: conferir se o 410031 existe no cadastro de cClassTrib; criar regra de base e regra de alíquota zeradas, regra de escrituração e regra de cálculo `[FAQ]`.
- Vale para devolução de entrada e de saída `[FAQ]`.

### 515001 — diferimento parcial (artigo 57811137807635)

- Regra de escrituração de IBS e CBS com cClassTrib 515001, na mesma operação em que o ICMS tem CST 51 e diferimento de 29,41% `[FAQ]`. Ver [[icms-diferimento]].

### Para a planilha

- A dupla CST e cClassTrib é o que mais varia entre linhas de IBS e CBS; base e alíquota tendem a se repetir `[inferência]` — deduzido do quadro acima.
- O CST é o prefixo de três dígitos do cClassTrib em todos os exemplos com CST em texto (000001 e 000; 200022 e 200; 410004 e 410) `[inferência]` — a ferramenta pode usar isso como validação de consistência, não como regra oficial.
- Para devolução, a coluna "CST de devolução" não é explicada por nenhum artigo; ver [[cst-de-devolucao-nao-considerado]].

## Quando não se aplica

- O artigo do 200022 cita em um ponto o código "2000024", com sete dígitos; é provável erro de digitação.
- Os perfis e as regras dos exemplos estão, em boa parte, só em imagem.
- Não foi localizado exemplo de crédito presumido de IBS e CBS, de alíquota zero (cesta básica), de exportação ou de regimes específicos.
- A leitura indicada no artigo de devolução (TDN pageId 1027812024) não foi feita.

## Fontes

- Central de Atendimento TOTVS, artigo 56892076822675 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892076822675 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56893277038355 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893277038355 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892805100051 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892805100051 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56863099996435 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863099996435 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56863198470163 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863198470163 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 57811137807635 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/57811137807635 — atualizado em 2026-11-22, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigos 56892853818131 (atualizado em 2026-12-04), 56520938233875 (2026-10-17) e 56894078743059 (2026-12-09) — exemplos com 000001 — acesso em 2026-12-17.

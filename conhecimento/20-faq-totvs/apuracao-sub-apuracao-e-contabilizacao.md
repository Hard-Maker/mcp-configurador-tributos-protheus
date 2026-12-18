---
titulo: Apuração, sub-apuração e contabilização dos tributos do Configurador
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56863441868307 — Sub-apuração com o Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863441868307 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56867662963091 — Contabilização dos tributos do Configurador — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867662963091 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56892052734355 — Tabelas do Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892052734355 (atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: artigo 56889490250259 — SPED Fiscal - Registros C195 e C197 via Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56889490250259 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, apuracao, sub-apuracao, contabilizacao, sped]
---

# Apuração, sub-apuração e contabilização dos tributos do Configurador

## Pergunta

Como os tributos calculados pelo Configurador chegam à apuração, à sub-apuração, ao SPED e à contabilidade?

## Resposta curta

Tributos com ID TOTVS padrão gravam nos livros (SF3 e SFT) e seguem para a apuração tradicional do imposto e para o SPED `[FAQ]`. Valores adicionais entram por códigos de ajuste de lançamento `[FAQ]`. A sub-apuração exige todos os impostos da operação no Configurador, com códigos de lançamento, mais `F4_NRLIVRO` na TES e o parâmetro `MV_APUSEP` `[FAQ]`. A Central não tem artigo que descreva a apuração de tributos genéricos nem a "regra de apuração".

## Detalhes

### Caminho até a apuração

- A regra de escrituração alimenta SFT e SF3, que são a origem da apuração `[FAQ]`. Ver [[onde-o-calculo-do-configurador-e-gravado]].
- O vínculo com o ID TOTVS é o que leva o tributo às obrigações acessórias e ao TAF (pelo Extrator Fiscal) `[FAQ]`. Ver [[id-totvs-e-cadastro-de-tributos]].
- Os registros C195 e C197 do SPED Fiscal saem do cadastro de mensagem e da regra de ajuste de lançamento; depois de escriturar o documento, gera-se o SPED `[FAQ]`. Ver [[codigos-de-ajuste-c195-c197-reflexo-e-credito-presumido]].
- Os exemplos de reflexo terminam na rotina de apuração do ICMS, onde o valor do código de ajuste aparece `[FAQ]`.

### Sub-apuração (artigo 56863441868307)

Requisitos:

1. Todos os impostos da operação configurados no FISA170, com seus códigos de lançamento `[FAQ]`.
2. Campo `F4_NRLIVRO` (número do livro) preenchido na TES `[FAQ]`.
3. Parâmetro `MV_APUSEP`, tipo caractere, com os números dos livros de apuração separada (exemplo: 1/2/3) `[FAQ]`.

- O exemplo do artigo é um crédito presumido em operação de SC `[FAQ]`.

### Contabilização (artigo 56867662963091)

- No documento fiscal, a contabilização usa os lançamentos padrão já existentes, lendo os valores da tabela F2D `[FAQ]`.
- Na apuração, os lançamentos padrão são 767 (inclusão) e 768 (exclusão ou estorno) `[FAQ]`.

### Tabelas de apuração citadas

| Tabela | Descrição no artigo |
|---|---|
| F2G | Regra de Apuração `[FAQ]` |
| F2H | Apuração Tributo Genérico `[FAQ]` |
| F2I | Saldos Apuração Trib. Genérico `[FAQ]` |
| F2J | Resumo Apuração por Regra `[FAQ]` |
| F2K | Resumo Analítico Trib. Gen. `[FAQ]` |
| F2L | Títulos Apuração Trib. Gen. `[FAQ]` |
| F2M | Ajustes Apuração Trib. Gen. `[FAQ]` |
| F2N | Regras de Título da Apuração `[FAQ]` |

### Para a planilha

- A coluna "regra de apuração" da aba "Jornada Unificada" corresponde, pelo nome, à tabela F2G; nenhum artigo lido explica quando preenchê-la nem o que ela controla `[inferência]` — deduzido apenas do nome da tabela.
- Se o cliente usa sub-apuração, a planilha precisa registrar o número do livro da TES, que não tem coluna hoje `[inferência]` — deduzido do requisito `F4_NRLIVRO`.

## Quando não se aplica

- A rotina de apuração de tributos genéricos (a que usa F2G a F2N) não é descrita em nenhum artigo localizado; o que se sabe dela é só a lista de tabelas.
- Não foi localizado artigo sobre a apuração de IBS e CBS, nem sobre os registros de IBS e CBS em SPED.
- Não foi localizado artigo sobre EFD-Contribuições com PIS e COFINS do Configurador.
- As telas do artigo de sub-apuração estão em imagem.

## Fontes

- Central de Atendimento TOTVS, artigo 56863441868307 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863441868307 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56520983189395.
- Central de Atendimento TOTVS, artigo 56867662963091 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867662963091 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892052734355 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892052734355 — atualizado em 2026-12-05, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56889490250259 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56889490250259 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigos 56891545929235 e 56867215265427 (atualizados em 2026-12-04) — exemplos de reflexo na apuração do ICMS — acesso em 2026-12-17.

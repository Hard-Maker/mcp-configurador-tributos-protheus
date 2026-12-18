---
titulo: Devolução não usa o CST de devolução da regra de escrituração
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "FAQ: Não consta o CST de devolução dos impostos do Configurador — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520995206163 (artigo 56520995206163, atualizado em 2026-10-17, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, diagnostico, devolucao, cst, escrituracao]
---

# Devolução não usa o CST de devolução da regra de escrituração

## Pergunta

A nota de origem foi calculada pelo Configurador de Tributos. Na devolução, o CST de devolução informado na regra de escrituração não é considerado. Por quê?

## Resposta curta

A devolução não recalcula com a regra atual: o sistema volta ao documento original, identifica a versão da regra usada na época e espelha a operação de forma inversa, mantendo base, alíquota e escrituração da data original `[FAQ]`. Se a regra de escrituração foi alterada depois, a devolução continua enxergando a versão antiga até que o documento original seja reprocessado `[FAQ]`.

## Detalhes

### Como a devolução é calculada

- O sistema retorna ao documento original, analisa os cálculos feitos e verifica a versão da regra de cálculo aplicada `[FAQ]`.
- O cálculo é refeito espelhando a operação: devolução de entrada gera a saída correspondente e devolução de saída gera a entrada correspondente `[FAQ]`.
- É usada a versão da regra vigente na emissão ou no lançamento do documento original, com a base de cálculo, a alíquota e a escrituração daquela data `[FAQ]`.

### Como corrigir

1. Ajustar a regra de escrituração como necessário `[FAQ]`.
2. Reprocessar o documento original, para que ele passe a apontar para a versão atualizada `[FAQ]`.

### Consequência para a parametrização

- O CST de devolução precisa estar correto na regra de escrituração antes de os documentos de origem serem lançados; correção posterior não alcança as notas já gravadas sem reprocessamento `[inferência]` — deduzido de a devolução usar a versão da regra do documento original.

### Para a planilha

- A coluna "CST de devolução" da aba "Jornada Unificada" deve ser preenchida já na primeira versão da regra de escrituração, pelo motivo acima `[inferência]`.

## Quando não se aplica

- Devolução de nota emitida sem IBS e CBS (operações de 2025 devolvidas em 2026) tem tratamento próprio; ver [[ibs-cbs-exemplos-por-cclasstrib]].
- O artigo não diz qual rotina faz o reprocessamento do documento original nem qual CST usar.
- O artigo existe só na versão de 2026-10-17; não foi localizada republicação mais recente.

## Fontes

- Central de Atendimento TOTVS, artigo 56520995206163 — "Não consta o CST de devolução dos impostos do Configurador" (título abreviado) — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520995206163 — atualizado em 2026-10-17, acesso em 2026-12-17.
- Leitura indicada e não lida aqui: TDN "CFGTRIB - Perguntas e Respostas - Configurador de Tributos", item sobre devolução de documento calculado pelo configurador.

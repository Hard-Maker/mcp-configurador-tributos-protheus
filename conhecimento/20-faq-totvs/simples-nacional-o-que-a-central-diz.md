---
titulo: Simples Nacional no Configurador — o que a Central diz (e o que não diz)
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56862755059475 — Reforma Tributária: Nota Técnica 2025.002 no Protheus — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56862755059475 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, simples-nacional, crt, lacuna]
---

# Simples Nacional no Configurador — o que a Central diz (e o que não diz)

## Pergunta

Existe orientação da Central de Atendimento TOTVS para parametrizar operações de empresa do Simples Nacional (ou compras de fornecedor do Simples) no Configurador de Tributos?

## Resposta curta

Não foi encontrado artigo sobre Simples Nacional no Configurador de Tributos. O único dado localizado é do artigo da Nota Técnica 2025.002: as orientações para CRT 1, CRT 2, CRT 4 (MEI) e para tributação monofásica virão em nota técnica futura, e IBS, CBS e IS para esses contribuintes valem a partir de 2027 `[FAQ]`.

## Detalhes

### O que foi lido

- O artigo sobre a NT 2025.002 informa que as regras para emitentes com CRT 1, CRT 2 e CRT 4 (MEI) e para o regime monofásico serão tratadas em nota técnica futura `[FAQ]`.
- O mesmo artigo cita o artigo 348 da LC 214/2025 como base para IBS, CBS e IS desses contribuintes a partir de 2027 `[FAQ]`.

### O que a busca devolveu

- A busca por "Simples Nacional" combinada com FISA170 trouxe apenas artigos de outras rotinas: apuração do Simples (FISA153, artigo 56864999304467), sublimite e código de regime (`MV_CODREG`) e gestão de transportes. Nenhum trata do Configurador.

### Para a planilha

- Linhas de emitente do Simples Nacional (CSOSN, crédito de ICMS do artigo 23 da LC 123, alíquota por faixa) não têm respaldo na Central; o preenchimento depende de outra fonte (TDN ou leitura do fonte) e deve ficar marcado como pendente `[inferência]` — deduzido da ausência de artigo.
- Para compras de fornecedor do Simples, o caminho é o mesmo: não há artigo; registrar como lacuna em [[_indice]] `[inferência]`.

## Quando não se aplica

- Esta nota não afirma que o Configurador não suporta o Simples Nacional; afirma apenas que a Central de Atendimento não tinha artigo sobre o assunto na data do acesso.
- A busca listou cerca de metade dos resultados para "FISA170"; pode haver artigo não visto.

## Fontes

- Central de Atendimento TOTVS, artigo 56862755059475 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56862755059475 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Busca na Central de Atendimento TOTVS por "Simples Nacional FISA170" — acesso em 2026-12-17 — sem resultado sobre o Configurador de Tributos. Artigo 56864999304467 (apuração do Simples, FISA153) apenas localizado.

---
titulo: TES Inteligente, tipo de operação e mesmo CFOP para fins diferentes
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "FAQ: A TES Inteligente irá permanecer com a implantação do Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891839302419 (artigo 56891839302419, atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: Como fazer uma Venda com o mesmo CFOP para fins diferentes no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56865052996243 (artigo 56865052996243, atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, tes-inteligente, perfil-operacao, cfop]
---

# TES Inteligente, tipo de operação e mesmo CFOP para fins diferentes

## Pergunta

A TES Inteligente continua existindo? Como diferenciar no Configurador duas operações que usam o mesmo CFOP, mas têm tributação diferente (por exemplo, venda para revenda e venda para consumo)?

## Resposta curta

A TES Inteligente não será descontinuada. O tipo de operação informado nela entra no perfil de operação e funciona como critério de validação da regra de cálculo `[FAQ]`. É esse tipo de operação que permite ter duas regras para o mesmo CFOP: cria-se um perfil de operação para cada finalidade e uma regra de cálculo para cada perfil `[FAQ]`.

## Detalhes

### Papel da TES Inteligente

- O cadastro de TES continua em uso, porque tem campos que não foram descontinuados `[FAQ]`. Ver [[campos-da-tes-que-permanecem]].
- O tipo de operação informado na TES Inteligente é usado como validação para aplicar a regra de cálculo `[FAQ]`.
- Essa informação é incluída no perfil de operação `[FAQ]`.

### Exemplo do artigo: CFOP 5101 para revenda e para consumo

Dados: mercadoria de 1.000,00; IPI 3,25%; ICMS 18%; PIS 1,65%; COFINS 7,6%; `MV_ESTADO` = SP; cliente em SP `[FAQ]`.

| Finalidade | ICMS | IPI | Base PIS/COFINS | PIS | COFINS |
|---|---|---|---|---|---|
| Revenda | 180,00 | 32,50 | 820,00 | 13,53 | 62,32 |
| Consumo | 185,85 (sobre 1.032,50, IPI na base) | 32,50 | 814,15 | 13,43 | 61,88 |

Valores conforme o artigo `[FAQ]`.

### Como o exemplo foi montado

- Tabela DJ no SIGACFG e TES Inteligente com os tipos 01 e 03, ambos chegando à mesma TES com CFOP 5101 e duplicata `[FAQ]`.
- Dois perfis de operação: um "para comercialização" e outro "para consumo" `[FAQ]`.
- Perfil de origem/destino separado para ICMS (operações internas) e para IPI, PIS e COFINS (todas as UFs) `[FAQ]`.
- Duas regras de base de ICMS: uma para revenda e outra com o IPI na base `[FAQ]`.
- Regras de cálculo distintas por finalidade: ICMS para revenda (600001) e ICMS para consumo (600004); IPI (600002), PIS (600005) e COFINS (600006) são únicas `[FAQ]`.

### Para a planilha

- Quando duas linhas da aba "Jornada Unificada" têm o mesmo CFOP e o mesmo tributo com cálculo diferente, o que as separa é o perfil de operação (tipo de operação), e não o CFOP `[inferência]` — deduzido do exemplo de regras 600001 e 600004.
- Tributos que não mudam com a finalidade (no exemplo, IPI, PIS e COFINS) ficam em uma linha só, com perfil de operação que cobre os dois tipos `[inferência]`.

## Quando não se aplica

- O conteúdo da tabela DJ, os tipos 01 e 03 e os campos dos perfis estão só em imagem; o artigo não diz em texto o que cada tipo significa.
- O artigo menciona vídeos em anexo que não foram vistos.

## Fontes

- Central de Atendimento TOTVS, artigo 56891839302419 — "A TES Inteligente irá permanecer com a implantação do Configurador de Tributos?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891839302419 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56865052996243 — "Como fazer uma Venda com o mesmo CFOP para fins diferentes no Configurador de Tributos?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56865052996243 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56520972251667.

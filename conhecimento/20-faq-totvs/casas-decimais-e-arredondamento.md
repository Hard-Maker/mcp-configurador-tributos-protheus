---
titulo: Casas decimais e arredondamento dos tributos do Configurador
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56891833509523 — Campo Config Arred (F2B_RND) arredondamento de imposto — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891833509523 (atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: artigo 56892145115283 — Como aumentar casas decimais das tabelas do configurador — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892145115283 (atualizado em 2026-12-06, acesso em 2026-12-17)"
  - "FAQ: artigo 57811137807635 — Como configurar o Diferimento parcial do ICMS no FISA170 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/57811137807635 (atualizado em 2026-11-22, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, arredondamento, decimais, f2b-rnd]
---

# Casas decimais e arredondamento dos tributos do Configurador

## Pergunta

Como o Configurador arredonda ou trunca o valor do tributo, e como aumentar as casas decimais de alíquotas e percentuais?

## Resposta curta

O arredondamento é definido por regra de cálculo, no campo Config. Arred. (`F2B_RND`), combinado com o parâmetro `MV_RNDSOBR` `[FAQ]`. Casas decimais são aumentadas no dicionário (SIGACFG), alterando tamanho e decimal do campo `[FAQ]`.

## Detalhes

### Campo `F2B_RND`

- Fica na Regra de Cálculo do Documento Fiscal e define se o tributo é arredondado ou truncado `[FAQ]`.
- Não é obrigatório; vazio, o sistema arredonda o valor calculado `[FAQ]`.

| `MV_RNDSOBR` | `F2B_RND` | Comportamento |
|---|---|---|
| Falso | qualquer | Sem tratamento de sobras; valores truncados por item `[FAQ]` |
| Verdadeiro | Verdadeiro | Arredondamento por item `[FAQ]` |
| Verdadeiro | Falso | Arredondamento no total do imposto: trunca por item e considera a sobra `[FAQ]` |

- O artigo afirma que essa tratativa é padrão e não pode ser ajustada por fornecedor, porque o legado também não permitia `[FAQ]`.
- O exemplo de diferimento parcial usa `MV_RNDSOBR` = `.T.` `[FAQ]`.

### Casas decimais

- A alteração é feita no Configurador (SIGACFG), em Base de Dados > Dicionário > Base de Dados, no campo "Tamanho e Decimal" `[FAQ]`.
- O exemplo do artigo passa de 2 para 5 casas decimais `[FAQ]`.
- No exemplo de diferimento parcial, o artigo pede que o grupo de campos numéricos siga as casas decimais do valor unitário `[FAQ]`.

### Para a planilha

- Percentuais com mais de duas casas (exemplos dos artigos: 29,41% de diferimento, 37,93% de MVA, 0,10% e 0,90% de IBS e CBS) só são gravados sem perda se o campo de destino tiver decimais suficientes no dicionário do ambiente `[inferência]` — deduzido da necessidade de alterar tamanho e decimal. A ferramenta deve conferir `X3_DECIMAL` antes de gravar.

## Quando não se aplica

- O artigo de casas decimais não diz quais campos ou tabelas alterar nem os impactos sobre dados já gravados.
- Foi localizado um segundo artigo sobre arredondamento (56891781581587) que não foi lido em detalhe.

## Fontes

- Central de Atendimento TOTVS, artigo 56891833509523 — "Campo Config Arred (F2B_RND) arredondamento de imposto Configurador de Tributos" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891833509523 — atualizado em 2026-12-05, acesso em 2026-12-17. Versão anterior: artigo 56521007101075.
- Central de Atendimento TOTVS, artigo 56892145115283 — "Como aumentar casas decimais das tabelas do configurador?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892145115283 — atualizado em 2026-12-06, acesso em 2026-12-17. Versão anterior: artigo 56520989606803.
- Central de Atendimento TOTVS, artigo 57811137807635 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/57811137807635 — atualizado em 2026-11-22, acesso em 2026-12-17.

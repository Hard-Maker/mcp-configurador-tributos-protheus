---
titulo: Perfis de participante e de produto — cadastro, facilitador e manutenção automática
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56867212020115 — Como cadastrar o perfil de participante ou dar manutenção — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867212020115 (atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: artigo 56892074922515 — Facilitador de cadastro no perfil de produtos e participante — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892074922515 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56865038700819 — Manutenção automática do Perfil de produtos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56865038700819 (atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: artigo 56892479548563 — SIGAEIC - Cadastro de Perfis no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892479548563 (atualizado em 2026-11-23, acesso em 2026-12-17)"
  - "FAQ: artigo 56894078743059 — IBS/CBS de forma híbrida na NF de importação — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56894078743059 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, perfil-participante, perfil-produto, facilitador]
---

# Perfis de participante e de produto — cadastro, facilitador e manutenção automática

## Pergunta

Como incluir clientes, fornecedores e produtos nos perfis do Configurador, e como manter esses perfis atualizados quando surgem cadastros novos?

## Resposta curta

Há cinco caminhos: inclusão manual, opção TODOS, facilitador (inclusão e remoção em massa), parâmetro `MV_FACAUTO` (pergunta ao cadastrar) e execução automática pelas rotinas FISA164 (participante) e FISA166 (produto) `[FAQ]`. Um cadastro novo que não entra em nenhum perfil não se enquadra na regra, e o tributo deixa de ser calculado pelo Configurador `[inferência]` — deduzido da exigência de enquadramento em [[por-que-a-regra-de-calculo-nao-calcula]].

## Detalhes

### Formas de cadastro do perfil de participante

1. Manual: selecionar cada participante da SA1 (clientes) ou da SA2 (fornecedores) `[FAQ]`.
2. Opção "TODOS" para clientes e fornecedores `[FAQ]`.
3. Facilitador do cadastro de perfil `[FAQ]`.
4. Parâmetro `MV_FACAUTO` = `.T.`: ao incluir um cliente, fornecedor ou produto, o sistema pergunta se ele deve entrar em perfil já existente `[FAQ]`.
5. Rotina FISA164 por execução automática (ExecAuto) `[FAQ]`.

### Como o perfil "todos" é gravado

- Participante: campo Participante com `TODOS` e campo Loja com `ZZ`, ou a quantidade de caracteres de loja usada no ambiente `[FAQ]`.
- No exemplo detalhado: `F22_CODIGO` = TPP001, com uma linha de tipo fornecedor e outra de tipo cliente (`F22_TPPART`), ambas com `F22_CLIFOR` = TODOS e `F22_LOJA` = ZZ `[FAQ]`.
- Produto: `F24_CODIGO` = TPP001 e `F24_CDPROD` = TODOS `[FAQ]`.

### Facilitador

- Serve para vincular cadastros em massa a um perfil e também para removê-los `[FAQ]`.
- Passos: abrir o perfil (ou criar um novo), clicar em Outras Ações, escolher o facilitador ("Cliente" ou "Fornecedor") e clicar em "Adicionar participante" `[FAQ]`.
- O mesmo processo vale para cliente, fornecedor e produto `[FAQ]`.

### Perfil de produto

- A manutenção automática usa a rotina FISA166 como ExecAuto; ela agrupa produtos com características semelhantes para enquadramento nas operações fiscais `[FAQ]`.
- O produto precisa estar cadastrado na SB1 com origem e NCM preenchidos, iguais aos usados no Configurador `[FAQ]`.
- O perfil de produto tem uma aba "Origens dos Produtos"; no cenário de importação inclui-se a origem "1 - ESTR. (IMPORTAÇÃO DIRETA)" `[FAQ]`.

### Para a planilha

- A coluna "perfil de participante" pode apontar para um perfil "todos" (`TODOS`/`ZZ`) quando a regra não depende de quem é o cliente ou fornecedor; o mesmo vale para "perfil de produto" com `TODOS` `[inferência]` — deduzido dos exemplos de IBS e CBS.
- A origem do produto pertence ao perfil de produto (aba própria) e também à regra por NCM; as duas precisam ser coerentes `[inferência]` — deduzido de os artigos citarem origem nos dois cadastros.

## Quando não se aplica

- A tela da opção TODOS e a pergunta do `MV_FACAUTO` estão só em imagem.
- Os artigos não descrevem os parâmetros do ExecAuto da FISA164 e da FISA166; remetem ao TDN (pageId 788607214 e 788614355).
- Não foi localizado artigo que explique o que acontece quando um participante está em dois perfis usados por regras concorrentes do mesmo tributo.

## Fontes

- Central de Atendimento TOTVS, artigo 56867212020115 — "Como cadastrar o perfil de participante ou dar Manutenção?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867212020115 — atualizado em 2026-12-05, acesso em 2026-12-17. Versão anterior: artigo 56520989728019.
- Central de Atendimento TOTVS, artigo 56892074922515 — "Como utilizar o Facilitador de cadastro no perfil de produtos e participante no Configurador de Tributos?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892074922515 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56520991502611.
- Central de Atendimento TOTVS, artigo 56865038700819 — "Como dar manutenção no cadastro de Perfil de produtos de forma automática?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56865038700819 — atualizado em 2026-12-05, acesso em 2026-12-17. Versão anterior: artigo 56520967534483.
- Central de Atendimento TOTVS, artigo 56892479548563 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892479548563 — atualizado em 2026-11-23, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56894078743059 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56894078743059 — atualizado em 2026-12-09, acesso em 2026-12-17.

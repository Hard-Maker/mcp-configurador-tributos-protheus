---
titulo: Erros e mensagens conhecidas do Configurador de Tributos
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56867249772179 — ERROR.LOG ao abrir o Configurador de Tributos (F21 unique constraint) — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867249772179 (atualizado em 2026-11-23, acesso em 2026-12-17)"
  - "FAQ: artigo 56520985316627 — Cannot find function CHARGECK2 em X170CARGA — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520985316627 (atualizado em 2026-10-17, acesso em 2026-12-17)"
  - "FAQ: artigo 56892214855059 — Erro ARQVAZIO na carga automática de CBS e IBS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892214855059 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56892870811795 — Help: Intervalo de Vigência ao alterar regra financeira — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892870811795 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56891782219667 — Help: ABFATGER na regra de título — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891782219667 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56892052137491 — Help: FOO_NOPRINC — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892052137491 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56863288763155 — Alert F24TITTIP ao informar o tipo em FKL_TIPO — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863288763155 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56892559366547 — Tipos FE-, FC- e CID não aparecem em FKL_TIPO — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892559366547 (atualizado em 2026-12-06, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, erro, mensagem, diagnostico]
---

# Erros e mensagens conhecidas do Configurador de Tributos

## Pergunta

Quais erros e mensagens do Configurador de Tributos têm causa e solução documentadas na Central?

## Resposta curta

Oito mensagens têm artigo próprio: três do lado fiscal (erro de chave duplicada ao abrir a rotina, função CHARGECK2 não encontrada e ARQVAZIO na carga de IBS e CBS) e cinco do lado financeiro (intervalo de vigência, ABFATGER, FOO_NOPRINC, F24TITTIP e tipos ausentes em `FKL_TIPO`) `[FAQ]`. A situação mais comum, porém, não gera mensagem: a regra simplesmente não calcula; ver [[por-que-a-regra-de-calculo-nao-calcula]].

## Detalhes

### Lado fiscal

| Mensagem | Causa | Solução |
|---|---|---|
| ERROR.LOG ao abrir o Configurador, com "DB error (Insert)" na tabela F21 e violação de chave única (ORA-00001, índice F21..._UNQ), no INSERT de `F21_CODIGO`, `F21_UFORI`, `F21_UFDEST` `[FAQ]` | Registro duplicado na tabela 12 da SX5 (UFs) `[FAQ]` | Corrigir a duplicidade na SX5 e abrir a rotina de novo `[FAQ]` |
| "cannot find function CHARGECK2 in AppMap on X170CARGA(FISA170.PRW)" `[FAQ]` | Fontes desatualizados `[inferência]` — deduzido de a solução ser a aplicação de pacote | Aplicar o pacote da release: 1211908 (12.1.2210), 1211907 (12.1.2310), 1211906 (12.1.2410) ou 1211905 (12.1.2510) `[FAQ]` |
| ARQVAZIO, com o texto "Efetue o cadastro da primeira regra de cálculo para efetuar a carga automática em questão." `[FAQ]` | Ambiente sem a última expedição contínua ou sem `UPDDISTR` `[FAQ]` | Atualizar o ambiente e executar o `UPDDISTR` `[FAQ]`. Ver [[ibs-cbs-cenarios-e-atualizacao-do-ambiente]] |

- O erro da F21 indica que os perfis de origem/destino são carregados a partir da tabela de UFs na abertura da rotina `[inferência]` — deduzido do INSERT em F21 e da causa apontada.

### Lado financeiro

| Mensagem | Causa | Solução |
|---|---|---|
| "Help: Intervalo de Vigência" ao alterar regra financeira em vigor `[FAQ]` | Alteração direta de regra financeira com vigência em curso `[FAQ]` | Passo a passo abaixo `[FAQ]` |
| "Help: ABFATGER" `[FAQ]` | Fato gerador "2 – Caixa" não permitido para o tipo de movimento `[FAQ]` | Na regra de título, "TP. Movto." = "2 – Impostos" `[FAQ]` |
| "FOO_NOPRINC" `[FAQ]` | Campo "Classificação do tipo de imposto" está como "informativo" `[FAQ]` | Alterar para "principal" `[FAQ]` |
| "Alert F24TITTIP" ao escolher o tipo (exemplo: CID) em `FKL_TIPO` `[FAQ]` | Tipo ausente em `MV_TIPIMP` `[FAQ]` | Incluir o tipo em `MV_TIPIMP` e, se faltar, na tabela 05 da SX5 `[FAQ]` |
| Tipos FE-, FC- e CID não aparecem na consulta de `FKL_TIPO` `[FAQ]` | Tipos fora de `MV_TIPIMP` `[FAQ]` | Incluir em `MV_TIPIMP` `[FAQ]` |

### Passo a passo do "Intervalo de Vigência" (artigo 56892870811795)

1. Outras Ações > Ajustar Vigência: encerrar a versão atual (no exemplo, de 01/01/2025 a 01/01/2025) `[FAQ]`.
2. Outras Ações > Alterar: informar a nova vigência (no exemplo, de 02/01/2025 a 31/12/2025) e os dados alterados (no exemplo, "Aplica-se à Carteira" = 1 – Pagar) `[FAQ]`.
3. O sistema gera a versão 0002 `[FAQ]`.
4. Em "Ativar/Desativar", deixar a versão anterior com Ativo = "2 – Não" `[FAQ]`.

- Alternativa: copiar a regra `[FAQ]`.
- O tributo da regra financeira não pode ser trocado em nenhum dos caminhos `[FAQ]`. Ver [[regra-financeira-vinculo-com-a-regra-fiscal]].

### Sintomas sem mensagem (remissões)

| Sintoma | Onde está |
|---|---|
| Tributo não aparece na nota | [[por-que-a-regra-de-calculo-nao-calcula]] |
| Não se sabe se o valor veio da TES ou do Configurador | [[imposto-veio-do-configurador-ou-da-tes]] |
| Regra existe e não é aplicada (status ou vigência) | [[status-e-vigencia-da-regra-de-calculo]] |
| Tributo calculado e sem título | [[regra-financeira-vinculo-com-a-regra-fiscal]] |
| Diferença de centavos | [[casas-decimais-e-arredondamento]] |
| CST de devolução ignorado | [[cst-de-devolucao-nao-considerado]] |
| XML sem grupo de IBS e CBS | [[cclasstrib-importacao-e-uso]] e [[nfe-nota-tecnica-2025-002-pre-requisitos]] |

## Quando não se aplica

- O artigo do erro da F21 descreve o ambiente como "a partir da 11.80" e banco Oracle; a mensagem muda em outros bancos.
- Não foi localizado artigo sobre tributo calculado em dobro (TES e Configurador ao mesmo tempo) como erro; o assunto aparece só como regra de prioridade em [[configurador-e-legado-prioridade-e-conflito]].
- Foram localizados e não lidos: grade "Tipo de Retenção x Natureza" que não aparece (56892777025683) e devolução com FUNRURAL gerando NCC incorreta (56521428349459).
- Rejeições da SEFAZ não são tratadas nos artigos do Configurador.

## Fontes

- Central de Atendimento TOTVS, artigo 56867249772179 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867249772179 — atualizado em 2026-11-23, acesso em 2026-12-17. Versão anterior: artigo 56520989482771.
- Central de Atendimento TOTVS, artigo 56520985316627 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520985316627 — atualizado em 2026-10-17, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892214855059 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892214855059 — atualizado em 2026-12-09, acesso em 2026-12-17. Duplicado: artigo 56891839027987.
- Central de Atendimento TOTVS, artigo 56892870811795 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892870811795 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56521381206419.
- Central de Atendimento TOTVS, artigo 56891782219667 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891782219667 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56521381141267.
- Central de Atendimento TOTVS, artigo 56892052137491 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892052137491 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56521427553555.
- Central de Atendimento TOTVS, artigo 56863288763155 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863288763155 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892559366547 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892559366547 — atualizado em 2026-12-06, acesso em 2026-12-17.

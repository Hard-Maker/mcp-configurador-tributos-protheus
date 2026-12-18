---
titulo: Como saber se o imposto veio do Configurador de Tributos ou da TES
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "FAQ: Como confirmar se os impostos estão sendo gerados pelo Configurador de Tributos ou TES — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892171078163 (artigo 56892171078163, atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: Como saber se o cálculo do imposto é legado ou configurador de tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891924980243 (artigo 56891924980243, atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, diagnostico, idtrib, legado]
---

# Como saber se o imposto veio do Configurador de Tributos ou da TES

## Pergunta

Um documento fiscal foi calculado. Como confirmar se cada imposto saiu do Configurador de Tributos ([[fisa170]]) ou do cálculo legado (TES e cadastros)?

## Resposta curta

Olhe o código e a descrição do imposto na tela do documento: se aparecer o código padrão do legado (exemplo do artigo: código `ICM`, descrição `ICMS`), o cálculo veio da TES; se aparecer o código e a descrição cadastrados no Configurador, o cálculo veio do Configurador `[FAQ]`. Na base de dados, o item calculado pelo Configurador recebe um identificador em `D1_IDTRIB`, `D2_IDTRIB` e `FT_IDTRIB` `[FAQ]`.

## Detalhes

### Onde olhar na tela (visão fiscal, artigo 56892171078163)

- Nota de saída: abrir o Pedido de Venda e consultar a Planilha Financeira `[FAQ]`.
- Nota de entrada: abrir o Documento de Entrada e consultar a aba Impostos `[FAQ]`.
- Em ambos os casos, conferir os campos de código e de descrição do imposto `[FAQ]`.

### O que fica gravado

- A gravação das tabelas do documento não muda por causa do Configurador `[FAQ]`.
- Quando o item é calculado pelo Configurador, o sistema gera um identificador de tributo (IDTRIB) nos campos `D1_IDTRIB` (SD1), `D2_IDTRIB` (SD2) e `FT_IDTRIB` (SFT) `[FAQ]`.
- As tabelas SF3, SF1, SF2, SC5 e SC6 não guardam IDTRIB `[FAQ]`.

### Ordem de decisão do sistema

- Com o Configurador ativo, ele é sempre a primeira fonte de definição do cálculo `[FAQ]`.
- O sistema só recorre aos cadastros tradicionais quando os dados da nota não se enquadram nos quatro perfis da regra (produto, participante, operação e origem/destino) `[FAQ]`. Ver [[por-que-a-regra-de-calculo-nao-calcula]].

### Visão do Financeiro (artigo 56891924980243)

- No Documento de Entrada, a aba "Tributos Genéricos – por item" mostra o perfil do participante quando o cálculo é do Configurador `[FAQ]`.
- No Financeiro, a consulta fica em Visualizar → Outras Ações → Consulta de Retenções `[FAQ]`.
- No cálculo legado, as configurações de imposto ficam nos cadastros de natureza e de fornecedor, e por isso essas consultas não exibem informação `[FAQ]`.

### Uso pela ferramenta

- Para decidir se um documento existente já usa o Configurador, a checagem objetiva é `FT_IDTRIB` (ou `D1_IDTRIB`/`D2_IDTRIB`) preenchido `[inferência]` — deduzido da afirmação de que o identificador só é gerado quando o cálculo vem do Configurador.

## Quando não se aplica

- Os artigos não descrevem o que a tela mostra quando parte dos impostos do mesmo item vem do Configurador e parte da TES (cenário híbrido). Ver [[configurador-e-legado-prioridade-e-conflito]].
- Os exemplos visuais (quatro telas) estão em imagem e não foram lidos; os nomes exatos das colunas da Planilha Financeira não constam em texto.
- O artigo do Financeiro não informa o conteúdo exibido na Consulta de Retenções quando o Configurador está em uso.

## Fontes

- Central de Atendimento TOTVS, artigo 56892171078163 — "Como confirmar se os impostos estão sendo gerados pelo Configurador de Tributos ou TES?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892171078163 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior do mesmo texto: artigo 56520972217619.
- Central de Atendimento TOTVS, artigo 56891924980243 — "Como saber se o cálculo do imposto é legado ou configurador de tributos?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891924980243 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56521374154131.
- Leituras indicadas pelo artigo e não lidas aqui: TDN "CFGTRIB - Cadastro de Perfis do Configurador de Tributos - Boas Práticas" (pageId 825324831) e "CFGTRIB - Cadastro de Regras de Cálculo no Configurador de Tributos - Boas Práticas" (pageId 887731155).

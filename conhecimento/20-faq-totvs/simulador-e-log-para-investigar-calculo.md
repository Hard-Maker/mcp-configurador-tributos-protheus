---
titulo: Simulador e log para investigar por que um tributo não foi calculado
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "FAQ: GFE - Como simular os impostos de IBS e CBS no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56856666018835 (artigo 56856666018835, atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: Mecanismo de aprovação de Regras de Cálculo (campo Status) — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520983388307 (artigo 56520983388307, atualizado em 2026-10-17, acesso em 2026-12-17)"
  - "FAQ: Como garantir o cálculo correto do tributo na nota fiscal utilizando a Regra de Cálculo — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892136462483 (artigo 56892136462483, atualizado em 2026-12-05, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, diagnostico, simulador, gfe]
---

# Simulador e log para investigar por que um tributo não foi calculado

## Pergunta

Existe uma forma de testar uma operação no Configurador de Tributos sem lançar a nota, para descobrir por que um tributo não foi calculado?

## Resposta curta

Sim. O Configurador tem uma rotina de simulação: informa-se a operação, adicionam-se itens e manda-se calcular `[FAQ]`. Regras em teste só calculam nessa simulação `[FAQ]`. O único passo a passo localizado na Central está num artigo do Gestão de Frete Embarcador, que abre o simulador pelo programa `CALLCONFIG` `[FAQ]`.

## Detalhes

### O que os artigos dizem sobre o simulador

- O Configurador de Tributos possui rotina para simular o cálculo dos impostos `[FAQ]`.
- Regra com status em teste aparece apenas no Simulador e não afeta notas reais `[FAQ]`.
- A consulta padrão de regras oculta as regras em teste, exceto no ambiente de simulação `[FAQ]`.
- O artigo de aprovação chama a ferramenta de "Simulador de Operações" `[FAQ]`.

### Passo a passo descrito (contexto GFE)

1. Menu do SIGAGFE: Atualizações > Cadastros > Cálculo de Frete > Gestor de Tributos (programa `CALLCONFIG`) `[FAQ]`.
2. Na tela principal, clicar em Iniciar Simulação `[FAQ]`.
3. Informar os dados da operação `[FAQ]`.
4. Clicar em Adicionar Itens `[FAQ]`.
5. Clicar em Calcular e analisar o retorno `[FAQ]`.

### Log do GFE como fonte dos dados da simulação

- Quando o romaneio não calcula IBS ou CBS e a causa não é evidente, o artigo manda ligar o log detalhado: nos parâmetros do GFE (`GFEX000`), pasta "Integração EDI", campo "Tipo Geração Log" igual a "3-Modo Debug" `[FAQ]`.
- O log passa a trazer os dados usados no cálculo; o exemplo mostra a mensagem "Não foi identificado impostos calculados pelo Configurador de Tributos", seguida de transportador, tipo de destinatário, cliente e loja, tipo de nota e produto (parâmetro `MV_PRITDF`) `[FAQ]`.
- Esses mesmos dados devem ser digitados na simulação para reproduzir o caso `[FAQ]`.

### Uso pela ferramenta

- A sequência de diagnóstico sugerida é: reproduzir a operação no simulador com participante, produto, CFOP e UFs do documento e comparar com a lista de conferência de [[por-que-a-regra-de-calculo-nao-calcula]] `[inferência]` — deduzido de o simulador receber os mesmos dados que definem o enquadramento nos perfis.

## Quando não se aplica

- Não foi localizado artigo da Central com o caminho do simulador dentro do próprio FISA170 nem com a descrição dos campos da tela; o caminho acima é o do módulo SIGAGFE.
- Os campos de "dados da operação" e os exemplos de retorno positivo e negativo estão só em imagem.
- O log em modo debug é do GFE; não foi localizado equivalente para Faturamento ou Compras.

## Fontes

- Central de Atendimento TOTVS, artigo 56856666018835 — "Logística - Linha Protheus - GFE - Como simular os impostos de IBS e CBS no Configurador de Tributos" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56856666018835 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56520983388307 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520983388307 — atualizado em 2026-10-17, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892136462483 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892136462483 — atualizado em 2026-12-05, acesso em 2026-12-17.

---
titulo: Configurador e legado juntos — prioridade, cenário híbrido e conflito
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "FAQ: Como configurar as regras dos impostos quando um imposto influencia o cálculo de outro — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520999427603 (artigo 56520999427603, atualizado em 2026-10-17, acesso em 2026-12-17)"
  - "FAQ: Como confirmar se os impostos estão sendo gerados pelo Configurador de Tributos ou TES — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892171078163 (artigo 56892171078163, atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: Como calcular IPI no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892036843411 (artigo 56892036843411, atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: Como configurar o cálculo do IBS e CBS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892129878675 (artigo 56892129878675, atualizado em 2026-11-23, acesso em 2026-12-17)"
  - "FAQ: Como realizar carga automática dos Tributos CBS e IBS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892015642387 (artigo 56892015642387, atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: Deduzir o valor do ICMS na base do PIS/COFINS Apuração — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867297813523 (artigo 56867297813523, atualizado em 2026-12-04, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, diagnostico, legado, hibrido, tes]
---

# Configurador e legado juntos — prioridade, cenário híbrido e conflito

## Pergunta

Quando o mesmo ambiente tem impostos na TES e regras no Configurador de Tributos, quem prevalece? É possível misturar os dois? O que causa valor errado?

## Resposta curta

O Configurador tem prioridade sobre o legado e se sobrepõe à TES mesmo que a TES esteja habilitada para calcular o imposto `[FAQ]`. A TOTVS admite dois cenários: tudo no Configurador (recomendado) ou híbrido, em que só IBS e CBS ficam no Configurador `[FAQ]`. Configuração legada conflitante com uma regra do Configurador pode gravar valores incorretos `[FAQ]`.

## Detalhes

### Prioridade

- Com o Configurador ativo, ele é a primeira fonte de definição do cálculo; o legado só entra quando a nota não se enquadra nos perfis `[FAQ]`.
- No exemplo de IPI, o artigo afirma que o cálculo do Configurador sobrepõe a TES mesmo com os campos da TES habilitados para calcular `[FAQ]`.
- Depois de criar as regras no FISA170, as configurações legadas devem ser desconsideradas, porque o FISA170 tem prioridade `[FAQ]`.

### Imposto que depende de outro

- Cada imposto deve ser tratado de forma independente dentro do Configurador `[FAQ]`.
- Para cada imposto que influencia o cálculo de outro, deve existir uma regra específica no FISA170 `[FAQ]`.
- Nos exemplos de base de PIS e COFINS com dedução ou soma de ICMS, IPI ou ICMS-ST, os artigos exigem que o imposto consultado e o PIS/COFINS sejam todos calculados pelo Configurador `[FAQ]`. Ver [[pis-cofins-apuracao-e-base-de-calculo]].

### Os dois cenários oficiais

| Cenário | Quem calcula o quê | Observação |
|---|---|---|
| 100% no Configurador | ICMS, IPI, PIS, COFINS, IBS e CBS no Configurador `[FAQ]` | É o cenário orientado pela TOTVS `[FAQ]` |
| Híbrido | ICMS, IPI, PIS, COFINS e demais impostos atuais nos cadastros legados; só IBS e CBS no Configurador `[FAQ]` | Disponível após a atualização por expedição contínua `[FAQ]` |

### Como o híbrido enxerga os valores da TES

- A base de IBS e CBS criada pela carga usa operandos como `O:VAL_ICMS`, `O:VAL_PS2` e `O:VAL_CF2` `[FAQ]`.
- Quando ICMS, PIS e COFINS vêm da TES, esses operandos trazem os valores calculados pelo legado e entram na fórmula por estarem informados na base `[FAQ]`.
- Quando esses tributos são do próprio Configurador, os mesmos operandos passam a referenciar os valores calculados por ele `[FAQ]`.
- No cenário 100% Configurador, um dos artigos monta a base de IBS e CBS com `VAL:` seguido do código da regra de cada tributo (exemplo: `VAL:I00001` para o ICMS) e manda configurar ICMS, PIS e COFINS primeiro `[FAQ]`. Ver [[ibs-cbs-base-de-calculo-e-aliquotas]].

### Sobre o tributo calculado em dobro

- Os artigos lidos não descrevem o sintoma "tributo em dobro". O que eles afirmam é que conflito entre FISA170 e legado gera resultados inesperados e incorretos na gravação `[FAQ]`.
- A leitura prática é que um imposto deve ter uma única origem por operação: ou a TES, ou uma regra do Configurador `[inferência]` — deduzido da orientação de tratar cada imposto de forma independente e desconsiderar o legado após criar a regra.

### Para a planilha

- A planilha deve registrar, por tributo e operação, se a linha substitui o legado ou convive com ele (híbrido), porque isso muda quais operandos a fórmula de base pode usar `[inferência]` — deduzido da diferença entre operandos legados e operandos `VAL:` de regra.

## Quando não se aplica

- O artigo sobre imposto que influencia outro não traz exemplo nem campos; é orientação geral.
- Não foi localizado artigo com procedimento para desligar o cálculo legado de um imposto específico na TES ao migrá-lo.

## Fontes

- Central de Atendimento TOTVS, artigo 56520999427603 — "Como configurar as regras dos impostos quando um imposto influencia o cálculo de outro?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520999427603 — atualizado em 2026-10-17, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892171078163 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892171078163 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892036843411 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892036843411 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892129878675 — "Como configurar o cálculo do IBS e CBS?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892129878675 — atualizado em 2026-11-23, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892015642387 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892015642387 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56867297813523 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867297813523 — atualizado em 2026-12-04, acesso em 2026-12-17.

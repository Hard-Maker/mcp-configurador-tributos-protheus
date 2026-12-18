---
titulo: Onde o cálculo do Configurador fica gravado (F2D, CJ3, CD2, livros)
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "FAQ: O código das regras de cálculo do documento fiscal (F2B_REGRA) grava em quais tabelas — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891794411411 (artigo 56891794411411, atualizado em 2026-12-10, acesso em 2026-12-17)"
  - "FAQ: Como contabilizar os tributos genéricos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867662963091 (artigo 56867662963091, atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: Campos que armazenam as informações dos impostos IBS e CBS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891639858835 (artigo 56891639858835, atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: Como gerar CJ3 para o IBS e CBS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863206728467 (artigo 56863206728467, atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: Impostos configurados no Configurador de Tributos não estão sendo integrados no TAF — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867698620179 (artigo 56867698620179, atualizado em 2026-11-23, acesso em 2026-12-17)"
  - "FAQ: Como configurar a redução de base do ICMS no FISA170 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891913405971 (artigo 56891913405971, atualizado em 2026-12-04, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, diagnostico, gravacao, f2d, cj3, cd2]
---

# Onde o cálculo do Configurador fica gravado (F2D, CJ3, CD2, livros)

## Pergunta

Depois que a nota é gravada, em quais tabelas ficam os valores e o código da regra do Configurador de Tributos? Por que a CJ3 ou o livro não foram gravados?

## Resposta curta

O valor de cada tributo calculado fica na F2D, ligada ao item pelo IDTRIB; a escrituração por item fica na CJ3 e só é gravada se a regra de cálculo tiver uma regra de escrituração vinculada `[FAQ]`. O código da regra (`F2B_REGRA`) não é gravado em SFT, SF3 nem CD2 `[FAQ]`. Tributo com ID TOTVS padrão também é gravado nos mesmos campos que a TES usava em SD2, SF2, SF3 e SFT `[FAQ]`.

## Detalhes

### Onde o código da regra aparece

| Tabela | Campo | Conteúdo |
|---|---|---|
| F2B (Regra Tributária) | `F2B_REGRA` | Código da regra de cálculo `[FAQ]` |
| F2D (Tributos Genéricos Calculados) | `F2D_TRIB` | Mesmo código, gravado no cálculo do item `[FAQ]` |
| CIN (Cadastro de Fórmulas) | `CIN_REGRA` | Mesmo código `[FAQ]` |
| CJ2 (Regra Escrituração) | `CJ2_CODIGO` | Mesmo código, segundo o artigo `[FAQ]` |

O artigo apenas lista esses quatro campos; ele não explica o papel de cada um. A relação entre `F2B_REGRA` e `CJ2_CODIGO` precisa ser confirmada no fonte, porque a regra de escrituração tem código próprio nos demais artigos.

- O código não é gravado em SFT, SF3 e CD2 `[FAQ]`.
- A CD2 mantém o código do modo legado, por causa do ID TOTVS usado e das regras de transmissão `[FAQ]`.
- A F2D guarda o código da regra (F2B), não o do tributo pai (F2E); o tributo pai é obtido a partir da regra `[FAQ]`.

### F2D — Tributos Genéricos Calculados

- É vinculada ao documento pelos campos `D1_IDTRIB` e `D2_IDTRIB` `[FAQ]`.
- Pode haver mais de um tributo por item e, portanto, mais de um registro na F2D para o mesmo item de SD1 ou SD2 `[FAQ]`.
- Campos citados: `F2D_TRIB` (código do tributo calculado), `F2D_BASE` (base), `F2D_ALIQ` (alíquota) e `F2D_VALOR` (valor) `[FAQ]`.
- A F2D deve ser exclusiva por filial, porque o vínculo é por documento fiscal; a F2B pode ser compartilhada `[FAQ]`. Ver [[compartilhamento-de-tabelas-entre-filiais]].

### CJ3 — Escrituração por item

- É gravada conforme a regra de escrituração vinculada dentro da Regra de Cálculo - Documentos Fiscais; sem esse vínculo não há CJ3 `[FAQ]`.
- A mesma orientação vale para qualquer cClassTrib `[FAQ]`.
- Campos citados para IBS e CBS: `CJ3_TRIB` (tributo), `CJ3_CST` (CST informado na regra de escrituração), `CJ3_CCT` (classificação tributária informada na regra de escrituração) e `CJ3_VALTRIB` (valor) `[FAQ]`.
- `CJ3_CCT` é gravado somente para IBS e CBS `[FAQ]`.
- O indicador de operação de serviço vai para `CJ3_INDOP` `[FAQ]`. Ver [[ibs-cbs-em-servicos-indop-e-ibs-municipal]].

### Livros e campos legados

- Com os IDs TOTVS padrão, ICMS, PIS e COFINS calculados pelo Configurador são gravados nos mesmos campos da TES nas tabelas SD2, SF2, SF3 e SFT `[FAQ]`.
- A regra de escrituração é quem alimenta SFT e SF3, que levam os dados para a apuração `[FAQ]`. Ver [[icms-reducao-de-base-de-calculo]].
- No exemplo de IPI, CD2, SF3 e SFT são gravadas conforme a configuração `[FAQ]`.
- O diferencial de alíquota de entrada do exemplo é gravado em `F3_ICMSCOM` `[FAQ]`.
- O ICMS efetivo é gravado em `FT_BICEFET`, `FT_PICEFET` e `FT_VICEFET` `[FAQ]`.

### Contabilização e integração

- Contabilização no documento fiscal: usa os lançamentos padrão já existentes da nota; os valores saem da F2D `[FAQ]`.
- Contabilização na apuração: lançamentos padrão 767 (inclusão) e 768 (exclusão ou estorno) `[FAQ]`.
- Integração com o TAF: feita pelo Extrator Fiscal, que lê `F2D_TRIB`; o tributo precisa estar vinculado ao ID TOTVS para ser enviado `[FAQ]`. Ver [[id-totvs-e-cadastro-de-tributos]].

### Para a ferramenta

- Para auditar uma regra aplicada, a consulta parte do item (IDTRIB), vai à F2D para valor, base e alíquota e à CJ3 para CST e classificação tributária `[inferência]` — deduzido dos vínculos descritos nos artigos.

## Quando não se aplica

- O artigo de campos de IBS e CBS usa o mesmo nome de campo para os dois tributos (`CJ3_VALTRIB` e `F2D_VALOR`); a separação é feita pelo registro de cada tributo `[inferência]` — deduzido de `CJ3_TRIB` e `F2D_TRIB` identificarem o tributo em cada linha.
- Os artigos não listam os índices nem as chaves completas de F2D e CJ3.

## Fontes

- Central de Atendimento TOTVS, artigo 56891794411411 — "O código das regras de cálculo do documento fiscal (F2B_REGRA) grava em quais tabelas?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891794411411 — atualizado em 2026-12-10, acesso em 2026-12-17. Versão anterior: artigo 56521019084051.
- Central de Atendimento TOTVS, artigo 56867662963091 — "Como contabilizar os tributos genéricos?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867662963091 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56520953758739.
- Central de Atendimento TOTVS, artigo 56891639858835 — "Campos que armazenam as informações dos impostos IBS e CBS" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891639858835 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56863206728467 — "Como gerar CJ3 para o IBS e CBS?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863206728467 — atualizado em 2026-12-05, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56867698620179 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867698620179 — atualizado em 2026-11-23, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56891913405971 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891913405971 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Dados complementares vieram dos artigos 56892029312659 (`F3_ICMSCOM`), 56890587771667 (ICMS efetivo), 56892036843411 (IPI) e 56892853818131 (`CJ3_CCT`), citados nas notas de cada tributo.

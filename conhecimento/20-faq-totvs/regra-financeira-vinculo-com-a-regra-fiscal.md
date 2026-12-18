---
titulo: Regra financeira — vínculo com a regra fiscal, títulos e manutenção
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56892071950611 — Impostos do Configurador não gerados no Financeiro — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892071950611 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56892074201107 — Como não gerar o imposto no Financeiro — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892074201107 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56891609428371 — Título com sigla TG não é gerado — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891609428371 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56892691513875 — Alterar tributo em regra financeira existente — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892691513875 (atualizado em 2026-12-10, acesso em 2026-12-17)"
  - "FAQ: artigo 56857291983763 — Como gerar GNRE pelo FISA170 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56857291983763 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, regra-financeira, financeiro, titulo, retencao]
---

# Regra financeira — vínculo com a regra fiscal, títulos e manutenção

## Pergunta

Por que o tributo calculado pelo Configurador na nota não gera título no Financeiro, e como manter a regra financeira?

## Resposta curta

O tributo só vai ao Financeiro quando a regra de cálculo do documento fiscal tem uma regra financeira vinculada `[FAQ]`. Sem o vínculo, o imposto é calculado na nota e nada é gerado em títulos `[FAQ]`. A regra financeira não permite trocar, excluir ou incluir tributo depois de criada; a manutenção é feita por ajuste de vigência, que gera nova versão `[FAQ]`.

## Detalhes

### Como vincular

1. Regras Fiscais > Regra de Cálculo do Documento Fiscal `[FAQ]`.
2. Alterar a regra do tributo `[FAQ]`.
3. Informar a regra financeira no campo de vínculo `[FAQ]`.

- Com o Configurador, fornecedor e natureza não levam parametrização de impostos no cadastro tradicional `[FAQ]`.
- Na natureza, o relacionamento é feito em "Tipo de retenção x natureza"; no fornecedor, em Outras Ações > Tipos de Retenções `[FAQ]`.
- Versão citada: a partir da 12.1.2210 `[FAQ]`.

### Como deixar de gerar

- Desvincular a regra financeira da regra de cálculo `[FAQ]`.
- Para manter os dois comportamentos (com e sem título), copiar a regra por Outras Ações > Copiar e manter duas regras `[FAQ]`.

### Título com sigla TG

- O título com a sigla TG deixa de aparecer quando a regra financeira tem regra de retenção vinculada; nesse caso o título sai com a numeração da nota `[FAQ]`.

### Manutenção da regra financeira

- Não é possível alterar, excluir ou adicionar tributo em regra financeira existente; o campo Tributo fica bloqueado `[FAQ]`.
- Nova versão: Outras Ações > Ajustar Vigência e, depois, Alterar (abas Dados Gerais, Regras Gerais e Contábil) `[FAQ]`.
- O erro de intervalo de vigência e o passo a passo de versão estão em [[erros-e-mensagens-conhecidas]].

### Exemplos de uso citados

| Tributo | Observação |
|---|---|
| ISS | Título exige regra financeira vinculada `[FAQ]` |
| PIS, COFINS e CSLL retidos; INSS | Título exige regra financeira vinculada `[FAQ]` |
| ICMS-ST com GNRE | Para gerar título na SE2 é preciso configurar o financeiro `[FAQ]` |
| Tributos da importação (SIGAEIC) | Regra financeira em branco na regra de cálculo `[FAQ]` |

### Para a planilha

- As colunas "regra financeira", "regra de título" e "regra de retenção" da aba "Jornada Unificada" ficam vazias quando o tributo é só calculado e escriturado; preenchidas, significam geração de título `[inferência]` — deduzido da regra de vínculo.
- A regra de retenção muda a forma do título (com ou sem sigla TG), o que afeta conciliação e relatórios do Financeiro `[inferência]` — deduzido do artigo sobre a sigla TG.

## Quando não se aplica

- Os cadastros da regra financeira (regra de título, regra de retenção, regra de vencimento, dedução, tabela progressiva, cumulatividade, fato gerador de caixa ou competência) estão em artigos de SIGAFIN que foram apenas localizados na busca; nenhum deles foi lido em detalhe.
- Foram localizados e não lidos: GNRE sem parcelamento (56857102166547), título de DIFAL com tipo TX (56892389334547) e grade "Tipo de Retenção x Natureza" que não aparece (56892777025683).
- Os nomes técnicos das tabelas e campos da regra financeira (FKK, FKL e outras) aparecem só de passagem em mensagens de erro.

## Fontes

- Central de Atendimento TOTVS, artigo 56892071950611 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892071950611 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892074201107 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892074201107 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56891609428371 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891609428371 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56521407339923.
- Central de Atendimento TOTVS, artigo 56892691513875 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892691513875 — atualizado em 2026-12-10, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56857291983763 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56857291983763 — atualizado em 2026-12-09, acesso em 2026-12-17.

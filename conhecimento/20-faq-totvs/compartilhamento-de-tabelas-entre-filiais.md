---
titulo: Compartilhamento das tabelas do Configurador entre filiais
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56891998895635 — Como compartilhar as regras dos perfis entre filiais no FISA170 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891998895635 (atualizado em 2026-12-06, acesso em 2026-12-17)"
  - "FAQ: artigo 56891783939091 — Compartilhamento das tabelas do Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891783939091 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56867698620179 — Impostos do Configurador não integrados no TAF — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867698620179 (atualizado em 2026-11-23, acesso em 2026-12-17)"
  - "FAQ: artigo 56892015642387 — Carga automática dos Tributos CBS e IBS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892015642387 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, multi-filial, compartilhamento, sx2]
---

# Compartilhamento das tabelas do Configurador entre filiais

## Pergunta

As regras e os perfis do Configurador podem ser compartilhados entre filiais? O que pode e o que não pode ser compartilhado?

## Resposta curta

Pode, mas a decisão é de implantação: o modo de compartilhamento deve ser definido antes de cadastrar e não deve ser alterado depois `[FAQ]`. Perfis só podem ser compartilhados se os cadastros que eles referenciam (SB1, SA1, SA2) também forem `[FAQ]`. A F2D (tributos calculados) deve ser exclusiva; a F2B (regra) pode ser compartilhada `[FAQ]`.

## Detalhes

### Regras gerais

- A estrutura de compartilhamento deve ser definida durante a implantação, conforme o levantamento feito `[FAQ]`.
- Alterar o compartilhamento depois da implantação não é recomendado, porque pode comprometer a confiabilidade da base `[FAQ]`.
- Tabela de movimento não pode ter compartilhamento maior que a tabela de cadastro com a qual se relaciona (relação 1:n) `[FAQ]`.
- Antes de compartilhar qualquer tabela do Configurador, analisar a base de dados `[FAQ]`.

### Perfis

- Para compartilhar perfis entre filiais, o artigo manda compartilhar as tabelas de perfil F20, F21, F22, F23, F24, F25, F26 e CIO e também os cadastros SB1, SA1 e SA2 `[FAQ]`.
- Caminho: SIGACFG > Base de Dados > Dicionário > Bases de Dados, na tabela desejada `[FAQ]`.
- Fazer backup das tabelas antes, para não perder os cadastros existentes `[FAQ]`.
- Havendo mais de um perfil, usar Outras Ações > Facilitadores para vincular os produtos aos perfis `[FAQ]`. Ver [[perfis-de-participante-e-de-produto-manutencao]].

### Regra e cálculo

| Tabela | Orientação |
|---|---|
| F2B (regra tributária) | Pode ser compartilhada, porque a mesma regra serve a várias filiais `[FAQ]` |
| F2D (tributos genéricos calculados) | Deve ser exclusiva, porque o vínculo é por documento fiscal, como na SFT `[FAQ]` |

### Tabelas das regras financeiras

- FK0 deve ter o mesmo nível de compartilhamento das tabelas da reestruturação da SE5 `[FAQ]`.
- FOI segue a SED, FOJ segue a SA1 e FOK segue a SA2; não usar nível superior ao do cadastro `[FAQ]`.
- As demais tabelas FO (exemplos: FOO, FOU, FOT, FOS) e a FKV seguem obrigatoriamente o compartilhamento da regra financeira (FKK) `[FAQ]`.

### Carga de IBS e CBS

- A carga automática de regras de IBS e CBS é feita na filial logada `[FAQ]`. Em tabelas exclusivas, isso significa repetir a carga por filial `[inferência]` — deduzido da frase do artigo.

### Para a planilha

- A coluna "filial" da aba "Jornada Unificada" só faz sentido linha a linha se F2B e as tabelas de regra forem exclusivas; com F2B compartilhada, a mesma linha vale para todas as filiais do compartilhamento `[inferência]` — deduzido do comportamento de `xFilial` em tabelas compartilhadas. O modo real precisa ser lido na SX2 do ambiente antes de gerar a carga.

## Quando não se aplica

- Foi localizado um terceiro artigo (56892074412563, "Compartilhamento de Tabelas de Perfis, Regras de Cálculo e Regra de Escrituração"), que segundo o resumo da busca informa que algumas tabelas estruturais não podem mudar de modo de compartilhamento; ele não foi lido em detalhe.
- Os artigos não dizem qual é o modo padrão de cada tabela na 12.1.2510.

## Fontes

- Central de Atendimento TOTVS, artigo 56891998895635 — "Como compartilhar as regras dos perfis entre filiais no FISA170?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891998895635 — atualizado em 2026-12-06, acesso em 2026-12-17. Versão anterior: artigo 56520982010643.
- Central de Atendimento TOTVS, artigo 56891783939091 — "Compartilhamento das tabelas do Configurador de Tributos" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891783939091 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56521355588883.
- Central de Atendimento TOTVS, artigo 56867698620179 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867698620179 — atualizado em 2026-11-23, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892015642387 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892015642387 — atualizado em 2026-12-09, acesso em 2026-12-17.

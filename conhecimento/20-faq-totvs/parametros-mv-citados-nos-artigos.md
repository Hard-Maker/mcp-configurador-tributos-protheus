---
titulo: Parâmetros MV_ citados nos artigos do Configurador de Tributos
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56862755059475 — Reforma Tributária - Nota Técnica 2025.002 - IBS - CBS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56862755059475 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56891833509523 — Campo Config Arred (F2B_RND) — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891833509523 (atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: artigo 56867212020115 — Como cadastrar o perfil de participante — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867212020115 (atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: artigo 56863441868307 — Sub Apuração junto com o configurador de tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863441868307 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56865038860307 — Alíquota de ISS por Município — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56865038860307 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56893277038355 — CBS/IBS Regular cClasstrib 200022 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893277038355 (atualizado em 2026-12-04, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, parametros, sx6]
---

# Parâmetros MV_ citados nos artigos do Configurador de Tributos

## Pergunta

Quais parâmetros (SX6) aparecem nos artigos da Central sobre o Configurador de Tributos e para que servem?

## Resposta curta

Os artigos citam dezesseis parâmetros. Os que interferem diretamente na parametrização são `MV_ESTADO` (UF da filial, presente em todos os exemplos), `MV_RNDSOBR` (arredondamento), `MV_FACAUTO` (inclusão automática em perfis), `MV_APUSEP` (sub-apuração), `MV_ISSXMUN` (ISS por município), `MV_PPDIFAL` (partilha do DIFAL) e `MV_CSTGXML` (CST de IBS e CBS levados ao XML) `[FAQ]`.

## Detalhes

### Cálculo e cadastros

| Parâmetro | Uso descrito no artigo | Artigo |
|---|---|---|
| `MV_ESTADO` | UF da filial; todos os exemplos partem dele para definir origem e destino `[FAQ]` | vários |
| `MV_RNDSOBR` | Com `F2B_RND`, define truncar por item, arredondar por item ou arredondar no total `[FAQ]`. Ver [[casas-decimais-e-arredondamento]]. | 56891833509523 |
| `MV_FACAUTO` | Com `.T.`, ao cadastrar cliente, fornecedor ou produto o sistema pergunta se o cadastro deve entrar em perfil existente `[FAQ]` | 56867212020115 |
| `MV_PPDIFAL` | Percentuais de partilha do DIFAL por ano; nos exemplos, 100/0 de 2019 em diante `[FAQ]`. Ver [[difal-e-fcp]]. | 56520947326355 |
| `MV_SUBTRIB` | Aparece preenchido no exemplo de GNRE de ICMS-ST (sigla da UF seguida de números) `[FAQ]`; o artigo não explica o conteúdo | 56857291983763 |
| `MV_ISSXMUN` | `.T.` para usar alíquota de ISS por município `[FAQ]`. Ver [[iss-e-aliquota-por-municipio]]. | 56865038860307 |
| `MV_APUSEP` | Números dos livros com apuração separada (exemplo: 1/2/3); indispensável para a sub-apuração `[FAQ]` | 56863441868307 |
| `MV_TIPIMP` | Tipos de título de imposto aceitos em `FKL_TIPO` na regra de título `[FAQ]`. Ver [[erros-e-mensagens-conhecidas]]. | 56863288763155 |
| `MV_EIC0064` | `.F.` no exemplo de importação híbrida `[FAQ]`; o artigo não explica o efeito | 56894078743059 |
| `MV_PRITDF` | Produto usado pelo GFE no cálculo, exibido no log `[FAQ]` | 56856666018835 |

### Reforma tributária e XML

| Parâmetro | Onde | Uso descrito |
|---|---|---|
| `MV_CSTGXML` | Protheus | Lista de CST de IBS e CBS; padrão 000/200/210/220/510/550/830; para incluir outro CST, acrescentar ao final com "/" `[FAQ]` |
| `MV_RTC55` | Protheus | Deve ser criado para atender a Nota Técnica 2025.002; o artigo remete ao TDN para o conteúdo `[FAQ]` |
| `MV_2500240` | Protheus | Data de início da obrigatoriedade, em produção, das novas regras de validação; padrão 03/08/2026 `[FAQ]` |
| `MV_250024D` | Protheus | Data de início das novas regras de devolução (referenciamento no grupo DFeReferenciado); padrão 01/09/2026 `[FAQ]` |
| `MV_NT25002` | TSS (tabela SPED000) | 10/11/2025; necessário para montar a tag `vItem` em produção facultativa antes de 05/01/2026 `[FAQ]` |
| `MV_RTC130` | TSS (tabela SPED000) | 01/01/2025 `[FAQ]` |

Detalhes em [[nfe-nota-tecnica-2025-002-pre-requisitos]].

### Para a ferramenta

- Antes de propor regras, ler `MV_ESTADO` de cada filial: os perfis de origem/destino dos exemplos são sempre montados a partir dele `[inferência]` — deduzido de todos os exemplos começarem por esse parâmetro.

## Quando não se aplica

- A lista cobre somente o que aparece nos artigos lidos; não é a relação oficial de parâmetros do Configurador.
- Tipo e conteúdo padrão só constam para `MV_APUSEP`, `MV_2500240`, `MV_250024D` e `MV_CSTGXML`; os demais precisam ser conferidos na SX6 ou no TDN.

## Fontes

- Central de Atendimento TOTVS, artigos 56862755059475, 56891833509523, 56867212020115, 56863441868307, 56865038860307, 56893277038355, 56520947326355, 56857291983763, 56863288763155, 56894078743059 e 56856666018835 — endereço padrão https://centraldeatendimento.totvs.com/hc/pt-br/articles/NUMERO — datas de atualização na tabela de artigos de [[_indice]], acesso em 2026-12-17.

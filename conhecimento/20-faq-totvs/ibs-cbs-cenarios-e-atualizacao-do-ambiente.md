---
titulo: IBS e CBS — cenários de uso (100% Configurador ou híbrido) e atualização do ambiente
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56892129878675 — Como configurar o cálculo do IBS e CBS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892129878675 (atualizado em 2026-11-23, acesso em 2026-12-17)"
  - "FAQ: artigo 56892858061203 — Reforma Tributária: como atualizar o ambiente para IBS e CBS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892858061203 (atualizado em 2026-11-23, acesso em 2026-12-17)"
  - "FAQ: artigo 56892036879251 — Reforma Tributária: por onde começar no Protheus — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892036879251 (atualizado em 2026-11-23, acesso em 2026-12-17)"
  - "FAQ: artigo 56892015642387 — Carga automática das regras de CBS e IBS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892015642387 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, reforma-tributaria, ibs, cbs, hibrido, atualizacao]
---

# IBS e CBS — cenários de uso (100% Configurador ou híbrido) e atualização do ambiente

## Pergunta

Para emitir nota com IBS e CBS no Protheus, é obrigatório migrar todos os tributos para o Configurador? O que precisa estar atualizado no ambiente?

## Resposta curta

Não é obrigatório migrar tudo. Há dois cenários: 100% Configurador, recomendado pela TOTVS, e híbrido, em que só IBS e CBS ficam no Configurador e os demais tributos continuam na TES `[FAQ]`. Em ambos, IBS e CBS só existem no Configurador `[FAQ]`. O ambiente precisa da expedição contínua aplicada, do dicionário atualizado (`UPDDISTR`) e da tabela de classificação tributária importada `[FAQ]`.

## Detalhes

### Os dois cenários

| Cenário | Como funciona |
|---|---|
| 100% Configurador | Todos os tributos da operação são calculados pelo FISA170; é o cenário recomendado `[FAQ]` |
| Híbrido | ICMS, IPI, PIS, COFINS e demais continuam pela TES e pelo legado; só IBS e CBS vão para o Configurador, depois de aplicada a expedição contínua `[FAQ]` |

- No híbrido, a base de IBS e CBS lê os valores calculados pelo legado por operandos `O:` (por exemplo, `O:VAL_ICMS`, `O:VAL_PS2`, `O:VAL_CF2`) `[FAQ]`.
- No 100% Configurador, a base referencia as regras de cálculo dos outros tributos por `VAL:` `[FAQ]`.
- Os exemplos de cada cenário estão em [[ibs-cbs-carga-automatica]] e [[ibs-cbs-base-de-calculo-e-aliquotas]]; o conflito entre os dois mundos está em [[configurador-e-legado-prioridade-e-conflito]].

### Atualização do ambiente

1. Aplicar a expedição contínua mais recente do módulo fiscal `[FAQ]`.
2. Colocar o arquivo `SDFBRA` na pasta `systemload` e executar o `UPDDISTR` `[FAQ]`.
3. Usar a rotina de cadastro de classificação tributária e importar a tabela publicada pela Sefaz `[FAQ]`. Ver [[cclasstrib-importacao-e-uso]].
4. Aplicar os pacotes da Nota Técnica 2025.002 para as tags do XML `[FAQ]`. Ver [[nfe-nota-tecnica-2025-002-pre-requisitos]].

- Ambiente sem a expedição contínua ou sem `UPDDISTR` causa o erro ARQVAZIO na carga automática `[FAQ]`. Ver [[erros-e-mensagens-conhecidas]].

### Onde a Central organiza o assunto

| Seção da Central | Identificador |
|---|---|
| Reforma Tributária | 33305945453079 `[FAQ]` |
| Escrita Fiscal - Configurador de Tributos | 26791332087191 `[FAQ]` |
| Financeiro - Configurador de Tributos | 30946086151959 `[FAQ]` |

### Para a ferramenta

- A ferramenta precisa saber o cenário do ambiente antes de sugerir fórmulas: a mesma base de IBS e CBS é escrita com `O:VAL_...` no híbrido e com `VAL:` mais código de regra no 100% Configurador `[inferência]` — deduzido das duas famílias de fórmula dos artigos.
- No híbrido, as linhas de ICMS, IPI, PIS e COFINS da planilha não viram regra de cálculo; servem só para conferência com o XML `[inferência]` — deduzido da definição do cenário.

## Quando não se aplica

- Os três artigos de 2026-11-23 são páginas de orientação geral com muitos links para o TDN (pageIds 525823851, 962623217, 835367539 e 945408020), que não foram lidos.
- Não foi localizado artigo sobre Imposto Seletivo (IS) no Configurador.
- Não foi localizado artigo sobre migração gradual, tributo a tributo, do legado para o Configurador além do aviso de que tributos dependentes devem estar todos do mesmo lado.

## Fontes

- Central de Atendimento TOTVS, artigo 56892129878675 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892129878675 — atualizado em 2026-11-23, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892858061203 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892858061203 — atualizado em 2026-11-23, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892036879251 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892036879251 — atualizado em 2026-11-23, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892015642387 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892015642387 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Os títulos dos artigos 56892858061203 e 56892036879251 estão resumidos no frontmatter; conferir o título exato pelo endereço.

---
titulo: FISA163 — Perfil tributário de origem e destino
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA163.PRW :: FISA163 (linha ~24)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA163.PRW :: MenuDef (linha ~51)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA163.PRW :: ModelDef (linha ~76)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA163.PRW :: ViewDef (linha ~134)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA163.PRW :: ExisteCarga (linha ~204)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA163.PRW :: FSA163CARG (linha ~229)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA163.PRW :: CriaUF_OD (linha ~268)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA163.PRW :: GrvCombUF (linha ~301)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA163.PRW :: FSA163GF21 (linha ~355)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: VldPerfil (linha ~318)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: x170Carga (linha ~943)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: QryTribGen (linha ~606)"
tags: [configurador-tributos, perfil, origem-destino, uf]
---

# FISA163 — Perfil tributário de origem e destino

## Para que serve

Cadastra os perfis de origem e destino usados pelo motor de cálculo do Configurador de Tributos. Um perfil é uma lista de pares "UF de origem + UF de destino". [código]

A regra tributária aponta para o perfil pelo campo `F2B_PEROD` (ver [[fisa160]]). [código]

## Como acessar

- Função `FISA163()`. Abre um browse de `F20` filtrado por filial corrente e `F20_TIPO == '01'`. Exige `F20` e `F21` no dicionário. [código]
- Na árvore do [[fisa170]], é o nó "Perfil de Origem e Destino" (identificador `024`). [código]
- Menu: Visualizar, Incluir, Alterar, Excluir e Copiar, todos pelo formulário MVC `VIEWDEF.FISA163`; e Facilitador, `FSA171WIZ("1","01")`, se a função existir no RPO (ver [[fisa171]]). [código]
- Dentro do formulário há o botão "Facilitador", `FSA171WIZ("2","01")`. [código]
- O modelo é publicado para REST com `PUBLISH MODEL REST NAME FISA163`. [código]

## Tabelas e campos

**`F20` — cabeçalho do perfil (comum aos quatro tipos)**

| Campo | Significado | Observação |
|---|---|---|
| `F20_FILIAL` | Filial | `xFilial("F20")` [código] |
| `F20_CODIGO` | Código do perfil | Só digitável na inclusão; máscara `@!` [código] |
| `F20_TIPO` | Tipo do perfil | Inicializado com `"01"` e oculto [código] |
| `F20_DESC` | Descrição | [código] |

O campo `F20_STATUS` fica fora do modelo desta rotina. [código]

**`F21` — pares de UF do perfil**

| Campo | Significado | Observação |
|---|---|---|
| `F21_FILIAL` | Filial | `xFilial("F21")` [código] |
| `F21_CODIGO` | Código do perfil | Relação com `F20_CODIGO`; oculto [código] |
| `F21_UFORI` | UF de origem | [código] |
| `F21_UFDEST` | UF de destino | [código] |
| `F21_TIPOPF` | Tipo do perfil | `"01"`, se o campo existir; oculto [código] |

## Regras e validações

- Código + tipo de perfil não se repete na filial (`VldPerfil`). [código]
- O par UF de origem + UF de destino não se repete dentro do perfil (`SetUniqueLine`). [código]
- O mesmo par pode estar em vários perfis: não há validação entre perfis no fonte. [inferência: a unicidade é declarada só dentro do perfil; a carga padrão repete pares entre perfis]
- Não existe valor `TODOS` para UF neste fonte. "Todas as UFs" é representado gravando todas as combinações, uma por linha. [código]
- Não existe marcação de exceção ("todas exceto"); ver [[excecoes-em-perfis]]. [código]
- No enquadramento, o motor exige uma linha de `F21` com exatamente a UF de origem e a UF de destino da operação; não há coringa. [código]
- Este fonte não contém verificação de uso do perfil em regras tributárias na exclusão. [código] Ver "A validar".

**Carga inicial (`FSA163CARG`)**

- É chamada por `x170Carga`, na abertura do [[fisa170]]. [código]
- Só roda se não existir nenhum perfil de tipo `01` na filial. [código]
- Lê as UFs da tabela genérica `12` do `SX5` e a UF da filial no parâmetro `MV_ESTADO`, e cria quatro perfis: [código]

| Código | Descrição | Pares gravados |
|---|---|---|
| `000001` | Operações Internas | UF da filial → UF da filial |
| `000002` | Todas as UFs | todas as combinações de UF × UF da tabela `12` |
| `000003` | Saídas Interestaduais | UF da filial → cada outra UF |
| `000004` | Entradas Interestaduais | cada outra UF → UF da filial |

**Gravação em lote (`FSA163GF21`)**

Função pública que recebe perfil, UF de origem e UF de destino e grava a linha em `F21` sem nenhuma verificação, nem de duplicidade nem de existência do perfil. [código]

## Valores de domínio

| Campo | Valor | Significado |
|---|---|---|
| `F20_TIPO` / `F21_TIPOPF` | `01` | Perfil de origem e destino [código] |
| `F21_UFORI`, `F21_UFDEST` | siglas de UF | A carga usa a tabela `12` do `SX5` [código] |

## Relação com a planilha modelo

Coluna **ORIGEM_DESTINO(UF)** da aba "Jornada Unificada" → código do perfil em `F20_CODIGO` (tipo `01`), informado na regra em `F2B_PEROD`. O prefixo numérico do valor da planilha ("000001 - …") é o próprio `F20_CODIGO`. [inferência: o formato de seis dígitos coincide com os códigos da carga]

| Valor na planilha | Como fica no ERP |
|---|---|
| "ORIGEM SP \| DESTINO SP" | Uma linha `F21_UFORI = SP`, `F21_UFDEST = SP`. Em filial com `MV_ESTADO = SP`, é o perfil padrão `000001`. [inferência: resultado da carga para essa UF] |
| "ORIGEM TODAS UFS (EXCETO SP) \| DESTINO SP" | Uma linha por UF de origem diferente de SP, todas com destino SP. Em filial de SP, é o perfil padrão `000004`. Não há operador "exceto". [inferência: resultado da carga para essa UF] |
| "ORIGEM SP \| DESTINO TODAS (EXCETO SP)" | Uma linha por UF de destino diferente de SP. Em filial de SP, é o perfil padrão `000003`. [inferência: resultado da carga] |
| Qualquer origem e destino | Perfil padrão `000002`. [código] |

Aba **"Regras por NCM"**, colunas "UF de origem" e "UF de destino" → linhas de `F21` do perfil ligado à regra. [inferência: são os únicos campos de UF nos perfis]

## Pontos de atenção

- Os perfis `000001`, `000003` e `000004` dependem da UF da filial no momento da carga. Em empresa com filiais em UFs diferentes, o mesmo código significa pares diferentes em cada filial, se a tabela não for compartilhada. [inferência: a carga usa `MV_ESTADO` e grava com `xFilial`]
- A carga não roda de novo se já houver qualquer perfil de tipo `01`. UF acrescentada depois à tabela `12` não entra nos perfis padrão. [código]
- A regra de CBS/IBS criada pela carga [[fisa160n]] usa o perfil `000002` fixo no fonte. [código]
- Os perfis padrão são editáveis; confira o conteúdo antes de reutilizar um código. [inferência: não há proteção para os códigos da carga]

## A validar

- Se a tabela `12` do `SX5` inclui `EX` (exterior) e, portanto, se os perfis padrão cobrem operações com o exterior.
- Validação de dicionário de `F21_UFORI` e `F21_UFDEST` (se aceitam valor fora da tabela de UFs).
- Se a exclusão de um perfil em uso por regra (`F2B_PEROD`) é bloqueada pela integridade referencial do dicionário; [[fisa164]] e [[fisa166]] citam esse bloqueio para os seus tipos.
- Modo de compartilhamento de `F20` e `F21` entre filiais.
- De onde o motor tira a UF de origem e a UF de destino de cada documento (entrada, saída, serviço) — ver notas do motor de cálculo.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Perfis/FISA163.PRW` — funções `FISA163`, `MenuDef`, `ModelDef`, `ViewDef`, `ExisteCarga`, `FSA163CARG`, `CriaUF_OD`, `GrvCombUF`, `FSA163GF21`, `AtuTpPF01`.
- `Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW` — função `VldPerfil` (linha ~318).
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW` — função `x170Carga` (linha ~943) e seleção do nó `024` (linha ~724).
- `Livros Fiscais/CONFXFIS.prw` — função `QryTribGen`, junção com `F21` (linha ~606).

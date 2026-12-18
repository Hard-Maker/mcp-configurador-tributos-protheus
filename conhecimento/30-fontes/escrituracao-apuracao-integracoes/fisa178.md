---
titulo: FISA178 — Cadastro de Mensagem
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISA178.PRW :: ModelDef (linha ~66)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISA178.PRW :: ValidModel (linha ~310)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISA178.PRW :: X178TPREG (linha ~562)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISA178.PRW :: Processar (linha ~939)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: MontaTree (linha ~425) e FSA170FUNC (linha ~762)"
tags: [configurador-tributos, mensagens, ajuste-de-lancamento]
---

# FISA178 — Cadastro de Mensagem

## Para que serve

Cadastra **textos com variáveis** (tabela `CJ8`). Cada mensagem tem um código e um texto livre no qual se inserem referências entre colchetes — por exemplo, a base ou o valor de um tributo — que o sistema troca pelo valor do documento na hora de gravar. `[código]`

Essas mensagens são usadas em dois lugares: `[código]`

- nas **regras de ajuste de lançamento** ([[fisa181]]), como descrição, complemento e observação do código de lançamento;
- nos **grupos de mensagens** ([[fisa320]]), que levam textos à NF-e e a outras obrigações.

## Como acessar

Árvore do [[fisa170]], pasta **Regra de Ajuste de Lançamento** → **Cadastro de Mensagem** (nó `045`). `[código]` Exige a tabela `CJ8`. O modelo é publicado como recurso REST (`FISA178`). `[código]`

A tela tem o cabeçalho (código), um painel "Campos de Filtro" que ajuda a escolher a referência a inserir, botões para montar o texto e o painel "Composição da Mensagem". `[código]`

## Tabelas e campos

**`CJ8`** `[código]`

| Campo | Título na tela | Observação |
|---|---|---|
| `CJ8_CODREF` | (código da mensagem) | Chave; só editável na inclusão |
| `CJ8_ID` | (oculto) | Identificador gerado automaticamente na inclusão |
| `CJ8_MENSG` | Composição da Mensagem | Texto com as referências |
| `CJ8_TPREGR` | Tipo da Regra | Filtro de apoio; ver domínio |
| `CJ8_TRIFIL` | Regra a ser consultada | Filtro de apoio; opções dependem do tipo |
| `CJ8_REGRA` | Tributo para a consulta | Filtro de apoio; tributo do legado |
| `CJ8_TBCONF` | Tributo Genérico | Filtro de apoio; tributo do Configurador |
| `CJ8_CONSUL` | Valor a ser adicionado na fórmula | Referência escolhida para inserir no texto |

Os campos de filtro só servem para montar o texto; o que vale na decodificação é o conteúdo de `CJ8_MENSG`. `[inferência]` — a conversão ([[fisxdescr]]) lê apenas o texto.

## Regras e validações

- Código não pode repetir, não aceita `* / - + ( )` nem espaço. `[código]`
- O texto da mensagem é obrigatório. `[código]`
- **Exclusão bloqueada** se o identificador da mensagem for encontrado em lançamento gravado (`CDA`, índice 3, ou `CDV`, índice 4): "Esta regra já foi utilizada na gravação dos tributos genéricos e não poderá ser excluída!". `[código]`
- **Validação do texto** (botão da tela): cada palavra no formato `[PREFIXO:SUFIXO]` é conferida. Vale se o par existir na lista de referências do legado, ou se o prefixo for o código de uma regra de cálculo vigente e o sufixo for um atributo de tributo do Configurador. As referências não reconhecidas são listadas ao usuário. `[código]`
- Habilitação dos filtros: "Tributo Genérico" só nos tipos `2` e `5`; "Tributo para a consulta" só no tipo `1` com esfera escolhida. `[código]`

## Valores de domínio

**`CJ8_TPREGR` — Tipo da Regra** `[código]`

| Valor | Rótulo | Opções de "Regra a ser consultada" (`CJ8_TRIFIL`) |
|---|---|---|
| `1` | Tributos | `1` Federal, `2` Estadual, `3` Municipal |
| `2` | Tributos Genéricos por Item | (sem opção; usa "Tributo Genérico") |
| `3` | Dados da Nota | `4` Cabeçalho da Nota, `5` Dados dos Itens |
| `4` | Cadastro | `6` Cadastro de Produto, `7` Dados Participante da Nota, `8` Cadastro de Natureza |
| `5` | Tributos Genéricos por Nota | (sem opção; usa "Tributo Genérico") |

A lista de tributos do legado por esfera (`CJ8_REGRA`) está no fonte: 18 federais (FUNRURAL, SENAR, AFRMM, SEST, PIS, COFINS, II, IRRF, INSS, IPI, CIDE, CPRB, CSLL, retenções e ST de PIS/COFINS, Zona Franca), 25 estaduais (fundos estaduais, ICMS, ICMS-ST, DIFAL, antecipação, FECP, créditos presumidos, frete, estorno) e 2 municipais (FUMIPQ, ISS). `[código]`

Sintaxe e lista de referências: [[identificadores-de-mensagem]] e [[fisxdescr]].

## Relação com a planilha modelo

| Coluna da planilha | Relação |
|---|---|
| (sem coluna direta) | Textos legais vinculados a uma linha da planilha (fundamento de isenção, de diferimento, de benefício) são cadastrados aqui e amarrados à regra pelo código de lançamento ([[fisa181]]) ou pelo grupo de mensagens ([[fisa320]]). `[inferência]` — é o único cadastro de texto do recorte; a planilha citada não tem coluna de mensagem. |

## Pontos de atenção

- A referência de tributo do Configurador usa como prefixo o **código da regra de cálculo**; se a regra for renomeada ou trocada, o texto deixa de ser convertido e a referência sai literal no documento. `[inferência]` — a conversão localiza o tributo do item pela sigla; quando não acha, não substitui ([[fisxdescr]]).
- As referências precisam estar separadas por espaço ou quebra de linha: o texto é quebrado em palavras por esses separadores. `[código]`

## A validar

- Rótulo e tamanho de `CJ8_CODREF` e opções exatas dos combos no dicionário.
- Índice 7 de `F2B`, usado para validar o prefixo (presume-se código da regra + indicador de versão vigente).
- Comportamento de referência seguida de pontuação colada.
- Qual chave as regras de ajuste guardam nos campos de mensagem (`CJA_CODMSG`, `CJA_CODCPL`, `CJA_TXTDSC`): as buscas usam o índice 1 de `CJ8`, enquanto a duplicidade de código é testada no índice 2; presume-se que o índice 1 seja o identificador.
- Eficácia do bloqueio de exclusão em `CDV`: outro fonte (`nfesefaz.prw`) descreve o índice 4 de `CDV` como iniciado por tipo de movimento e espécie, o que não combina com uma busca pelo identificador da mensagem.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISA178.PRW` — `FISA178` (linha ~26), `ModelDef` (linha ~66), `ViewDef` (linha ~111), `VldCod` (linha ~212), `EditRegra` (linha ~248), `EditConsul` (linha ~262), `EditTbConf` (linha ~285), `ValidModel` (linha ~310), `X178TPREG` (linha ~562), `X178TRIFIL` (linha ~577), `X178REGRA` (linha ~639), `X178CONSUL` (linha ~731), `xForCheck` (linha ~906), `Processar` (linha ~939).
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW` — `MontaTree` (linha ~425), `FSA170FUNC` (linha ~762).

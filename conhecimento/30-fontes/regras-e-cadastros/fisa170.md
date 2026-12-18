---
titulo: FISA170 — Configurador de Tributos (painel, árvore de rotinas e carga inicial)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: FISA170 (linha ~24)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: x174Rotinas (linha ~217)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: MontaTree (linha ~362)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: FBrowseMon (linha ~535)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: FSA170FUNC (linha ~614)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: x170Carga (linha ~943)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: GetVerRls (linha ~1120)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: HasCustEst (linha ~1138)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: FSA170Sanit (linha ~1231)"
tags: [configurador-tributos, fisa170, arvore-de-rotinas, carga-inicial, dicionario]
---

# FISA170 — Configurador de Tributos (painel, árvore de rotinas e carga inicial)

## Para que serve

- É a tela de entrada do Configurador de Tributos: monta uma árvore à esquerda e, ao clicar em um nó, abre à direita o browse da rotina correspondente. `[código]`
- Não mantém tabela própria: cada nó chama outra rotina (FISA160, FISA161, FISA168, FINA024*, etc.). `[código]`
- Ao ser aberta, executa a carga inicial e as atualizações de base (`x170Carga`) antes de exibir a tela. `[código]`

## Como acessar

- Função `FISA170()`. O caminho de menu do módulo não está no fonte. `[código]`
- A rotina também publica um modelo REST com o nome `FISA170`. `[código]`
- Há um botão "Relação de Rotinas" (`x174Rotinas`) que lista os fontes do Configurador e suas descrições. `[código]`

### Árvore montada em `MontaTree`

A árvore tem duas raízes: "Regras Fiscais" (000) e "Regras Financeiras" (200). Dentro de "Regras Fiscais" os nós ficam agrupados em Cadastros (001 a 013), Perfis (021 a 024), Regras de Cálculo (041 a 044), Regra de Ajuste de Lançamento (045 e 046), Regra de IPM (047), Mensagens (048 a 050), Apuração (061 a 064) e Relatórios (081 a 083). Nós condicionais dependem de três sinalizadores: `lOnda2` (tabela `CIN` existe e função `FisExecNPI` compilada), `lIpm` (tabela `CKD` existe e função `FISA322` compilada) e `lVersao` (retorno de `GetVerRls`). `[código]`

| Nó | Texto na árvore | Rotina chamada | Tabela do browse | Filtro do browse | Condição |
|----|-----------------|----------------|------------------|------------------|----------|
| 001 | Tributo | [[fisa168]] | `F2E` | — | sempre |
| 002 | Unidade Ref. Fiscal | [[fisa167]] | `F29` | — | sempre |
| 003 | Regra de Tabela Progressiva | [[fisa160a]] | `CIQ` | — | `lOnda2` |
| 004 | Regras por NCM | [[fisa160b]] | `CIS` | — | `lOnda2` |
| 005 | Dependentes | [[fisa160c]] | `CIV` | `CIV_ALTERA == '2'` | `lOnda2` |
| 006 | ISS | [[fisa160d]] | `CIX` | — | `lOnda2` |
| 007 | CST | [[fisa160i]] | `CJ0` (índice 2) | — | `lOnda2` |
| 008 | Guia de Escrituração | [[fisa160l]] | `CJ4` | — | `lOnda2` |
| 009 | Código da Receita | [[fisa160m]] | `CJ5` | — | `lOnda2` |
| 010 | Indicadores Econômicos FCA | [[fisa121]] | `F0R` | — | sempre |
| 011 | Tabela cClassTrib-IBS/CBS | [[taxclassification]] | `CKB` | — | sempre |
| 012 | Tabela Código Crédito Presumido IBS/CBS | [[presumedcredit]] | `CJN` | — | sempre |
| 013 | Tabela Códigos Indicadores de Operação | [[taxindop]] | `CI1` | — | função do cadastro compilada |
| 021 | Perfil de Produto | [[fisa166]] | `F20` | `F20_TIPO == '04'` | sempre |
| 022 | Perfil de Operação | [[fisa165]] | `F20` | `F20_TIPO == '03'` | sempre |
| 023 | Perfil de Participante | [[fisa164]] | `F20` | `F20_TIPO == '02'` | sempre |
| 024 | Perfil de Origem/Destino | [[fisa163]] | `F20` | `F20_TIPO == '01'` | sempre |
| 041 | Regra de Base de Cálculo | [[fisa161]] | `F27` | `F27_ALTERA == '2'` | sempre |
| 042 | Regra de Alíquota | [[fisa162]] | `F28` | `F28_ALTERA == '2'` | sempre |
| 043 | Regra de Escrituração | [[fisa160j]] | `CJ2` | `CJ2_ALTERA == '2'` | `lOnda2` |
| 044 | Regra de Cálculo - Documentos Fiscais | [[fisa160]] | `F2B` | `F2B_ALTERA == '2'` ou vazio | sempre |
| 045 | Cadastro de Mensagem | [[fisa178]] | `CJ8` | — | `lVersao` |
| 046 | Regra de Ajuste de Lançamento | [[fisa181]] | `CJ9` (+ `CJA`) | — | `lVersao` |
| 047 | Cadastro de Regra de IPM | [[fisa322]] | `CKD` | — | `lIpm` |
| 048 | Identificadores de Mensagens | cadastro TLPP `messageIdentifier` | `CK6` | — | sempre |
| 049 | Grupos de Mensagens | cadastro TLPP `messageGroup` | `CK7` (+ `CK8`, `CK9`) | `CK7_ALTERA == '2'` | sempre |
| 050 | Mensagens Decodificadas | cadastro TLPP `decodedMessage` | `CKA` (+ `CJL`) | — | sempre |
| 061 | Regra de Título da Apuração | [[fisa176]] | `F2N` | — | sempre |
| 062 | Regra de Apuração | [[fisa169]] | `F2G` | — | sempre |
| 063 | Apuração dos Tributos Genéricos | [[fisa173]] | `F2H` | — | sempre |
| 064 | Apuração de IPM | [[fisa325]] | `CKG` | — | `lIpm` |
| 081 a 083 | Relatórios dos tributos genéricos | [[fisr160]], [[fisr160a]], [[fisr181]] | — | — | sempre |
| 201 | Regra de Título | [[fina024tit]] | `FKL` | — | sempre |
| 202 | Regra de Dedução | [[fina024ded]] | `FKV` | — | sempre |
| 203 | Regra de Tabelas Progressivas | [[fina024tpr]] | `FKS` | — | sempre |
| 204 | Regra de Cálculo - Títulos Financeiros | [[fina024cal]] | `FKN` | — | sempre |
| 205 | Regra de Vencimento | [[fina024vct]] | `FKP` | — | sempre |
| 206 | Regra de Retenção | [[fina024ret]] | `FKO` | — | sempre |
| 207 | Regra de Cumulatividade | [[fina024cum]] | `FKT` | — | sempre |
| 208 | Regra de Valores Acessórios | [[fina024va]] | `FKU` | — | sempre |
| 209 | Regra Financeira | [[fina024rfi]] | `FKK` | — | sempre |
| 300 e 301 | Grupo de regras de custo, montado por `FISA170EST` | cadastro de regra de custo do módulo de estoque (`MATA041Inf`) | — | — | `HasCustEst()` |

Toda a tabela acima vem de `MontaTree` (textos e condições) e de `FSA170FUNC` (rotina, alias, filtro e índice de cada nó). `[código]`

## Tabelas e campos

- A rotina exige a tabela `F20` no dicionário; sem ela exibe o alerta de dicionário desatualizado e não abre. `[código]`
- Na entrada, abre as tabelas `F20` a `F2N` (`F20`, `F21`, `F22`, `F23`, `F24`, `F25`, `F26`, `F27`, `F28`, `F29`, `F2A`, `F2B`, `F2C`, `F2E`, `F2F`, `F2G`, `F2H`, `F2I`, `F2J`, `F2K`, `F2L`, `F2M`, `F2N`) e, se existirem no dicionário, `CIQ`/`CIR`, `CIS`/`CIT`/`CIU`/`CIZ`, `CIV`, `CIX`/`CIY`, `CJ0`/`CJ1`, `CJ2`, `CJ4`, `CJ5`/`CJ6`/`CJ7`, `F0R`, `CJ8` e `CK6` a `CKA`. `[código]`
- Se o alias de um nó não existir no dicionário, o clique no nó mostra a mensagem "Dicionário desatualizado..." (`HelpDic`) e o browse não abre. `[código]`

## Regras e validações

### Carga inicial (`x170Carga`)

Roda a cada entrada na rotina, dentro de uma única transação, nesta ordem: `[código]`

1. `FSA163CARG` — carga dos perfis de origem e destino (ver [[fisa163]]).
2. `FSA168F2C` — carga e atualização dos IDs TOTVS dos tributos na `F2C` (ver [[fisa168]]).
3. `FSA168F2E` — carga dos tributos de fábrica na `F2E` (ver [[fisa168]]).
4. `FSA165CARG` — carga dos perfis de operação (ver [[fisa165]]).
5. `FSA169CARG` — carga das regras de apuração (ver [[fisa169]]).
6. Somente se a tabela `CIN` existir, a função `xFisFormul` estiver compilada e a `F2B` tiver os campos `F2B_ALTERA`, `F2B_DTALT` e `F2B_HRALT`: carga dos operandos primários (`FORMCARG`), das fórmulas de URF (`FSA167F29`), das regras de base (`FSA161F27`), das regras de alíquota (`FSA162F28`) e das regras de cálculo (`FSA160F2B`).
7. Se o campo `CIN_FNPI_M` existir (release 12.1.2410 em diante): recarga das fórmulas em `FSA160CIN` e `FS160CIN`.
8. Se o campo `F2B_STATUS` existir: `AtuF2BStatus` grava "2" em toda regra com status em branco (ver [[status-e-aprovacao-de-regras]]).
9. Se existirem `CJ0` e `CJ1`: carga dos CST em `FSA160ICJ0` (ver [[fisa160i]]).
10. `AtuTpPF01` a `AtuTpPF04` — acerto do tipo de perfil nas tabelas de perfis.
11. Criação dos identificadores de mensagens, se a classe correspondente existir.
12. Se existir `CK2`: carga dos dados adicionais (`ChargeCk2`).
13. Se `AltF3CodISS()` for verdadeiro: `AjustCIY` (ver [[fisa160d]]).
14. `FSA170Sanit` — saneamento.

### Saneamento (`FSA170Sanit`)

- Na 12.1.2510 a função só chama `SanitizaF22()`, quando compilada, para sanear a tabela de perfil de participante (ver [[fisa164]]). Nenhuma outra tabela é saneada por ela. `[código]`

### Liberação por release (`GetVerRls`)

- Retorna verdadeiro quando o release do repositório é exatamente "12.1.033" ou maior ou igual a "12.1.2210". `[código]`
- Só controla a exibição do grupo "Regra de Ajuste de Lançamento" (nós 045 e 046). `[código]`

### Dependências de dicionário e de fontes

- `lOnda2` falso (sem `CIN` ou sem `FisExecNPI`) esconde os nós 003 a 009 e 043, ou seja, tabela progressiva, regras por NCM, dependentes, ISS, CST, guia, código da receita e regra de escrituração. `[código]`
- O nó 013 (indicadores de operação) só aparece se a função do cadastro TLPP estiver compilada. `[código]`
- O nó 301 só aparece quando `HasCustEst()` encontra regras de custo no módulo de estoque. `[código]`

## Valores de domínio

Legendas de browse definidas em `FBrowseMon`: `[código]`

| Campo | Valor | Legenda |
|-------|-------|---------|
| `F2B_STATUS` | `1` | Regra em teste |
| `F2B_STATUS` | `2` ou vazio | Regra aprovada |
| `FKK_ATIVO` | `1` | Regra ativa |
| `FKK_ATIVO` | `2` | Regra inativa |
| `F20_STATUS` (perfis de participante e de produto) | vazio ou `1` | Manual |
| `F20_STATUS` | `2` | Automatizado |
| `F20_STATUS` | `3` | Manual (em conformidade com o filtro) |
| `F20_STATUS` | `4` | Manual (fora de conformidade com o filtro) |
| `F2H_STATUS` | `1` | Saldo Devedor - Não Gerou Título |
| `F2H_STATUS` | `2` | Saldo Devedor - Título Gerado |
| `F2H_STATUS` | `3` | Saldo Credor |
| `F2H_STATUS` | `4` | Sem Saldos |
| `F2H_STATUS` | `5` | Contabilizado |

## Relação com a planilha modelo

- Cada linha da aba "Jornada Unificada" corresponde a uma regra do nó 044 ([[fisa160]]), que por sua vez aponta para cadastros dos nós 001, 021 a 024, 041 a 043, 062 e 209. `[inferência]` — deduzido dos vínculos gravados na `F2B` descritos em [[anatomia-da-regra-tributaria]].
- A aba "Regras por NCM" corresponde ao nó 004 ([[fisa160b]]). `[inferência]` — deduzido da correspondência de colunas com os campos da `CIU`.
- O mapa coluna a coluna está em [[_indice]].

## Pontos de atenção

- A carga roda toda vez que a rotina é aberta e pode alterar dados: atualiza a descrição dos tributos de fábrica, preenche status em branco e completa tabelas de CST. `[código]`
- O filtro do nó 044 esconde as versões históricas (`F2B_ALTERA == '1'`); elas só aparecem no botão "Histórico de Alterações" (ver [[fisa160h]]). `[código]`
- Os nós 201 a 209 pertencem ao módulo financeiro (fontes FINA024*), fora da pasta do Configurador de Tributos. `[código]`

## A validar

- Caminho de menu no SIGAFIS para chegar ao FISA170.
- O que `SanitizaF22` altera na base (fonte fora deste escopo).
- Conteúdo da carga `FORMCARG` (operandos primários), descrito em [[fiscompfor]].

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: FISA170 (linha ~24)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: x174Rotinas (linha ~217)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: MontaTree (linha ~362)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: FBrowseMon (linha ~535)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: FSA170FUNC (linha ~614)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: x170Carga (linha ~943)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: GetVerRls (linha ~1120)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: HasCustEst (linha ~1138)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: FSA170Sanit (linha ~1231)

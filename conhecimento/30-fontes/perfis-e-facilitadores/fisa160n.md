---
titulo: FISA160N — Carga automática de cadastros (TaxConfiguratorLoader)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: FISA160N (linha ~26)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: TaxConfiguratorLoader (linha ~80)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: executeLoads (linha ~184)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: loadParticipants (linha ~211)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: loadProducts (linha ~267)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: saveParticipant (linha ~388)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: saveProduct (linha ~445)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: saveBase (linha ~503)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: saveRate (linha ~579)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: saveRule (linha ~658)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: buildParticipants (linha ~769)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: buildProducts (linha ~789)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: buildBases (linha ~808)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: buildRates (linha ~829)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: buildRules (linha ~850)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: getPerfilCode (linha ~898)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: incrementCode (linha ~1059)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: generateMD5 (linha ~1083)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: getRuleKey (linha ~1106)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: MenuDef (linha ~101)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: GetChvMd5 (linha ~2672)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: QryTribGen (linha ~658)"
tags: [configurador-tributos, carga, cbs, ibs, reforma-tributaria, regra-tributaria, md5]
---

# FISA160N — Carga automática de cadastros (TaxConfiguratorLoader)

## Para que serve

Cria de uma vez, sem digitação, um conjunto fixo de cadastros do Configurador de Tributos: um perfil de participante, um perfil de produto, uma base de cálculo, duas alíquotas e duas regras tributárias (CBS e IBS) com vigência no ano de 2026. [código]

O conteúdo da carga está escrito no próprio fonte. A rotina não lê arquivo nem planilha. [código]

Serve também de referência de como o padrão grava uma regra completa por programa: pelos modelos MVC dos cadastros, na ordem perfis → base → alíquota → regra. [código]

## Como acessar

- Opção "Carga Regras de Cálculo CBS/IBS" no menu do cadastro de regras ([[fisa160]]), que chama `FISA160N` com a filial corrente. [código]
- Função `FISA160N(cFilialLogada, lAutomato)`. [código]
- Em modo interativo: [código]
  1. Pede confirmação informando que as regras de CBS e IBS de 2026 serão incluídas para a filial.
  2. Executa a carga e mostra a lista dos cadastros criados.
  3. Se nada foi criado, informa que as cargas já existiam e pergunta se deve incluir as regras de novo com outro código; se sim, repete a carga em modo forçado.
- Com `lAutomato` verdadeiro, executa a carga sem perguntas. [código]
- Se o módulo corrente for o GFE e existir a função `GFEXFBMCI`, ela é chamada ao final com a mensagem de resultado. [código]
- A carga só faz algo se existir a tabela `CIN` e a função `FisExecNPI`; sem isso `executeLoads` retorna sem gravar nada. [código]

## Tabelas e campos

A carga grava pelos modelos MVC dos cadastros; as tabelas são as de cada rotina. [código]

| O que cria | Modelo usado | Tabelas | Campos preenchidos |
|---|---|---|---|
| Perfil de participante | [[fisa164]] | `F20`, `F22` | `F20_CODIGO`, `F20_DESC`, `F20_TIPO`; `F22_TPPART`, `F22_CLIFOR`, `F22_LOJA`, `F22_CODIGO` |
| Perfil de produto | [[fisa166]] | `F20`, `F24` | `F20_CODIGO`, `F20_DESC`, `F20_TIPO`; `F24_CDPROD`, `F24_CODIGO` |
| Base de cálculo | [[fisa161]] | `F27` e fórmula em `CIN` | `F27_CODIGO`, `F27_DESC`, `F27_VALORI`; `F27_REDBAS` e `F27_TPRED` se houver redução; fórmula pela função `Fsa161Form` |
| Alíquota | [[fisa162]] | `F28` e fórmula em `CIN` | `F28_CODIGO`, `F28_DESC`, `F28_VALORI`, `F28_TPALIQ`, `F28_ALIQ`; ou fórmula pela função `Fsa162Form` |
| Regra tributária | [[fisa160]] | `F2B` | `F2B_REGRA`, `F2B_DESC`, `F2B_TRIB`, `F2B_VIGINI`, `F2B_VIGFIM`, `F2B_RBASE`, `F2B_RALIQ`, `F2B_CODESC`, `F2B_PEROD`, `F2B_PERFPA`, `F2B_PERFOP`, `F2B_PERFPR`, `F2B_TRBMAJ` (se informado), `F2B_STATUS` (se o campo existir) |

A regra financeira (`F2B_RFIN`) e a regra de apuração (`F2B_RAPUR`) não são preenchidas pela carga. [código]

## Regras e validações

**Ordem de execução**: perfis de participante, perfis de produto, bases, alíquotas e, por fim, regras. Os códigos gerados nas primeiras etapas alimentam as regras. [código]

**Verificação de existência antes de criar**

| Cadastro | Como a carga decide que já existe |
|---|---|
| Perfil de participante | Procura em `F22` as linhas `TODOS` de fornecedor e de cliente; só reaproveita se o código do perfil encontrado contiver `TPP`. Se faltar qualquer uma, cria perfil novo. [código] |
| Perfil de produto | Procura em `F24` a linha `TODOS`; só reaproveita se o código do perfil contiver `TPP`. [código] |
| Base de cálculo | Calcula a chave MD5 da fórmula e procura em `F27`. [código] |
| Alíquota | Calcula a chave MD5 de tipo de alíquota + fórmula e procura em `F28`. [código] |
| Regra | Calcula a chave MD5 do conteúdo da regra e procura em `F2B`. [código] |

Se o cadastro já existe, a carga usa o código existente e não grava. No modo forçado, só as regras são gravadas de novo, com código novo; perfis, base e alíquotas continuam sendo reaproveitados. [código]

**Chave MD5 da regra**

- A chave é o texto fixo `CONFITRIB-` seguido do MD5 da concatenação destes campos da regra: `F2B_TRIB`, `F2B_RBASE`, `F2B_RALIQ`, `F2B_PEROD`, `F2B_PERFPA`, `F2B_PERFOP`, `F2B_PERFPR`, `F2B_RFIN`, `F2B_RAPUR`, `F2B_RND`, `F2B_RBASES`, `F2B_TRBMAJ`, `F2B_DEDDEP`, `F2B_DEDPRO`, `F2B_CODESC`, `F2B_MAXMIN`, `F2B_RGGUIA`, `F2B_VLRMAX`, `F2B_VLRMIN`, `F2B_OPRMIN`, `F2B_OPRMAX`. [código]
- O cadastro de regras calcula a mesma chave, com os mesmos campos, ao gravar qualquer regra, e a guarda em `F2B_CHVMD5` (função `GetChvMd5` de `FISA160.PRW`). Quando a gravação vem da integração de classificação tributária, o prefixo é `CLASSTRIB-`. [código]
- Para que serve: reconhecer uma regra pelo conteúdo, e não pelo código. A carga usa a chave para não criar duas vezes uma regra idêntica. [código]
- A busca acrescenta `2` à chave. [código] Esse `2` corresponde ao indicador de registro vigente (`_ALTERA = '2'`) usado no versionamento dos cadastros. [inferência: o motor filtra a versão vigente com `F27_ALTERA = '2'` e a busca usa um índice que termina nesse valor]
- Vigência, descrição, código e status não entram na chave. Duas regras iguais em tudo, com vigências diferentes, têm a mesma chave. [código]
- Para base e alíquota, a fórmula é normalizada pela função `xFisSYard` antes do MD5. [código]

**Códigos gerados**

- Prefixos: `TPP` para perfil de participante e também para perfil de produto, `TB` para base, `TA` para alíquota, `TR` para regra. [código]
- O novo código é o prefixo seguido do sufixo do maior código existente com aquele prefixo, somado de um. [código]

**Gravação**

- Cada cadastro é gravado com `VldData` e `CommitData` do modelo MVC correspondente; portanto valem as validações de cada cadastro. [código]
- Se a validação falhar, a carga não mostra o erro: o cadastro apenas não aparece na lista de resultados. [código]
- Descrição da regra, quando não informada: "tributo - PROD perfil - PART perfil - OPER perfil - ORIG-DEST perfil". [código]

## Valores de domínio

**Conteúdo fixo da carga**

| Cadastro | Conteúdo |
|---|---|
| Perfil de participante | Descrição "Perfil de Participantes: TODOS Clientes TODOS Fornecedores"; linhas fornecedor `TODOS` e cliente `TODOS` [código] |
| Perfil de produto | Descrição "Perfil de Produtos: TODOS"; linha `TODOS` [código] |
| Base de cálculo | Descrição "Base de calculo: CBS FED/IBS EST"; `F27_VALORI = 11` (fórmula) [código] |
| Alíquota 1 | "Alíquota 0.9%"; `F28_VALORI = 04`; 0,9; `F28_TPALIQ = 1` (percentual) [código] |
| Alíquota 2 | "Alíquota 0.1%"; `F28_VALORI = 04`; 0,1; `F28_TPALIQ = 1` [código] |
| Regra CBS | Tributo `CBSFED`; alíquota 1; base acima; perfis criados acima; perfil de operação `000051`; perfil de origem e destino `000002`; vigência 01/01/2026 a 31/12/2026; `F2B_STATUS = 1` [código] |
| Regra IBS | Tributo `IBSEST`; alíquota 2; demais dados iguais aos da regra CBS [código] |

Fórmula da base de cálculo gravada pela carga: [código]

```
( O:VAL_MERCADORIA + O:FRETE + O:SEGURO + O:DESPESAS + O:VAL_II )
- ( O:DESCONTO + O:VAL_PS2 + O:VAL_CF2 + O:VAL_ICM_TRIBUTADO + O:VAL_DIFAL
    + O:VAL_FECP + O:VAL_FCPDIF + O:VAL_ISS_TRIBUTADO + O:VAL_IPI_TRIBUTADO )
```

Os perfis `000051` ("TODOS OS CFOPs") e `000002` ("Todas as UFs") são os das cargas padrão descritas em [[fisa165]] e [[fisa163]]. [código]

## Relação com a planilha modelo

A carga não lê a planilha. O que ela mostra é a correspondência entre as colunas de uma linha da aba "Jornada Unificada" e os parâmetros de gravação de uma regra (`saveRule`): [código]

| Coluna da planilha | Parâmetro de `saveRule` | Campo |
|---|---|---|
| Regra | `cCodRegra`, `cDesc` | `F2B_REGRA`, `F2B_DESC` |
| Tributo | `cTributo` | `F2B_TRIB` |
| Regra de cálculo (base) | `cCodBase` | `F2B_RBASE` |
| Regra de cálculo (alíquota) | `cCodAliquota` | `F2B_RALIQ` |
| Escrituração | `cCodEscrituracao` | `F2B_CODESC` |
| PRODUTO | `cPerfilProduto` | `F2B_PERFPR` |
| PARTICIPANTE | `cPerfilParticipantes` | `F2B_PERFPA` |
| OPERACAO | `cPerfilOperacao` | `F2B_PERFOP` |
| ORIGEM_DESTINO(UF) | `cPerfilOrigemDestino` | `F2B_PEROD` |
| Status | `cStatus` | `F2B_STATUS` |
| Regra financeira | não há parâmetro | `F2B_RFIN` não é gravado pela carga |

Os métodos `saveParticipant`, `saveProduct`, `saveBase`, `saveRate` e `saveRule` são públicos na classe. [código] Uma carga própria a partir da planilha poderia seguir o mesmo caminho, pelos modelos MVC. [inferência: o padrão grava assim e os modelos são os mesmos da tela] Ver [[da-planilha-ao-cadastro]].

## Pontos de atenção

- Os perfis `000051` e `000002` estão fixos no fonte. Se as cargas padrão de [[fisa165]] e [[fisa163]] não rodaram na filial, ou se esses perfis foram alterados, as regras de CBS e IBS ficam com perfil errado ou deixam de ser gravadas. [inferência: a carga não confere a existência nem o conteúdo desses perfis]
- A vigência é fixa em 2026 e as alíquotas são as de teste de 2026 (0,9% e 0,1%). [código]
- **As regras nascem com `F2B_STATUS` = `1`, que o motor não calcula em produção.** A consulta de enquadramento descarta regras com status `1`, a não ser quando é chamada para executar regras de teste; o comentário do fonte diz que, fora do teste, só vêm os tributos em produção. [código] Depois da carga é preciso aprovar as regras `CBSFED` e `IBSEST` para que calculem nos documentos; ver [[status-e-aprovacao-de-regras]]. [inferência: a carga grava `1` e o filtro do motor é `F2B_STATUS <> '1'`]
- Sem a tabela `CIN` ou a função `FisExecNPI`, o modo interativo cai na mensagem de que as cargas já foram incluídas, embora nada tenha sido gravado. [inferência: `executeLoads` não faz nada e a mensagem de sucesso fica vazia, que é a condição dessa mensagem]
- Em `getPerfilCode`, a consulta do maior código tem os filtros na ordem tipo de perfil e depois marca de exclusão, mas os valores são passados na ordem inversa (espaço e depois o tipo). [código] Com isso a consulta tende a não achar registro e o código gerado tende a ser sempre o primeiro da série. [inferência: os filtros ficam `F20_TIPO = ' '` e `D_E_L_E_T_ = '02'` ou `'04'`]
- O mesmo prefixo `TPP` é usado para perfil de participante e de produto; como a chave de `F20` inclui o tipo, o mesmo código pode existir nos dois tipos. [inferência: `VldPerfil` valida código + tipo]
- A procura do perfil de participante usa a chave `TODOS` com um espaço no final, o que pressupõe campo `F22_CLIFOR` de seis posições. [inferência: o texto fixo tem seis caracteres]
- O perfil de produto criado recebe todas as origens da tabela `S0`, porque o modelo de [[fisa166]] as sugere na inclusão e a carga não as altera. [inferência: comentário de `A166Copia` diz que `CargaOrigem` insere as origens durante a gravação]

## A validar

- Formato exato do primeiro código gerado para cada prefixo (por exemplo `TB` seguido de quantos dígitos), que depende do retorno da consulta de máximo e da função `Soma1`.
- Nomes e demais valores do domínio de `F2B_STATUS` na tela da regra (pelo motor, `1` é regra em teste) e como se promove a regra para produção — ver [[status-e-aprovacao-de-regras]] e [[fisa160]].
- Significado dos códigos `F27_VALORI = 11`, `F28_VALORI = 04` e `06` — ver [[fisa161]] e [[fisa162]].
- Composição dos índices usados nas buscas (`F22` ordem 2, `F24` ordem 2, `F27` ordem 6, `F28` ordem 7, `F2B` ordem 8), que estão no dicionário.
- Se as bases e alíquotas também guardam a chave MD5 em campo próprio.
- O que a função `GFEXFBMCI` faz com a mensagem no módulo GFE.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp` — função `FISA160N` e classe `TaxConfiguratorLoader` (métodos `new`, `executeLoads`, `loadParticipants`, `loadProducts`, `loadBases`, `loadRates`, `loadRules`, `saveParticipant`, `saveProduct`, `saveBase`, `saveRate`, `saveRule`, `loadExists`, `buildParticipants`, `buildProducts`, `buildBases`, `buildRates`, `buildRules`, `getDescRule`, `getPerfilCode`, `getBaseCode`, `getRateCode`, `getRuleCode`, `incrementCode`, `generateMD5`, `getRuleKey`, `buildMessage`).
- `Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW` — `MenuDef` (linha ~101), gravação de `F2B_CHVMD5` (linhas ~1345 e ~1494) e `GetChvMd5` (linha ~2672).
- `Livros Fiscais/CONFXFIS.prw` — função `QryTribGen` (linha ~454): comentário sobre registro vigente com `F27_ALTERA = 2` (linha ~658) e filtro de status da regra (linhas ~883–887).

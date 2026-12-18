---
titulo: Enquadramento — como o motor escolhe a regra de tributo de cada item
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisTribGen (linha ~101)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: QryTribGen (linha ~454)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: AddTrbGen (linha ~1202)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisPosTLeg (linha ~3139)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: BldValTrib (linha ~5882)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: GetPosTrib (linha ~6055)"
  - "Fonte: Livros Fiscais/matxfis.prx :: MaFisIni (linha ~423)"
tags: [configurador-tributos, motor-de-calculo, enquadramento, perfis, vigencia]
---

# Enquadramento — como o motor escolhe a regra de tributo de cada item

## Resumo

Para cada item do documento, o motor executa **uma única consulta** que parte da regra de tributo (`F2B`) e exige que os quatro perfis da regra (origem/destino, participante, operação e produto) contenham os dados do item, que a regra esteja vigente na data de emissão e que pertença à filial corrente. [código]
**Todas** as regras que passam nesse filtro entram no item e são calculadas: não existe ordem de prioridade, critério de "regra mais específica" nem descarte de duplicidade. [código]
Se nenhuma regra passar, o item fica sem tributo do Configurador e os tributos seguem pelo cálculo legado (TES). [código]

## Como funciona

### Pré-condições para o motor sequer consultar as regras

- A rotina chamadora precisa ter iniciado o cálculo fiscal com o indicador de tributos genéricos ligado (parâmetro 33 de `MaFisIni`, guardado em `NF_CALCTG`); sem isso `FisTribGen` não faz nada. [código]
- Precisa existir ao menos uma regra `F2B` na filial (`NF_TEMF2B`); `MaFisRecal` só chama o Configurador quando esse indicador é verdadeiro. [código]
- O participante do documento precisa constar em **algum** perfil de participante (`F22`), seja pelo código e loja, seja pelo registro genérico `TODOS` / loja `ZZ…`; essa verificação é feita uma vez em `MaFisIni` e guardada em `NF_PERF_PART`. Se for falsa, a consulta de regras não é executada. [código] Exceção: na devolução ou beneficiamento com item de origem (`IT_RECORI`), os tributos são carregados do documento original por `FisDevTrbGen` sem testar `NF_PERF_PART`. [código: `CONFXFIS.prw :: FisTribGen`, ramo anterior ao teste do indicador]
- O item precisa ter produto, participante, loja, tipo de participante, UF de origem, UF de destino e CFOP preenchidos, e não pode estar marcado como item de integração sem recálculo (`MaFisIsInteg`). [código]

### Quando o enquadramento é refeito

O motor refaz a consulta (zerando os tributos genéricos do item) quando o campo alterado é um destes: produto, código/loja do participante, UF de origem, UF de destino, CFOP, TES, data de emissão, natureza, classificação fiscal (origem do produto + CST), tipo de operação, código de ISS, NCM, CEST ou município; ou quando a chamada não informa campo. [código]
Para alterações de outros campos (quantidade, valor, frete etc.) os tributos já enquadrados são apenas recalculados, sem nova consulta. [código]

### Dados do item usados no filtro

| Dado do item | Origem na `MATXFIS` | Onde é comparado |
|---|---|---|
| UF de origem e UF de destino | `NF_UFORIGEM`, `NF_UFDEST` | `F21_UFORI`, `F21_UFDEST` (perfil `F2B_PEROD`) |
| Tipo de participante | `"2"` se cliente, `"1"` se fornecedor (`NF_CLIFOR`) | `F22_TPPART` (perfil `F2B_PERFPA`) |
| Código e loja do participante | `NF_CODCLIFOR`, `NF_LOJA` | `F22_CLIFOR` + `F22_LOJA`, ou `TODOS` + loja `ZZ…` |
| CFOP | `IT_CF` | `F23_CFOP` (perfil `F2B_PERFOP`) |
| Tipo de operação | `IT_TPOPER` | `F26_TPOPER` ou `TODOS` — só comparado se o item tiver tipo de operação |
| Código de ISS | `IT_CODISS` | `CIO_CODISS` ou `TODOS` — só comparado se o item tiver código de ISS |
| Produto | `IT_PRODUTO` | `F24_CDPROD` ou `TODOS` (perfil `F2B_PERFPR`) |
| Origem do produto | 1º caractere de `IT_CLASFIS` | `F25_ORIGEM` — só comparado se a origem estiver preenchida |
| Data da operação | `NF_DTEMISS` | vigência de `F2B` e das regras por NCM (`CIU`) |
| NCM, CEST, EX, unidades de medida | `IT_POSIPI`, `IT_CEST` etc. | **não filtram a regra**; só localizam MVA, pauta, majoração e alíquota por NCM |

Todas as linhas da tabela acima: [código] (`FisTribGen` monta o objeto com os dados; `QryTribGen` monta as junções).

### O filtro, em palavras

Uma regra `F2B` é enquadrada quando, ao mesmo tempo: [código]

1. `F2B_FILIAL` é a filial corrente (`xFilial("F2B")`); cada tabela de perfil e de regra também é lida na sua própria filial.
2. A data de emissão é maior ou igual a `F2B_VIGINI` e menor ou igual a `F2B_VIGFIM`, ou `F2B_VIGFIM` está em branco.
3. `F2B_ALTERA` é diferente de `'1'` (versão antiga da regra) e, se o campo `F2B_STATUS` existir, é diferente de `'1'` (regra em teste) — exceto quando a chamada pede regras em teste (`NF_F2B_TESTE`, usado pelo simulador).
4. O tributo da regra existe no cadastro de tributos (`F2E_TRIB = F2B_TRIB`).
5. Os quatro perfis da regra contêm os dados do item (tabela acima). As junções são obrigatórias: basta um perfil não conter o dado para a regra ficar de fora.
6. A regra de base (`F2B_RBASE` → `F27`) e a regra de alíquota (`F2B_RALIQ` → `F28`) existem na versão vigente (`F27_ALTERA = '2'`, `F28_ALTERA = '2'`).

A regra de escrituração (`F2B_CODESC` → `CJ2`, versão `CJ2_ALTERA = '2'`), a regra de base auxiliar, a URF, as fórmulas (`CIN`) e os índices por NCM (`CIU`) entram por junção opcional: a falta deles **não** impede o enquadramento. [código]

### Mais de uma regra do mesmo tributo no mesmo item

- A consulta não tem ordenação, não tem prioridade e não elimina duplicidade; cada linha retornada vira um tributo genérico do item (`AddTrbGen` sempre acrescenta um elemento novo em `IT_TRIBGEN`). [código]
- Portanto, duas regras `F2B` diferentes do mesmo tributo que casem com o item são **ambas calculadas** e cada uma é gravada com o seu código de regra `F2B_REGRA` em `F2D_TRIB`, desde que tenha base ou valor maior que zero, dedução por dependente, marca de valor zero ou seja IBS/CBS com incidência tributada — regra que resulta em base e valor zero sem essas marcas não gera `F2D`. [código: `CONFXFIS.prw :: FisGrvTrbGen`]
- Para a ligação com o tributo legado (ICMS, IPI, PIS…), o motor guarda por ID de tributo (`F2E_IDTRIB`) apenas a **primeira** posição acrescentada (`IT_TG_IDTRIB_IDX`); é essa primeira regra que alimenta os campos legados do item. [código] O teste que decide se o Configurador assume o tributo legado (`ChkTribLeg` → `FisPosTLeg` → `FisTGVldVal`) também olha só essa primeira posição: se a primeira regra tiver base e valor zero e a segunda tiver valor, o legado continua valendo e a segunda ainda é gravada em `F2D`. [código]
- Já o mapa usado para resolver operandos do tipo `T:VAL:<ID>` guarda, por ID de tributo, a **última** regra lida da consulta. [código]
- Como a consulta não tem ordenação, qual das duas é "primeira" ou "última" depende da ordem em que o banco devolve as linhas. [inferência: ausência de `ORDER BY` em `QryTribGen`]
- Conclusão prática: duas regras do mesmo tributo para o mesmo item são **erro de parametrização** — o tributo é lançado em dobro no `F2D`/`CJ3` e o valor que vai para os campos legados fica imprevisível. [inferência: consequência dos quatro itens anteriores]

### Nenhuma regra enquadrada

- `IT_TRIBGEN` fica vazio, nada é gravado em `F2D`/`CJ3` e o campo `IDTRIB` do item fica em branco. [código]
- O cálculo legado, que roda antes do Configurador dentro de `MaFisRecal`, permanece valendo para todos os tributos. [código]
- O motor não emite aviso ao usuário nesse caso. [inferência: não há `Help`/mensagem no ramo sem linhas de `FisTribGen`]

### Regras por NCM (`CIU`) dentro do enquadramento

A mesma consulta busca, para o tributo da regra, até quatro registros `CIU` pelo NCM do item: tipo `1` (MVA), `2` (pauta), `3` (majoração) e `4` (alíquota). Cada um é filtrado por tributo (`CIU_TRIB`), UF de origem (ou `**`), UF de destino (ou `**`), vigência (`CIU_VIGINI`/`CIU_VIGFIM`), origem do produto, e opcionalmente CEST e EX da NCM; a pauta também considera a unidade de medida (1ª ou 2ª unidade do produto, ou `**`). Na origem do produto há diferença entre os tipos: a MVA exige origem igual à do item ou `*` (linha com origem vazia não casa); pauta, majoração e alíquota aceitam origem igual, `*` ou vazia. O NCM é comparado por igualdade e a ligação é por tributo (`CIU_TRIB = F2E_TRIB`), não por regra. [código: `CONFXFIS.prw :: QryTribGen`]
Esses registros não decidem se a regra entra; só preenchem os índices que as fórmulas leem (ver [[aplicacao-de-base-aliquota-e-indices]]). [código]

## O que pode, o que deve e o que não pode

- **Deve**: cada combinação de tributo × CFOP × UF origem/destino × participante × produto deve ser atendida por **uma só** regra vigente. Linhas da planilha que diferem só em um perfil precisam de perfis que não se sobreponham. [inferência: decorre de não haver prioridade]
- **Deve**: ao criar uma regra nova para substituir outra, encerrar a vigência da anterior (`F2B_VIGFIM`), pois vigências sobrepostas enquadram as duas. [inferência]
- **Pode**: usar `TODOS` em participante, produto, tipo de operação e código de ISS para generalizar um perfil. [código]
- **Não pode**: esperar que uma regra com perfil "específico" (um produto) prevaleça sobre outra com perfil "genérico" (`TODOS`) — as duas entram. [código]
- **Não pode**: generalizar CFOP ou UF com curinga; no perfil de operação o CFOP é comparado por igualdade e no perfil origem/destino as UFs também. [código]
- **Atenção**: participante que não está em nenhum perfil de participante desliga o enquadramento de regras para o documento inteiro; a carga de tributos da nota de origem na devolução não depende desse indicador. [código]

## Relação com a planilha modelo

- Cada linha da aba "Jornada Unificada" corresponde a uma regra `F2B` com os seus quatro perfis; as colunas de perfil são exatamente os quatro filtros obrigatórios. [inferência: correspondência entre as colunas descritas e as junções de `QryTribGen`]
- Ao preencher a planilha a partir de XML, conferir que não existam duas linhas do mesmo tributo cujos perfis aceitem o mesmo item (mesmo CFOP, mesma UF origem/destino, mesmo participante ou `TODOS`, mesmo produto ou `TODOS`).
- A aba "Regras por NCM" corresponde aos registros `CIU`; ela nunca seleciona a regra, só fornece alíquota, MVA, pauta e majoração para a regra já enquadrada. [código]

## A validar

- Se existirem dois registros `CIU` do mesmo tipo que atendam o item (por exemplo um com a UF específica e outro com `**`, ou vigências sobrepostas), a junção devolve duas linhas para a mesma regra e o tributo seria acrescentado duas vezes com o mesmo código. Não há tratamento para isso em `QryTribGen`/`AddTrbGen`. O cadastro impede o caso pela tela: `FISA160B.PRW :: PosVldCIU` recusa, na mesma aba e tributo, linhas com UF igual ou `**`, vigência sobreposta e origem coincidente (ver [[fisa160b]]). [código] Resta confirmar em base de teste o que acontece com registros `CIU` gravados fora da tela (carga direta), que não passam por essa validação.
- Confirmar em base de teste o comportamento com duas regras do mesmo tributo (qual alimenta os campos legados).
- Não localizei validação no cadastro de regras que impeça sobreposição de perfis entre regras do mesmo tributo (o cadastro está fora do escopo desta pasta; ver [[fisa160]]).

## Fontes

- Fonte: Livros Fiscais/CONFXFIS.prw :: FisTribGen (linha ~101) — pré-condições, lista de campos que refazem o enquadramento, montagem dos dados do item.
- Fonte: Livros Fiscais/CONFXFIS.prw :: QryTribGen (linha ~454) — junções com `F2E`, `F21`, `F22`, `F23`, `F26`, `CIO`, `F24`, `F25`, `F27`, `F28`, `F2A`, `CIN`, `CIU`, `CIY`, `CIT`, `CJ2`; filtros de filial, vigência, `F2B_ALTERA` e `F2B_STATUS`.
- Fonte: Livros Fiscais/CONFXFIS.prw :: AddTrbGen (linha ~1202) — um elemento por linha; índice por ID guarda a primeira posição.
- Fonte: Livros Fiscais/CONFXFIS.prw :: FisPosTLeg (linha ~3139) — posição do tributo por ID usada na ligação com o legado.
- Fonte: Livros Fiscais/CONFXFIS.prw :: BldValTrib (linha ~5882) — mapa ID do tributo → código da regra.
- Fonte: Livros Fiscais/CONFXFIS.prw :: GetPosTrib (linha ~6055) — busca do tributo no item pelo código da regra.
- Fonte: Livros Fiscais/matxfis.prx :: MaFisIni (linha ~423; trechos ~569–580) — `NF_TEMF2B`, `NF_CALCTG`, `NF_PERF_PART`.
- Fonte: Livros Fiscais/matxfis.prx :: MaFisRecal (linha ~3282; trecho ~5722) — condição de chamada do Configurador.

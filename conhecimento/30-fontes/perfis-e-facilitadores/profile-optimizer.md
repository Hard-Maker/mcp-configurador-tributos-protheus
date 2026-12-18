---
titulo: Otimizador de perfis (ProfileOptimizer)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: ProfileOptimizer (linha ~28)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: setTypes (linha ~93)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: getData (linha ~138)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: process (linha ~156)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: getSupplierFields (linha ~187)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: getCustomerFields (linha ~218)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: getProductFields (linha ~253)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: getParticipantModelFields (linha ~305)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: getProductModelFields (linha ~322)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: getFieldsSBZ (linha ~387)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: findProfiles (linha ~409)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: getQueryParticipant (linha ~503)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: getQueryProduct (linha ~717)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: getQueryProfileProduct (linha ~832)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: updateProfiles (linha ~866)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: changeBranch (linha ~959)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: getArqProp (linha ~993)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: ProfileOptimizerMVC (linha ~1022)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: addLegend (linha ~1167)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: showLegend (linha ~1197)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: updAllStatus (linha ~1224)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: updLineStatus (linha ~1283)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: getFilters (linha ~1334)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: isInFilter (linha ~1376)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: getPartQuery (linha ~1517)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: updProfStatus (linha ~1588)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: ModelDef (linha ~117)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: F164EhTodos (linha ~774)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: getParStCode (linha ~1076)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: f164ProfOp (linha ~1101)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: getDesTpFil (linha ~1214)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: ModelDef (linha ~116)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: f166ProfOp (linha ~861)"
  - "Fonte: Livros Fiscais/CRM980EventBRAFIS.prw :: AfterTTS (linha ~144)"
tags: [configurador-tributos, perfis, perfil-de-participante, perfil-de-produto, otimizador-de-perfis, filtros-de-perfil]
---

# Otimizador de perfis (ProfileOptimizer)

## Para que serve

O otimizador de perfis mantém sozinho a lista de itens de dois tipos de perfil do Configurador de Tributos ([[fisa170]]): o perfil de participante (`F20_TIPO` = `02`, itens em `F22`, rotina [[fisa164]]) e o perfil de produto (`F20_TIPO` = `04`, itens em `F24`, rotina [[fisa166]]). [código]

Perfis de origem/destino (`01`) e de operação (`03`) ficam fora: a classe só define os tipos `02` e `04`. [código]

### O que é o filtro de um perfil

- O perfil pode guardar um **filtro**: um conjunto de critérios sobre o cadastro de clientes, fornecedores ou produtos. [código]
- O cabeçalho do filtro fica em `CKJ`: aponta o perfil (`CKJ_CODIGO` + `CKJ_TIPOPF`) e diz sobre qual cadastro o filtro vale (`CKJ_TIPO`: `1` fornecedor, `2` cliente, `3` produto). [código]
- Os critérios ficam em `CKK`, ligados ao cabeçalho por `CKK_IDFILT` = `CKJ_ID`. Cada linha é um par chave/valor: `CKK_CHAVE` traz o nome do atributo (por exemplo `A1_EST`) e `CKK_VALOR` traz o conteúdo aceito (por exemplo `SP`). [código]
- Um perfil de participante pode ter um filtro de fornecedores e outro de clientes; cada um só é comparado com o seu próprio cadastro. [código]

### Como um registro entra ou sai sozinho

- **Entra**: quando um cliente, fornecedor ou produto é incluído ou alterado no cadastro, o otimizador procura os perfis cujo filtro esse registro atende e inclui o registro neles com status `2` (automatizado). [código]
- **Não entra** se o perfil já tem a linha genérica "TODOS" daquele tipo, ou se o registro já está no perfil (mesmo que como linha manual). [código]
- **Sai**: se o registro está em um perfil com status `2` e, depois da alteração, deixou de atender o filtro desse perfil, a linha é excluída. [código]
- **Nunca sai sozinho** o registro que foi incluído à mão (status `1`, `3` ou `4`): a busca de exclusão só olha linhas com status `2`. [código]

### O que significa cada status

| Status | Onde aparece | Significado de negócio |
| --- | --- | --- |
| `1` manual | linha (`F22_STATUS`, `F24_STATUS`) e perfil (`F20_STATUS`) | Linha incluída à mão em perfil que não tem filtro para aquele tipo de cadastro. Status vazio é tratado como manual. [código] |
| `2` automatizado | linha e perfil | Linha incluída pelo otimizador por atender o filtro. [código] |
| `3` manual em conformidade | linha e perfil | Linha incluída à mão, o perfil tem filtro e o registro atende o filtro. [código] |
| `4` manual fora de conformidade | linha e perfil | Linha incluída à mão, o perfil tem filtro e o registro **não** atende o filtro. A linha continua no perfil; o status só avisa. [código] |

## Como acessar

Não há item de menu próprio: o otimizador é uma classe TLPP chamada por outras rotinas. [código]

### Gatilhos

| Gatilho | Chamada | Sobre o quê |
| --- | --- | --- |
| Gravação do cadastro de cliente | `CRM980EventBRAFIS :: AfterTTS` chama `f164ProfOp('CUSTOMER', nOperation)` | Só o cliente que acabou de ser gravado. [código] |
| Gravação do cadastro de fornecedor | O cabeçalho de `f164ProfOp` cita `MATA020EVBRA.prw`, função `AfterTTS()` | Só o fornecedor gravado. [código] (li o comentário, não o fonte `MATA020EVBRA`) |
| Gravação do cadastro de produto | O cabeçalho de `f166ProfOp(nOperation, cCodProd)` cita `MATA010EVBRA`, função `AfterTTS()` | Só o produto gravado. [código] (li o comentário, não o fonte `MATA010EVBRA`) |
| Tela MVC do perfil | [[fisa164]] e [[fisa166]] instanciam `ProfileOptimizerMVC` | Legenda e status das linhas do perfil aberto. [código] |
| API REST de perfis | Os controllers instanciam `ProfileOptimizer` | Só para trocar de filial (`changeBranch`/`restoreBranch`) e ler a lista de campos de produto (`getFields`); não chamam `process()`. [código] Ver [[api-rest-perfis]]. |

Condições para `f164ProfOp` e `f166ProfOp` executarem: país `BRA`, campos de status existentes no dicionário (`F20_STATUS` com `F22_STATUS` ou `F24_STATUS`), classe `ProfileOptimizer` compilada e operação de inclusão ou alteração. Exclusão de cadastro não dispara o otimizador. [código]

Escopo de cada execução: o registro posicionado em `SA1`, `SA2` ou `SB1` é comparado com todos os filtros daquele tipo existentes na filial corrente (`CKJ_FILIAL`, `CKK_FILIAL`, `F22_FILIAL`, `F24_FILIAL` pela filial logada). [código]

Não existe, nos fontes lidos, método que varra o cadastro inteiro quando um filtro é criado ou alterado. [código]

### Classes e métodos

Classe `ProfileOptimizer` (namespace `totvs.protheus.backoffice.fiscal.configurador.profiles.profileoptimizer`):

| Método | O que faz |
| --- | --- |
| `new()` | Cria o objeto com a lista de perfis a tratar vazia. [código] |
| `setTypes(cProfileType, cType)` | Define o cadastro: `SUPPLIER` (tabela `SA2`, modelo `FISA164`, submodelo `FISA164PARTICIPANTE`), `CUSTOMER` (`SA1`, mesmo modelo) ou `PRODUCT` (`SB1`, modelo `FISA166`, submodelo `FISA166PRODUTO`), e carrega a lista de campos filtráveis. [código] |
| `setProduct(cCodProd)` | Guarda o código do produto a processar. [código] |
| `getData()` | Lê os campos filtráveis do registro posicionado. [código] |
| `process()` | Método principal: dentro de uma transação, chama `getData`, `findProfiles` e `updateProfiles`. [código] |
| `findProfiles()` | Executa a consulta de inclusão (perfis cujo filtro o registro atende) e a de exclusão (perfis em que o registro está como automatizado); o perfil que aparece nas duas fica só como inclusão. [código] |
| `getQueryParticipant`, `getQueryProduct`, `getQueryProfileProduct` | Montam as consultas SQL descritas em "Regras e validações". [código] |
| `updateProfiles()` | Abre o modelo MVC do perfil em alteração e inclui ou exclui a linha do registro. [código] |
| `getFields()` | Devolve a lista de campos filtráveis do tipo definido. [código] |
| `getSupplierFields`, `getCustomerFields`, `getProductFields` | Listas fixas de campos filtráveis. [código] |
| `getFieldsSBZ`, `fisRetFldProd`, `getArqProp` | Trocam campos de `SB1` por campos de `SBZ` quando `MV_ARQPROP` é falso e `MV_ARQPROD` = `SBZ`. [código] |
| `changeBranch`, `restoreBranch` | Trocam e restauram a filial corrente (`cFilAnt`); usados pela API. [código] |
| `destroy()` | Libera a memória. [código] |

Classe `ProfileOptimizerMVC` (apoio às telas [[fisa164]] e [[fisa166]]):

| Método | O que faz |
| --- | --- |
| `new(oModel, cModel, cSubModel, cFiltersModel, cFilterItemsModel, cFieldStatus, cFieldLegend, cTypeProfile)` | Guarda os nomes do modelo, dos submodelos de itens, de filtros e de itens de filtro, e dos campos de status e legenda. [código] |
| `setDefaultModel(oModel)` | Troca o modelo em uso. [código] |
| `addCmpLegend(oObject, lModel)` | Cria o campo virtual de legenda (`F22_LEGEND` ou `F24_LEGEND`) na estrutura do modelo ou da tela. [código] |
| `addLegend(cStatusLine)` | Converte o status na cor da legenda. [código] |
| `showLegend()` | Mostra a janela de legenda com os quatro status. [código] |
| `updLineStatus(oSubModel)` | Calcula o status de uma linha manual: `1` sem filtro, `3` atende o filtro, `4` não atende. [código] |
| `updAllStatus()` | Recalcula o status das linhas manuais e, a partir delas, o status do perfil. [código] |
| `getFilters`, `isInFilter`, `getPartQuery` | Leem os itens de filtro do modelo e consultam `SA1`, `SA2` ou `SB1` para saber se o registro atende. [código] |
| `updProfStatus(...)` | Grava `F20_STATUS` conforme a combinação de status das linhas. [código] |

## Tabelas e campos

| Tabela | Campo | Significado | Obrigatório |
| --- | --- | --- | --- |
| `CKJ` | `CKJ_FILIAL` | Filial do filtro; lida com a filial corrente. [código] | não verificado no dicionário |
| `CKJ` | `CKJ_ID` | Identificador do filtro; chave para `CKK_IDFILT`. [código] | não verificado no dicionário |
| `CKJ` | `CKJ_CODIGO` | Código do perfil (`F20_CODIGO`). [código] | não verificado no dicionário |
| `CKJ` | `CKJ_TIPOPF` | Tipo do perfil (`F20_TIPO`): `02` ou `04`. [código] | não verificado no dicionário |
| `CKJ` | `CKJ_TIPO` | Cadastro a que o filtro se aplica: `1`, `2` ou `3`. [código] | não verificado no dicionário |
| `CKK` | `CKK_IDFILT` | Filtro a que o item pertence. [código] | não verificado no dicionário |
| `CKK` | `CKK_CHAVE` | Nome do atributo filtrado ou chave de faixa (`_FR`, `_TO`). [código] | não verificado no dicionário |
| `CKK` | `CKK_VALOR` | Valor aceito para a chave. [código] | não verificado no dicionário |
| `F20` | `F20_CODIGO`, `F20_TIPO` | Perfil localizado por filial + código + tipo antes de abrir o modelo. [código] | — |
| `F20` | `F20_STATUS` | Status do perfil, gravado por `updProfStatus`. [código] | — |
| `F22` | `F22_TPPART`, `F22_CLIFOR`, `F22_LOJA` | Linha do participante incluída ou excluída pelo otimizador. [código] | — |
| `F22` | `F22_TIPOPF` | Tipo do perfil na linha (`02`), usado na consulta de exclusão. [código] | — |
| `F22` | `F22_STATUS` | Status da linha; o otimizador grava `2`. [código] | — |
| `F24` | `F24_CDPROD` | Produto incluído ou excluído pelo otimizador. [código] | — |
| `F24` | `F24_TIPOPF` | Tipo do perfil na linha (`04`), usado na consulta de exclusão. [código] | — |
| `F24` | `F24_STATUS` | Status da linha; o otimizador grava `2`. [código] | — |
| `SA1` | campos `A1_...` da lista abaixo | Cadastro de clientes; só leitura. [código] | — |
| `SA2` | campos `A2_...` da lista abaixo | Cadastro de fornecedores; só leitura. [código] | — |
| `SB1` | campos `B1_...` da lista abaixo | Cadastro de produtos; só leitura. [código] | — |
| `SB5` | `B5_NBS`, `B5_TPAPUR`, `B5_INDCPRB` | Dados complementares do produto, ligados por `B5_COD`; só leitura. [código] | — |
| `SBZ` | `BZ_...` (nove campos) | Usada no lugar de `SB1` para nove campos quando `MV_ARQPROP` é falso e `MV_ARQPROD` = `SBZ`; só leitura. [código] | — |

Gravações: o otimizador só grava em `F22` e `F24` (linhas) por meio do modelo MVC; `F20_STATUS` é gravado por `ProfileOptimizerMVC`; `CKJ` e `CKK` são apenas lidas aqui (quem grava é a API, ver [[api-rest-perfis]]). [código]

## Regras e validações

### Atributos que podem ser usados como filtro

**Cliente (`SA1`), 23 campos** — `A1_COD`, `A1_LOJA`, `A1_PESSOA`, `A1_TIPO`, `A1_EST`, `A1_COD_MUN`, `A1_MUN`, `A1_PAIS`, `A1_VEND`, `A1_REGIAO`, `A1_TRANSP`, `A1_COND`, `A1_RECISS`, `A1_GRPTRIB`, `A1_TPESSOA`, `A1_RECINSS`, `A1_RECCOFI`, `A1_RECCSLL`, `A1_RECPIS`, `A1_GRPVEN`, `A1_SIMPNAC`, `A1_MINIRF`, `A1_CONTRIB`. [código]

**Fornecedor (`SA2`), 19 campos** — `A2_COD`, `A2_LOJA`, `A2_EST`, `A2_COD_MUN`, `A2_MUN`, `A2_TIPO`, `A2_TRANSP`, `A2_COND`, `A2_RECISS`, `A2_PAIS`, `A2_RECINSS`, `A2_GRPTRIB`, `A2_CNAE`, `A2_RECPIS`, `A2_RECCSLL`, `A2_RECCOFI`, `A2_SIMPNAC`, `A2_MINIRF`, `A2_CONTRIB`. [código]

**Produto, 32 campos** — de `SB1`: `B1_COD`, `B1_POSIPI`, `B1_ESPECIE`, `B1_EX_NCM`, `B1_TIPO`, `B1_LOCPAD`, `B1_GRUPO`, `B1_CODISS`, `B1_IMPZFRC`, `B1_ORIGEM`, `B1_CLASFIS`, `B1_GRTRIB`, `B1_IRRF`, `B1_INSS`, `B1_PIS`, `B1_COFINS`, `B1_CSLL`, `B1_VLR_COF`, `B1_FRETISS`, `B1_SITTRIB`, `B1_MEPLES`, `B1_CEST`, `B1_GRPCST`, `B1_TE`, `B1_TS`, `B1_IMPORT`, `B1_TPREG`, `B1_CNAE`, `B1_TRIBMUN`; de `SB5`: `B5_NBS`, `B5_TPAPUR`, `B5_INDCPRB`. [código]

Quando `MV_ARQPROP` é falso e `MV_ARQPROD` = `SBZ`, nove campos de produto passam a ser lidos de `SBZ` e a chave esperada muda junto: `B1_LOCPAD` → `BZ_LOCPAD`, `B1_CODISS` → `BZ_CODISS`, `B1_ORIGEM` → `BZ_ORIGEM`, `B1_CLASFIS` → `BZ_CLASFIS`, `B1_GRTRIB` → `BZ_GRTRIB`, `B1_IRRF` → `BZ_IRRF`, `B1_PIS` → `BZ_PIS`, `B1_COFINS` → `BZ_COFINS`, `B1_CSLL` → `BZ_CSLL`. [código]

Nenhum outro atributo é comparado pelo otimizador: CNPJ, inscrição estadual, regime, descrição e demais campos do cadastro não estão na lista. [código]

### Operadores disponíveis

| Operador | Existe? | Como se escreve no filtro |
| --- | --- | --- |
| Igual | Sim | Um item com `CKK_CHAVE` = nome do campo e `CKK_VALOR` = valor. [código] |
| Contido em lista (um de vários valores) | Sim | Vários itens com a mesma chave; basta o registro bater com um deles. [código] |
| Faixa de/até (maior ou igual, menor ou igual) | Só para código e loja do participante e código do produto | Chaves `A1_COD_FR`, `A1_COD_TO`, `A1_LOJA_FR`, `A1_LOJA_TO`, `A2_COD_FR`, `A2_COD_TO`, `A2_LOJA_FR`, `A2_LOJA_TO`, `B1_COD_FR`, `B1_COD_TO`; os limites são inclusivos. [código] |
| UF + município | Sim, caso especial de igualdade | Chaves `A1_COD_MUN` e `A2_COD_MUN` com o valor no formato `UF-código` (o comentário do fonte dá o exemplo `SP-47809`); o otimizador compara com a UF e o código de município do cadastro juntos. [código] |
| Diferente, não contido, "exceto" | **Não** | Não há chave nem coluna de operador em `CKK`; as consultas só usam igualdade e faixa. [código] |
| Contém, começa com | **Não** | A comparação é pelo valor inteiro. [código] |
| Maior ou menor em outros campos | **Não** | Faixa só existe para as dez chaves `_FR`/`_TO` acima. [código] |

### Como os critérios se combinam

- Itens com **chaves diferentes** combinam por **E**: o registro precisa atender todas as chaves presentes no filtro. [código]
- Itens com a **mesma chave** combinam por **OU**: basta atender um dos valores. [código]
- Não existe **OU** entre chaves diferentes dentro do mesmo filtro. [código]
- Campo que não aparece no filtro não restringe. [código]
- No perfil de participante, o filtro de fornecedor (`CKJ_TIPO` = `1`) e o de cliente (`CKJ_TIPO` = `2`) são avaliados em separado; na prática o perfil recebe os fornecedores que atendem um e os clientes que atendem o outro. [código]
- As consultas agrupam por código de perfil e tipo de filtro, então vale um filtro por tipo de cadastro em cada perfil. [código]

### O que dá e o que não dá para expressar

| Necessidade | Dá? | Como, e com que limite |
| --- | --- | --- |
| "Todos" | Não é filtro | É a linha genérica "TODOS" do próprio perfil ([[fisa164]], [[fisa166]]); perfil com essa linha não recebe inclusões do otimizador. [código] |
| "Todos exceto Simples Nacional" | Só na forma positiva | Não há "exceto". O campo `A1_SIMPNAC` (cliente) ou `A2_SIMPNAC` (fornecedor) é filtrável, então o filtro tem de ser escrito como "campo igual ao código de não optante". [código] Quem estiver com o campo em branco fica de fora, porque a comparação é por igualdade. [inferência] (da consulta de `getQueryParticipant`, que só conta itens cujo valor é igual ao do cadastro) |
| "Fornecedores do exterior" | Só na forma positiva | Filtro de fornecedor com igualdade em um atributo que identifique o exterior; os candidatos na lista são `A2_EST`, `A2_PAIS` e `A2_TIPO`. [código] Com `A2_PAIS` seria preciso listar cada país estrangeiro, pois não há "diferente de Brasil". [inferência] (da ausência de operador de negação) |
| "Produtos com NCM X" | Sim | Item com chave `B1_POSIPI` e valor igual ao NCM completo; vários NCM viram vários itens com a mesma chave. [código] |
| "Produtos de um capítulo de NCM" (prefixo) | Não | Não existe "começa com"; seria preciso listar cada NCM completo. [código] |
| "Todos exceto NCM X" | **Não** | Não há negação; o filtro só conseguiria listar todos os outros NCM um a um. [código] |
| "Clientes de uma UF" ou "de um município" | Sim | `A1_EST` = UF; `A1_COD_MUN` = `UF-código`. [código] |
| "Faixa de códigos de produto" | Sim | `B1_COD_FR` e `B1_COD_TO`. [código] |

### Como o otimizador decide incluir e excluir

1. Lê o registro posicionado e monta a consulta de inclusão: para cada chave do filtro, conta quantos itens existem e quantos batem com o cadastro; o perfil é selecionado quando toda chave presente tem pelo menos um item que bate. [código]
2. Monta a consulta de exclusão: perfis em que o registro já está com status `2` (`F22_STATUS` ou `F24_STATUS`). [código]
3. Perfil que está na lista de exclusão e também na de inclusão é mantido. [código]
4. Para cada perfil a incluir, abre o modelo MVC em alteração; se não houver a linha "TODOS" do tipo e o registro ainda não estiver no perfil, adiciona a linha com status `2`. [código]
5. Para cada perfil a excluir, apaga a linha do registro. [código]
6. Só grava se houve mudança e se a validação do modelo (`vldData`) passar; se a validação falhar, nada é gravado e nenhuma mensagem é emitida. [código]

### Cálculo do status na tela (ProfileOptimizerMVC)

- Linha com status `2` não é recalculada; linha com status vazio, `1`, `3` ou `4` é recalculada. [código]
- Linha manual em perfil sem filtro para o tipo dela recebe `1`; com filtro, recebe `3` se o registro atende e `4` se não atende. [código]
- Status do perfil (`F20_STATUS`), nesta ordem de prioridade: existe alguma linha `1` → `1`; só há linhas `2` → `2`; há linha `3` e nenhuma `4` → `3`; há linha `4` → `4`. [código]
- A verificação "atende o filtro" da tela usa as mesmas regras do otimizador: igualdade, lista para a mesma chave, faixa `_FR`/`_TO` e UF + município. [código]

## Valores de domínio

| Campo | Código gravado | Significado |
| --- | --- | --- |
| `F20_STATUS`, `F22_STATUS`, `F24_STATUS` | `1` | Manual; legenda cinza. [código] |
| `F20_STATUS`, `F22_STATUS`, `F24_STATUS` | `2` | Automatizado; legenda azul. [código] |
| `F20_STATUS`, `F22_STATUS`, `F24_STATUS` | `3` | Manual em conformidade com o filtro; legenda verde. [código] |
| `F20_STATUS`, `F22_STATUS`, `F24_STATUS` | `4` | Manual fora de conformidade com o filtro; legenda vermelha. [código] |
| `CKJ_TIPO` | `1` | Filtro sobre fornecedores (`SA2`). [código] |
| `CKJ_TIPO` | `2` | Filtro sobre clientes (`SA1`). [código] |
| `CKJ_TIPO` | `3` | Filtro sobre produtos (`SB1`). [código] |
| `CKJ_TIPOPF` | `02` | Filtro de perfil de participante. [código] |
| `CKJ_TIPOPF` | `04` | Filtro de perfil de produto. [código] |
| `F22_TPPART` | `1` / `2` | Fornecedor / cliente; é o mesmo código usado em `CKJ_TIPO`. [código] |
| `CKK_CHAVE` | nome do campo | Igualdade com o campo do cadastro. [código] |
| `CKK_CHAVE` | campo + `_FR` | Limite inferior da faixa (de). [código] |
| `CKK_CHAVE` | campo + `_TO` | Limite superior da faixa (até). [código] |
| parâmetro `cType` de `setTypes` | `SUPPLIER`, `CUSTOMER`, `PRODUCT` | Cadastro a processar. [código] |
| parâmetro `cProfileType` de `setTypes` | `PARTICIPANT` | Define o tipo de perfil `02`; para produto o tipo `04` é definido pelo próprio `cType`. [código] |

## Relação com a planilha modelo

| Coluna da planilha | Campo do ERP | Observação |
| --- | --- | --- |
| PARTICIPANTE = "TODOS" | linha "TODOS" em `F22` ([[fisa164]]) | Não usa filtro. O otimizador não acrescenta linhas a perfil que já tem "TODOS" do tipo. [código] |
| PARTICIPANTE = "TODOS (exceto simples nacional)" | `CKK_CHAVE` = `A1_SIMPNAC` e/ou `A2_SIMPNAC` | Só pode ser escrito na forma positiva (igual ao código de não optante); não combina com a linha "TODOS". [código] |
| PARTICIPANTE = "Fornecedores exterior" | filtro `CKJ_TIPO` = `1` com `A2_EST`, `A2_PAIS` ou `A2_TIPO` | O valor que identifica exterior não está nestes fontes; ver "A validar". [código] |
| PRODUTO = "TODOS" | linha "TODOS" em `F24` ([[fisa166]]) | Não usa filtro. [código] |
| PRODUTO por NCM | `CKK_CHAVE` = `B1_POSIPI` | Um item por NCM completo. [código] |
| PRODUTO = "TODOS exceto NCM X" | sem equivalente em filtro | O filtro não tem negação; a ferramenta não deve sugerir filtro para este caso. [código] |
| ORIGEM_DESTINO(UF) | — | Perfil tipo `01`; o otimizador não trata. [código] |
| OPERACAO | — | Perfil tipo `03`; o otimizador não trata. [código] |

## Pontos de atenção

- **Sem negação.** Qualquer "exceto" da planilha precisa virar lista positiva ou lista manual de itens; o filtro não expressa exclusão. [código]
- **Chave simples de código não vale para o otimizador.** Para `A1_COD`, `A1_LOJA`, `A2_COD`, `A2_LOJA` e `B1_COD` a consulta de inclusão só lê as chaves `_FR` e `_TO`. [código] Para um único código, usar "de" e "até" iguais. [inferência] (da leitura das consultas de inclusão)
- **Chave desconhecida tem efeito diferente por tipo.** No perfil de participante, item com chave fora da lista é ignorado; no perfil de produto, ele conta como chave não atendida e o perfil deixa de selecionar qualquer produto. [inferência] (da diferença entre `getQueryParticipant`, que soma por campo conhecido, e `getQueryProduct`, que exige todas as chaves gravadas atendidas)
- **Ambiente com `SBZ`.** Com `MV_ARQPROP` falso e `MV_ARQPROD` = `SBZ`, o otimizador procura as chaves com prefixo `BZ_` para os nove campos trocados; um item gravado como `B1_ORIGEM` não seria reconhecido. [inferência] (de `fisRetFldProd` e `getQueryProduct`)
- **Linha "TODOS" de participante.** O otimizador procura a linha "TODOS" com loja `ZZ` (dois caracteres fixos), enquanto [[fisa164]] preenche a loja com `Z` até o tamanho do campo `F22_LOJA`. [código]
- **Falha silenciosa.** Se o modelo do perfil recusar a alteração, o otimizador não grava e não avisa. [código]
- **Só a filial corrente.** Perfis de outras filiais não são atualizados na gravação do cadastro. [código]
- **Exclusão de cadastro não limpa perfis.** O otimizador só roda em inclusão e alteração. [código]
- **Linha automatizada em perfil que perdeu o filtro.** Na próxima gravação daquele cadastro, a linha com status `2` é excluída, porque o perfil não aparece mais na consulta de inclusão. [inferência] (da regra de `findProfiles`)
- **Registros bloqueados.** As consultas do otimizador não olham campo de bloqueio do cadastro. [código]
- **Atualização do status na tela.** Em `FISA164` e `FISA166` a chamada de `updAllStatus` no construtor do modelo está comentada; em `FISA166` existe um gatilho em `F24_CDPROD` que chama `updLineStatus`. [código]

## A validar

- Confirmar em `MATA020EVBRA` e `MATA010EVBRA` as chamadas de `f164ProfOp('SUPPLIER', ...)` e `f166ProfOp`; aqui só foi lido o comentário de cabeçalho das funções.
- Domínio de `A1_SIMPNAC` e `A2_SIMPNAC` (qual código significa optante e não optante) e se há cadastros com o campo em branco; o dicionário não foi lido.
- Qual atributo e qual valor identificam fornecedor do exterior no cadastro do cliente (`A2_EST`, `A2_TIPO` ou `A2_PAIS`).
- Descrições do combo de `CKJ_TIPO` no dicionário (`getDesTpFil` lê o `X3_CBOX`).
- Se a busca da linha "TODOS" com loja `ZZ` funciona quando `F22_LOJA` tem mais de dois caracteres.
- Em que momento `F20_STATUS` é recalculado nesta release, já que a chamada de `updAllStatus` nos modelos está comentada.
- Qual prefixo de chave (`B1_` ou `BZ_`) a tela grava em ambiente com `SBZ`.
- Se a linha "TODOS" em perfil que também tem filtro fica com status `4` (pela leitura de `updLineStatus` e `isInFilter`, ela seria consultada no cadastro como código "TODOS" e não seria encontrada).
- Comportamento com mais de um valor para a mesma chave `_FR` ou `_TO` (a montagem das consultas de tela e de busca só prevê um).
- Se existe, fora dos fontes lidos, rotina ou job que reprocesse todos os cadastros contra um filtro novo.
- Como resolver "todos exceto NCM X" e "todos exceto Simples Nacional" sem filtro: lista manual no perfil ou desenho diferente das regras; depende de [[fisa164]], [[fisa166]] e das regras de [[fisa170]].

## Fontes

- `Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp` :: classe `ProfileOptimizer` (linha ~28), `setTypes` (~93), `getData` (~138), `process` (~156), `getSupplierFields` (~187), `getCustomerFields` (~218), `getProductFields` (~253), `getParticipantModelFields` (~305), `getProductModelFields` (~322), `fisRetFldProd` (~340), `setProduct` (~374), `getFieldsSBZ` (~387), `findProfiles` (~409), `getQueryParticipant` (~503), `getQueryProduct` (~717), `getQueryProfileProduct` (~832), `updateProfiles` (~866), `changeBranch` (~959), `restoreBranch` (~976), `getArqProp` (~993).
- Mesmo arquivo :: classe `ProfileOptimizerMVC` (linha ~1022), `new` (~1067), `addCmpLegend` (~1118), `addLegend` (~1167), `showLegend` (~1197), `updAllStatus` (~1224), `updLineStatus` (~1283), `getFilters` (~1334), `isInFilter` (~1376), `getPartQuery` (~1517), `updProfStatus` (~1588).
- `Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW` :: constantes de status (linha ~9), `ModelDef` (~117), `F164EhTodos` (~774), `getParStCode` (~1076), `f164ProfOp` (~1101), `objProfileOptimizerMVC` (~1127), `getParStDesc` (~1190), `getDesTpFil` (~1214).
- `Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW` :: `ModelDef` (linha ~116, gatilho em ~147), `objProfileOptimizerMVC` (~779), `updLineStatus` (~812), `f166ProfOp` (~861).
- `Livros Fiscais/CRM980EventBRAFIS.prw` :: `AfterTTS` (linha ~144, chamada em ~154).

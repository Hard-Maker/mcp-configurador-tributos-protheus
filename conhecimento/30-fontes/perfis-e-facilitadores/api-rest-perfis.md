---
titulo: "API REST de perfis de participante e de produto"
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/controllers/backoffice.fiscal.configurador.profiles.participant.controller.tlpp :: ParticipantProfileController (linha ~24)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/controllers/backoffice.fiscal.configurador.profiles.product.controller.tlpp :: ProductProfileController (linha ~24)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/controllers/backoffice.fiscal.configurador.profiles.lib.controller.tlpp :: ProfilesLibController (linha ~22)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/services/backoffice.fiscal.configurador.profiles.participant.service.tlpp :: ParticipantProfileService (linha ~18)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/services/backoffice.fiscal.configurador.profiles.product.service.tlpp :: ProductProfileService (linha ~16)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/repositories/backoffice.fiscal.configurador.profiles.participant.repository.tlpp :: ParticipantProfileRepository (linha ~17)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/repositories/backoffice.fiscal.configurador.profiles.product.repository.tlpp :: ProductProfileRepository (linha ~16)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/repositories/backoffice.fiscal.configurador.profiles.lib.repository.tlpp :: ProfilesLibRepository (linha ~12)"
tags: [perfil, api, rest, participante, produto, F20, F22, F24, F25, CKJ, CKK]
---

# API REST de perfis de participante e de produto

## Para que serve

Sim, é uma API REST. Os nove fontes `controllers`, `services` e `repositories` da pasta `Perfis` formam um serviço HTTP em três camadas: o controller declara as rotas, o service aplica as regras e o repository lê e grava. [código]

A API cria, altera, exclui e consulta **perfis de participante** (`F20_TIPO` = `02`) e **perfis de produto** (`F20_TIPO` = `04`), com seus itens e seus filtros automáticos. [código]

**Não há rota para perfil de origem/destino (`01`) nem para perfil de operação (`03`)** nestes fontes. [código]

É o único caminho, nos fontes lidos, que grava os filtros `CKJ`/`CKK` usados pelo [[profile-optimizer]]; as telas [[fisa164]] e [[fisa166]] não exibem esses filtros. [código]

Para a pergunta "existe carga em massa de perfis?": a API aceita uma lista de participantes ou de produtos em **JSON** numa única chamada. Não é importação de arquivo e não cobre regras tributárias; ver [[importacao-em-massa]]. [código]

## Como acessar

As rotas são declaradas por anotações TLPP (`@get`, `@post`, `@put`, `@delete`). [código]

A autenticação e a publicação do serviço REST não estão nestes fontes; ver "A validar". [código]

### Perfil de participante — base `/api/fiscal/tax-configurator/v1/participant-profile`

| Método e rota | O que faz | Sucesso |
| --- | --- | --- |
| `POST` (base) | Inclui um perfil de participante. | 201 |
| `PUT /:code` | Altera o perfil `code`. | 200 |
| `DELETE /:code` | Exclui o perfil `code`. | 200 |
| `GET` (base) | Lista os perfis de participante. | 200 |
| `GET /:code` | Consulta um perfil, com os participantes paginados. | 200 |
| `POST /participants/search/count` | Conta clientes ou fornecedores que atendem a um conjunto de filtros. | 200 |
| `POST /participants/search/list` | Lista clientes ou fornecedores que atendem a um conjunto de filtros. | 200 |

### Perfil de produto — base `/api/fiscal/tax-configurator/v1/product-profile`

| Método e rota | O que faz | Sucesso |
| --- | --- | --- |
| `POST` (base) | Inclui um perfil de produto. | 201 |
| `PUT /:code` | Altera o perfil `code`. | 200 |
| `DELETE /:code` | Exclui o perfil `code`. | 200 |
| `GET` (base) | Lista os perfis de produto. | 200 |
| `GET /:code` | Consulta um perfil de produto. | 200 |
| `POST /products/search/count` | Conta produtos que atendem a um conjunto de filtros. | 200 |
| `POST /products/search/list` | Lista produtos que atendem a um conjunto de filtros. | 200 |

### Apoio — base `/api/fiscal/tax-configurator/v1/profiles/lib`

| Método e rota | O que faz |
| --- | --- |
| `GET /lookup-data/:code` | Devolve os itens de uma consulta de apoio (UF, país, município, NCM etc.). |
| `GET /params-sx6/:code` | Devolve o conteúdo de um parâmetro do sistema (`param`, `type`, `value`). |

### Parâmetros comuns

- `branchCode` (query): filial em que a operação roda. O controller troca a filial corrente antes de executar e restaura ao final. [código]
- `page` e `pageSize` (query nas consultas; corpo nas buscas): paginação. [código]
- `filter` (query nas listagens): texto procurado, sem distinção de maiúsculas, na filial, no código e na descrição do perfil. [código]

### Respostas

- Sucesso: `success` verdadeiro, `message` e o objeto do recurso (`participantProfile`, `productProfile`, `participantProfiles`, `productProfiles`, `participants`, `products`). [código]
- Erro: `success` falso, `message`, `detailedMessage` e, quando faltam dados, `missingFields` com os nomes dos campos ausentes. [código]
- Códigos de erro usados: 400 (dados ausentes, perfil já cadastrado, recusa do modelo), 404 (perfil ou registros não localizados) e 500 (demais erros). [código]

## Tabelas e campos

| Tabela | Campo | Propriedade JSON | Observação |
| --- | --- | --- | --- |
| `F20` | `F20_CODIGO` | `code` | Obrigatório na inclusão. [código] |
| `F20` | `F20_DESC` | `description` | Obrigatório. [código] |
| `F20` | `F20_TIPO` | — | Fixo: `02` (participante) ou `04` (produto). [código] |
| `F20` | `F20_STATUS` | `status.code` (só leitura) | Devolvido nas consultas; ver [[profile-optimizer]]. [código] |
| `F22` | `F22_TPPART` | `participants[].type.code` | `1` fornecedor, `2` cliente. [código] |
| `F22` | `F22_CLIFOR` | `participants[].code` | Código do cliente ou fornecedor. [código] |
| `F22` | `F22_LOJA` | `participants[].store` | Loja. [código] |
| `F22` | `F22_STATUS` | `participants[].status.code` | Gravado quando o campo existe. [código] |
| `F24` | `F24_CDPROD` | `products[].code` | Código do produto. [código] |
| `F24` | `F24_STATUS` | `products[].status.code` | Gravado quando o campo existe. [código] |
| `F25` | `F25_ORIGEM` | `origins[].id` | Origem do produto. [código] |
| `CKJ` | `CKJ_ID`, `CKJ_CODIGO`, `CKJ_TIPOPF`, `CKJ_TIPO` | `filters[].id`, `filters[].type.code` | Cabeçalho do filtro; o identificador é gerado pela API. [código] |
| `CKK` | `CKK_ID`, `CKK_IDFILT`, `CKK_CHAVE`, `CKK_VALOR` | `filters[].items[].id`, `.key`, `.value` | Critérios do filtro. [código] |
| `F2B` | `F2B_PERFPA` | — | Lido para bloquear a exclusão em lote de perfil em uso. [código] |
| `SA1`, `SA2`, `SB1`, `SB5`, `SBZ` | campos filtráveis | `items[].key` | Só leitura, nas buscas. [código] |

A gravação passa pelos modelos MVC `FISA164` e `FISA166` (grids `FISA164PARTICIPANTE`, `FISA164FILTERS`, `FISA164ITEMS`, `FISA166PRODUTO`, `FISA166ORIGEM`, `FISA166FILTERS`, `FISA166ITEMS`), exceto no caminho em lote descrito abaixo. [código]

## Regras e validações

### Inclusão de perfil de participante

- Corpo obrigatório: `code`, `description` e `participants` com ao menos um item; cada item precisa de `code`, `store` e `type.code`. [código]
- `filters` é opcional; quando vem, cada filtro precisa de `type.code` e `items`, e cada item precisa de `key` e `value`. O valor só pode vir vazio nas chaves `A1_COD_FR`, `A1_LOJA_FR`, `A2_COD_FR` e `A2_LOJA_FR`. [código]
- Perfil já existente (filial + código + tipo `02`) é recusado com "Perfil de participante já cadastrado". [código]
- **Caminho normal (menos de 1.000 participantes)**: usa o modelo `FISA164`; valem todas as validações da tela (ver [[fisa164]]). Se o modelo recusar, a mensagem dele volta no erro 400. [código]
- **Caminho em lote (1.000 participantes ou mais, e gravação em lote disponível no ambiente)**: grava o cabeçalho `F20` direto, com status `2` (automatizado), os participantes em `F22` por inserção em lote e os filtros em `CKJ`/`CKK` direto. [código]
- No caminho em lote o modelo MVC não é acionado; a resposta não traz o objeto `participantProfile`. [código]

### Alteração de perfil de participante

- Corpo obrigatório: `description` e `participants`; cada participante traz `action` (`insert`, `update` ou `delete`), `code`, `store`, `type.code` e `key` (`code`, `store`, `type`) para localizar a linha. [código]
- Filtros: cada um com `action`, `type.code` e `items`; `id` é obrigatório em `update` e `delete`. Os itens seguem a mesma lógica. [código]
- Linha, filtro ou item não localizado gera erro com a identificação do que faltou. [código]
- Filtro que fica sem nenhum item é excluído automaticamente. [código]
- A alteração sempre usa o modelo `FISA164`, qualquer que seja a quantidade. [código]

### Exclusão de perfil de participante

- Perfil inexistente devolve 404. [código]
- Com 1.000 participantes ou mais (e gravação em lote disponível): a API verifica antes se alguma regra tributária da filial usa o perfil (`F2B_PERFPA`); se usar, recusa com "Existe regra tributaria vinculada a este perfil de participante. Exclusao nao permitida". Depois marca como excluídos `F22`, `CKK`, `CKJ` e `F20`, em uma transação. [código]
- Abaixo desse volume: usa o modelo `FISA164` em operação de exclusão. [código] O comentário do fonte diz que a verificação de `F2B` do caminho em lote replica "o check que o modelo faria". [inferência] (o bloqueio, nesse caminho, vem do próprio modelo e não está escrito nestes fontes)

### Perfil de produto

- Inclusão: `code`, `description` e `products` obrigatórios; perfil já existente é recusado com "Perfil de produto já cadastrado". [código]
- `origins` é opcional. Quando vem, a API apaga as origens sugeridas pelo modelo e mantém só as informadas; quando não vem, ficam todas as origens sugeridas (ver [[fisa166]]). [código]
- `filters` é opcional; só o primeiro elemento da lista é usado, porque o perfil de produto tem um único filtro (`CKJ_TIPO` = `3`). [código]
- As chaves do filtro são conferidas contra a lista de campos filtráveis do [[profile-optimizer]]; chave fora da lista é recusada com "Foram informados campos invalidos para o filtro", exceto `B1_COD_FR` e `B1_COD_TO`. [código]
- Alteração: itens de `products`, `origins` e `filters` com `action` igual a `insert`, `update`, `delete` ou `none`; produtos são localizados por `key` (código do produto) e origens por `key` (código da origem). [código]
- Inclusão, alteração e exclusão sempre usam o modelo `FISA166`; não há caminho em lote para produto. [código]

### Buscas de apoio à montagem do perfil

- `participants/search`: corpo com `type.code` (`1` ou `2`) e `items` (pares `key`/`value`). Só são aceitas as chaves da lista de campos filtráveis do tipo, mais as chaves de faixa; chave inválida devolve 400. [código]
- `products/search`: corpo com `items`. A busca ignora produtos bloqueados (`B1_MSBLQL`). [código]
- Regras de combinação iguais às do otimizador: chaves diferentes combinam por E; vários valores da mesma chave combinam por OU; `_FR` e `_TO` são limites inclusivos; `A1_COD_MUN`/`A2_COD_MUN` aceitam o formato `UF-código`. [código]
- Não há operador de negação nas buscas. [código]
- Tamanho de página na busca de participantes: padrão 15, máximo 500; com `context=bulkPreview` o máximo sobe para 10.000. Na busca de produtos o padrão é 15 e o fonte não impõe máximo. [código]
- A lista de participantes é devolvida em blocos (resposta fragmentada de 32 KB). [código]
- Os registros devolvidos pela busca vêm com status `2` (automatizado), prontos para serem enviados na inclusão do perfil. [código]

### Consultas

- Listagem (`GET` base): devolve `company`, `branch`, `code`, `description` e `status` de cada perfil, com `hasNext`, `total`, `page`, `pageSize` e `enableFilters`. Sem resultado, devolve 404. [código]
- A listagem não filtra por filial: traz perfis de todas as filiais da tabela e informa a filial de cada um. [código]
- `enableFilters` indica se os campos de status existem no dicionário (condição para usar filtros automáticos). [código]
- Consulta de um perfil de participante: participantes paginados (padrão 50, máximo 500 por página), com `name`, `type`, `status` e `key`, mais os filtros. [código]
- Consulta de um perfil de produto: devolve todos os produtos, as origens e o filtro, sem paginação. [código]

### Consultas de apoio (`lookup-data`)

Códigos aceitos e tabela consultada: `12`, `A2`, `02`, `60`, `21`, `S0` (tabelas genéricas `SX5`); `SYA` (países); `CC2SA1` e `CC2SA2` (municípios, com o campo extra `estcodmun` no formato `UF-código`); `SE4`; `SA4`; `SA3`; `ACY`; `F0G`; `WD2` e `SYD4` (NCM, tabela `SYD`); `F08`; `SBM`; `NNR`; `SF4`; `EL0`. Código fora da lista devolve 404 ("Consulta padrão não localizada"). [código]

## Valores de domínio

| Item | Valor | Significado |
| --- | --- | --- |
| `participants[].type.code`, `filters[].type.code` | `1` | Fornecedor. [código] |
| `participants[].type.code`, `filters[].type.code` | `2` | Cliente. [código] |
| filtro de produto (`CKJ_TIPO`) | `3` | Produto (fixo). [código] |
| `action` | `insert`, `update`, `delete` | Operação sobre a linha. [código] |
| `action` (só produto) | `none` | Linha sem alteração. [código] |
| `status.code` | `1`, `2`, `3`, `4` | Manual, automatizado, manual em conformidade, manual fora de conformidade; ver [[profile-optimizer]]. [código] |
| limite do caminho em lote | 1.000 | Quantidade de participantes a partir da qual inclusão e exclusão usam gravação direta. [código] |

## Relação com a planilha modelo

| Coluna da planilha | O que a API permite |
| --- | --- |
| PARTICIPANTE | Criar o perfil com lista explícita de clientes e fornecedores e, opcionalmente, com filtro automático (`CKJ`/`CKK`). [código] |
| PRODUTO | Criar o perfil com lista explícita de produtos, origens e, opcionalmente, filtro automático (por exemplo por NCM, chave `B1_POSIPI`). [código] |
| ORIGEM_DESTINO(UF) | Nada: não há rota. Usar [[fisa163]] ou [[fisa171]]. [código] |
| OPERACAO | Nada: não há rota. Usar [[fisa165]] ou [[fisa171]]. [código] |

Para uma ferramenta que preenche o ERP a partir da planilha, esta API é o caminho programático mais direto para os perfis de participante e de produto, com duas ressalvas: [inferência] (da cobertura das rotas e das regras acima)

- "exceto" continua sem representação: a busca e o filtro só têm igualdade, lista e faixa; ver [[excecoes-em-perfis]];
- o marcador "TODOS" passa pelas regras do modelo MVC no caminho normal; o envio de "TODOS" pela API não foi testado; ver "A validar".

## Pontos de atenção

- **Caminho em lote sem validação do modelo.** A partir de 1.000 participantes, a inclusão grava direto em `F20`, `F22`, `CKJ` e `CKK`. [código] As validações de linha do [[fisa164]] (participante existente, duplicidade, convivência com "TODOS") não são executadas nesse caminho. [inferência] (o modelo não é aberto no ramo em lote)
- **Cabeçalho gravado como automatizado.** No caminho em lote o perfil nasce com `F20_STATUS` = `2`, mesmo que as linhas tragam outro status. [código]
- **Quem envia o status é o chamador.** A API grava em `F22_STATUS`/`F24_STATUS` o que vier em `status.code`; não recalcula. [código]
- **Listagem multi-filial.** A consulta de todos os perfis não restringe pela filial, ao contrário das demais rotas. [código]
- **Filtro criado não varre o cadastro.** Gravar `CKJ`/`CKK` não inclui ninguém no perfil; a tela chamadora precisa buscar os registros (rotas `search`) e enviá-los na lista. Depois disso, só cadastros incluídos ou alterados são avaliados; ver [[profile-optimizer]]. [código]
- **Sem rota para regras.** Regras de cálculo, bases, alíquotas e escrituração não são tratadas aqui. [código]

## A validar

- Qual tela consome esta API (o comentário de [[fisa164]] cita PO-UI) e como ela é aberta no menu.
- Autenticação, perfil de acesso e configuração do serviço REST exigidos para estas rotas.
- Comportamento ao enviar o marcador `TODOS` como participante ou produto, no caminho normal e no caminho em lote.
- Se a exclusão pelo modelo `FISA164`/`FISA166` (abaixo de 1.000 itens, e sempre para produto) bloqueia perfil usado em regra tributária.
- Unicidade de participante no caminho em lote (lista com itens repetidos).
- Condição exata de "gravação em lote disponível" (`FWBulk():CanBulk()`), que depende do ambiente.

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/controllers/backoffice.fiscal.configurador.profiles.participant.controller.tlpp :: ParticipantProfileController (linha ~24)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/controllers/backoffice.fiscal.configurador.profiles.participant.controller.tlpp :: create (linha ~113)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/controllers/backoffice.fiscal.configurador.profiles.participant.controller.tlpp :: update (linha ~188)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/controllers/backoffice.fiscal.configurador.profiles.participant.controller.tlpp :: isValidSearchParticipantKey (linha ~598)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/controllers/backoffice.fiscal.configurador.profiles.product.controller.tlpp :: ProductProfileController (linha ~24)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/controllers/backoffice.fiscal.configurador.profiles.product.controller.tlpp :: validateUpdateFiltersRequest (linha ~472)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/controllers/backoffice.fiscal.configurador.profiles.lib.controller.tlpp :: ProfilesLibController (linha ~22)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/services/backoffice.fiscal.configurador.profiles.participant.service.tlpp :: create (linha ~70)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/services/backoffice.fiscal.configurador.profiles.participant.service.tlpp :: delete (linha ~154)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/services/backoffice.fiscal.configurador.profiles.participant.service.tlpp :: searchParticipants (linha ~279)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/services/backoffice.fiscal.configurador.profiles.product.service.tlpp :: createProduct (linha ~69)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/services/backoffice.fiscal.configurador.profiles.product.service.tlpp :: validateFiltersProduct (linha ~244)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/services/backoffice.fiscal.configurador.profiles.lib.service.tlpp :: getLookupData (linha ~56)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/repositories/backoffice.fiscal.configurador.profiles.participant.repository.tlpp :: deleteBulk (linha ~285)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/repositories/backoffice.fiscal.configurador.profiles.participant.repository.tlpp :: findAll (linha ~743)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/repositories/backoffice.fiscal.configurador.profiles.participant.repository.tlpp :: searchParticipants (linha ~1349)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/repositories/backoffice.fiscal.configurador.profiles.participant.repository.tlpp :: setbulkParticipants (linha ~1644)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/repositories/backoffice.fiscal.configurador.profiles.product.repository.tlpp :: addOrigins (linha ~234)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/repositories/backoffice.fiscal.configurador.profiles.product.repository.tlpp :: searchProducts (linha ~840)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/repositories/backoffice.fiscal.configurador.profiles.lib.repository.tlpp :: findLookup (linha ~57)

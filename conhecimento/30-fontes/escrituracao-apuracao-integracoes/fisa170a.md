---
titulo: FISA170A — Simulador do Configurador de Tributos
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/FISA170A.prw :: callConfig (linha ~10)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.calculation.simulator.controller.tlpp :: SimulatorCalculate (linha ~18)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.calculation.service.tlpp :: TaxCalculationService (linha ~20)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.operation.simulator.controller.tlpp :: SimulatorOperationController (linha ~20)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.operation.simulator.dao.tlpp :: SimulatorInvoiceDAO (linha ~13)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.reprocessing.service.tlpp :: SimulatorReprocessingManager (linha ~18)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.simulator.diagnose.controller.tlpp :: SimulatorDiagnose (linha ~17)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.simulator.utils.tlpp :: SimulatorTools (linha ~8)"
  - "Fonte: Livros Fiscais/mata930.prx :: simulatorReprocessing (linha ~2585)"
  - "Fonte: Livros Fiscais/matxfis.prx :: MaFisIni (linha ~297)"
  - "Fonte: Livros Fiscais/backoffice.fiscal.taxconfiguratorintegration.tciclass.tlpp :: TCIProcessing (linha ~17)"
tags: [configurador-tributos, simulador, rest, tlpp]
---

# FISA170A — Simulador do Configurador de Tributos

## Para que serve

O Simulador é uma tela web (aplicativo `configuradorfiscal`) aberta de dentro do Protheus, apoiada em rotas REST escritas em TLPP sob o prefixo `/api/fiscal/v1/simulator/`. `[código]` Ele oferece três operações e um conjunto de consultas de apoio:

| Operação | Rota | O que faz |
|---|---|---|
| Cálculo de operação hipotética | `POST /api/fiscal/v1/simulator/calculate` | Monta em memória um documento com participante, itens, CFOP e valores informados e devolve os tributos que as regras do Configurador calcularam, por item, com CST, valores de livro e lançamentos de ajuste. `[código]` |
| Diagnóstico de enquadramento | `POST /api/fiscal/v1/simulator/diagnose` | Para **uma** regra de cálculo, diz qual perfil ou condição impediu o enquadramento da operação informada. Detalhe em [[simulador-diagnostico]]. `[código]` |
| Comparação com nota já escriturada | `POST /api/fiscal/v1/simulator/operation/data-compare` | Recalcula em memória uma nota existente pelas regras do Configurador e põe o resultado lado a lado com os tributos gravados no livro fiscal (`SFT`). `[código]` |
| Consultas de apoio | 21 rotas `GET` | Listas de filiais, regras, CFOP, origens, produtos, clientes, fornecedores, séries, notas e participantes de notas, usadas para preencher a tela. `[código]` |

A lista completa de rotas, com parâmetros e respostas, está em [[simulador-rotas-rest]]. O uso do simulador para testar regra antes de liberar, inclusive de fora do ERP, está em [[simulador-como-validador]].

## Como acessar

- O fonte `FISA170A.prw` contém uma única função, `callConfig()`, que executa `FwCallApp("configuradorfiscal")`; o comentário do fonte diz que `FwCallApp` executa as classes em Angular no Protheus. `[código]`
- O nome a chamar é `callConfig`, não `FISA170A`: não existe função com o nome do arquivo. `[código]`
- Dentro da pasta `Configurador de Tributos` nenhum outro fonte chama `callConfig` nem cita `configuradorfiscal`; o `FISA170.PRW` (árvore do Configurador, ver [[fisa170]]) não tem nó para o simulador. `[código]` A entrada de menu que dispara `callConfig` não está nos fontes lidos — ver "A validar".
- O código do aplicativo web (telas) não faz parte dos fontes AdvPL/TLPP lidos; o que se documenta aqui é o lado servidor. `[código]`

## Tabelas e campos

O simulador **não grava em tabela**: nos fontes da pasta `Simulador` não há `RecLock`, `MaFisWrite` nem comando de atualização; há apenas consultas. `[código]`

| Alias | Campos usados | Uso no simulador |
|---|---|---|
| `F2B` | `F2B_REGRA`, `F2B_DESC`, `F2B_TRIB`, `F2B_ALTERA`, `F2B_STATUS`, `F2B_PERFPA`, `F2B_PERFPR`, `F2B_PEROD`, `F2B_PERFOP`, `F2B_VIGINI`, `F2B_VIGFIM` | Lista de regras de cálculo (`cfgrules`) e leitura dos perfis, vigência e status no diagnóstico. Cadastro em [[fisa160]]. `[código]` |
| `F2E` | `F2E_TRIB`, `F2E_DESC` | Descrição do tributo da regra, por junção com `F2B_TRIB`. `[código]` |
| `F21` | `F21_CODIGO`, `F21_UFORI`, `F21_UFDEST` | Perfil de origem/destino, lido no diagnóstico. `[código]` |
| `F22` | `F22_CODIGO`, `F22_TPPART`, `F22_CLIFOR`, `F22_LOJA` | Perfil de participante, lido no diagnóstico. `[código]` |
| `F23` | `F23_CODIGO`, `F23_CFOP` | Perfil de operação (CFOP), lido no diagnóstico. `[código]` |
| `F24` | `F24_CODIGO`, `F24_CDPROD` | Perfil de produto (produtos), lido no diagnóstico. `[código]` |
| `F25` | `F25_CODIGO`, `F25_ORIGEM` | Perfil de produto (origens), lido no diagnóstico. `[código]` |
| `SA1` / `SA2` | `A1_COD`, `A1_LOJA`, `A1_NOME`, `A1_TIPO`, `A1_EST` / `A2_COD`, `A2_LOJA`, `A2_NOME`, `A2_EST` | Listas de clientes e fornecedores; UF do participante no diagnóstico. `[código]` |
| `SB1` | `B1_COD`, `B1_DESC`, `B1_UM`, `B1_ORIGEM`, `B1_POSIPI`, `B1_MSBLQL` | Lista de produtos (não bloqueados) e dados do item na comparação. `[código]` |
| `SF1` / `SF2` | documento, série, participante, espécie, data, UF, valores | Listas de notas, séries e participantes por período. Só notas de tipo `N`. `[código]` |
| `SFT` | campos de base, alíquota e valor por tributo legado (`FT_BASEICM`, `FT_VALICM`, `FT_BASEPIS`…) | Lado "nota" da comparação. `[código]` |
| `SX5` | tabela `13` (CFOP) e tabela `S0` (origem do produto) | Listas de CFOP e de origem. `[código]` |
| `SM0` | filiais do grupo de empresas corrente | Lista de filiais; UF da filial (`M0_ESTENT`) no diagnóstico. `[código]` |

## Regras e validações

### Cálculo (`POST /api/fiscal/v1/simulator/calculate`)

Corpo JSON com duas chaves obrigatórias, `cabecalho` (objeto não vazio) e `itens` (lista com pelo menos um elemento); sem isso o serviço levanta a exceção "Objeto json inválido". `[código]`

| Chave | Campo | Uso |
|---|---|---|
| `cabecalho` | `filial` | Passa a ser a filial corrente (`cFilAnt`) durante o cálculo e é restaurada no fim. `[código]` |
| `cabecalho` | `data` | Texto convertido por `CToD` e gravado em `dDataBase` durante o cálculo. `[código]` |
| `cabecalho` | `codParticipante`, `lojaParticipante` | Código e loja do cliente ou fornecedor (parâmetros 1 e 2 de `MaFisIni`). `[código]` |
| `cabecalho` | `tipoParticipante` | `C` cliente, `F` fornecedor (parâmetro 3). `[código]` |
| `cabecalho` | `tipoOperacao` | Tipo da nota: `N`, `D`, `B`, `C`, `P`, `I` (parâmetro 4). `[código]` |
| `cabecalho` | `categoriaParticipante` | Tipo do cliente: `F` consumidor final, `L` produtor rural, `R` revendedor, `S` solidário, `X` exportação (parâmetro 5). `[código]` |
| `cabecalho` | `regrateste` | `T` faz o motor considerar regras com status "Em teste" (parâmetro 37 de `MaFisIni`). `[código]` |
| `cabecalho` | `frete`, `desconto`, `despesa`, `seguro` | Numéricos; quando maiores que zero alteram `NF_FRETE`, `NF_DESCONTO`, `NF_DESPESA`, `NF_SEGURO`. São comparados com zero sem teste de existência. `[código]` |
| `itens[]` | `codigo` | Código do produto. `[código]` |
| `itens[]` | `tes` | TES, opcional para o motor. `[código]` |
| `itens[]` | `cfop` | CFOP do item; depois de `MaFisAdd` o simulador força `IT_CF` com este valor, mesmo havendo TES. `[código]` |
| `itens[]` | `quantidade`, `valorUnitario`, `valorTotal` | Quantidade, preço unitário e valor da mercadoria. `[código]` |
| `itens[]` | `desconto`, `frete`, `despesa`, `seguro` | Valores do item. `[código]` |
| `itens[]` | `origemProduto` | Passado no parâmetro 28 de `MaFisAdd`; assume vazio se ausente. `[código]` |
| `itens[]` | `codigoServico`, `tpOper` | Opcionais: código de serviço e tipo da operação (comentado no fonte como `C6_OPER`). `[código]` |
| `itens[]` | `freteAutonomo`, `nfOri`, `serieOri`, `recnoOri` | Opcionais; recebem `0` ou vazio quando ausentes. `[código]` |

Sequência do processamento: verifica se a classe `TCIProcessing` existe no repositório; troca data e filial; chama `MaFisIni` com o indicador de tributos genéricos ligado (`lCalcTG`); chama `MaFisAdd` para cada item; lê os resultados pela classe `TCIProcessing`; chama `MaFisEnd`. `[código]` O motor está documentado em [[matxfis]].

Resposta (HTTP 200):

- `tributos` — totais por regra, no formato da planilha financeira: `codigo`, `descricao`, `base`, `aliquota`, `valor`, `nome`. Só entram linhas de tributo genérico (nome `TG`), ou seja, tributos calculados pelo Configurador; impostos do cálculo legado não aparecem. `[código]`
- `tributos_por_item` — por número do item e por código de regra: `cod_regra`, `desc_regra`, `base_trib`, `aliq_trib`, `val_trib`, `cst`, `valor_tributado`, `valor_isento`, `valor_outros`, `valor_nao_tribut`, `valor_diferido`, `valor_majorado`, `status` ("Em teste" quando o status da regra é `1`, senão "Aprovada"). `[código]`
- Um tributo só entra em `tributos_por_item` se tiver base, valor ou alíquota maior que zero, dedução de dependentes maior que zero ou indicador de valor zero ligado. `[código]`
- Item sem nenhuma regra enquadrada traz a chave `Aviso` com o texto "Não há tributos calculados pelo configurador de tributos". `[código]`
- `lancamentos_por_item` — por item, `ajustes[]` e `declaratorios[]` (valores declaratórios), cada um com `item`, `sequencia`, `codigo`, `base_calculo`, `aliquota`, `valor`, `sistema`, `outros_valores`, `observacao`, `cod_regra`; sem lançamentos, vem `Aviso` com "Não houve lançamentos.". Só entram lançamentos originados do Configurador. `[código]` A origem desses códigos está em [[fisa178]] e [[codigos-de-ajuste-e-cbenef]].

Erros: corpo vazio ou que não é JSON devolve 400; qualquer exceção do processamento devolve 500 com a descrição do erro (por exemplo dependência `TCIProcessing` ausente ou JSON sem `cabecalho`/`itens`). `[código]`

### Comparação com nota (`POST /api/fiscal/v1/simulator/operation/data-compare`)

Corpo JSON:

| Chave | Campo | Uso |
|---|---|---|
| `configuracao` | `filial` | Filial corrente durante o processamento e filtro da nota. `[código]` |
| `configuracao` | `dataoperacao` | Data-base durante o processamento (`CtoD`). `[código]` |
| `configuracao` | `tipomovimento` | `S` saída; qualquer outro valor é tratado como entrada. `[código]` |
| `configuracao` | `considerateste` | `S` considera regras "Em teste". `[código]` |
| `nota` | `emissao`, `serie`, `numero` | Identificam a nota; `emissao` vira data inicial e final do reprocessamento. `[código]` |
| `participante` | `codigo`, `loja` | Cliente ou fornecedor da nota. `[código]` |

Processamento:

1. Procura a nota no livro por item (`SFT`) por filial, tipo de movimento, série, número, participante e loja. Não achou: código 103, "A nota fiscal informada não foi encontrada!". `[código]`
2. Executa o reprocessamento fiscal `MATA930` em modo automático, limitado àquela nota, passando o gerenciador do simulador. `[código]`
3. Com o gerenciador presente, o `MATA930` liga o cálculo de tributos genéricos e, se pedido, as regras em teste, e **pula** a exclusão de `SFT`/`SF3`, a gravação do livro (`MaFisWrite`, `MaFisAtuSF3`), os lançamentos (`MAFISCDA`) e o ponto de entrada `MT930SF3`; ao fim de cada nota entrega o resultado em memória ao gerenciador. `[código]` Os pontos de entrada `MTA930F1` e `MTA930F2`, executados no início do laço de cada nota, **não** estão sob essa guarda e continuam rodando na simulação. `[código]` — `Livros Fiscais/mata930.prx`, laços de entrada e de saída.
4. Na carga da nota, o motor reaplica a TES de cada item (`D1_TES` ou `D2_TES`) para forçar o cálculo dos tributos genéricos. `[código]`
5. Se a simulação não gerou nenhum tributo: código 104, mensagem de que os dados da nota não enquadraram regras do Configurador. `[código]`

Resposta (HTTP 200): `cabecalho` (`especie`, `participante`, `serie`, `numero`), `simulacao.tributos` (totais simulados), `nota.tributos` (totais lidos do livro) e `itens`, indexado por item com quatro dígitos, com `codigo`, `descricao`, `NCM`, `tributos` e `outros_tributos`. `[código]`

- Cada tributo carrega `origem` ("Configurador" ou "Nota"), `tributo`, `cod_regra`, `desc_regra`, `base_trib`, `aliq_trib`, `val_trib`, `cst`, os seis valores de livro e `status`. `[código]`
- `tributos` reúne os tributos presentes dos dois lados (mesmo ID TOTVS de tributo); `outros_tributos` reúne os que existem só de um lado. `[código]`
- O lado "Nota" vem de campos legados da `SFT` e só entra quando a soma de base, valor, tributado, isento e outros é maior que zero. `[código]`
- O lado "Nota" cobre os IDs TOTVS 000002, 000003, 000005 a 000012, 000015, 000016, 000018 a 000028, 000036 a 000038, 000040 a 000046 e 000056; IBS, CBS e IS (000060 a 000063) não têm leitura do lado da nota, portanto aparecem só como simulados em `outros_tributos`. `[código]`

Erros: 400 para corpo vazio (código 101) ou JSON inválido (código 100); 404 para os códigos 103 e 104; 500 para os demais, com `code`, `message` e `detailedMessage`. `[código]`

### Diagnóstico (`POST /api/fiscal/v1/simulator/diagnose`)

Recebe `cabecalho` (com `codRegra`) e `itens`; devolve `items[]` com as não conformidades da regra informada. Contrato e lista de motivos em [[simulador-diagnostico]]. `[código]`

### Consultas de apoio

Todas são `GET`, paginadas por `page` e `pageSize`, e devolvem `items`, `hasNext` e `nextPageHref`; a variante `/:id` devolve um único objeto. `[código]` Tabela em [[simulador-rotas-rest]].

## Valores de domínio

- `F2B_STATUS`: `1` regra em teste; `2` ou vazio regra aprovada (legenda do browse em `FISA170.PRW`). `[código]`
- `F2B_ALTERA`: `2` versão vigente da regra (não alterada); `1` versão antiga guardada no histórico. A lista de regras do simulador só traz `F2B_ALTERA = '2'`. `[código]`
- `tipoParticipante`: `C` ou `F`. `tipoOperacao`: `N`, `D`, `B`, `C`, `P`, `I`. `regrateste`: `T` para incluir regras em teste. `tipomovimento` / `tipoMovimento`: `E` ou `S`. `[código]`

ID TOTVS de tributo e nome curto usados na comparação (`getTotvsIdTaxes`): `[código]`

| ID | Tributo | ID | Tributo | ID | Tributo |
|---|---|---|---|---|---|
| 000001 | INSS - prod. rural | 000022 | IPI | 000043 | COFINS - retenção |
| 000002 | GILRAT - FUNRURAL | 000023 | CIDE | 000044 | COFINS ST |
| 000003 | SENAR | 000024 | CPRB | 000045 | PIS - retenção |
| 000004 | AFRMM | 000025 | FEEF | 000046 | PIS ST |
| 000005 | FABOV | 000026 | CSLL | 000047 | ISS bitributado |
| 000006 | FACS | 000027 | PROTEGE-GO | 000048 | PIS - majoração |
| 000007 | FAMAD | 000028 | FUMIPQ | 000049 | COFINS - majoração |
| 000008 | FASE/MT | 000029 | Créd. presumido ICMS | 000051 | Frete autônomo |
| 000009 | FETHAB | 000030 | Créd. presumido prest. serviço | 000052 | ICMS ZFM |
| 000010 | FUNDERSUL | 000031 | PRODEPE | 000053 | PIS ZFM |
| 000011 | FUNDESA | 000032 | Créd. presumido carga tributária | 000054 | COFINS ZFM |
| 000012 | IMA/MT | 000036 | INSS patronal | 000056 | ICMS ST |
| 000013 | SEST/SENAT | 000037 | DIFAL | 000057 | Frete embarcador |
| 000014 | TPDP | 000038 | ICMS complementar | 000058 | Crédito outorgado |
| 000015 | PIS - apuração | 000039 | Antecipação de ICMS | 000059 | ICMS monofásico |
| 000016 | COFINS - apuração | 000040 | FECP | 000060 | IBS UF |
| 000017 | II | 000041 | FECP ST | 000061 | IBS municipal |
| 000018 | IRRF | 000042 | FECP complementar | 000062 | CBS |
| 000019 | INSS | | | 000063 | IS |
| 000020 | ISS | | | | |
| 000021 | ICMS | | | | |

## Relação com a planilha modelo

| Coluna da planilha | Onde aparece no simulador |
|---|---|
| CFOP | Entrada `itens[].cfop` do cálculo e do diagnóstico; o diagnóstico confere o CFOP contra `F23_CFOP` do perfil de operação da regra (`F2B_PERFOP`). `[código]` |
| CST | Saída `tributos_por_item.<item>.<regra>.cst`. `[código]` |
| Regra (código) | Entrada `cabecalho.codRegra` do diagnóstico (`F2B_REGRA`) e chave de `tributos_por_item`. `[código]` |
| Base, alíquota e valor esperados | Saídas `base_trib`, `aliq_trib`, `val_trib`. `[código]` |
| Livro/Incidência | Os campos `valor_tributado`, `valor_isento`, `valor_outros`, `valor_nao_tribut`, `valor_diferido` e `valor_majorado` mostram em que coluna do livro o valor caiu. `[inferência]` — correspondência deduzida do nome dos campos; a regra de escrituração em si não é devolvida. |
| Códigos de ajuste | Saída `lancamentos_por_item.<item>.ajustes[].codigo` e `declaratorios[].codigo`. `[código]` |
| cClassTrib, Indicador de Operação | **Não são devolvidos** pelas rotas do simulador: a classe `TCIProcessing` monta `cclasstrib` e `indicador_operacao` no detalhe do livro, mas o controlador do simulador repassa só o CST e os seis valores. `[código]` |
| Regra de Apuração, Código da Escrituração, Total NF/Duplicata | Não são devolvidos pelas rotas do simulador. `[código]` Ver [[regra-de-apuracao]]. |

## Pontos de atenção

- O cálculo usa as regras **já gravadas** no ambiente. O corpo da requisição não carrega definição de regra, só códigos de cadastro. `[código]`
- A resposta do cálculo traz apenas tributos do Configurador. Uma operação tributada só pelo legado (TES) volta com `Aviso` em todos os itens. `[código]`
- O CFOP informado prevalece sobre o que a TES sugeriria, porque o simulador altera `IT_CF` depois de adicionar o item. `[código]` Em documento real o CFOP sai da TES e das regras do documento; ver [[cfop-de-entrada-na-importacao-de-xml]].
- Na lista de regras (`cfgrules`), `filter` é comparação exata com `F2B_REGRA`, e regras com `F2B_ALTERA` vazio ficam fora, embora a árvore do Configurador aceite vazio ou `2`. `[código]`
- Nas listas de CFOP e de origem, a página 2 começa na posição `page × pageSize` (20, com `pageSize` 10), pulando as posições 11 a 19. `[código]` Quem consome a API de fora deve pedir a lista inteira em uma página.
- As rotas `/cfop/:id`, `/orige/:id` e `/products/:id` sinalizam "não encontrado" com `code: 400` no corpo, sem alterar o status HTTP no fonte. `[código]`
- A comparação com nota só lista notas de tipo `N` e depende de a nota ter registro em `SFT`. `[código]`
- O `MATA930` só segue pelo caminho automático com 13 parâmetros quando a execução é sem interface (`IsBlind`), o que é o caso de uma requisição REST. `[inferência]` — o teste do fonte aceita 11 parâmetros ou execução sem interface; o simulador envia 13.

## A validar

- Qual item de menu (e em qual módulo) chama `callConfig`; o cadastro de menus não está nos fontes lidos.
- Formato exato das datas aceitas (`cabecalho.data`, `configuracao.dataoperacao`, `nota.emissao`): o fonte usa `CtoD`, que depende do formato de data do ambiente; presume-se `dd/mm/aaaa`.
- Comportamento quando `regrateste` não é enviado no cálculo (o fonte compara a chave com `T` sem testar existência).
- Regras em teste: conferido que a consulta de enquadramento (`Livros Fiscais/CONFXFIS.prw :: QryTribGen`) acrescenta `F2B_STATUS <> '1'` quando o campo existe e a chamada não pede regras em teste. `[código]` Falta conferir os caminhos que não passam por essa consulta (por exemplo a lista de retenções de `FisRetTG`, que não filtra status). Ver [[enquadramento-de-regras]].
- Se customizações nos pontos de entrada `MTA930F1`/`MTA930F2` do ambiente gravam dados; se gravarem, a comparação com nota deixa de ser somente leitura.
- Requisitos de autenticação e de preparação de ambiente das rotas (não há tratamento explícito nos fontes do simulador).

## Fontes

- `Livros Fiscais/Configurador de Tributos/Simulador/FISA170A.prw :: callConfig (linha ~10)`
- `Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.calculation.simulator.controller.tlpp :: calculate (linha ~61), makeRequestJson (linha ~90), runCalcProcess (linha ~114), prepareItemsToCalc (linha ~142), setCalcResult (linha ~202), setDataItems (linha ~225), setDataAdjustments (linha ~299)`
- `Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.calculation.service.tlpp :: checkDependencies (linha ~77), checkData (linha ~96), startCalculationEngine (linha ~122), runCalculationEngine (linha ~156), getGenericTaxes (linha ~229), getGenericTaxesPerItem (linha ~254), getAdjustments (linha ~285)`
- `Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.operation.simulator.controller.tlpp :: dataToCompare (linha ~93), createRequestJson (linha ~148), findInvoice (linha ~191), prepareSimulation (linha ~225), getDataToCompare (linha ~263), getItemData (linha ~361), setSimulationDataItems (linha ~528), organizeItemTaxes (linha ~660), setTaxes (linha ~772), getTotvsIdTaxes (linha ~849)`
- `Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.operation.simulator.dao.tlpp :: loadInvoices (linha ~54), getTaxesPerItem (linha ~361)`
- `Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.reprocessing.service.tlpp :: runReprocessing (linha ~81), loadReprocessingTaxes (linha ~95), setF2Bteste (linha ~178)`
- `Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.simulator.utils.tlpp :: setSystemDate (linha ~43), setBranch (linha ~75)`
- `Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.api.cfgrules.tlpp :: GetCfgRulesCodes (linha ~157)`
- `Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.api.cfop.tlpp :: SimuCfop (linha ~54), SimuCfopId (linha ~144)`
- `Livros Fiscais/mata930.prx :: MATA930 (linha ~94), A930RPEntrada (linhas ~400 a ~640), A930RPSaida (linhas ~1116 a ~1240), Ma930Param (linha ~1292), simulatorReprocessing (linha ~2585)` — consultado para entender a chamada.
- `Livros Fiscais/matxfis.prx :: MaFisIni (linha ~297, parâmetros 33 e 37), MaFisIniNF (linhas ~6152, ~6391 e ~6743)` — consultado para entender a chamada.
- `Livros Fiscais/backoffice.fiscal.taxconfiguratorintegration.tciclass.tlpp :: dataItems (linha ~703), setSpreadsheetData (linha ~813), setBookDetail (linha ~926), setTaxAdjustments (linha ~1087)` — consultado para o formato da resposta.
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW (linhas ~584 a ~586 e ~754)` — legenda de `F2B_STATUS` e filtro de `F2B_ALTERA`.
- `Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW (linhas ~1450 a ~1456)` — significado de `F2B_ALTERA`.

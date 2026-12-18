---
titulo: Simulador do Configurador de Tributos — rotas REST
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.calculation.simulator.controller.tlpp :: SimulatorCalculate:calculate (linha ~61)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.simulator.diagnose.controller.tlpp :: SimulatorDiagnose:diagnose (linha ~53)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.operation.simulator.controller.tlpp :: dataToCompare (linha ~93)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.api.cfgrules.tlpp :: GetCfgRulesCodes (linha ~157)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.api.cfop.tlpp :: SimuCfop (linha ~54)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.operation.simulator.dao.tlpp :: SimulatorInvoiceDAO:loadInvoices (linha ~54)"
tags: [configurador-tributos, simulador, rest, api]
---

# Simulador do Configurador de Tributos — rotas REST

Todas as rotas têm o prefixo `/api/fiscal/v1/simulator/` e são declaradas por anotação nos fontes TLPP da pasta `Simulador`. São 3 rotas `POST` (processamento) e 21 rotas `GET` (consultas de apoio). Nenhuma grava em tabela. `[código]` Visão geral da rotina em [[fisa170a]]; uso como validador em [[simulador-como-validador]].

## Rotas de processamento (POST)

| Método e caminho | O que faz | Corpo (resumo) | Resposta (resumo) |
|---|---|---|---|
| `POST /api/fiscal/v1/simulator/calculate` | Calcula uma operação hipotética com o motor fiscal e devolve os tributos do Configurador. `[código]` | `cabecalho` + `itens[]` | `tributos`, `tributos_por_item`, `lancamentos_por_item` |
| `POST /api/fiscal/v1/simulator/diagnose` | Para **uma** regra de cálculo, lista os motivos pelos quais a operação informada não se enquadra. `[código]` | `cabecalho` (com `codRegra`) + `itens[]` | `items[]` de não conformidades |
| `POST /api/fiscal/v1/simulator/operation/data-compare` | Recalcula em memória uma nota já escriturada e compara com o que está no livro. `[código]` | `configuracao`, `nota`, `participante` | `cabecalho`, `simulacao`, `nota`, `itens` |

### `calculate` — corpo

`[código]` em todos os campos abaixo.

| Onde | Campo | Conteúdo |
|---|---|---|
| `cabecalho` | `filial` | Filial em que o cálculo roda |
| `cabecalho` | `data` | Data da operação (texto, formato de data do ambiente) |
| `cabecalho` | `codParticipante`, `lojaParticipante` | Cliente ou fornecedor |
| `cabecalho` | `tipoParticipante` | `C` cliente, `F` fornecedor |
| `cabecalho` | `tipoOperacao` | Tipo da nota: `N`, `D`, `B`, `C`, `P`, `I` |
| `cabecalho` | `categoriaParticipante` | Tipo do cliente: `F`, `L`, `R`, `S`, `X` |
| `cabecalho` | `regrateste` | `T` inclui regras com status "Em teste" |
| `cabecalho` | `frete`, `desconto`, `despesa`, `seguro` | Valores do documento |
| `itens[]` | `codigo` | Produto |
| `itens[]` | `tes` | TES (opcional) |
| `itens[]` | `cfop` | CFOP; prevalece sobre o da TES |
| `itens[]` | `quantidade`, `valorUnitario`, `valorTotal` | Quantidade e valores |
| `itens[]` | `desconto`, `frete`, `despesa`, `seguro` | Valores do item |
| `itens[]` | `origemProduto` | Origem da mercadoria |
| `itens[]` | `codigoServico`, `tpOper`, `freteAutonomo`, `nfOri`, `serieOri`, `recnoOri` | Opcionais |

### `calculate` — resposta (HTTP 200)

- `tributos[]`: `codigo`, `descricao`, `base`, `aliquota`, `valor`, `nome` — totais por regra. `[código]`
- `tributos_por_item.<item>.<regra>`: `cod_regra`, `desc_regra`, `base_trib`, `aliq_trib`, `val_trib`, `cst`, `valor_tributado`, `valor_isento`, `valor_outros`, `valor_nao_tribut`, `valor_diferido`, `valor_majorado`, `status` ("Em teste" ou "Aprovada"). Item sem regra enquadrada traz `Aviso`. `[código]`
- `lancamentos_por_item.<item>`: `ajustes[]` e `declaratorios[]`, cada um com `item`, `sequencia`, `codigo`, `base_calculo`, `aliquota`, `valor`, `sistema`, `outros_valores`, `observacao`, `cod_regra`. `[código]`
- Erros: 400 (corpo vazio ou JSON inválido); 500 com a descrição da exceção. `[código]`

### `diagnose` — corpo e resposta

| Onde | Campo | Conteúdo |
|---|---|---|
| `cabecalho` | `codRegra` | Código da regra de cálculo (`F2B_REGRA`) a diagnosticar |
| `cabecalho` | `filial` | Filial usada nas consultas |
| `cabecalho` | `data` | Data da operação, comparada com a vigência da regra |
| `cabecalho` | `codParticipante`, `lojaParticipante`, `tipoParticipante` | Participante (`F` fornecedor; outro valor, cliente) |
| `cabecalho` | `tipoMovimento` | `E` entrada; outro valor, saída |
| `cabecalho` | `regrateste` | `T` aceita regra em teste |
| `itens[]` | `item`, `codigo`, `cfop`, `origemProduto` | Número do item, produto, CFOP e origem |

Resposta (HTTP 200): `items[]`, cada elemento com `item`, `naoconformidade`, `regrasdocadastro`, `dadosdaoperacao`, `sugestaodevalidacao`, `codigodoperfil`. Sem nenhuma não conformidade, vem um único elemento "Cenário válido". Erros: 400 (corpo vazio ou JSON inválido), 500 (exceção). `[código]` Detalhe em [[simulador-diagnostico]].

### `operation/data-compare` — corpo e resposta

| Onde | Campo | Conteúdo |
|---|---|---|
| `configuracao` | `filial`, `dataoperacao`, `tipomovimento` (`S` saída; outro, entrada), `considerateste` (`S` inclui regras em teste) | Contexto |
| `nota` | `emissao`, `serie`, `numero` | Identificação da nota |
| `participante` | `codigo`, `loja` | Cliente ou fornecedor |

Resposta (HTTP 200): `cabecalho` (`especie`, `participante`, `serie`, `numero`), `simulacao.tributos`, `nota.tributos` e `itens.<item>` com `codigo`, `descricao`, `NCM`, `tributos` (presentes dos dois lados) e `outros_tributos` (só de um lado); cada tributo com `origem` ("Configurador" ou "Nota"), `tributo`, `cod_regra`, `desc_regra`, `base_trib`, `aliq_trib`, `val_trib`, `cst`, valores de livro e `status`. Erros: 400 (códigos 100 e 101), 404 (103 nota não encontrada; 104 nenhuma regra enquadrada), 500. `[código]`

## Rotas de consulta (GET)

Padrão das listas: parâmetros `page` e `pageSize`; resposta com `items`, `hasNext` e `nextPageHref`. A variante `/:id` devolve um objeto só. `[código]`

| Caminho (após o prefixo) | Parâmetros de consulta | Campos de cada item | Origem |
|---|---|---|---|
| `branches` e `branches/:id` | `filter` (código exato da filial), `page`, `pageSize` (padrão 30) | `id`, `company`, `description` | Filiais do grupo de empresas corrente com acesso do usuário `[código]` |
| `cfgrules` e `cfgrules/:id` | `filter` (código **exato** da regra), `filial`, `page`, `pageSize` (padrão 10) | `id` (`F2B_REGRA`), `ruledescription`, `tax` (`F2B_TRIB`), `taxdescription` | `F2B` com `F2B_ALTERA = '2'`, junto de `F2E` `[código]` |
| `cfop` e `cfop/:id` | `filter`, `type` (`E` traz CFOP iniciados por 1 a 4; `S`, por 5 em diante), `page`, `pageSize` (padrão 10) | `id`, `descfop` | Tabela 13 do `SX5` `[código]` |
| `orige` e `orige/:id` | `filter`, `page`, `pageSize` (padrão 10) | `id`, `descorig` | Tabela `S0` do `SX5` (ver [[fisa170a]]) `[código]` |
| `products` e `products/:id` | `filter` (início do código), `filial`, `page`, `pageSize` (padrão 10) | `id`, `descit`, `unitit`, `orige`, `origdesc` | `SB1`, não bloqueados `[código]` |
| `customer` e `customer/:id` | `filter` (início do código), `filial`, `page`, `pageSize` (padrão 30) | `id`, `store`, `description`, `type` (`A1_TIPO`) | `SA1` `[código]` |
| `vendor` e `vendor/:id` | `filter` (início do código), `filial`, `page`, `pageSize` (padrão 30) | `id`, `store`, `description`, `type` (vazio) | `SA2` `[código]` |
| `invoices` e `invoices/:id` | **obrigatórios:** `filial`, `tipomovimento`, `periodoinicio`, `periodofim`; opcionais: `participante`, `serie`, `filter`, `page`, `pageSize` (padrão 10) | `invoice`, `serie`, `participant`, `store`, `companyname`, `typeofinvoice`, `issuedate`, `state`, `grossvalue`, `netvalue` | `SF1` (por data de digitação) ou `SF2` (por emissão), tipo `N` `[código]` |
| `invoice-series` e `invoice-series/:id` | os mesmos obrigatórios; opcionais: `participante`, `filter`, `page`, `pageSize` | `idserie` | Séries das notas do período `[código]` |
| `invoice-participants` e `invoice-participants/:id` | os mesmos obrigatórios; opcionais: `serie`, `filter`, `page`, `pageSize` | `participant`, `store`, `companyname` | Participantes das notas do período `[código]` |
| `check-field/:field` | — | `field` (existe) ou `code` 404 com mensagem | Dicionário `SX3` `[código]` |

Contagem: dez pares lista + `/:id` e a rota `check-field`, 21 no total. `[código]`

## Particularidades que afetam quem consome de fora

- Nas rotas de notas, sem os quatro parâmetros obrigatórios a resposta é `code: 400`, "Parâmetros da consulta não atendidos". `[código]`
- `cfop/:id`, `orige/:id` e `products/:id` informam "não encontrado" com `code: 400` dentro do corpo. `[código]`
- Em `cfop` e `orige`, a partir da página 2 a posição inicial é `page × pageSize`, o que pula registros; pedir tudo em uma página evita o problema. `[código]`
- `cfgrules` não faz busca parcial: `filter` e `:id` comparam o código inteiro. Para listar todas as regras, paginar sem `filter`. `[código]`
- `cfgrules` ignora regras com `F2B_ALTERA` diferente de `2`. `[código]`

## Outras portas REST do recorte

Os cadastros em MVC deste recorte publicam o modelo como recurso REST do framework: `FISA169` (regra de apuração), `FISA173`, `FISA174`, `FISA174AJU`, `FISA174DET` (apuração), `FISA176` (regra de título), `FISA177`, `FISA178` (cadastro de mensagem), `FISA181` (regra de ajuste de lançamento) e `MATA041` (regra de custo). `[código]` — declaração `PUBLISH MODEL REST NAME` no início de cada fonte. O caminho e o formato dessas chamadas são definidos pelo framework, não por estes fontes. `[inferência]` — a declaração só nomeia o recurso; ver "A validar".

## A validar

- Autenticação exigida pelo servidor REST e configuração necessária para as rotas responderem (nada disso é tratado nos fontes do simulador).
- Formato de data aceito (`data`, `dataoperacao`, `emissao`, `periodoinicio`, `periodofim`).
- Caminho, verbos e formato dos recursos publicados por `PUBLISH MODEL REST NAME` nesta release.
- Valores aceitos em `tipomovimento` nas rotas de notas (presume-se `E` e `S`).
- `operation/data-compare` executa o `MATA930` com as gravações suprimidas, mas os pontos de entrada `MTA930F1` e `MTA930F2` continuam sendo chamados (`Livros Fiscais/mata930.prx`); verificar se o ambiente tem customização neles antes de usar a rota em produção.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.calculation.simulator.controller.tlpp` — `calculate` (linha ~61).
- `.../Simulador/backoffice.fiscal.simulator.diagnose.controller.tlpp` — `diagnose` (linha ~53); `.../backoffice.fiscal.simulator.diagnose.service.tlpp` — `runDiagnosisEngine` (linha ~93).
- `.../Simulador/backoffice.fiscal.operation.simulator.controller.tlpp` — `dataToCompare` (linha ~93); `.../backoffice.fiscal.operation.simulator.dao.tlpp` — `loadInvoices` (linha ~54).
- `.../Simulador/backoffice.fiscal.api.branches.tlpp` (linhas ~14, ~38, ~126), `api.cfgrules.tlpp` (linhas ~13, ~37, ~157), `api.cfop.tlpp` (linhas ~13, ~32, ~54), `api.orige.tlpp` (linhas ~12, ~30), `api.products.tlpp` (linhas ~15, ~36, ~183), `api.customer.tlpp` (linhas ~13, ~37, ~157), `api.vendor.tlpp` (linhas ~13, ~37, ~157), `api.invoices.tlpp` (linhas ~13, ~26, ~40), `api.invoiceseries.tlpp` (linhas ~13, ~26), `api.invoiceparticipants.tlpp` (linhas ~13, ~26), `api.checkfield.tlpp` (linha ~11).

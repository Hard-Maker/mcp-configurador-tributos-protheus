---
titulo: COMXCOL — Importador XML / Monitor TOTVS Colaboração
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: COMXCOL (linha ~33)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: MenuDef (linha ~231)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: COMCOLVIN (linha ~284)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: MontaTela (linha ~526)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: ColLoadImp (linha ~1601)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: COMCOLGER (linha ~1792)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: ProcDocs (linha ~1977)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: COMCOLTES (linha ~2607)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: MontaSD1 (linha ~3172)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: ImportCol (linha ~6313)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: ComXTudoOk (linha ~6492)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: ColAtuImp (linha ~7219)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: ColConDHJ (linha ~7571)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: COLCLALOT (linha ~8843)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: COMCOLIMP (linha ~9200)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL2.PRW :: ImpXMLNFsT (linha ~50)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL2.PRW :: ImpXTra (linha ~1690)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL2.PRW :: MtTribNf (linha ~2164)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/SCHEDCOMCOL.prw :: SchedComCol (linha ~25)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/MATA140I.PRW :: ImpXML_NFe (linha ~24)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/MATA116I.PRW :: ImpXML_Cte (linha ~22)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/mata103.prw :: MATA103 (linhas ~2962, ~3107, ~3608) e a103AtTrib (linha ~28730)"
tags: [configurador-tributos, importador-xml, totvs-colaboracao, documento-de-entrada, cfop, tes, ibs-cbs]
---

# COMXCOL — Importador XML / Monitor TOTVS Colaboração

## Para que serve

`COMXCOL.PRW` reúne o monitor e os motores de Compras que recebem o XML de documentos emitidos por terceiros e os transformam em documento de entrada. O cabeçalho do fonte o descreve como "funções do monitor e engines de Compras para TOTVS Colaboração ou Importador XML". `[código]`

`COMXCOL2.PRW` é a continuação do mesmo fonte: importação de NFS-e vinda do TOTVS Transmite, cadastro automático, gravação em massa dos tributos do XML e a montagem do JSON de tributos entregue ao motor fiscal na classificação. `[código]`

O processo tem duas etapas separadas, e é isso que explica de onde saem CFOP, TES e produto:

1. **XML → registro de importação.** O XML é lido e gravado nas tabelas de trabalho `SDS` (cabeçalho) e `SDT` (itens), mais `DKM` (IBS, CBS e IS informados no XML). Nada é escriturado nesta etapa. `[código]`
2. **Registro de importação → documento.** A partir de `SDS`/`SDT` o sistema monta os vetores de cabeçalho e itens e executa, por rotina automática, a pré-nota ([[mata140]]) ou o documento de entrada classificado ([[mata103]]), que gravam `SF1`/`SD1`. `[código]`

### Ordem das funções

| Passo | Função | O que faz |
|---|---|---|
| 1 | `SchedComCol` (SCHEDCOMCOL.prw, linha ~25) | Job agendado. Busca na fila `CKO` os documentos pendentes da filial, por código de fila (109, 214, 273, 319, filtrados por `MV_COLEDI`), e chama `ImportCol` para cada um. Marca a fila como processada, com erro ou pendente. `[código]` |
| 2 | `ImportCol` (COMXCOL.PRW, linha ~6313) | Faz o parse do XML, identifica a filial (`DirFilial`, linha ~6159) e escolhe o importador pela tag raiz. `[código]` |
| 3 | `ImpXML_NFe` (MATA140I.PRW, linha ~24), `ImpXML_Cte` (MATA116I.PRW, linha ~22), `ImpXMLNFsT` (COMXCOL2.PRW, linha ~50) e demais | Validam o XML, convertem fornecedor e produto, definem o tipo do documento e gravam `SDS`, `SDT` e `DKM`. `[código]` |
| 4 | `ColAtuImp` (COMXCOL.PRW, linha ~7219) | Para cada item que já tem TES, simula o documento de entrada só para calcular impostos e o CFOP de entrada. `[código]` |
| 5 | `ProcDocs` (COMXCOL.PRW, linha ~1977) | Gera o documento. É chamado sozinho logo após a importação quando `MV_COMCOL1` é 1 ou 2, ou pelo usuário na opção "Gerar Docto" (`COMCOLGER`, linha ~1792). `[código]` |
| 6 | `MontaSF1` (linha ~2944) e `MontaSD1` (linha ~3172) | Montam cabeçalho e itens a partir de `SDS`/`SDT`. A TES de cada item vem de `COMCOLTES` (linha ~2607). `[código]` |
| 7 | `MSExecAuto` de `MATA140` ou `MATA103` | Grava a pré-nota ou o documento classificado. Sucesso grava `DS_STATUS = "P"`; erro grava `DS_STATUS = "E"` e o texto em `DS_DOCLOG`. `[código]` |

### Importador escolhido pela tag raiz do XML

| Tag raiz | Documento | Função chamada |
|---|---|---|
| `NFEPROC` ou `NFE` | NF-e | `ImpXML_NFe` ([[mata140i]]) `[código]` |
| `CTE`, `CTEPROC`, `CTESIMPPROC` | CT-e | `GFEA118XML` quando `MV_INTGFE` está ligado e `MV_INTGFE2 = "1"`; caso contrário `ImpXML_CTe` ([[mata116i]]) `[código]` |
| `CTEOSPROC` | CT-e OS | `ImpXMLCTeOS` `[código]` |
| `INVOIC_NFE_COMPL` | Aviso de embarque | `ImpXML_Ave` `[código]` |
| `PROCNEOGRIDNFSE` | NFS-e (TOTVS Colaboração) | `ImpXML_NFs` ([[mata140i]]) `[código]` |
| `PROCTRANSMITENFSE` | NFS-e (TOTVS Transmite) | `ImpXMLNFsT` (COMXCOL2.PRW) `[código]` |

XML com erro de sintaxe gera a ocorrência COM001; XML que não se encaixa em nenhum tipo gera COM059. `[código]`

## Como acessar

- Função `COMXCOL()`. O título da tela é "Importador XML" quando `MV_IMPXML` está ligado e o campo `CKO_ARQXML` existe; caso contrário é "Monitor TOTVS Colaboração". `[código]`
- A tela é um browse com marcação sobre a tabela `SDS`, filtrado pelas perguntas do grupo `MTA140I`. `[código]`
- Opções do menu: Pesquisar, Visualizar, Alterar/Vinc. Docto (`COMCOLVIN`), Gerar Docto (`COMCOLGER`), Excluir, Reprocessar (`COMCOLREP`), Legenda e Ferramenta de Auxílio. Com a integração TOTVS Transmite ativa e o campo `DS_CLALOT` criado, aparecem também Classificação em Lote (`COMCOLLOT`) e Atualizar Status Transmite. `[código]`
- Execução sem tela: o job `SchedComCol` importa a fila; a própria `COMXCOL` aceita cabeçalho e itens por parâmetro para rotina automática. `[código]`

## Tabelas e campos

| Alias | Conteúdo | Quem mantém |
|---|---|---|
| `CKO` | Fila de XML recebidos, com situação de processamento | Job `SchedComCol` e a camada de TOTVS Colaboração `[código]` |
| `SDS` | Cabeçalho do documento importado | `ImpXML_NFe`, `ImpXML_Cte`, `ImpXMLNFsT`, monitor `COMXCOL` `[código]` |
| `SDT` | Itens do documento importado | Os mesmos importadores e a tela "Alterar/Vinc. Docto" `[código]` |
| `DKM` | Tributos IBS UF, IBS municipal, CBS e IS de cada item: valor do XML e valor do sistema | Importadores (`COMNEWIMP`, COMXCOL2 linha ~2119), `COLUPDDKM` (COMXCOL linha ~9674) e a aba Impostos do monitor `[código]` |
| `SA5` / `SA7` | Amarração produto × fornecedor e produto × cliente | Usadas na conversão do produto; ver [[conversao-de-produto-do-fornecedor]] `[código]` |
| `DHJ` | Relaciona CFOP a tipo de operação | Lida por `ColConDHJ` (linha ~7571) `[código]` |
| `SF1` / `SD1` | Documento de entrada gerado | [[mata140]] e [[mata103]] `[código]` |

Campos de `SDS` que governam o processo:

| Campo | Significado |
|---|---|
| `DS_STATUS` | Situação do registro (ver Valores de domínio) `[código]` |
| `DS_TIPO` | Tipo do documento, definido na importação (ver Valores de domínio) `[código]` |
| `DS_ESPECI` | Espécie. `"SPED"` para NF-e e `"NFS"` para NFS-e do Transmite `[código]` |
| `DS_ARQUIVO` | Nome do arquivo; os três primeiros caracteres são o código da fila (109, 214, 273, 319) `[código]` |
| `DS_DOCLOG` | Texto da ocorrência quando a geração falha `[código]` |
| `DS_CLALOT` | "1" quando o documento passou pela Classificação em Lote e ainda precisa recalcular impostos `[código]` |

Campos de `SDT` ligados a CFOP, TES, produto e tributos:

| Campo | Significado |
|---|---|
| `DT_COD` | Código interno do produto, resultado da conversão `[código]` |
| `DT_PRODFOR` / `DT_DESCFOR` | Código (`cProd`) e descrição (`xProd`) do produto no XML `[código]` |
| `DT_CODCFOP` | CFOP informado pelo emitente no XML, gravado como veio `[código]` |
| `DT_CFOP` | Indicador "S"/"N": o CFOP do XML está na lista do parâmetro `MV_XMLCFND` `[código]` |
| `DT_CODCFEN` | CFOP de entrada. Campo opcional (o fonte testa a existência). Ver [[cfop-de-entrada-na-importacao-de-xml]] `[código]` |
| `DT_TES` | TES do item `[código]` |
| `DT_OPER` | Tipo de operação, usado em compra governamental `[código]` |
| `DT_PEDIDO` / `DT_ITEMPC` | Pedido de compra vinculado `[código]` |
| `DT_NFORI` / `DT_SERIORI` / `DT_ITEMORI` | Nota de origem (devolução, complemento) `[código]` |
| `DT_TESIPI`, `DT_TESICM`, `DT_TESISS`, `DT_TESPIS`, `DT_TESCOF`, `DT_TESICST` e `DT_ALIQ...` | Valores e alíquotas calculados pelo sistema na simulação `[código]` |
| `DT_XML...` e `DT_XALQ...` | Valores e alíquotas informados no XML `[código]` |
| `DT_CLASFIS` | Situação tributária do ICMS vinda do XML, convertida conforme `MV_COLCFIS` `[código]` |
| `DT_ITXML` | Número do item no XML; liga o item aos registros de `DKM` `[código]` |

Campos de `DKM` (um registro por item e por tributo):

| Campo | Significado |
|---|---|
| `DKM_TRIB` | Sigla do tributo: `IBSUF`, `IBSMUN`, `CBS` ou `IS` `[código]` |
| `DKM_IDTRIB` | Código do tributo no Configurador (chave de `F2E`) `[código]` |
| `DKM_XMLBAS` / `DKM_XMLALQ` / `DKM_XMLVLR` | Base, alíquota e valor informados no XML `[código]` |
| `DKM_BASE` / `DKM_ALIQ` / `DKM_VALOR` | Base, alíquota e valor do sistema. Nascem zerados na importação da NF-e `[código]` |
| `DKM_CST` / `DKM_CLASTR` | CST e classificação tributária do XML. `DKM_CLASTR` é a junção: três primeiros caracteres CST, três últimos o código de classificação `[código]` |
| `DKM_CSTRE` / `DKM_CLAREG` / `DKM_ALQEFE` / `DKM_VLREFE` | Dados do grupo de tributação regular do XML `[código]` |
| `DKM_PDIF` / `DKM_VDIF` / `DKM_VDEV` / `DKM_PREDAL` | Diferimento, devolução de tributo e redução de alíquota do XML `[código]` |
| `DKM_CODCRE` / `DKM_ALQPRE` / `DKM_VLRPRE` / `DKM_VSPRE` | Crédito presumido do XML `[código]` |
| `DKM_ESPECI` / `DKM_ORIGEM` / `DKM_TABELA` | Espécie, origem (`"COMXCOL"`) e tabela de origem do registro `[código]` |

Índice 1 de `DKM`: filial, documento, série, fornecedor, loja, espécie, item, produto e tributo. `[código]`

## Regras e validações

### Tipo do documento

O tipo (`DS_TIPO`) é decidido na importação da NF-e pela finalidade (`finNFe`) e pelo CFOP do XML: `[código]`

- Finalidade 1: tipo N. Passa a O (bonificação), B (beneficiamento) ou D (devolução) quando o CFOP do item está em `MV_XMLCFPC`, `MV_XMLCFBN` ou `MV_XMLCFDV`. O ponto de entrada `A140ICFOP` pode devolver O, B ou D. `[código]`
- Finalidade 2: tipo C (complemento). `[código]`
- Finalidade 3: não é tratada; gera a ocorrência COM004. `[código]`
- Finalidade 4: N se o CFOP está em `MV_XMLCFNO`, B se está em `MV_XMLCFBN`, senão D. `[código]`
- Finalidades 5 e 6: tipos "5" (crédito) e "6" (débito). `[código]`

### Produto

O código do produto do XML é convertido para o código interno pelas amarrações `SA5` (fornecedor) ou `SA7` (cliente, nos tipos D e B). Não encontrado, o XML não é importado (COM012 ou COM027) ou fica pendente de revisão cadastral. O detalhe está em [[conversao-de-produto-do-fornecedor]]. `[código]`

### CFOP

O CFOP do XML é guardado em `DT_CODCFOP` e não é convertido. O CFOP de entrada fica em `DT_CODCFEN` e sai da TES, pelo motor fiscal, ou da digitação do usuário. O detalhe, com a ordem de prioridade, está em [[cfop-de-entrada-na-importacao-de-xml]]. `[código]`

### TES — de onde vem

Há dois momentos distintos.

**Na importação da NF-e** o campo `DT_TES` só é preenchido quando o item tem pedido de compra: recebe `C7_TES` do pedido (MATA140I.PRW :: ImpXML_NFe, linha ~3457). Sem pedido, `DT_TES` fica vazio. `[código]`

**Na geração do documento** a função `COMCOLTES` (linha ~2607) procura a TES na ordem abaixo e para na primeira que encontrar: `[código]`

| Tipo do documento | Ordem de busca |
|---|---|
| C (complemento) | `DT_TES` → `A5_TESCP` da amarração → `B1_TE` do produto `[código]` |
| O (bonificação) | `DT_TES` → `A5_TESBP` da amarração → `B1_TE` do produto `[código]` |
| T (CT-e) | `DT_TES` → `CTe_RetTES` (parâmetro `MV_XMLTECT`, ponto de entrada `A116TECT`) → `B1_TE` do produto `[código]` |
| N, D, B, 5, 6 | `DT_TES` → (só devolução) `F4_TESDV` da TES do item da nota de saída original → `C7_TES` do pedido vinculado → TES inteligente → `B1_TE` do produto `[código]` |

Regras que acompanham a busca:

- A TES inteligente é chamada como `MaTESInt` de entrada, com o tipo de operação obtido de `DHJ` pelo **CFOP do XML** (`DT_CODCFOP`), o fornecedor (ou cliente, nos tipos D e B) e o produto. Sem registro em `DHJ` para o CFOP do emitente, a TES inteligente não tem tipo de operação para pesquisar. `[código]`
- Depois da busca, o ponto de entrada `COMCOLF4` recebe fornecedor, loja, produto e a TES encontrada; se devolver uma TES existente em `SF4`, ela substitui a anterior. `[código]`
- A TES vai para `D1_TES` quando `MV_COMCOL1 = 2` ou o CT-e é classificado direto; para `D1_TESACLA` (TES a classificar) quando `MV_COMCOL1 = 1`; com `MV_COMCOL1 = 0`, vai para `D1_TES` se `MV_COLTEG` estiver ligado, senão para `D1_TESACLA`. Quando a TES vem de `DT_TES`, o campo de destino é `D1_TES`. `[código]`
- Nos tipos C, O e T, a falta de TES com destino `D1_TES` gera erro, a menos que `MV_ERRCTEG` esteja ligado. `[código]`

### Simulação de impostos (`ColAtuImp`)

`ColAtuImp` monta um documento de um item só e executa `MATA103` em modo automático com o parâmetro de gravação desligado: nada é gravado, apenas os impostos são calculados. O próprio [[mata103]] comenta que essa chamada é "via Totvs Colaboração apenas para atualizar impostos". `[código]`

O resultado volta em um vetor por item e é gravado em `SDT`: valores e alíquotas de IPI, ICMS, ISS, PIS, COFINS, ICMS ST e FCP, e o CFOP calculado (`D1_CF`), que vai para `DT_CODCFEN`. `[código]`

A simulação é disparada: `[código]`

- no fim da importação da NF-e, para todo item com `DT_TES` preenchido (MATA140I.PRW, linha ~3505);
- quando o usuário informa a TES ou o CFOP de entrada no item (o cabeçalho da função a descreve como validação dos campos `DT_TES` e `DT_CODCFEN`);
- quando o vínculo com pedido de compra traz `C7_TES` diferente da TES do item (linha ~5566);
- quando o vínculo com a nota de origem de uma devolução traz a TES de devolução `F4_TESDV` (linha ~4660);
- ao abrir um documento que passou pela Classificação em Lote (`COMCOLIMP`, linha ~9200).

Se a TES gera duplicata (`F4_DUPLIC = "S"`), a simulação exige condição de pagamento. `[código]`

### Participação do Configurador de Tributos

| Momento | O que acontece | Condição |
|---|---|---|
| Importação | Os grupos `IBSCBS` e `IS` do item do XML são lidos e gravados em `DKM`, um registro por tributo, com os valores do XML. `[código]` | A tabela `DKM` existir no dicionário. `[código]` |
| Simulação | O [[mata103]] devolve, além dos impostos legados, valor e alíquota de IBS UF, IBS municipal, CBS e IS calculados pelas regras do Configurador (identificadores 000060 a 000063). `[código]` | A classe `backoffice.com.generictaxes.generictaxes` existir no repositório e o item ter tributos genéricos calculados. `[código]` |
| Conferência | A aba Impostos do monitor mostra, por tributo, o valor do sistema ao lado do valor do XML, com legenda verde ou vermelha. Para `DKM` há também as colunas de valor e alíquota "Regular". O usuário pode alterar valor e alíquota do sistema. `[código]` | `DKM` existir e o item ter registros nela. `[código]` |
| Geração classificada | `MtTribNf` (COMXCOL2.PRW, linha ~2164) monta um JSON com os tributos de `DKM` por item e por identificador do tributo, e o entrega ao `MATA103`. `[código]` | `DKM` existir e o documento ser gerado classificado. `[código]` |
| Dentro do `MATA103` | `a103AtTrib` (mata103.prw, linha ~28730) repassa o JSON ao integrador `TaxOperandIntegrator`, que ajusta os tributos genéricos do item com os valores recebidos. `[código]` | `DKM` existir, o campo `D1_IDTRIB` existir (tributos genéricos ativos), haver nota carregada no motor fiscal, a execução ser automática e a classe do integrador existir. `[código]` |

O JSON de `MtTribNf` leva, para cada tributo: `[código]`

- base, alíquota e valor do **sistema** (`DKM_BASE`, `DKM_ALIQ`, `DKM_VALOR`) quando `DKM_VALOR` é maior que zero; caso contrário, os do **XML** (`DKM_XMLBAS`, `DKM_XMLALQ`, `DKM_XMLVLR`);
- CST (`DKM_CST`) e código de classificação tributária (três últimos caracteres de `DKM_CLASTR`), ambos do XML;
- diferimento (`DKM_VDIF`, `DKM_PDIF`), redução de alíquota (`DKM_PREDAL`), base original (`DKM_XMLBAS`) e alíquota original (`DKM_ALQEFE`).

O identificador do tributo sai da sigla (`IBSUF` → 000060, `IBSMUN` → 000061, `CBS` → 000062, `IS` → 000063); para outras siglas, de `F2E_IDTRIB` pelo código em `DKM_IDTRIB`. `[código]`

O CFOP de entrada é enviado ao documento **depois** da TES. O comentário do fonte justifica: "para cálculo do conf. tributos" (`MontaSD1`, linha ~3409). `[código]`

### Geração do documento (`ProcDocs`)

- `MV_COMCOL1` define o que acontece logo após a importação: 0 deixa o documento no monitor, 1 gera pré-nota, 2 gera documento classificado. CT-e também é gerado direto quando `MV_CTECLAS` está ligado. `[código]`
- Na geração automática só entram os tipos listados em `MV_COMCOL2` (padrão `"NDCOTB56"`), e o tipo C é sempre deixado para o usuário. `[código]`
- O documento só é gerado classificado se todos os itens tiverem TES (`ColVerTes`, linha ~7453). `[código]`
- Na geração manual, quando os itens têm TES, o sistema pergunta: Classificado, Classificado para todos, Pré-nota, Pré-nota para todos ou Abortar. Na pré-nota a TES é movida de `D1_TES` para `D1_TESACLA`. `[código]`
- Antes de gerar, `COMCOLGER` compara os valores calculados com os do XML e, havendo diferença, avisa "Divergência Fiscal" com as opções Cancelar, Ignorar e Conformes. `[código]`
- Documento com `DS_STATUS = "B"` (revisão cadastral pendente) ou "E" não é gerado. `[código]`
- O cabeçalho gerado leva `F1_ORIGEM = "COMXCOL"` e o indicador de origem TOTVS Colaboração, que a pré-nota usa para tratar o CFOP e o pedido. `[código]`

### Classificação em Lote

Disponível com a integração TOTVS Transmite. O usuário informa, para vários documentos de uma vez, TES, CFOP de entrada, condição de pagamento, centro de custo, conta, natureza e outros campos. A TES é validada contra `SF4` e o CFOP contra a tabela 13 do `SX5`. A gravação é feita por atualização direta em `SDT`/`SDS` e marca `DS_CLALOT = "1"`. `[código]`

Ao abrir o documento depois disso, os impostos são recalculados item a item. Se o recálculo falhar, o sistema **apaga** `DT_TES` e `DT_CODCFEN` do item e avisa que a conferência deve ser manual. `[código]`

### Parâmetros

| Parâmetro | Efeito | Onde |
|---|---|---|
| `MV_IMPXML` | Liga o Importador XML (em vez do Monitor TOTVS Colaboração) | COMXCOL linha ~40 `[código]` |
| `MV_COMCOL1` | 0 monitor, 1 pré-nota, 2 classificado, logo após importar | ImportCol linha ~6320 `[código]` |
| `MV_COMCOL2` | Tipos de documento aceitos na geração automática | ProcDocs linha ~1994 `[código]` |
| `MV_CTECLAS` | CT-e gerado já classificado | ProcDocs linha ~1995 `[código]` |
| `MV_COLTEG` | Com `MV_COMCOL1 = 0`, TES sugerida vai para `D1_TES` | COMCOLTES linha ~2622 `[código]` |
| `MV_ERRCTEG` | Suprime o erro de TES não encontrada | COMCOLTES linha ~2625 `[código]` |
| `MV_XMLTECT` / `MV_XMLCPCT` / `MV_XMLPFCT` | TES, condição de pagamento e produto frete do CT-e | [[mata116i]] `[código]` |
| `MV_XMLCFPC` / `MV_XMLCFBN` / `MV_XMLCFDV` / `MV_XMLCFNO` | Listas de CFOP do XML que definem bonificação, beneficiamento, devolução e retorno normal | [[mata140i]] `[código]` |
| `MV_XMLCFND` | Lista de CFOP do XML que grava `DT_CFOP = "S"` | [[mata140i]] linha ~1733 `[código]` |
| `MV_COLCFIS` / `MV_COLCLAS` | Conversão e envio da situação tributária do ICMS (`D1_CLASFIS` só é enviado quando `MV_COLCLAS` é menor que 2) | MontaSD1 linha ~3382 `[código]` |
| `MV_XMLXPED` | Controla o envio do pedido de compra na simulação de impostos | ColAtuImp linha ~7241 `[código]` |
| `MV_DIVIZER` | Tratamento de divergência com valor zero na aba Impostos | ColLoadImp linha ~1612 `[código]` |
| `MV_INTGFE` / `MV_INTGFE2` | Desviam o CT-e para o Gestão de Frete Embarcador | ImportCol linha ~6321 `[código]` |
| `MV_XMLCID` / `MV_XMLCSEC` / `MV_APITRAN` / `MV_XMLCAUT` | Credenciais e cadastro automático da integração TOTVS Transmite | COMXCOL2 :: ImpXTra linha ~1690 `[código]` |
| `MV_COLEDI` | Códigos de fila que o job processa | SCHEDCOMCOL linha ~25 `[código]` |

### Pontos de entrada

| Ponto de entrada | Assunto | Onde |
|---|---|---|
| `COMCOLF4` | Substitui a TES sugerida | COMCOLTES linha ~2620 `[código]` |
| `A116TECT` | TES do CT-e | [[mata116i]] `[código]` |
| `A140ICFOP` | Tipo do documento a partir do CFOP do XML | [[mata140i]] `[código]` |
| `COMFILCFOP` | Filtro do monitor por CFOP do XML | COMXCOL linha ~162 `[código]` |
| `A140IPRD` | Código interno do produto | [[mata140i]] `[código]` |
| `A116PRDF` | Produto frete do CT-e | [[mata116i]] `[código]` |
| `MT140ISV` / `MT140FSV` | Código de serviço e filtro de produto da NFS-e | COMXCOL2 :: ImpXMLNFsT `[código]` |
| `COLF1D1` | Altera cabeçalho e itens antes da geração | ProcDocs linha ~1998 `[código]` |
| `COMXPROC` / `COMXPARA` | Decide se processa o documento; troca `MV_COMCOL1` e `MV_CTECLAS` em tempo de execução | ProcDocs linhas ~1996 e ~1997 `[código]` |
| `COLSTTS` / `COMCOL2` | Após a geração do documento | ProcDocs linha ~1999; COLNfeAut linha ~3492 `[código]` |
| `COLDVIMP` | Divergência de impostos na aba Impostos | ColLoadImp linha ~1613 `[código]` |
| `A140IGRV` / `A140IIMP` | Após gravar `SDS`/`SDT`; tratamento de impostos do XML | [[mata140i]] `[código]` |

## Valores de domínio

`DS_STATUS`: `[código]`

| Valor | Significado |
|---|---|
| vazio | Importado, aguardando geração (a legenda mostra a cor do tipo do documento) `[inferência]` — a legenda só tem cores próprias para P, E, B e I; as demais cores são por `DS_TIPO` |
| P | Documento gerado |
| E | Documento com ocorrência |
| B | Pendente de revisão cadastral |
| I | Documento em duplicidade |

`DS_TIPO`: N normal, O bonificação, D devolução, B beneficiamento, C complemento de preço/quantidade, T transporte, 5 crédito, 6 débito. `[código]`

Códigos de fila: 109 NF-e, 214 CT-e, 273 CT-e OS, 319 NFS-e. `[código]`

`DT_CFOP`: "S" quando o CFOP do XML está em `MV_XMLCFND`, senão "N". Na pré-nota, "S" dispensa a exigência de pedido de compra imposta por `MV_PCNFE`. `[código]`

Situação da fila `CKO` gravada pelo job: 0 pendente, 1 processado, 2 erro, 4 XML fora de leiaute (COM059). `[código]`

## Relação com a planilha modelo

- **Coluna CFOP.** Para operações de entrada que chegam pelo Importador XML, o CFOP que identifica a operação no ERP é o de entrada (`DT_CODCFEN`, depois `D1_CF`), não o do XML (`DT_CODCFOP`). Ver [[cfop-de-entrada-na-importacao-de-xml]]. `[código]`
- **Colunas de CST e classificação tributária de IBS/CBS.** O XML do fornecedor traz esses dados e eles ficam em `DKM_CST` e `DKM_CLASTR`. Servem para conferir a regra parametrizada contra o que o fornecedor destacou; não substituem a decisão de parametrização. `[inferência]` — o monitor apenas compara valor do sistema com valor do XML; o efeito do CST do XML dentro do motor não foi confirmado (ver A validar).
- **Alíquotas e valores de IBS, CBS e IS.** A aba Impostos do monitor é um ponto de conferência pronto: se a regra do Configurador calcula valor diferente do XML, a linha fica vermelha. Vale como teste da parametrização junto com [[simulador-como-validador]]. `[inferência]` — decorre da comparação feita por `ColLoadImp`.

## Pontos de atenção

- `DT_TES` vazio significa `DT_CODCFEN` vazio e nenhum imposto calculado em `SDT`: a simulação só roda para itens com TES. `[código]`
- A TES inteligente depende de `DHJ` ter o CFOP **do emitente** (5xxx, 6xxx) associado a um tipo de operação. É um cadastro fácil de esquecer na implantação. `[código]`
- Quando o documento é gerado classificado e `DKM_VALOR` está zerado, o valor entregue ao motor é o do XML. O valor que prevalece no documento depende do integrador, não lido neste recorte. `[código]`
- Na Classificação em Lote, uma TES ou CFOP que impeça o cálculo faz o sistema limpar os dois campos do item, sem gerar ocorrência no documento. `[código]`
- `ImpXMLNFsT` não grava CFOP do XML: NFS-e não tem CFOP. O produto é localizado pelo código de serviço. `[código]`
- Itens de `DKM` dependem de `DT_ITXML`: em documentos com `DKM`, a tela não deixa salvar item com "Item XML" vazio ou alterado (`ComXTudoOk`, linha ~6492). `[código]`

## A validar

- Caminho de menu da rotina `COMXCOL` no módulo de Compras: não está no fonte.
- Validações de dicionário (`X3_VALID`) de `DT_TES` e `DT_CODCFEN`: o disparo de `ColAtuImp` por esses campos foi constatado pelo cabeçalho da função, não pelo dicionário.
- Comportamento de `TaxOperandIntegrator:ProcessItemTaxJson`: o que exatamente é sobreposto no tributo genérico (valor, base, alíquota, CST, classificação) e em que condição. `a103AtTrib` só repassa o tributo quando a terceira posição do vetor de tributos genéricos é zero ou quando há indicador de desvio; o significado dessa posição não foi confirmado. Ver [[mata103]] e [[matxfis]].
- Se a importação da NF-e cria os quatro registros de `DKM` por item mesmo quando o XML não traz o grupo `IBSCBS` ou `IS`.
- `ImpXML_NFs` (NFS-e via TOTVS Colaboração), `ImpXML_Ave`, `ImpXMLCTeOS` e o desvio para `GFEA118XML` não foram lidos.
- Significado funcional das tabelas `DKD`, `DKN`, `DHS` e `DHR`, usadas na geração do documento, e das tabelas do consolidador de XML (`DKA`, `DKB`, `DKC`, `D3Q`, ligadas por `MV_CSDXML`).
- Descrição oficial dos parâmetros `MV_`: os efeitos acima foram lidos do uso no código, não do `SX6`.
- Descrição oficial de `SDS`, `SDT`, `DKM` e `CKO` no `SX2`.

## Fontes

- Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: COMXCOL (linha ~33), MenuDef (linha ~231), COMCOLVIN (linha ~284), MontaTela (linha ~526), ColVAImp (linha ~1502), ColLoadImp (linha ~1601), COMCOLGER (linha ~1792), ProcDocs (linha ~1977), COMCOLTES (linha ~2607), MontaSF1 (linha ~2944), MontaSD1 (linha ~3172), DirFilial (linha ~6159), ImportCol (linha ~6313), ComXTudoOk (linha ~6492), ColAtuImp (linha ~7219), ColVerTes (linha ~7453), ColConDHJ (linha ~7571), ComTesCla (linha ~8491), COMCOLLOT (linha ~8766), COLCLALOT (linha ~8843), COLGRVCLALOT (linha ~9102), COMCOLIMP (linha ~9200), COLUPDDKM (linha ~9674)
- Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL2.PRW :: ImpXMLNFsT (linha ~50), ImpCadAutP (linha ~1502), ImpCadAutA (linha ~1518), ImpXTra (linha ~1690), COMNEWIMP (linha ~2119), MtTribNf (linha ~2164)
- Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/SCHEDCOMCOL.prw :: SchedComCol (linha ~25)
- Fonte: Gestão de Suprimentos/Gestão de Compras/MATA140I.PRW :: ImpXML_NFe (linhas ~613 a ~708 tipo do documento; ~1733 CFOP; ~1815 a ~1919 leitura de IBSCBS e IS; ~2598 a ~2735 montagem de DKM; ~3422 a ~3466 gravação; ~3505 simulação)
- Fonte: Gestão de Suprimentos/Gestão de Compras/MATA116I.PRW :: ImpXML_Cte (linha ~22), CTe_RetTES (linha ~2094)
- Fonte: Gestão de Suprimentos/Gestão de Compras/mata103.prw :: MATA103 (linha ~70; comentário da linha ~2962; chamada de a103AtTrib na linha ~3107; vetor de impostos nas linhas ~3608 a ~3659), a103AtTrib (linha ~28730)
- Fonte: Gestão de Suprimentos/Gestão de Compras/mata140.prw :: tratamento do CFOP e do pedido na origem TOTVS Colaboração (linhas ~423 e ~1658)

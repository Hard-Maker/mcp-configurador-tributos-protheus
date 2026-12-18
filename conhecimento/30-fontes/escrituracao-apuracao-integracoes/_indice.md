---
titulo: Índice — Escrituração, apuração, simulador e integrações do Configurador de Tributos
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuração/ (FISA169, FISA173 a FISA177, FISA322 a FISA325)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/ (FISA178.PRW, FISA181.PRW, CALCODLAN.PRW, FISXDESCR.prw)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/ (controladores e serviços .tlpp)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Mensagens/ (FISA320 e classes .tlpp)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Integracoes/tss/backoffice.fiscal.integration.xml.nfe.isibscbs.tlpp"
  - "Fonte: Sped/TSS Motor Tributário/backoffice.fiscal.tss.xml.tlpp"
  - "Fonte: Rdmake Padrao/expedicao/sped nf-e/nfesefaz.prw"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/MATA140I.PRW"
  - "Fonte: Entradas/Gestão de Estoque/FISA170xEST.PRW"
  - "Fonte: Entradas/Gestão de Estoque/FISA160xEST.PRW"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: FSA160JINC (linha ~1469), x160JTotDp (linha ~1314)"
tags: [configurador-tributos, indice, apuracao, simulador, integracoes]
---

# Índice — Escrituração, apuração, simulador e integrações do Configurador de Tributos

Esta pasta descreve o que acontece **depois do cálculo**: apuração, títulos e guias, códigos de ajuste e cBenef, mensagens, XML da NF-e com IBS/CBS/IS, simulador (rotas REST), importador de XML de entrada e integração com custo. Os cadastros de regras, os perfis e o motor de cálculo ficam nas outras pastas de `30-fontes`.

## Notas

### Conceitos

| Nota | Assunto |
|---|---|
| [[regra-de-apuracao]] | Cumulativo, não cumulativo e o caminho do valor até o título |
| [[codigos-de-ajuste-e-cbenef]] | Como nascem os códigos de ajuste do SPED e o cBenef da NF-e |
| [[simulador-como-validador]] | Uso do simulador para validar regra, inclusive de fora do ERP |
| [[simulador-diagnostico]] | Serviço que explica por que uma regra não se enquadrou |
| [[cfop-de-entrada-na-importacao-de-xml]] | De onde vem o CFOP de entrada (`DT_CODCFEN`) e a TES na importação |
| [[conversao-de-produto-do-fornecedor]] | Conversão do código de produto do fornecedor na importação |

### Rotinas

| Nota | Rotina | Tabelas principais |
|---|---|---|
| [[fisa169]] | Regra de apuração | `F2G` |
| [[fisa173]] | Apuração dos tributos genéricos (título, guia, contabilização) | `F2H` a `F2M` |
| [[fisa174]] | Tela da apuração, ajustes manuais e saldos (FISA174, FISA174AJU, FISA174DET) | `F2K`, `F2M` |
| [[fisa175]] | Processamento da apuração e assistente (FISA175, FISA175WIZ) | `F2H`, `F2I`, `F2J`, `F2K` |
| [[fisa176]] | Regra de título da apuração | `F2N` |
| [[fisa177]] | Consulta do cabeçalho de regras | `CIN` |
| [[fisa322]] | Regra de IPM | `CKD`, `CKE`, `CKF` |
| [[fisa325]] | Apuração de IPM (FISA325, FISA323, FISA324) | `CKG`, `CKH`, `CKI` |
| [[fisa178]] | Cadastro de mensagem | `CJ8` |
| [[fisa181]] | Regra de ajuste de lançamento | `CJ9`, `CJA` |
| [[calcodlan]] | Geração dos códigos de lançamento no documento | `CDA`, `CDV` |
| [[fisxdescr]] | Conversor de referências e mensagens dos lançamentos | `CJL` |
| [[fisa320]] | Mensagens: identificadores, grupos e mensagens decodificadas | `CK6` a `CK9`, `CKA` |
| [[fisa170a]] | Simulador (tela e operações) | sem tabela própria |
| [[integracao-xml-nfe-ibs-cbs-is]] | Tags de IBS, CBS e IS no XML da NF-e enviado ao TSS | lê `CJ3` |
| [[comxcol]] | Importador XML / Monitor TOTVS Colaboração | `SDS`, `SDT`, `DKM` |
| [[fisa170xest]] | Regra de custo (FISA170xEST e FISA160xEST) | `D4H`, `F2B_RCUSTO` |

### Referências

| Nota | Assunto |
|---|---|
| [[simulador-rotas-rest]] | Rotas REST do simulador: método, caminho, parâmetros e resposta |
| [[identificadores-de-mensagem]] | Identificadores de mensagem e referências de texto |

### Notas relacionadas em outras pastas

[[fisa160]] (regra de cálculo), [[fisa160j]] (regra de escrituração), [[fisa165]] (perfil de operação), [[fisa170]] (árvore do Configurador), [[matxfis]] (motor).

## Coluna da planilha → rotina → tabela.campo → valores aceitos

Colunas da aba "Jornada Unificada" citadas no projeto. As rotinas de cadastro dessas colunas são de outras pastas; aqui fica o que este recorte confirmou sobre o **uso** de cada uma.

| Coluna da planilha | Rotina | Tabela.campo | Valores aceitos | Onde este recorte usa |
|---|---|---|---|---|
| Regra de Apuração | [[fisa169]] (cadastro); informada em [[fisa160]] | `F2B.F2B_RAPUR` → `F2G.F2G_CODIGO` | Código existente em `F2G`. De fábrica: `000001` Tributo Não Cumulativo, `000002` Tributo Cumulativo; o cliente pode criar outros `[código]` | Define débito, crédito e estorno na apuração ([[regra-de-apuracao]]) |
| Código da Escrituração | [[fisa160j]] | `CJ2.CJ2_CODIGO` (na regra de cálculo, ver índice de regras e cadastros) | Código de regra de escrituração existente `[código]` | Sem regra de escrituração o tributo não entra no XML ([[integracao-xml-nfe-ibs-cbs-is]]) |
| Livro/Incidência | [[fisa160j]] | `CJ2.CJ2_INCIDE` | `1` Tributado; `2` Isento; `3` Outros; `4` Tributado e Isento; `5` Tributado e Outros; `6` Isento e Outros; `7` Tributado, Isento e Outros; `8` Integração `[código]` | Fonte dos valores isento, outros e diferido usados pelos códigos de ajuste ([[calcodlan]]) |
| Total NF/Duplicata | [[fisa160j]] | `CJ2.CJ2_STOTNF` | `1` Sem ação; `2` Subtrai somente do total da nota; `3` Subtrai do total da nota e da duplicata; `4` Subtrai somente do total da duplicata; `5` Soma somente no total da nota; `6` Soma no total da nota e da duplicata; `7` Soma somente no total da duplicata; `8` Gross up no total da duplicata; `9` Soma no total e não soma nas despesas acessórias `[código]` | Decide como o custo de entrada trata o tributo ([[fisa170xest]]) |
| cClassTrib | [[fisa160j]] | `CJ2.CJ2_CSTCCT` (código completo) e `CJ2.CJ2_CCT` (três últimos caracteres); validados em `CKB` | Código existente no cadastro de classificação tributária. Na tela, preencher este campo bloqueia "Tabela CST", "CST" e "CST de devolução", e vice-versa `[código]` | Tag `cClassTrib` = `CJ3_CST` + `CJ3_CCT` do tributo ([[integracao-xml-nfe-ibs-cbs-is]]) |
| CST | [[fisa160j]] | `CJ2.CJ2_CSTCAB` (tabela de CST) + `CJ2.CJ2_CST`; `CJ2.CJ2_CSTDEV` (devolução); validados em `CJ1` | CST existente na tabela de CST informada `[código]` | Tag `CST` do grupo IBS/CBS vem de `CJ3_CST`; CST de ICMS participa da decisão de cBenef em algumas UFs ([[codigos-de-ajuste-e-cbenef]]) |
| Indicador de Operação | [[fisa160j]] | `CJ2.CJ2_INDOP` → `CI1.CI1_CODIGO` | Código existente em `CI1` `[código]` | Escriturado em `CJ3_INDOP`; vai ao XML como `cIndOp` em condições restritas ([[integracao-xml-nfe-ibs-cbs-is]]) |
| CFOP | [[fisa165]] (perfil de operação) | `F23.F23_CFOP`, ligado por `F2B.F2B_PERFOP` | CFOP da tabela 13 do `SX5` `[código]` | Entrada do simulador e do diagnóstico ([[fisa170a]]). Em XML de entrada, o CFOP da operação é `SDT.DT_CODCFEN` → `SD1.D1_CF`, e não `DT_CODCFOP` ([[cfop-de-entrada-na-importacao-de-xml]]) |

Informações que a planilha citada não tem e que este recorte mostrou serem necessárias: `[inferência]` — comparação entre as colunas informadas no projeto e os cadastros lidos.

| Informação | Rotina | Tabela.campo | Observação |
|---|---|---|---|
| Código de ajuste / cBenef | [[fisa181]] | `CJA.CJA_CODTAB`, `CJA.CJA_CODLAN`, `CJA.CJA_REGCAL` | Por regra de cálculo; tabela `01` a `04` |
| Mensagem legal | [[fisa178]], [[fisa320]] | `CJ8`; `CK7`/`CK9`; vínculo em `F2B_MSGCOD`, `CJ2_MSGCOD`, `CKC_MSGCOD` | Por regra ou por CFOP do perfil |
| Regra de título e guia da apuração | [[fisa176]] | `F2N` | Por tributo, não por CFOP |
| Regra de custo | [[fisa170xest]] | `F2B.F2B_RCUSTO` → `D4H` | Por regra de cálculo |
| Regra de IPM | [[fisa322]] | `CKD`, `CKE`, `CKF` | Só para quem apura IPM pelo Configurador |

## Tabelas citadas

### Mantidas pelas rotinas desta pasta

| Alias | Descrição | Rotina que mantém |
|---|---|---|
| `F2G` | Regra de apuração | [[fisa169]] |
| `F2H` | Cabeçalho da apuração (um por tributo e período) | [[fisa175]], [[fisa173]] |
| `F2I` | Saldos credores da apuração | [[fisa175]], [[fisa173]] |
| `F2J` | Valores apurados por regra de cálculo e lado | [[fisa175]] |
| `F2K` | Resumo da apuração | [[fisa175]], [[fisa174]] |
| `F2L` | Vínculo da apuração com o título gerado | [[fisa173]] |
| `F2M` | Ajustes manuais de débito e crédito | [[fisa174]] |
| `F2N` | Regra de título e guia da apuração, por tributo | [[fisa176]] |
| `CKD`, `CKE`, `CKF` | Regra de IPM: cabeçalho, códigos por UF e rateio por município | [[fisa322]] |
| `CKG`, `CKH`, `CKI` | Apuração de IPM: cabeçalho, resultado por município e detalhe por item | [[fisa325]] |
| `CJ8` | Cadastro de mensagem (texto com referências) | [[fisa178]] |
| `CJ9`, `CJA` | Regra de ajuste de lançamento: cabeçalho e códigos por regra de cálculo | [[fisa181]] |
| `CJL` | Textos de mensagem já convertidos | [[fisxdescr]] (lançamentos) e [[fisa320]] (grupos) |
| `CK6` | Identificador de mensagem (destino do texto) | [[fisa320]] |
| `CK7`, `CK9`, `CK8` | Grupo de mensagens, mensagens do grupo e destinos | [[fisa320]] |
| `CKA` | Mensagens decodificadas por documento | [[fisa320]] |
| `SDS`, `SDT` | Documento importado de XML: cabeçalho e itens | [[comxcol]] |
| `DKM` | IBS, CBS e IS por item importado: valor do XML e do sistema | [[comxcol]] |
| `CKO` | Fila de XML recebidos | [[comxcol]] |

### Lidas ou gravadas em conjunto com outras rotinas

| Alias | Descrição | Quem mantém |
|---|---|---|
| `F2B` | Regra de cálculo (`F2B_RAPUR`, `F2B_RCUSTO`, `F2B_MSGCOD`, perfis, status, vigência) | [[fisa160]] |
| `F2E` | Cadastro de tributos | Fora desta pasta |
| `F2D` | Tributo calculado por item de documento | Motor de cálculo |
| `CJ2` | Regra de escrituração | [[fisa160j]] |
| `CJ3` | Escrituração do tributo por item (CST, classificação, valores) | Motor de cálculo; lida pela integração do XML |
| `CIN` | Fórmulas e cabeçalho de regras | Rotinas de regra; consultada por [[fisa177]] |
| `CJ4` | Regra de guia | Cadastro `FISA160L` |
| `FKK` | Regra financeira | Fora desta pasta |
| `SF6` | Guia de recolhimento | Gravada pela apuração ([[fisa173]]) |
| `FK7`, `SE1`, `SE2` | Título financeiro | Gravados pela apuração ([[fisa173]]) |
| `SFT`, `SF3` | Livro fiscal por item e resumo | Motor de livros fiscais |
| `CDA` | Lançamentos do documento (tabelas 5.1.1, 5.3 e IPI) | Motor de livros fiscais, a partir de [[calcodlan]] |
| `CDV` | Lançamentos da tabela 5.2 do documento | Motor de livros fiscais, a partir de [[calcodlan]] |
| `CDO`, `CDY`, `CC6`, `CCK` | Cadastros de códigos: tabela 5.1.1, 5.2, 5.3 e IPI 4.5.4 | Cadastros do SPED, não lidos |
| `F3K` | Códigos de valores declaratórios do legado (por CST, CFOP, produto) | Fora desta pasta |
| `CJ0`, `CJ1` | Tabelas de CST e CST | [[fisa160i]] |
| `CKB` | Classificação tributária de IBS/CBS (cClassTrib) | Fora desta pasta |
| `CI1` | Indicador de operação | Fora desta pasta |
| `CKC` | Mensagens por CFOP no perfil de operação | [[fisa165]] |
| `F21` a `F25` | Perfis: origem/destino, participante, operação (CFOP), produto, origem do produto | Notas de perfis |
| `F26` | Tipos de operação do perfil de operação | [[fisa165]] |
| `CLN` | Códigos do IPM por UF | Não localizado |
| `CC2` | Municípios | Cadastro geral |
| `D4H` | Regra de custo | `MATA041` ([[fisa170xest]]) |
| `DHJ` | CFOP × tipo de operação (TES inteligente) | Fora desta pasta |
| `SA5`, `SA7` | Produto × fornecedor e produto × cliente | Cadastros de Compras e Faturamento |
| `SF4` | TES | Cadastro geral |
| `SD1`, `SF1`, `SD2`, `SF2` | Documentos de entrada e saída | Compras e Faturamento |
| `SA1`, `SA2`, `SB1`, `SM0`, `SX5` | Clientes, fornecedores, produtos, filiais e tabelas genéricas | Cadastros gerais; lidos pelo simulador |
| `DE7`, `DT6`, `DUY` | Tabelas do TMS citadas na conversão de produto e no IPM | TMS, não lidas |
| `DKA`, `DKB`, `DKC`, `DKD`, `DKN`, `DHS`, `DHR`, `D3Q` | Tabelas auxiliares do importador | Apenas citadas em [[comxcol]] |

## Rotas REST

Prefixo: `/api/fiscal/v1/simulator/`. Detalhe em [[simulador-rotas-rest]]. `[código]`

| Método | Caminho | O que faz |
|---|---|---|
| POST | `calculate` | Calcula uma operação hipotética e devolve tributos e lançamentos por item |
| POST | `diagnose` | Explica por que uma regra não se enquadrou na operação ([[simulador-diagnostico]]) |
| POST | `operation/data-compare` | Recalcula uma nota gravada e compara com o livro |
| GET | `branches`, `branches/:id` | Filiais |
| GET | `cfgrules`, `cfgrules/:id` | Regras de cálculo vigentes |
| GET | `cfop`, `cfop/:id` | CFOP (parâmetro `type` = `E` ou `S`) |
| GET | `orige`, `orige/:id` | Origem do produto |
| GET | `products`, `products/:id` | Produtos |
| GET | `customer`, `customer/:id` | Clientes |
| GET | `vendor`, `vendor/:id` | Fornecedores |
| GET | `invoices`, `invoices/:id` | Notas do período |
| GET | `invoice-series`, `invoice-series/:id` | Séries das notas do período |
| GET | `invoice-participants`, `invoice-participants/:id` | Participantes das notas do período |
| GET | `check-field/:field` | Existência de campo no dicionário |

Modelos MVC publicados como recurso REST do framework: `FISA169`, `FISA173`, `FISA174`, `FISA174AJU`, `FISA174DET`, `FISA176`, `FISA177`, `FISA178`, `FISA181`, `MATA041`. `[código]` Caminho e formato são do framework e não foram confirmados.

Não há rota REST nos fontes de mensagens ([[fisa320]]), de IPM, da integração do XML nem do importador. `[código]` — nenhum desses fontes declara rota; o importador não foi varrido por inteiro para esse fim.

## Lacunas

### Informação que está no dicionário, não nos fontes

- Rótulos e opções de combos: `F2G_DEVOL`, `CJ4_MODO`, `CK6_OBRACE`, `CK8_TIPO`, `CKE_CONSMU`, `CKE_CONVLS`, `D4H_OPERA`, `CJA_VALOR`, `CJA_VLOUTR`, `CJA_NFBASE`, `CJA_NFALIQ`, `CJA_TITGUI`.
- Índices: `F2H` (índice 1), `CJ8` (índices 1 e 2), `CDV` (índice 4), `F2B` (índice 7).
- Consultas padrão, validações e obrigatoriedade de `F2B_RAPUR`, `F2N_*`, `DT_TES`, `DT_CODCFEN`.
- Descrição oficial dos parâmetros (`MV_CODCST`, `MV_CSTGXML`, `MV_XMLCFND`, `MV_CONVCFO`, `MV_CFOTES`) e das tabelas no `SX2`.

### Comportamento não confirmado

- **SPED Fiscal:** como os registros de ajuste e de observação leem `CDA`, `CDV`, `CJL` e `CKA` quando a origem é o Configurador. Os fontes do SPED não foram lidos nesse ponto.
- **cBenef:** qual tabela (5.2 ou 5.3) cada UF usa e teste ponta a ponta da regra de ajuste até o XML.
- **Regra de ajuste:** uso de `CJA_GUIA`, `CJA_TITULO`, `CJA_TITGUI`, `CJA_NFBASE`, `CJA_NFALIQ` e `CJA_GERMSG` depois da gravação; equivalência entre `CJA_REGCAL` e o código da regra de cálculo.
- **Simulador:** autenticação e configuração do servidor REST; formato de data; se regras "Em teste" ficam fora do cálculo normal; valores de `tipomovimento`.
- **XML IBS/CBS/IS:** origem da data de início (`dDataRTC`); como `CJ3` é gravada a partir de `CJ2`; grupos de monofásico, ZFM e ajuste de competência; NFC-e, CT-e, NFCom e NFS-e.
- **Importador:** efeito do CST e da classificação do XML dentro do motor; CT-e e NFS-e (CFOP de entrada e produto); automação cadastral; comportamento quando a TES inteligente não acha tipo de operação.
- **Apuração:** convivência com as apurações legadas; notas canceladas; regra com mais de uma versão ativa; título (tipo, natureza, vencimento) definido pela regra financeira.
- **IPM:** cadastro que mantém `CLN`; gravação dos acumulados em um caso de borda de `FISA324Apu`; escolha entre Configurador e legado no registro 1400.
- **Custo:** tratamento do valor `9` de "Total NF/Duplicata"; consumo do resultado pelo custo médio e por transferências.
- **Mensagens:** quinta opção de obrigação acessória; opções do CT-e; quem preenche `F6_CODMSD`; referência com pontuação colada.

### Não lido

- `ImpXML_NFs`, `ImpXML_Ave`, `ImpXMLCTeOS` e o desvio para o GFE no importador.
- Fontes de transmissão de outros modelos de documento.
- Cadastros de códigos do SPED (`CDO`, `CDY`, `CC6`, `CCK`) e relatório `FISR181`.
- Menus: o caminho de menu do importador e do simulador não está nos fontes.

Cada nota traz a sua lista completa em "A validar".

## Fontes

- `Livros Fiscais/Configurador de Tributos/Apuração/` — FISA169, FISA173, FISA174, FISA174AJU, FISA174DET, FISA175, FISA175WIZ, FISA176, FISA177, FISA322, FISA323, FISA324, FISA325.
- `Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/` — `FISA178.PRW`, `FISA181.PRW`, `CALCODLAN.PRW`, `FISXDESCR.prw`.
- `Livros Fiscais/Configurador de Tributos/Simulador/` — controladores e serviços do simulador.
- `Livros Fiscais/Configurador de Tributos/Mensagens/` — `FISA320` e classes de mensagens.
- `Livros Fiscais/Configurador de Tributos/Integracoes/tss/backoffice.fiscal.integration.xml.nfe.isibscbs.tlpp`.
- `Sped/TSS Motor Tributário/backoffice.fiscal.tss.xml.tlpp` e `Rdmake Padrao/expedicao/sped nf-e/nfesefaz.prw` — consultados para a integração do XML e o cBenef.
- `Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW`, `COMXCOL2.PRW` e `Gestão de Suprimentos/Gestão de Compras/MATA140I.PRW`.
- `Entradas/Gestão de Estoque/FISA170xEST.PRW`, `FISA160xEST.PRW`, `backoffice.stock.calculationcost.tlpp`.
- `Livros Fiscais/IMPXFIS.prw` — `xMaFisAjIt`, `xFisCDA`, `xFisAtuSF3`, consultados para entender as chamadas.
- `Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW` — `FSA160JINC` (linha ~1469), `x160JTotDp` (linha ~1314), `VldCST` (linha ~783), `VldIndOp` (linha ~1501), `FSA160JCCTExiste` (linha ~1571), consultados só para os valores aceitos das colunas.

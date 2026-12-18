---
titulo: FISA171 — Facilitador de manutenção de perfis tributários
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: FSA171WIZ (linha ~25)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: FSA171PNIN (linha ~328)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: FSA171PRD (linha ~388)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: MontaEstrut (linha ~458)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: VldGet (linha ~1040)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: MarkPerfil (linha ~1134)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: FSA171QRY (linha ~1182)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: SetMarkAll (linha ~1460)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: VLDMARK (linha ~1494)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: VldPerOper (linha ~1517)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: DescPerfil (linha ~1575)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: FSA171PUF (linha ~1609)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: FSA171POPE (linha ~1674)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: FSA171CLI (linha ~1744)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: AddMarkBro (linha ~1785)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: ResumoProd (linha ~2114)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: AtuResumoUF (linha ~2444)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: GravarUF (linha ~2564)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: GravaPerOp (linha ~2681)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: GravarProd (linha ~2831)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: GRVF24PRD (linha ~2945)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: MontaMsgLote (linha ~3154)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: SelProduto (linha ~3244)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: SelCliente (linha ~3298)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: AtuQryBro (linha ~3367)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: ResumoCli (linha ~3428)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: GRVF22CLI (linha ~3524)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: GRVF22FOR (linha ~3680)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: GetOrigens (linha ~3836)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: FSA171FOR (linha ~3867)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: SelFornecedor (linha ~3908)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: ResumoFor (linha ~3978)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: GetISSF3Source (linha ~4081)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: FSA171OISS (linha ~4107)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: F22ExistTodos (linha ~4164)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: MontaWSA1 (linha ~4211)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: MontaWSA2 (linha ~4243)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: InsF22SQL (linha ~4285)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: DelF22SQL (linha ~4353)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: EnsF20SQL (linha ~4402)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: GrvF20SQL (linha ~4464)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: MontaWSB1 (linha ~4485)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: InsF24SQL (linha ~4539)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: DelF24SQL (linha ~4588)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: GrvF20SQLPRD (linha ~4630)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: GrvF25SQLPRD (linha ~4655)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: GrvF25Linha (linha ~4723)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA163.PRW :: MenuDef (linha ~62)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA163.PRW :: ViewDef (linha ~186)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: MenuDef (linha ~82)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: ViewDef (linha ~289)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: FISA164RunWiz (linha ~307)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: MenuDef (linha ~67)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: ViewDef (linha ~634)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: MenuDef (linha ~74)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: ViewDef (linha ~273)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: FISA166RunWiz (linha ~290)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: x174Rotinas (linha ~269)"
tags: [configurador-tributos, perfil, facilitador, assistente, participante, produto, operacao, origem-destino]
---

# FISA171 — Facilitador de manutenção de perfis tributários

## Para que serve

O FISA171 é um assistente (wizard) que adiciona ou remove itens em lote nos perfis tributários do Configurador de Tributos: pares de UF de origem e destino, clientes, fornecedores, CFOP, tipos de operação, códigos de serviço de ISS e produtos. [código]

Ele parte do perfil e alcança muitos cadastros de uma vez, escolhidos por filtro (participantes e produtos) ou por marcação em lista (UF, CFOP, tipo de operação, código de ISS). O caminho inverso, de um cadastro para vários perfis, é o [[fisa172]]. [código]

O fonte não tem browse nem menu próprio. Expõe uma única função pública, `FSA171WIZ`; todas as demais são `Static Function`. [código]

**Importação por arquivo: não encontrado.** O fonte inteiro foi pesquisado por funções de leitura de arquivo (`FOpen`, `FT_FUse`, `FRead`, `MemoRead`, `cGetFile`, `TFileDialog`, `FWFileReader`, leitores de XML) e por extensões (`.csv`, `.txt`, `.xml`, `.xls`), sem nenhuma ocorrência. O FISA171 não lê CSV, TXT, XML nem planilha para carregar itens de perfil. [código]

## Como acessar

Assinatura: `FSA171WIZ(cTpWiz, cTpPerfil, cTpPart)`. Os dois últimos parâmetros têm valor padrão vazio. [código]

| Parâmetro | Valor | Significado |
|---|---|---|
| `cTpWiz` | `"1"` | Chamada "por fora", pelo menu do browse da rotina de perfil. O assistente ganha o passo "Perfis", em que o usuário marca um ou vários perfis já existentes [código] |
| `cTpWiz` | `"2"` | Chamada de dentro do formulário MVC do perfil. Não há passo "Perfis": o assistente trabalha só no perfil aberto, lido do modelo ativo (`FWModelActive`) [código] |
| `cTpPerfil` | `"01"` | Perfil de origem e destino (UF) [código] |
| `cTpPerfil` | `"02"` | Perfil de participante; exige `cTpPart` [código] |
| `cTpPerfil` | `"03"` | Perfil de operação: CFOP, tipo de operação e código de ISS [código] |
| `cTpPerfil` | `"04"` | Perfil de produto [código] |
| `cTpPart` | `"CLI"` | Só lido quando `cTpPerfil = "02"`: assistente de clientes (`SA1`) [código] |
| `cTpPart` | `"FOR"` | Só lido quando `cTpPerfil = "02"`: assistente de fornecedores (`SA2`) [código] |

Com `cTpPerfil = "02"` e `cTpPart` diferente de `"CLI"` e `"FOR"`, nenhum passo de filtro, seleção ou gravação é montado. [código]

Quem chama (todas as chamadas ficam atrás de `FindFunction("FSA171WIZ")`; as opções de menu são declaradas com `OPERATION 4`): [código]

| Rotina | Opção no menu do browse | Botão dentro do formulário |
|---|---|---|
| [[fisa163]] | "Facilitador" → `FSA171WIZ("1","01")` | "Facilitador" → `FSA171WIZ("2","01")` |
| [[fisa164]] | "Facilitador - Clientes" → `FSA171WIZ("1","02","CLI")`; "Facilitador - Fornecedores" → `FSA171WIZ("1","02","FOR")` | Mesmos dois nomes → `FISA164RunWiz("CLI")` ou `FISA164RunWiz("FOR")`, que chama `FSA171WIZ("2","02",cTpPart)` |
| [[fisa165]] | "Facilitador" → `FSA171WIZ("1","03")` | "Facilitador" → `FSA171WIZ("2","03")` |
| [[fisa166]] | "Facilitador" → `FSA171WIZ("1","04")` | "Facilitador" → `FISA166RunWiz()`, que chama `FSA171WIZ("2","04")` |

Os tipos de assistente resultam da combinação de três escolhas: [código]

- **Tipo de item**: UF (01), clientes (02/CLI), fornecedores (02/FOR), operação (03), produtos (04).
- **Modo de chamada**: browse (`"1"`, vários perfis de uma vez) ou formulário (`"2"`, só o perfil aberto).
- **Ação**: adicionar ou remover, escolhida pelo usuário no primeiro passo.

A posição das rotinas de perfil na árvore do Configurador está em [[fisa170]]. O FISA170 cita o fonte `FISA171.PRW` numa lista interna de rotinas (`x174Rotinas`), com rótulo cujo comentário aparece truncado como "dor de Manutenção - Perfis Tributários". [código]

## Tabelas e campos

### Tabelas gravadas

Colunas e caminhos de gravação usados pelo facilitador: [código]

| Tabela | O que é | Campos gravados | Como grava |
|---|---|---|---|
| `F20` | Cabeçalho do perfil | `F20_FILIAL`, `F20_CODIGO`, `F20_DESC`, `F20_TIPO`, `F20_STATUS = '1'` | Só no modo formulário dos tipos 02 e 04, ao adicionar: `EnsF20SQL`, por SQL direto |
| `F21` | UF de origem e destino do perfil 01 | Perfil, UF origem, UF destino; no formulário também `F21_DUFORI` e `F21_DUFDST` (descrições) | Browse: `FSA163GF21` para incluir, `RecLock` + `dbDelete` para remover. Formulário: linhas do grid `FISA163ORIGEMDESTINO` |
| `F22` | Participantes do perfil 02 | `F22_FILIAL`, `F22_CODIGO`, `F22_TPPART`, `F22_CLIFOR`, `F22_LOJA` e, se o campo existir, `F22_TIPOPF = '02'` | `INSERT` e `DELETE` por `TCSqlExec` (`InsF22SQL`, `DelF22SQL`) |
| `F23` | CFOP do perfil 03 | `F23_CFOP` | Browse: `FSA165GF23`. Formulário: grid `FISA165CFOP` |
| `F26` | Tipo de operação do perfil 03 | `F26_TPOPER` | Browse: `FSA165GF26`. Formulário: grid `FISA165TPOPER` |
| `CIO` | Código de serviço de ISS do perfil 03 | `CIO_CODISS` | Só se o alias `CIO` existir no dicionário. Browse: `FSA165GCIO`. Formulário: grid `FISA165CDSERV` |
| `F24` | Produtos do perfil 04 | `F24_FILIAL`, `F24_CODIGO`, `F24_CDPROD` e, se o campo existir, `F24_TIPOPF = '04'` | `INSERT` e `DELETE` por `TCSqlExec` (`InsF24SQL`, `DelF24SQL`) |
| `F25` | Origens do produto do perfil 04 | `F25_FILIAL`, `F25_CODIGO`, `F25_ORIGEM` e, se existirem, `F25_TIPOPF = "04"` e `F25_DSORIG` | Só no modo formulário, ao adicionar: `GrvF25SQLPRD` copia as linhas do grid `FISA166ORIGEM` por `RecLock`, sem alterar as que já existem |

### Tabelas consultadas

Origem dos dados de cada lista, filtro e validação: [código]

| Tabela | Uso no facilitador |
|---|---|
| `F20` | Lista de perfis do passo "Perfis": `F20_FILIAL` da filial corrente, `F20_TIPO` igual ao tipo do assistente, não excluídos. Colunas `F20_CODIGO` e `F20_DESC` |
| `SX5` tabela `12` | UF: listas de origem e destino (tipo 01) e validação do filtro "Estado" de clientes e fornecedores |
| `SX5` tabela `13` | Lista de CFOP (tipo 03) |
| `SX5` tabela `DJ` | Lista de tipos de operação (tipo 03) |
| `SX5` tabela `60` | Lista de códigos de ISS (tipo 03), no comportamento padrão |
| `CCQ` | Lista de códigos de ISS (`CCQ_CODIGO`, `CCQ_DESC`) quando a consulta padrão (`X3_F3`) do campo `CIO_CODISS` é `CCQ` |
| `SX5` tabela `S0` | Lista de origens do produto, usada como filtro (tipo 04) |
| `SX5` tabela `02` | Validação e consulta do filtro "Tipo de Produto" |
| `SX5` tabela `21` | Validação e consulta do filtro "Grupo de Tributação" de produto |
| `SA1` | Clientes: fonte da seleção do tipo 02/CLI (`A1_COD`, `A1_LOJA`, `A1_NOME`) |
| `SA2` | Fornecedores: fonte da seleção do tipo 02/FOR (`A2_COD`, `A2_LOJA`, `A2_NOME`) |
| `SB1` | Produtos: fonte da seleção do tipo 04 (`B1_COD`, `B1_DESC`) |
| `SYD` | Consulta e validação do NCM digitado no filtro (descrição `YD_DESC_P`) |
| `SBM` | Consulta padrão do grupo de produto no filtro (descrição `BM_DESC`) |
| `F0G` | Consulta padrão do CEST no filtro (`F0G1` ou `F0G`; descrição `F0G_DESCRI`) |
| `CC2` | Validação do código de município no filtro (descrição `CC2_MUN`) |
| `ACY` | Consulta e validação do grupo de vendas do cliente (descrição `ACY_DESCRI`) |

As listas de `SX5` mostram `X5_CHAVE` e `X5_DESCRI` da filial `xFilial("SX5")`. [código]

### Filtros de clientes (`SA1`)

Campos, operadores e forma de entrada, montados por `MontaEstrut("SA1")` e aplicados por `FSA171QRY` e `MontaWSA1`: [código]

| Rótulo na tela | Campo | Operador | Entrada |
|---|---|---|---|
| Pessoa Física/Jurídica | `A1_PESSOA` | `=` | Combo com as opções do dicionário; usa o 1º caractere da opção |
| Tipo de Cliente | `A1_TIPO` | `=` | Combo do dicionário; 1º caractere |
| Tipo de Pessoa | `A1_TPESSOA` | `=` | Combo do dicionário; 2 primeiros caracteres |
| Optante Pelo SIMPLES Nacional | `A1_SIMPNAC` | `=` | Combo do dicionário; 1º caractere |
| Contribuinte | `A1_CONTRIB` | `=` | Combo do dicionário; 1º caractere |
| Grupo de Tributação | `A1_GRPTRIB` | `=` | Digitação livre, sem consulta e sem validação |
| Estado | `A1_EST` | `=` | Consulta `12`; precisa existir em `SX5` tabela `12`. Trocar o estado limpa o município |
| Código Município | `A1_COD_MUN` | `=` | Consulta `CC2CIY`; exige o estado preenchido e validado em `CC2`. Só entra no filtro se o estado também estiver preenchido |
| Grupo de Vendas | `A1_GRPVEN` | `=` | Consulta `ACY`; precisa existir em `ACY` |

### Filtros de fornecedores (`SA2`)

Montados por `MontaEstrut("SA2")` e aplicados por `FSA171QRY` e `MontaWSA2`: [código]

| Rótulo na tela | Campo | Operador | Entrada |
|---|---|---|---|
| Tipo de Pessoa | `A2_TIPO` | `=` | Combo do dicionário; 1º caractere |
| Grupo de Tributação | `A2_GRPTRIB` | `=` | Digitação livre, sem consulta e sem validação |
| Contribuinte | `A2_CONTRIB` | `=` | Combo do dicionário; 1º caractere |
| Optante Pelo SIMPLES Nacional | `A2_SIMPNAC` | `=` | Combo do dicionário; 1º caractere |
| Estado | `A2_EST` | `=` | Consulta `12`; precisa existir em `SX5` tabela `12` |
| Código Município | `A2_COD_MUN` | `=` | Consulta `CC2CIY`; exige estado. Só entra no filtro se o estado também estiver preenchido |

### Filtros de produtos (`SB1`)

Montados por `MontaEstrut("SB1")` e `FSA171PRD`, aplicados por `FSA171QRY` e `MontaWSB1`: [código]

| Rótulo na tela | Campo | Operador | Entrada |
|---|---|---|---|
| Código De / Código Até | `B1_COD` | Faixa: `>=` e `<=` | Consulta `SB1`; cada ponta precisa existir em `SB1` ou ser toda preenchida com `Z` (a descrição exibida vira "TODOS") |
| NCM De / NCM Até | `B1_POSIPI` | Faixa: `>=` e `<=` | Consulta `SYD`; cada ponta precisa existir em `SYD` ou ser toda `Z` |
| Tipo de Produto | `B1_TIPO` | `=` | Consulta `02`; precisa existir em `SX5` tabela `02` |
| Grupo de Tributação | `B1_GRTRIB` | `=` | Consulta `21`; precisa existir em `SX5` tabela `21` |
| CEST De / CEST Até | `B1_CEST` | Faixa: `>=` e `<=` | Consulta `F0G1` (ou `F0G`); sem validação de existência |
| GRUPO De / GRUPO Até | `B1_GRUPO` | Faixa: `>=` e `<=` | Consulta `SBM`; sem validação de existência |
| Origens dos Produtos (lista com marcação) | `B1_ORIGEM` | `IN` (origens marcadas) | Lista de `SX5` tabela `S0`, toda marcada de início. Sem nenhuma origem marcada, o filtro de origem não é aplicado |

### Condições fixas e regras comuns dos filtros

- Todos os filtros preenchidos são combinados com `AND`; filtro em branco não restringe. [código]
- Cada faixa (código, NCM, CEST, grupo) só é aplicada se as duas pontas estiverem preenchidas. Com uma ponta só, a faixa é ignorada sem aviso. [código]
- Os filtros de igualdade aceitam um único valor por execução. Não há lista de valores, "diferente de", "exceto" nem busca por parte do conteúdo. [código]
- Sempre entram: filial corrente do cadastro (`A1_FILIAL`, `A2_FILIAL`, `B1_FILIAL`) e registros não excluídos. [código]
- Registros bloqueados (`A1_MSBLQL`, `A2_MSBLQL`, `B1_MSBLQL` igual a `'1'`) ficam de fora quando `fisExtCmp('12.1.2310', .F., <tabela>, <campo>)` retorna verdadeiro. [código] Essa função não está no fonte; pelo uso, confirma a existência do campo. [inferência: dos argumentos passados]

## Regras e validações

### Passos do assistente

Sequência montada em `FSA171WIZ`; os nomes vêm dos comentários ao lado das constantes de texto: [código]

| Passo | Nome | Quando aparece | O que o usuário faz |
|---|---|---|---|
| 1 | "Início" | Sempre | Lê a apresentação e escolhe a ação no combo "Selecione a ação deste facilitador:" — `1=Adicionar <item>` ou `2=Remover <item>` |
| 2 | "Perfis" | Só com `cTpWiz = "1"` | Marca um ou mais perfis do tipo do assistente. A lista vem desmarcada |
| 3 | "Filtros" | Sempre | Depende do tipo (ver abaixo) |
| 4 | "Seleção" (participantes) ou "Seleção dos Produtos" | Só tipos 02 e 04 | Confere a lista de registros que o filtro trouxe. Não há coluna de marcação |
| 5 | "Confirmação" | Sempre | Vê o resumo "Resumo das informações que serão ADICIONADAS" ou "REMOVIDAS" e conclui |

- O `<item>` do combo vem de `DescPerfil`: "Origem e Destino", "Participante", "CFOP / Tipo de Operação / ISS" (ou "CFOP / Tipo de Operação" sem o alias `CIO`) e "Produto". [código]
- Passo "Filtros" do tipo 01: duas listas lado a lado, "UF de Origem" e "UF de Destino". [código]
- Passo "Filtros" do tipo 02: formulário com os filtros de cliente ou de fornecedor. [código]
- Passo "Filtros" do tipo 03: listas "CFOPs" e "Tipos de Operação". Se o alias `CIO` existe no dicionário, há um segundo passo "Filtros" com a lista "Códigos de ISS". [código]
- Passo "Filtros" do tipo 04: formulário de filtros de produto e, abaixo, a lista "Origens dos Produtos". [código]
- A gravação roda ao avançar do passo "Confirmação", com a mensagem "Processando Informações...". Não há pergunta adicional de confirmação. [código]
- No modo browse, a confirmação mostra também os perfis marcados. Para clientes, fornecedores e produtos, mostra só uma amostra de até 50 registros. [código]

### Como a seleção funciona

- **Listas com marcação** (UF, CFOP, tipo de operação, código de ISS, origem do produto): a consulta devolve todas as linhas já marcadas. O usuário desmarca o que não quer, linha a linha ou pelo cabeçalho. Só a lista de perfis (`F20`) vem desmarcada. [código]
- **UF, CFOP, tipo de operação e código de ISS não têm filtro**: nem faixa, nem prefixo. A escolha é só por marcação na lista completa da tabela. [código]
- **Participantes e produtos são escolhidos só pelo filtro.** A lista do passo "Seleção" é montada sem coluna de marcação (`AddMarkBro` recebe `lHabilita = .F.`); não dá para escolher registro a registro. [código]
- A gravação de participantes e produtos não usa a lista da tela: reaplica os mesmos filtros em SQL sobre `SA1`, `SA2` ou `SB1`. Tudo o que atende ao filtro no momento da gravação é processado. [código]
- **Sem nenhum filtro preenchido**, entram todos os clientes, fornecedores ou produtos ativos da filial, um registro por linha. [código]
- Lista de participantes com um único perfil: ao adicionar, mostra só quem ainda não está no perfil; ao remover, só quem já está. Com vários perfis marcados, mostra todos os que atendem ao filtro. [código]
- A lista de produtos não considera o que já está no perfil. [código]

### O que dá e o que não dá para selecionar

| Pergunta | Resposta |
|---|---|
| Produtos por NCM? | Sim, por faixa em `B1_POSIPI` (NCM De e NCM Até, as duas pontas obrigatórias). Para um NCM só, repetir o mesmo valor nas duas pontas [código] |
| Produtos por origem? | Sim, marcando origens da tabela `S0`; vira `B1_ORIGEM IN (...)` [código] |
| Produtos por grupo, tipo, grupo de tributação, CEST, faixa de código? | Sim: `B1_GRUPO` (faixa), `B1_TIPO` (igualdade), `B1_GRTRIB` (igualdade), `B1_CEST` (faixa), `B1_COD` (faixa) [código] |
| Produtos "exceto" um NCM? | Não há operador de exclusão [código] |
| Participantes por Simples Nacional? | Sim: `A1_SIMPNAC` para clientes e `A2_SIMPNAC` para fornecedores, por igualdade com uma opção do combo [código] |
| Participantes por contribuinte? | Sim: `A1_CONTRIB` e `A2_CONTRIB`, por igualdade [código] |
| Participantes por tipo de pessoa? | Sim: `A1_PESSOA`, `A1_TIPO` e `A1_TPESSOA` para clientes; `A2_TIPO` para fornecedores [código] |
| Participantes por UF e município? | Sim: `A1_EST` e `A1_COD_MUN`; `A2_EST` e `A2_COD_MUN`. Uma UF por execução [código] |
| Participantes por país ou exterior? | Não há filtro de país. Nenhum campo de país de `SA1` ou `SA2` é usado; o mais próximo é o filtro "Estado" [código] |
| Clientes e fornecedores na mesma execução? | Não. São dois assistentes separados [código] |
| CFOP por faixa ou por dígito inicial? | Não. Só marcação individual na lista de `SX5` tabela `13` [código] |
| Importar a lista de um arquivo? | Não encontrado [código] |

### O que grava

| Tipo | Modo browse (`cTpWiz = "1"`) | Modo formulário (`cTpWiz = "2"`) |
|---|---|---|
| 01 UF | `GravarUF`: para cada perfil × UF de origem × UF de destino, inclui o par por `FSA163GF21` se ele ainda não existe em `F21`, ou exclui o registro se existe. Dentro de uma transação [código] | Inclui ou exclui linhas no grid `FISA163ORIGEMDESTINO` do formulário aberto [código] |
| 02 Participante | `GRVF22CLI` ou `GRVF22FOR`: `INSERT` em `F22` de quem atende ao filtro e ainda não está no perfil, ou `DELETE` de quem atende ao filtro. Um comando SQL por perfil [código] | Mesmo SQL, só no perfil aberto. Ao adicionar, antes grava o cabeçalho `F20` por `EnsF20SQL` [código] |
| 03 Operação | `GravaPerOp`: por perfil, chama `FSA165GF23` (CFOP), `FSA165GF26` (tipo de operação) e, com `CIO`, `FSA165GCIO` (ISS), passando a ação `'1'` ou `'2'`. Dentro de uma transação [código] | Inclui ou exclui linhas nos grids `FISA165CFOP`, `FISA165TPOPER` e `FISA165CDSERV` [código] |
| 04 Produto | `GRVF24PRD`: `INSERT` em `F24` dos produtos do filtro que ainda não estão no perfil, ou `DELETE` dos que atendem ao filtro [código] | Ao adicionar: `EnsF20SQL` (cabeçalho), `GrvF25SQLPRD` (origens do grid) e `INSERT` em `F24`. Ao remover: só o `DELETE` em `F24` [código] |

- **Vários perfis de uma vez**: só no modo browse, marcando mais de um perfil no passo "Perfis". [código]
- **Perfil novo**: o modo browse só altera perfis que já existem em `F20`; `InsF22SQL` ainda exige que exista `F20` ativo do tipo `'02'` para o código. [código]
- No modo formulário dos tipos 02 e 04, ao adicionar, o próprio facilitador grava o cabeçalho a partir do código, da descrição e do tipo digitados: reativa um `F20` excluído de mesmo código e tipo ou insere um novo com `F20_STATUS = '1'`. [código] O domínio de `F20_STATUS` está em [[fisa164]].
- No modo formulário dos tipos 01 e 03, o facilitador só mexe nos grids em memória; a gravação fica para a confirmação do formulário. [inferência: não há comando de gravação nesse ramo de `GravarUF` e `GravaPerOp`]
- No modo formulário dos tipos 02 e 04, o facilitador liga a variável `lWizOK`; `FISA164RunWiz` e `FISA166RunWiz` então desativam o modelo, mudam a operação para visualização e acionam o cancelamento do formulário. O formulário é fechado sem a gravação normal do MVC. [código]
- **Modo de exclusão**: existe em todos os tipos (ação `2=Remover`). Em `F22` e `F24` a remoção é `DELETE` físico por SQL; em `F21`, no modo browse, é exclusão lógica (`dbDelete`). [código]
- **Origens do perfil de produto**: as origens marcadas no passo "Filtros" servem só para filtrar `SB1`. Elas não são gravadas em `F25`. No modo browse o facilitador não toca em `F25`. [código]
- O facilitador nunca grava o marcador `TODOS`, nem em `F22` nem em `F24`. [código]
- A mensagem final (`MontaMsgLote`) informa perfis processados, registros selecionados, vínculos incluídos ou removidos e quantos já existiam. Para UF e operação a mensagem traz o total processado e o total adicionado ou removido. [código]

### Bloqueios e mensagens

- Modo formulário: só funciona com o formulário em inclusão ou alteração; caso contrário exibe "Operação permitida somente na inclusão ou edição!". [código]
- Modo formulário: código e descrição do perfil precisam estar preenchidos; caso contrário exibe "Para utilização do facilitador, os campos de código e descrição do perfil devem estar preenchidos!". [código]
- Passo "Perfis": exige ao menos um perfil marcado ("Deverá ser selecionado ao menos um perfil para prosseguir"). [código]
- Tipo 01: exige ao menos uma UF de origem e ao menos uma UF de destino marcadas. [código]
- Tipo 03: exige ao menos um CFOP, ou um tipo de operação, ou um código de ISS marcado. [código]
- Tipos 02 e 04: o passo "Seleção" exige que o filtro traga ao menos um registro ("Deverá ser selecionado ao menos um cliente para prosseguir" e equivalentes). [código]
- Filtros com validação: código inexistente gera "Registro Não Encontrado!"; município sem estado gera "Informe o Estado primeiro.". [código]
- **`TODOS` em participantes**: ao adicionar, `F22ExistTodos` procura no perfil uma linha com `F22_CLIFOR = "TODOS"`, loja `"ZZ"` ajustada por `AvKey` ao tamanho de `F22_LOJA` e o mesmo `F22_TPPART`. Se achar, exibe "No perfil de participantes ja existe o codigo TODOS, sendo assim nao sera adicionado nenhum novo codigo, no perfil: <código>!" e pula esse perfil; os demais perfis marcados seguem. [código]
- A checagem de `TODOS` vale por tipo de participante: `"2"` no assistente de clientes e `"1"` no de fornecedores. Na remoção não há checagem. [código]
- **`TODOS` em produtos**: `GRVF24PRD` não verifica se o perfil já tem o produto `TODOS`. [código]
- A remoção apaga de `F22` ou `F24` só as linhas cujo código existe em `SA1`, `SA2` ou `SB1` e atende ao filtro. A linha `TODOS` não corresponde a um cadastro e por isso não é removida pelo facilitador. [inferência: da condição `EXISTS` de `DelF22SQL` e `DelF24SQL`]
- **Limite de quantidade**: não há limite de registros no caminho ativo de gravação. O único número fixo é a amostra de 50 linhas do resumo. [código]

## Valores de domínio

| Item | Valor | Significado |
|---|---|---|
| `cTpWiz` | `"1"` | Chamada pelo menu do browse [código] |
| `cTpWiz` | `"2"` | Chamada pelo botão do formulário [código] |
| `cTpPerfil` e `F20_TIPO` | `"01"` | Origem e destino [código] |
| `cTpPerfil` e `F20_TIPO` | `"02"` | Participante [código] |
| `cTpPerfil` e `F20_TIPO` | `"03"` | Operação [código] |
| `cTpPerfil` e `F20_TIPO` | `"04"` | Produto [código] |
| `cTpPart` | `"CLI"` / `"FOR"` | Clientes / fornecedores [código] |
| Ação (`cAcao`) | `"1"` | Adicionar [código] |
| Ação (`cAcao`) | `"2"` | Remover [código] |
| `F22_TPPART` | `"1"` | Fornecedor: valor gravado por `GRVF22FOR` [código] |
| `F22_TPPART` | `"2"` | Cliente: valor gravado por `GRVF22CLI` [código] |
| `F22_TIPOPF` | `'02'` | Gravado nas linhas de participante, se o campo existir [código] |
| `F24_TIPOPF`, `F25_TIPOPF` | `'04'` | Gravado nas linhas de produto e de origem, se o campo existir [código] |
| `F20_STATUS` | `'1'` | Valor gravado por `EnsF20SQL` ao criar ou reativar o cabeçalho [código] |

## Relação com a planilha modelo

| Coluna da planilha | Assistente | Como preencher o perfil |
|---|---|---|
| ORIGEM_DESTINO(UF) | Tipo 01, em [[fisa163]] | Marcar as UFs de origem e as de destino. O facilitador grava em `F21` todas as combinações origem × destino [código] |
| PARTICIPANTE | Tipo 02, em [[fisa164]] | Filtrar clientes e, em outra execução, fornecedores. Grava em `F22` uma linha por participante [código] |
| OPERACAO | Tipo 03, em [[fisa165]] | Marcar os CFOPs na lista de `SX5` tabela `13`. Grava em `F23` [código] |
| PRODUTO | Tipo 04, em [[fisa166]] | Filtrar produtos. Grava em `F24` uma linha por produto [código] |

Exemplos da planilha:

- **"ORIGEM SP | DESTINO SP"**: deixar marcada só SP nas duas listas; gera um par. [inferência: dos laços de `GravarUF`]
- **"ORIGEM TODAS UFS (EXCETO SP) | DESTINO SP"**: desmarcar SP na origem e deixar só SP no destino; gera um par para cada UF de origem restante. [inferência: dos laços de `GravarUF`]
- Um conjunto de pares que não seja o cruzamento completo de origens e destinos pede mais de uma execução. [inferência: `GravarUF` sempre grava origem × destino]
- **PARTICIPANTE "TODOS"**: o facilitador não cria o marcador `TODOS`. Sem filtro ele grava cada participante individualmente. O marcador é digitado no cadastro do perfil, ver [[fisa164]]. [código]
- **"TODOS (exceto simples nacional)"**: usar o filtro "Optante Pelo SIMPLES Nacional" com a opção de não optante, uma vez no assistente de clientes e outra no de fornecedores. O resultado é uma lista explícita. [inferência: do filtro de igualdade em `A1_SIMPNAC` e `A2_SIMPNAC`]
- Cadastros com `A1_SIMPNAC` ou `A2_SIMPNAC` em branco não entram em nenhuma opção do filtro. [inferência: a comparação é por igualdade com o código da opção]
- **"Fornecedores exterior"**: não há filtro de país. A alternativa pelo filtro "Estado" ou "Tipo de Pessoa" depende de como o exterior está cadastrado; ver "A validar". [código]
- **OPERACAO com conjunto de CFOPs**: marcar cada CFOP e desmarcar todos os tipos de operação e códigos de ISS, que também vêm marcados. O CFOP precisa existir em `SX5` tabela `13` para aparecer. [código]
- **PRODUTO "TODOS"**: o facilitador não cria o marcador `TODOS`; ver [[fisa166]]. [código]
- **"TODOS exceto NCM 11111111"**: não há exceção no filtro. Dá para chegar ao mesmo conjunto em duas execuções (adicionar com o filtro amplo e depois remover com NCM De e NCM Até iguais ao NCM excluído) ou com faixas de NCM abaixo e acima do excluído. [inferência: da faixa em `B1_POSIPI` e de `DelF24SQL`, que remove por filtro]
- Listas montadas pelo facilitador são um retrato do momento da execução: cadastros criados depois não entram sozinhos no perfil. [inferência: `F22` e `F24` guardam códigos, não o filtro] O [[fisa172]] cobre a amarração de um cadastro novo.

## Pontos de atenção

- **Tudo vem marcado.** Nas listas de UF, CFOP, tipo de operação, código de ISS e origem do produto, avançar sem desmarcar significa processar a tabela inteira. No tipo 03 isso inclui todos os tipos de operação e todos os códigos de ISS, mesmo que a intenção seja mexer só em CFOP. Vale também para a ação de remover. [código]
- O clique no cabeçalho da coluna de marcação marca tudo na primeira vez e desmarca tudo na segunda. Como as listas já vêm marcadas, o primeiro clique não muda nada. [código]
- **Faixa com uma ponta só é ignorada.** Preencher apenas "NCM De" não filtra por NCM. [código]
- **Participantes e produtos não podem ser escolhidos um a um.** O que define o lote é o filtro, e a gravação reaplica o filtro no banco. [código]
- **Gravação fora do MVC.** Participantes e produtos são gravados por `TCSqlExec`, sem passar pelo modelo de [[fisa164]] e [[fisa166]]. [código] As validações de linha desses modelos não são executadas nesse caminho. [inferência: o modelo não é acionado]
- `InsF22SQL` e `InsF24SQL` gravam só as colunas listadas em "Tabelas gravadas". Campos de status da linha (`F22_STATUS` e equivalentes) não são preenchidos pelo facilitador. [código]
- As gravações por SQL de participantes e produtos não abrem transação e não testam o retorno de `TCSqlExec`. A quantidade informada na mensagem final é contada antes do `INSERT` ou `DELETE`. [código]
- Em `GravaPerOp`, o retorno das funções `FSA165GF23`, `FSA165GF26` e `FSA165GCIO` é sobrescrito a cada chamada e não interrompe o processamento. [código]
- **Modo formulário nos tipos 02 e 04**: o facilitador grava direto no banco e o formulário é fechado em seguida, inclusive quando nada foi gravado por causa do `TODOS`. [código] Linhas digitadas à mão no grid de participantes ou de produtos, ainda não salvas, não são gravadas por esse caminho. [inferência: só `F20`, `F25` e o `INSERT` por filtro têm gravação explícita]
- Registros bloqueados no cadastro ficam fora da inclusão e também da remoção, porque o mesmo filtro vale para as duas ações. [inferência: de `MontaWSA1`, `MontaWSA2` e `MontaWSB1`]
- A função `GravarProd` (gravação de produto com `FWBulk`, lote de 100.000) continua no fonte, mas nada a chama: o passo de confirmação de produtos chama `GRVF24PRD`. O vetor `aResumoProd`, que ela usaria, nunca é preenchido. [código]
- O cabeçalho do fonte informa que a rotina está disponível somente na versão 12. [código]

## A validar

- Valor inicial da ação: o fonte atribui a `cAcao` o texto completo do primeiro item do combo e depois compara com `"1"` e `"2"`. A conversão para o código depende do componente `TComboBox`, que não está no fonte. Confirmar o comportamento quando o usuário não toca no combo.
- Códigos das opções dos combos (`A1_PESSOA`, `A1_TIPO`, `A1_TPESSOA`, `A1_SIMPNAC`, `A1_CONTRIB`, `A2_TIPO`, `A2_SIMPNAC`, `A2_CONTRIB`): vêm do dicionário (`X3CBox`), não do fonte. Confirmar qual código significa "não optante", "não contribuinte" e "exterior" na base.
- Exterior: confirmar se `SX5` tabela `12` tem a chave `EX` e se clientes e fornecedores do exterior são cadastrados com `A1_EST` ou `A2_EST` igual a `EX`. O mesmo vale para usar `EX` como UF de origem ou destino no tipo 01.
- Título da tela de filtros de fornecedor: usa a constante `STR0041`, que em outros pontos do fonte está comentada como "Processamento Concluído com Sucesso!". O comentário local diz "Preencha os filtros abaixo para selecionar os fornecedores...". Conferir o texto real na tela.
- Textos das constantes sem comentário no fonte (`STR0050` a `STR0052`, `STR0054`, `STR0055`, `STR0060`, `STR0063` a `STR0066`): o texto não está no fonte.
- Loja do `TODOS`: `F22ExistTodos` procura a loja `"ZZ"` completada por `AvKey`. Se `F22_LOJA` tiver mais de 2 posições e o [[fisa164]] gravar a loja toda com `Z`, a checagem pode não encontrar o `TODOS`. Confirmar o tamanho do campo e o conteúdo gravado.
- Origem em branco: com origens marcadas o filtro é `B1_ORIGEM IN (...)`. Se produtos com `B1_ORIGEM` vazio entram ou não depende de como `FormatIn` trata o separador final da lista; a função não está no fonte.
- Voltar e avançar no assistente de participantes: `aResumoPerfil` só é montado na construção do passo "Confirmação" (`ResumoCli`, `ResumoFor`) e não há função de atualização como `AtuResumoUF`, `AtuResOper` e `AtuResumoPR`. Se o painel só é construído na primeira passagem, como diz o comentário de `AtuResumoUF`, mudar os perfis marcados depois de ter chegado à confirmação pode não surtir efeito. Testar.
- Voltar e avançar no modo formulário de participantes: `AtuQryBro` refaz a lista sem o código do perfil (ele só é lido quando existe a lista de perfis do modo browse). Ao remover, a lista pode vir vazia e bloquear o avanço. Testar.
- `EnsF20SQL` reativa o `F20` excluído mais recente de mesmo código e tipo sem verificar se já existe um ativo. Confirmar se pode gerar cabeçalho duplicado quando há um ativo e um excluído com a mesma chave.
- Efeito dos vínculos gravados por SQL sobre o controle de status e os filtros automáticos de perfil descritos em [[fisa164]] e [[fisa166]]: não tratado neste fonte.
- O que `FSA163GF21`, `FSA165GF23`, `FSA165GF26` e `FSA165GCIO` validam ao gravar: está nas notas [[fisa163]] e [[fisa165]], não neste fonte.
- Finalidade da lista `x174Rotinas` do [[fisa170]], em que `FISA171.PRW` aparece: não analisada aqui.

## Fontes

Todas em `Livros Fiscais/Configurador de Tributos/`, release 12.1.2510.

- `Facilitadores/FISA171.PRW :: FSA171WIZ (linha ~25)` — parâmetros, validações do modo formulário, montagem dos passos.
- `Facilitadores/FISA171.PRW :: FSA171PNIN (linha ~328)` — passo "Início" e combo de ação.
- `Facilitadores/FISA171.PRW :: FSA171PRD (linha ~388)`, `MontaEstrut (linha ~458)`, `VldGet (linha ~1040)` — campos de filtro e validações.
- `Facilitadores/FISA171.PRW :: MarkPerfil (linha ~1134)`, `FSA171QRY (linha ~1182)` — consultas de `F20`, `SB1`, `SA1`, `SA2`, `SX5` e `CCQ`.
- `Facilitadores/FISA171.PRW :: SetMarkAll (linha ~1460)`, `VLDMARK (linha ~1494)`, `VldPerOper (linha ~1517)`, `AddMarkBro (linha ~1785)` — marcação e validação das listas.
- `Facilitadores/FISA171.PRW :: DescPerfil (linha ~1575)` — nomes dos tipos de perfil.
- `Facilitadores/FISA171.PRW :: FSA171PUF (linha ~1609)`, `FSA171POPE (linha ~1674)`, `FSA171OISS (linha ~4107)`, `GetISSF3Source (linha ~4081)` — listas de UF, CFOP, tipo de operação e ISS.
- `Facilitadores/FISA171.PRW :: FSA171CLI (linha ~1744)`, `FSA171FOR (linha ~3867)`, `SelCliente (linha ~3298)`, `SelFornecedor (linha ~3908)`, `SelProduto (linha ~3244)`, `AtuQryBro (linha ~3367)`, `GetOrigens (linha ~3836)` — telas de filtro e de seleção.
- `Facilitadores/FISA171.PRW :: ResumoProd (linha ~2114)`, `ResumoCli (linha ~3428)`, `ResumoFor (linha ~3978)`, `AtuResumoUF (linha ~2444)` — resumo e amostra de 50 linhas.
- `Facilitadores/FISA171.PRW :: GravarUF (linha ~2564)`, `GravaPerOp (linha ~2681)` — gravação de UF e operação.
- `Facilitadores/FISA171.PRW :: GRVF22CLI (linha ~3524)`, `GRVF22FOR (linha ~3680)`, `F22ExistTodos (linha ~4164)`, `MontaWSA1 (linha ~4211)`, `MontaWSA2 (linha ~4243)`, `InsF22SQL (linha ~4285)`, `DelF22SQL (linha ~4353)` — gravação de participantes e checagem de `TODOS`.
- `Facilitadores/FISA171.PRW :: GRVF24PRD (linha ~2945)`, `MontaWSB1 (linha ~4485)`, `InsF24SQL (linha ~4539)`, `DelF24SQL (linha ~4588)`, `GravarProd (linha ~2831)` — gravação de produtos e função sem uso.
- `Facilitadores/FISA171.PRW :: EnsF20SQL (linha ~4402)`, `GrvF20SQL (linha ~4464)`, `GrvF20SQLPRD (linha ~4630)`, `GrvF25SQLPRD (linha ~4655)`, `GrvF25Linha (linha ~4723)` — cabeçalho e origens no modo formulário.
- `Facilitadores/FISA171.PRW :: MontaMsgLote (linha ~3154)` — mensagem final.
- `Perfis/FISA163.PRW :: MenuDef (linha ~62)` e `ViewDef (linha ~186)` — chamadas do tipo 01.
- `Perfis/FISA164.PRW :: MenuDef (linha ~82)`, `ViewDef (linha ~289)`, `FISA164RunWiz (linha ~307)` — chamadas do tipo 02 e fechamento do formulário.
- `Perfis/FISA165.PRW :: MenuDef (linha ~67)` e `ViewDef (linha ~634)` — chamadas do tipo 03.
- `Perfis/FISA166.PRW :: MenuDef (linha ~74)`, `ViewDef (linha ~273)`, `FISA166RunWiz (linha ~290)` — chamadas do tipo 04 e fechamento do formulário.
- `Cadastros/FISA170.PRW :: x174Rotinas (linha ~269)` — citação do fonte na lista de rotinas.

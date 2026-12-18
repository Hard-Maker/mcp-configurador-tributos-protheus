---
titulo: FISA166 — Perfil tributário de produto
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: FISA166 (linha ~36)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: MenuDef (linha ~63)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: ModelDef (linha ~93)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: ViewDef (linha ~199)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: VldPerfil (linha ~318)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: CargaOrigem (linha ~342)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: FSA166GF24 (linha ~381)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: FSA166DPRD (linha ~491)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: FSA166X3 (linha ~665)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: ValidDel (linha ~704)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: f166ProfOp (linha ~861)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: A166OPEN (linha ~944)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: A166Copia (linha ~1236)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: A166Excluir (linha ~1346)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: FISA170 (linha ~109)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: QryTribGen (linha ~645)"
tags: [configurador-tributos, perfil, produto, origem-do-produto]
---

# FISA166 — Perfil tributário de produto

## Para que serve

Cadastra os perfis de produto usados pelo motor de cálculo do Configurador de Tributos. Um perfil de produto tem duas listas: os códigos de produto que pertencem ao perfil e as origens de produto (tabela de origem da mercadoria) aceitas. [código]

O perfil não guarda NCM, grupo, tipo ou outro atributo do produto na tela de cadastro: a lista é de códigos de produto (`B1_COD`) ou o marcador `TODOS`. [código]

A regra tributária aponta para o perfil pelo campo `F2B_PERFPR` (ver [[fisa160]]). [código]

## Como acessar

- Função `FISA166()`. Abre um browse da tabela `F20` filtrado por filial corrente e `F20_TIPO == '04'`. [código]
- Exige as tabelas `F20`, `F24` e `F25` no dicionário; sem elas exibe aviso de dicionário desatualizado. [código]
- Opções do menu: [código]

| Opção | O que executa |
|---|---|
| Visualizar | `A166OPEN(1)`: tela própria com a lista de produtos do perfil |
| Incluir | formulário MVC `VIEWDEF.FISA166` |
| Alterar | formulário MVC `VIEWDEF.FISA166` |
| Excluir | `A166OPEN(4)`: prévia dos primeiros 1.000 produtos e, ao confirmar, `A166Excluir` |
| Copiar | `A166OPEN(5)`: pede novo código e nome e chama `A166Copia` |
| Facilitador | `FSA171WIZ("1","04")`, se a função existir no RPO (ver [[fisa171]]) |
| Altera Descricao do Perfil | `FSA166DESC()`: troca só `F20_DESC` |

- Dentro do formulário há os botões "Facilitador" e, com o controle de status ativo, "Legenda". [código]
- O modelo é publicado para REST com `PUBLISH MODEL REST NAME FISA166`. [código] Há também uma API REST própria para perfis de produto, descrita em [[api-rest-perfis]].
- Na árvore do [[fisa170]], é o nó "Perfil de Produto" (identificador `021`). [código]

## Tabelas e campos

**`F20` — cabeçalho do perfil**

| Campo | Significado | Observação |
|---|---|---|
| `F20_CODIGO` | Código do perfil | Só digitável na inclusão; máscara `@!` [código] |
| `F20_TIPO` | Tipo do perfil | Inicializado com `"04"` e oculto [código] |
| `F20_DESC` | Descrição | No formulário só é editável na inclusão; depois, pela opção "Altera Descricao do Perfil" [código] |
| `F20_STATUS` | Status quanto aos filtros automáticos | Fora da tela (ver [[profile-optimizer]]) [código] |

**`F24` — produtos do perfil**

| Campo | Significado | Observação |
|---|---|---|
| `F24_CODIGO` | Código do perfil | Preenchido pela relação com `F20_CODIGO` [código] |
| `F24_CDPROD` | Código do produto | Código existente em `SB1` ou o texto `TODOS` [código] |
| `F24_DSPROD` | Descrição do produto | Inicializada por `FSA166DPRD`: descrição de `SB1` ou "TODOS OS PRODUTOS" [código] |
| `F24_CODNCM` | Campo de NCM existente na tabela | Removido da tela pelo `ViewDef`; nenhuma função deste fonte o preenche [código] |
| `F24_TIPOPF` | Tipo do perfil | `"04"`, se o campo existir [código] |
| `F24_STATUS` | Status da linha quanto aos filtros automáticos | Fora da tela; alimenta a legenda [código] |

**`F25` — origens de produto do perfil**

| Campo | Significado | Observação |
|---|---|---|
| `F25_CODIGO` | Código do perfil | Preenchido pela relação com `F20_CODIGO` [código] |
| `F25_ORIGEM` | Código da origem do produto | Valores da tabela genérica `S0` do `SX5` [código] |
| `F25_DSORIG` | Descrição da origem | Carregada do `SX5` [código] |
| `F25_TIPOPF` | Tipo do perfil | `"04"`, se o campo existir [código] |

**`CKJ` e `CKK` — filtros do perfil**

Como em [[fisa164]]: quando as tabelas existem, o modelo ganha os grids opcionais `FISA166FILTERS` e `FISA166ITEMS`, usados só em PO-UI segundo o comentário do fonte. [código] Ver [[profile-optimizer]].

## Regras e validações

**Chave e duplicidade**

- Código + tipo de perfil não se repete na filial (`VldPerfil`). [código]
- Produto não se repete dentro do perfil (`SetUniqueLine` em `F24_CDPROD`). [código]
- Origem não se repete dentro do perfil (`SetUniqueLine` em `F25_ORIGEM`). [código]
- O mesmo produto pode estar em vários perfis: não há validação entre perfis no fonte. [inferência: a unicidade é declarada só dentro do perfil]

**Produto**

- A função `FSA166X3`, chamada na abertura do [[fisa170]], descreve a validação do campo `F24_CDPROD`: vazio, ou código existente em `SB1`, ou o texto `TODOS`. [código] A validação efetiva fica no dicionário; ver "A validar".
- No enquadramento, o motor procura em `F24` uma linha do perfil com o código do produto do item ou com `TODOS`. A comparação é por código de produto; o NCM não entra. [código]
- `TODOS` significa todos os produtos. `TODOS` e produtos específicos não convivem: na confirmação a rotina pergunta se pode excluir os específicos e, se o usuário recusar, bloqueia a gravação. Em execução sem interface a exclusão é automática. [código]
- Não existe marcação de exceção ("todos exceto"); ver [[excecoes-em-perfis]]. [código]

**Origem do produto**

- Na inclusão, a rotina preenche o grid de origens com todas as origens da tabela `S0` do `SX5`. O usuário remove as que não pertencem ao perfil. [código]
- O grid de origens não é opcional: o fonte só o torna opcional durante a cópia. [código] Logo um perfil precisa de ao menos uma origem. [inferência: grid MVC é obrigatório quando não declarado opcional]
- No enquadramento, a origem só é conferida quando a operação informa a origem do produto; nesse caso o motor exige uma linha de `F25` com a mesma origem. Não há `TODOS` para origem. [código]
- Como produto e origem são listas separadas, o perfil representa "estes produtos, com qualquer uma destas origens". Não há como dizer "produto A só com origem 1 e produto B só com origem 2" no mesmo perfil. [inferência: `F24` e `F25` não têm campo que as relacione linha a linha]

**Gravação em lote (`FSA166GF24`)**

Função pública usada por rotinas externas. Recebe perfil, operação (`"INCLUI"` ou `"EXCLUI"`) e código do produto. [código]

- Só age se o perfil existir em `F20` com tipo `04`. [código]
- Na inclusão: ignora produto já presente; se o perfil tem `TODOS`, não grava e devolve o perfil na lista de "não atualizados"; caso contrário grava direto em `F24` com status em branco. [código]
- Na exclusão: apaga a linha, se existir. [código]
- Não valida a existência do produto em `SB1`. [código]

**Exclusão do perfil (`A166Excluir`)**

- Bloqueada se existir regra tributária (`F2B`) na filial com `F2B_PERFPR` igual ao código do perfil. [código]
- Se liberada, marca como excluídos `F24`, `F25`, `CKK`, `CKJ` e `F20` por SQL direto. [código]

**Cópia do perfil (`A166Copia`)**

- Cria o cabeçalho pelo modelo, descarta as origens sugeridas automaticamente e copia produtos e origens do perfil de origem por SQL. [código]
- Os filtros (`CKJ`/`CKK`) não são copiados. [código]

**Otimizador**

- `f166ProfOp(nOperation, cCodProd)` executa o otimizador de perfis para o produto informado, em inclusão ou alteração, somente no Brasil. Segundo o comentário do fonte, é chamada pelo cadastro de produtos após a gravação (`MATA010EVBRA`, função `AfterTTS`). [código]
- Ao digitar um produto no grid, um gatilho atualiza o status da linha (`updLineStatus`). [código]

## Valores de domínio

| Campo | Valor | Significado |
|---|---|---|
| `F20_TIPO` / `F24_TIPOPF` / `F25_TIPOPF` | `04` | Perfil de produto [código] |
| `F24_CDPROD` | `TODOS` | Todos os produtos [código] |
| `F25_ORIGEM` | códigos da tabela `S0` do `SX5` | Origem da mercadoria [código] |
| `F24_STATUS` | mesmos códigos de `F22_STATUS` | Ver [[fisa164]] e [[profile-optimizer]] [inferência: o mesmo componente `ProfileOptimizerMVC` é usado nos dois cadastros] |

## Relação com a planilha modelo

Coluna **PRODUTO** da aba "Jornada Unificada" → código do perfil em `F20_CODIGO` (tipo `04`), informado na regra em `F2B_PERFPR`.

| Valor na planilha | Como fica no ERP |
|---|---|
| "TODOS - Todos os produtos" | Perfil com uma linha `F24_CDPROD = TODOS` e as origens desejadas em `F25`. A carga [[fisa160n]] cria um perfil assim. [código] |
| "TODOS exceto NCM 11111111, 22222222" | Não há exceção nem NCM no cadastro. É preciso um perfil com a lista dos códigos de produto cujos NCM não são os excluídos, montada pelo [[fisa171]] ou mantida por filtro automático ([[profile-optimizer]]). Ver [[excecoes-em-perfis]]. [inferência: `F24` guarda código de produto] |
| NCM específico | Um perfil com todos os produtos daquele NCM, listados por código. [inferência: mesmo motivo] |

Aba **"Regras por NCM"**, coluna "origem do produto" → linhas de `F25_ORIGEM` do perfil de produto. [inferência: é o único lugar do perfil que guarda origem]

## Pontos de atenção

- O campo `F24_CODNCM` existe na tabela mas está escondido. Não assuma que o perfil filtra por NCM: neste fonte nada grava nem lê esse campo, e nenhum outro fonte da pasta `Livros Fiscais` o cita. [código]
- Perfil por lista envelhece: produto novo só entra sozinho se houver filtro automático e o otimizador rodar ([[profile-optimizer]]). [inferência: `F24` é lista estática]
- A origem considerada é a do perfil (`F25`). Perfil criado sem revisar as origens fica com todas as origens da tabela `S0`. [código]
- Exclusão e cópia são feitas por SQL direto, fora do modelo MVC. [código]
- O grid de produtos aceita até 9.999.999 linhas. [código]

## A validar

- Validação efetiva de `F24_CDPROD` no dicionário: `FSA166X3` monta a expressão mas não a aplica dentro deste fonte.
- Uso do campo `F24_CODNCM` fora da pasta `Livros Fiscais` (a busca feita cobriu só essa pasta).
- Se o grid de produtos pode ficar vazio na inclusão e na alteração pelo formulário MVC.
- Obrigatoriedade e tamanhos dos campos no dicionário; modo de compartilhamento de `F20`, `F24` e `F25`.
- Como o motor compara a origem do item do documento com `F25` (origem do cadastro do produto ou do item da nota) — ver notas do motor de cálculo.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW` — funções `FISA166`, `MenuDef`, `ModelDef`, `ViewDef`, `FISA166RunWiz`, `VldPerfil`, `CargaOrigem`, `FSA166GF24`, `FSA166DPRD`, `FSA166X3`, `AtuTpPF04`, `ValidDel`, `updLineStatus`, `f166ProfOp`, `FSA166DESC`, `A166OPEN`, `A166Copia`, `A166Excluir`.
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW` — chamada de `FSA166X3` (linha ~109) e seleção do nó `021` (linha ~706).
- `Livros Fiscais/CONFXFIS.prw` — função `QryTribGen`, junções com `F24` e `F25` (linhas ~645 a ~656).

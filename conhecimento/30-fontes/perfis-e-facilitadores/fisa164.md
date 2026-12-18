---
titulo: FISA164 — Perfil tributário de participante
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: FISA164 (linha ~43)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: MenuDef (linha ~71)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: ModelDef (linha ~102)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: ViewDef (linha ~201)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: A164ChgF3 (linha ~335)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: VldCliFor (linha ~405)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: FSA164GF22 (linha ~637)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: F164EhTodos (linha ~774)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: ValidDel (linha ~785)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: getParStCode (linha ~1076)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: f164ProfOp (linha ~1101)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: VldF22Grid (linha ~1247)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: SanitizaF22 (linha ~1324)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: A164OPEN (linha ~1373)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: A164Copia (linha ~1604)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: A164Excluir (linha ~1685)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: F164ExcedeLim (linha ~1768)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: FSA164DESC (linha ~1811)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: VldPerfil (linha ~318)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: FSA170Sanit (linha ~1231)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: QryTribGen (linha ~613)"
tags: [configurador-tributos, perfil, participante, cliente, fornecedor]
---

# FISA164 — Perfil tributário de participante

## Para que serve

Cadastra os perfis de participante usados pelo motor de cálculo do Configurador de Tributos. Um perfil de participante é uma lista de clientes e fornecedores, identificados por código e loja. [código]

O perfil não guarda atributos do participante (regime, tipo de pessoa, contribuinte, UF, país). Ele guarda somente a lista de códigos, ou o marcador `TODOS` para um tipo inteiro (todos os clientes ou todos os fornecedores). [código]

A regra tributária aponta para o perfil pelo campo `F2B_PERFPA` (ver [[fisa160]]). [código]

## Como acessar

- Função `FISA164()`. Abre um browse da tabela `F20` filtrado por filial corrente e `F20_TIPO == '02'`. [código]
- Se as tabelas `F20` e `F22` não existirem no dicionário, a rotina exibe aviso de dicionário desatualizado e não abre. [código]
- Opções do menu: [código]

| Opção | O que executa |
|---|---|
| Visualizar | `A164OPEN(1)`: tela própria (não é o formulário MVC) com código, nome e a lista completa de participantes |
| Incluir | formulário MVC `VIEWDEF.FISA164` |
| Alterar | formulário MVC `VIEWDEF.FISA164` |
| Excluir | `A164OPEN(4)`: mostra prévia dos primeiros 1.000 participantes e, ao confirmar, chama `A164Excluir` |
| Copiar | `A164OPEN(5)`: pede novo código e novo nome e chama `A164Copia` |
| Facilitador - Clientes | `FSA171WIZ("1","02","CLI")`, se a função existir no RPO (ver [[fisa171]]) |
| Facilitador - Fornecedores | `FSA171WIZ("1","02","FOR")`, se a função existir no RPO |
| Altera Descricao do Perfil | `FSA164DESC()`: troca só `F20_DESC`, sem carregar o grid |

- Dentro do formulário MVC há botões "Facilitador - Clientes", "Facilitador - Fornecedores" e, quando o controle de status está ativo, "Legenda". [código]
- O modelo é publicado para REST com `PUBLISH MODEL REST NAME FISA164`. [código] Existe também uma API REST própria para perfis de participante, descrita em [[api-rest-perfis]].
- Na árvore do [[fisa170]], é o nó "Perfil de Participante" (identificador `023`). [código]

## Tabelas e campos

**`F20` — cabeçalho do perfil (comum aos quatro tipos de perfil)**

| Campo | Significado | Observação |
|---|---|---|
| `F20_FILIAL` | Filial | `xFilial("F20")` [código] |
| `F20_CODIGO` | Código do perfil | Só pode ser digitado na inclusão; máscara `@!` (maiúsculas) [código] |
| `F20_TIPO` | Tipo do perfil | Inicializado com `"02"` e oculto na tela [código] |
| `F20_DESC` | Descrição | No formulário só é editável na inclusão; depois, só pela opção "Altera Descricao do Perfil" [código] |
| `F20_STATUS` | Status do perfil quanto aos filtros automáticos | Fora da tela; gravado pela classe de apoio `ProfileOptimizerMVC` (método `updProfStatus`), pela API REST na inclusão em lote e pelo [[fisa171]] ao criar o cabeçalho (ver [[profile-optimizer]] e [[api-rest-perfis]]) [código] |
| `F20_NATOPE` | Campo existente na tabela | Só aparece na cópia do cabeçalho em `A164Copia`; uso não identificado neste fonte [código] |

**`F22` — participantes do perfil**

| Campo | Significado | Observação |
|---|---|---|
| `F22_FILIAL` | Filial | `xFilial("F22")` [código] |
| `F22_CODIGO` | Código do perfil | Preenchido pela relação com `F20_CODIGO`; obrigatoriedade retirada no modelo [código] |
| `F22_TPPART` | Tipo do participante | `1` = fornecedor, `2` = cliente [código] |
| `F22_CLIFOR` | Código do cliente ou fornecedor | Consulta padrão muda conforme o tipo: `SA2` para fornecedor, `SA1` para cliente. Aceita `TODOS` [código] |
| `F22_LOJA` | Loja | Preenchida por gatilho a partir do cadastro; para `TODOS` a loja é uma sequência de `Z` do tamanho do campo [código] |
| `F22_RAZSOC` | Razão social | Preenchida por gatilho e por cache; não é chave [código] |
| `F22_TIPOPF` | Tipo do perfil | Inicializado com `"02"`, se o campo existir [código] |
| `F22_STATUS` | Status da linha quanto aos filtros automáticos | Fora da tela; alimenta a legenda [código] |

**`CKJ` e `CKK` — filtros do perfil**

Quando as duas tabelas existem no dicionário, o modelo ganha dois grids opcionais: `FISA164FILTERS` (`CKJ`, ligado por `CKJ_CODIGO` = `F20_CODIGO` e `CKJ_TIPOPF` = `F20_TIPO`) e `FISA164ITEMS` (`CKK`, ligado por `CKK_IDFILT` = `CKJ_ID`). O comentário do fonte diz que esse modelo só é usado em PO-UI; os grids não aparecem na tela do SmartClient. [código] O funcionamento dos filtros está em [[profile-optimizer]].

A obrigatoriedade de cada campo vem do dicionário (SX3), que não está no fonte; ver "A validar".

## Regras e validações

**Chave e duplicidade**

- O par código + tipo de perfil não pode se repetir na filial: a validação de `F20_CODIGO` chama `VldPerfil`, que procura `F20` por filial + código + `"02"`. [código]
- Dentro do perfil, a combinação tipo + código + loja do participante não pode se repetir (`SetUniqueLine`). [código]
- O mesmo participante pode constar em vários perfis: não há validação entre perfis no fonte. [inferência: a unicidade é declarada só para as linhas de um mesmo perfil]

**Validação do participante**

- A loja é validada por `VldCliFor`: aceita a combinação `TODOS` + loja `ZZ…`; para tipo `1` exige que código + loja exista em `SA2`; para tipo `2`, em `SA1`. Loja em branco passa na validação do campo. [código]
- Ao gravar, linhas novas com tipo, código ou loja em branco são apagadas do grid em vez de gerar erro (`VldF22Grid`). [código]

**`TODOS`**

- `TODOS` vale por tipo de participante: uma linha tipo `2` com `F22_CLIFOR = "TODOS"` e loja `ZZ…` significa todos os clientes; a mesma linha com tipo `1` significa todos os fornecedores. A razão social exibida nesses casos vem de textos fixos da rotina. [código]
- `TODOS` e participantes específicos do mesmo tipo não convivem. Na confirmação, se o grid tiver `TODOS` e também códigos específicos do mesmo tipo, a rotina pergunta se pode excluir os específicos; se o usuário recusar, a gravação é bloqueada. Em execução sem interface a exclusão é automática. [código]
- É permitido misturar tipos: por exemplo `TODOS` para clientes e uma lista específica de fornecedores no mesmo perfil. [código]
- Não existe marcação de exceção. Não há campo nem valor que signifique "todos exceto"; ver [[excecoes-em-perfis]]. [código]
- No enquadramento, o motor procura em `F22` uma linha do perfil com o tipo do participante do documento e com o código + loja dele, ou com `TODOS` + loja `ZZ…`. [código]

**Gravação em lote (`FSA164GF22`)**

Função pública usada por rotinas externas, como o facilitador. Recebe perfil, operação (`"INCLUI"` ou `"EXCLUI"`), tipo, código e loja. [código]

- Só age se o perfil existir em `F20` com tipo `02`. [código]
- Na inclusão: se o participante já está no perfil, não faz nada; se o perfil já tem `TODOS` para aquele tipo, não grava e devolve o perfil na lista de "não atualizados"; caso contrário grava a linha direto em `F22`. [código]
- Na exclusão: apaga a linha correspondente, se existir. [código]
- Esta função não valida a existência do participante em `SA1`/`SA2`. [código]

**Exclusão do perfil (`A164Excluir`)**

- Bloqueada se existir regra tributária (`F2B`) na filial com `F2B_PERFPA` igual ao código do perfil. A mensagem informa violação de integridade com a tabela `F2B`. [código]
- Se liberada, marca como excluídos os participantes (`F22`), os filtros (`CKK`, `CKJ`) e o cabeçalho (`F20`) por comandos SQL diretos. [código]

**Cópia do perfil (`A164Copia`)**

- Cria o novo cabeçalho pelo modelo MVC e copia os participantes por SQL, incluindo `F22_STATUS`. [código]
- Os filtros (`CKJ`/`CKK`) não são copiados. [código]

**Controle de status e otimizador**

- O controle de status só é ativado se existirem `F20_STATUS`, `F22_STATUS` e a classe `ProfileOptimizerMVC`. [código]
- `f164ProfOp(cType, nOperation)` executa o otimizador de perfis para participantes, com `cType` igual a `'CUSTOMER'` ou `'SUPPLIER'`, somente no Brasil e somente em inclusão ou alteração. Segundo o comentário do fonte, é chamada pelos cadastros de fornecedor e de cliente após a gravação (`MATA020EVBRA.prw` e `CRM980EventBRAFIS.prw`, função `AfterTTS`). [código]

**Saneamento**

- `SanitizaF22` apaga, em todas as filiais, linhas de `F22` com tipo, código ou loja em branco e linhas sem cabeçalho `F20` tipo `02` correspondente. É chamada por `FSA170Sanit`, dentro da carga executada na abertura do [[fisa170]]. [código]

## Valores de domínio

| Campo | Valor | Significado |
|---|---|---|
| `F20_TIPO` / `F22_TIPOPF` | `02` | Perfil de participante [código] |
| `F22_TPPART` | `1` | Fornecedor (`SA2`) [código] |
| `F22_TPPART` | `2` | Cliente (`SA1`) [código] |
| `F22_CLIFOR` + `F22_LOJA` | `TODOS` + `ZZ…` | Todos os participantes daquele tipo [código] |
| `F20_STATUS` / `F22_STATUS` | `1` | `MANUAL` [código] |
| `F20_STATUS` / `F22_STATUS` | `2` | `AUTOMATIZADO` [código] |
| `F20_STATUS` / `F22_STATUS` | `3` | `MANUAL_EM_CONFORMIDADE` [código] |
| `F20_STATUS` / `F22_STATUS` | `4` | `MANUAL_FORA_CONFORMIDADE` [código] |

O significado de negócio de cada status está em [[profile-optimizer]].

## Relação com a planilha modelo

Coluna **PARTICIPANTE** da aba "Jornada Unificada" → código do perfil em `F20_CODIGO` (tipo `02`), informado na regra em `F2B_PERFPA`.

| Valor na planilha | Como fica no ERP |
|---|---|
| "TODOS" | Perfil com duas linhas: tipo `1` + `TODOS` e tipo `2` + `TODOS`. A carga [[fisa160n]] cria exatamente esse perfil. [código] |
| "TODOS (exceto simples nacional)" | Não há exceção no perfil. É preciso um perfil com a lista explícita dos participantes que não são do Simples Nacional, montada pelo [[fisa171]] ou mantida por filtro automático ([[profile-optimizer]]). Ver [[excecoes-em-perfis]]. [inferência: decorre de `F22` só guardar código e loja] |
| "Fornecedores exterior" | Perfil com linhas tipo `1` para cada fornecedor estrangeiro, listados um a um ou selecionados por critério no facilitador. [inferência: mesmo motivo] |
| Clientes ou fornecedores nomeados | Uma linha por código + loja. [código] |

## Pontos de atenção

- Perfil por lista envelhece: cliente ou fornecedor cadastrado depois não entra sozinho num perfil de lista manual. A entrada automática depende do otimizador e de filtros cadastrados ([[profile-optimizer]]). [inferência: `F22` é lista estática e o otimizador é disparado pelos cadastros]
- Acima de 270.000 participantes num perfil, a razão social deixa de ser exibida na alteração, por desempenho. [código]
- O grid aceita até 9.999.999 linhas. [código]
- Exclusão e cópia não passam pelo modelo MVC: são feitas por SQL direto, então pontos de entrada e validações de dicionário do modelo não atuam sobre elas. [inferência: `A164Excluir` e `A164Copia` usam `TcSqlExec`]
- O bloqueio de exclusão olha só `F2B_PERFPA` da filial corrente. [código]

## A validar

- Obrigatoriedade, tamanho e validações de dicionário (SX3) dos campos de `F20` e `F22`.
- Modo de compartilhamento das tabelas `F20` e `F22` entre filiais.
- Se a opção "Alterar" do formulário MVC permite excluir todas as linhas do grid (perfil vazio).
- Endereço e formato do serviço REST gerado por `PUBLISH MODEL REST NAME FISA164`.
- Como o motor de cálculo trata um perfil que não contém o participante do documento (regra não se aplica?) — ver notas do motor de cálculo.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW` — funções `FISA164`, `MenuDef`, `ModelDef`, `ViewDef`, `A164ChgF3`, `A164TRG`, `VldCliFor`, `A164RAZSOC`, `FSA164GF22`, `F164EhTodos`, `ValidDel`, `getParStCode`, `getParStDesc`, `f164ProfOp`, `VldF22Grid`, `isF22LineEmpty`, `SanitizaF22`, `A164OPEN`, `A164Copia`, `A164Excluir`, `F164ExcedeLim`, `FSA164DESC`.
- `Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW` — função `VldPerfil` (linha ~318), compartilhada pelos quatro cadastros de perfil.
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW` — seleção do nó `023` (linha ~718) e função `FSA170Sanit` (linha ~1231).
- `Livros Fiscais/CONFXFIS.prw` — função `QryTribGen`, junção com `F22` (linha ~613).

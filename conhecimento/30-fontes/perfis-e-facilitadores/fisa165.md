---
titulo: FISA165 — Perfil tributário de operação
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: FISA165 (linha ~29)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: MenuDef (linha ~56)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: ModelDef (linha ~82)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: ViewDef (linha ~338)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: Fisa165POS (linha ~657)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: MemoToArr (linha ~740)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: CK2VAL (linha ~818)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: AddDadosAd (linha ~883)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: GrvCfop (linha ~1130)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: FSA165CARG (linha ~1184)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: AllCfops (linha ~1417)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: FSA165GF23 (linha ~1460)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: FSA165GF26 (linha ~1535)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: FSA165DOPE (linha ~1608)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: CargaTpOper (linha ~1633)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: FSA165GCIO (linha ~1656)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: ValidDel (linha ~1750)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: vldMsgFld (linha ~1902)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: chkDupRows (linha ~2023)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: F165VldIdTrib (linha ~2150)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: PosVldCI7 (linha ~2188)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: F165VldCI6CI7 (linha ~2291)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: x170Carga (linha ~943)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: QryTribGen (linha ~623)"
tags: [configurador-tributos, perfil, operacao, cfop, tipo-de-operacao, codigo-de-servico]
---

# FISA165 — Perfil tributário de operação

## Para que serve

Cadastra os perfis de operação usados pelo motor de cálculo do Configurador de Tributos. Um perfil de operação reúne três listas: CFOPs, tipos de operação e códigos de serviço (ISS). [código]

O mesmo cadastro carrega ainda três complementos ligados ao perfil: mensagens por CFOP/tipo de operação/código de serviço, dados adicionais de operação (ver [[dado-adicional]]) e, em release posterior, políticas de tributo por tipo de nota. [código]

A regra tributária aponta para o perfil pelo campo `F2B_PERFOP` (ver [[fisa160]]). [código]

## Como acessar

- Função `FISA165()`. Abre um browse de `F20` filtrado por filial corrente e `F20_TIPO == '03'`. Exige `F20` e `F23` no dicionário. [código]
- Menu: Visualizar, Incluir, Alterar, Excluir e Copiar, todos pelo formulário MVC `VIEWDEF.FISA165`; e Facilitador, `FSA171WIZ("1","03")`, se a função existir no RPO (ver [[fisa171]]). [código]
- Dentro do formulário há o botão "Facilitador", `FSA171WIZ("2","03")`. [código]
- A tela tem o cabeçalho e um conjunto de abas: "CFOP'S", "Tipo de operação", "Código de Serviço", "Mensagens" (se existir a tabela `CKC`), "Dados Adicionais de Operação" (se existirem `CK2` e `CK4`) e a aba de políticas de tributo por tipo de nota (se `CI6` e `CI7` estiverem habilitadas). [código]
- O modelo é publicado para REST com `PUBLISH MODEL REST NAME FISA165`. [código]
- Na árvore do [[fisa170]], é o nó "Perfil de Operação" (identificador `022`). [código]

## Tabelas e campos

**`F20` — cabeçalho**: `F20_CODIGO` (só digitável na inclusão, máscara `@!`), `F20_TIPO` (inicializado com `"03"`, oculto), `F20_DESC`. O campo `F20_STATUS` fica fora do modelo desta rotina. [código]

**`F23` — CFOPs do perfil**

| Campo | Significado | Observação |
|---|---|---|
| `F23_CODIGO` | Código do perfil | Relação com `F20_CODIGO` [código] |
| `F23_CFOP` | CFOP | Não se repete no perfil; o grid é obrigatório [código] |
| `F23_TIPOPF` | Tipo do perfil | `"03"`, se o campo existir [código] |

**`F26` — tipos de operação do perfil**

| Campo | Significado | Observação |
|---|---|---|
| `F26_CODIGO` | Código do perfil | Relação com `F20_CODIGO` [código] |
| `F26_TPOPER` | Tipo de operação | Código da tabela genérica `DJ` do `SX5` ou o texto `TODOS` [código] |
| `F26_DESCRI` | Descrição | Inicializada por `FSA165DOPE` [código] |
| `F26_TIPOPF` | Tipo do perfil | `"03"`, se o campo existir [código] |

**`CIO` — códigos de serviço do perfil** (só se a tabela existir)

| Campo | Significado | Observação |
|---|---|---|
| `CIO_CODIGO` | Código do perfil | Relação com `F20_CODIGO` [código] |
| `CIO_CODISS` | Código de serviço | Validado por `VldCodISS`, função definida fora deste fonte; aceita `TODOS` [código] |
| `CIO_TIPOPF` | Tipo do perfil | `"03"`, se o campo existir [código] |

**`CKC` — mensagens do perfil** (só se a tabela existir): `CKC_CODIGO` (perfil), `CKC_CFOP`, `CKC_TPOPER`, `CKC_CODISS`, `CKC_MSGCOD` (código da mensagem). [código]

**`CK4` — dados adicionais do perfil** (só se `CK2` e `CK4` existirem): `CK4_CODF20` (código do perfil), `CK4_CODIGO` (código do dado adicional, cadastrado em `CK2`), `CK4_CONTEU` (valor). Na tela são usados campos auxiliares que não vão para o banco: código, valor, descrição e um campo memo com a lista. [código]

**`CI6` e `CI7` — política de tributo para documentos com origem**: `CI6` guarda o tipo de nota (`CI6_TPNOTA`) por perfil; `CI7` guarda, por tipo de nota, tributo (`CI7_TRIB`), modo (`CI7_MODO`) e vigência (`CI7_VIGINI`, `CI7_VIGFIM`). O recurso é ligado por uma verificação que cita a release 12.1.2610. [código]

## Regras e validações

**Chave e listas**

- Código + tipo de perfil não se repete na filial (`VldPerfil`, em `FISA166.PRW`). [código]
- O grid de CFOP não pode ficar vazio: todo perfil de operação tem ao menos um CFOP. [código]
- CFOP, tipo de operação e código de serviço não se repetem dentro do perfil. [código]
- Os grids de tipo de operação e de código de serviço são opcionais. [código]
- O mesmo CFOP pode estar em vários perfis: não há validação entre perfis no fonte. [inferência: a unicidade é declarada só dentro do perfil; a carga padrão repete CFOPs entre perfis]

**`TODOS`**

- Tipo de operação: na inclusão, a rotina já sugere uma linha `TODOS` ("TODOS OS TIPOS DE OPERACAO"). `TODOS` e tipos específicos não convivem: na confirmação a rotina pergunta se pode excluir os específicos; se o usuário recusar, bloqueia. [código]
- Código de serviço: mesma regra do tipo de operação, aplicada a `CIO_CODISS`. [código]
- CFOP: este fonte não trata `TODOS` em `F23_CFOP`. O perfil padrão "TODOS OS CFOPs" é montado com a lista de todos os CFOPs de quatro dígitos da tabela `13` do `SX5`, um por linha. [código]
- Não existe marcação de exceção ("todos exceto"); ver [[excecoes-em-perfis]]. [código]

**Como o motor usa as três listas no enquadramento**

- CFOP: exige uma linha de `F23` com exatamente o CFOP da operação. Não há coringa para CFOP. [código]
- Tipo de operação: só é conferido quando a operação tem tipo de operação informado; nesse caso exige linha de `F26` com o mesmo tipo ou com `TODOS`. [código]
- Código de serviço: só é conferido quando a operação tem código de serviço; nesse caso exige linha de `CIO` com o mesmo código ou com `TODOS`. [código]
- Consequência: perfil sem nenhuma linha em `F26` não enquadra operação que tenha tipo de operação, e perfil sem linha em `CIO` não enquadra operação que tenha código de serviço. [inferência: as junções com `F26` e `CIO` são obrigatórias quando o dado existe na operação]

**Mensagens (`CKC`)**

- `CKC_CFOP` tem de ser um CFOP presente na aba de CFOPs ou `TODOS`. [código]
- `CKC_TPOPER` pode ficar vazio, ser `TODOS`, ou ser um tipo presente na aba; se a aba tiver `TODOS`, aceita qualquer código da tabela `DJ` do `SX5`. [código]
- `CKC_CODISS` segue a mesma lógica, com a tabela `60` do `SX5`. [código]
- A combinação CFOP + tipo de operação + código de serviço + mensagem não se repete, e a rotina também recusa linhas que se sobrepõem por causa de `TODOS`. [código]

**Dados adicionais (`CK4`)**

- O código informado tem de existir em `CK2` com tipo `2` (perfil de operação). [código]
- O valor é escolhido numa lista montada a partir do cadastro do dado adicional: opções fixas (`CK2_CBOX`) ou devolvidas por função (`CK2_FUNORI`). [código]
- Um mesmo código não pode constar duas vezes no perfil. [código]
- Na alteração, a rotina apaga todos os `CK4` do perfil e regrava a partir da lista; na exclusão do perfil, apaga os `CK4`. [código]
- Detalhes em [[dado-adicional]].

**Política de tributo por tipo de nota (`CI6`/`CI7`)**

- Tipo de nota não se repete no perfil; cada tipo de nota precisa de ao menos um detalhe completo (tributo, modo e vigência inicial). [código]
- O tributo tem de existir no cadastro de tributos (`F2E`) ou ser `TODOS`. [código]
- Vigências do mesmo tributo (ou de `TODOS`) não podem se sobrepor. [código]

**Gravação em lote**

`FSA165GF23` (CFOP), `FSA165GF26` (tipo de operação) e `FSA165GCIO` (código de serviço) recebem o código do perfil, uma lista e a ação (`'1'` inclui o que falta, `'2'` exclui o que existe). Abrem o modelo em alteração, só para perfil existente com tipo `03`, e gravam pelo MVC, passando pelas validações do modelo. [código]

**Exclusão do perfil**

- É feita pelo formulário MVC padrão. Este fonte não contém verificação de uso do perfil em regras tributárias. [código] Ver "A validar".

## Valores de domínio

| Campo | Valor | Significado |
|---|---|---|
| `F20_TIPO` / `F23_TIPOPF` / `F26_TIPOPF` / `CIO_TIPOPF` | `03` | Perfil de operação [código] |
| `F26_TPOPER` | `TODOS` ou código da tabela `DJ` do `SX5` | Tipo de operação [código] |
| `CIO_CODISS` | `TODOS` ou código de serviço | Código de serviço; a aba de mensagens confere com a tabela `60` do `SX5` [código] |
| `CK4_CODIGO` | códigos de `CK2` tipo `2` | Ver [[dado-adicional]] [código] |
| `CI7_TRIB` | `TODOS` ou código de `F2E` | Tributo da política [código] |

**Perfis criados pela carga inicial (`FSA165CARG`)**

A carga é chamada por `x170Carga`, na abertura do [[fisa170]], e só roda se não houver nenhum registro de `F23` na filial. Cria 53 perfis com códigos sequenciais a partir de `000001`, cada um com `F26_TPOPER = TODOS`. Só grava CFOPs que existam na tabela `13` do `SX5` com quatro dígitos. [código]

| Códigos | Conteúdo |
|---|---|
| `000001`–`000004` | Aquisição de serviço de comunicação: interna, interestadual, importação, todas |
| `000005`–`000008` | Aquisição de energia elétrica: interna, interestadual, importação, todas |
| `000009`–`000012` | Aquisição de serviço de transporte: interna, interestadual, importação, todas |
| `000013`–`000016` | Aquisição de combustível: interna, interestadual, importação, todas |
| `000017`–`000020` | Aquisição para comercialização: interna, interestadual, importação, todas |
| `000021`–`000024` | Aquisição para industrialização: interna, interestadual, importação, todas |
| `000025` | Todas as entradas (CFOPs iniciados por 1, 2 ou 3, exceto os de devolução de compras) |
| `000026`–`000029` | Venda: interna, interestadual, mercado externo, todas |
| `000030`–`000033` | Revenda: interna, interestadual, mercado externo, todas |
| `000034`–`000037` | Venda de combustível: interna, interestadual, exportação, todas |
| `000038`–`000041` | Prestação de serviço de transporte: interna, interestadual, exterior, todas |
| `000042`–`000045` | Venda de energia elétrica: interna, interestadual, exportação, todas |
| `000046`–`000049` | Prestação de serviço de comunicação: interna, interestadual, exterior, todas |
| `000050` | Todas as saídas (CFOPs iniciados por 5, 6 ou 7, exceto os de devolução de vendas) |
| `000051` | Todos os CFOPs (todos os de quatro dígitos da tabela `13`, inclusive devoluções) |
| `000052` | Devolução de compras |
| `000053` | Devolução de vendas |

A numeração acima decorre da ordem das chamadas no fonte. [inferência: o código é incrementado a cada perfil gravado, na sequência das chamadas de `GrvCfop`] As listas de CFOP de cada grupo estão fixas em `FSA165CARG`.

## Relação com a planilha modelo

Colunas **OPERACAO** e **CFOP** da aba "Jornada Unificada" → código do perfil em `F20_CODIGO` (tipo `03`), informado na regra em `F2B_PERFOP`.

| Valor na planilha | Como fica no ERP |
|---|---|
| Um CFOP | Perfil com uma linha em `F23` e tipo de operação `TODOS`. [código] |
| Conjunto de CFOPs | Perfil com uma linha de `F23` por CFOP. [código] |
| Todas as operações | Perfil com todos os CFOPs listados; a carga padrão já entrega o `000051`. [código] |
| "Todos exceto CFOP X" | Não há exceção: liste todos os CFOPs desejados, sem o X. Ver [[excecoes-em-perfis]]. [inferência: `F23` é lista de CFOPs sem operador] |

Antes de criar um perfil novo, vale conferir se um dos 53 perfis padrão já cobre o conjunto de CFOPs da linha da planilha. [inferência: a carga cobre os grupos mais comuns]

## Pontos de atenção

- Os códigos `000001` a `000053` só correspondem à tabela acima se a carga padrão rodou naquela filial e ninguém alterou os perfis. Confira antes de reutilizar. [inferência: a carga só roda com `F23` vazia e os perfis são editáveis]
- A regra de CBS/IBS criada pela carga [[fisa160n]] usa o perfil de operação `000051` fixo no fonte. [código]
- Serviço: ao montar perfil para operações com código de serviço, inclua a linha `TODOS` ou os códigos na aba "Código de Serviço"; a aba é opcional na tela, mas a falta dela impede o enquadramento. [inferência: ver a regra de enquadramento acima]
- CFOP ausente da tabela `13` do `SX5` na hora da carga não entra em nenhum perfil padrão. [código]
- Na aba de dados adicionais, clicar em "Adiciona" sem valor escolhido não inclui nada e não avisa. [código]
- A verificação de código repetido na aba de dados adicionais procura o código como trecho do texto da lista; um código que seja parte de outro já listado é recusado como repetido. [código]
- As abas de CFOP e de tipo de operação aceitam até 9.999.999 linhas; código de serviço e mensagens, 9.999. [código]

## A validar

- Validação de dicionário de `F23_CFOP` (se aceita CFOP inexistente no `SX5` ou o texto `TODOS`) e de `F26_TPOPER`.
- Onde está definida `VldCodISS` e o que ela aceita.
- Se a exclusão de um perfil de operação em uso por regra (`F2B_PERFOP`) é bloqueada pela integridade referencial do dicionário; este fonte não faz a verificação que [[fisa164]] e [[fisa166]] fazem.
- Qual campo do documento fiscal o motor compara com `F26_TPOPER` (tabela `DJ`) e com `CIO_CODISS` — ver notas do motor de cálculo.
- Se as tabelas `CI6`/`CI7` e a aba de políticas estão disponíveis na 12.1.2510, já que a habilitação cita a 12.1.2610.
- Significado e opções de `CI6_TPNOTA` e `CI7_MODO` (vêm do dicionário).

## Fontes

- `Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW` — funções `FISA165`, `MenuDef`, `ModelDef`, `ViewDef`, `Fisa165POS`, `GravaCK4`, `MemoToArr`, `DeleteCK4`, `CK2VAL`, `AddDadosAd`, `validAddic`, `GetCK4`, `GrvCfop`, `FSA165CARG`, `AllCfops`, `FSA165GF23`, `FSA165GF26`, `FSA165DOPE`, `CargaTpOper`, `FSA165GCIO`, `AtuTpPF03`, `ValidDel`, `vldMsgGrp`, `vldMsgFld`, `validLine`, `chkDupRows`, `F165VldVigCI7`, `F165VldIdTrib`, `PosVldCI7`, `F165VldCI6CI7`.
- `Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW` — função `VldPerfil` (linha ~318).
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW` — função `x170Carga` (linha ~943) e seleção do nó `022` (linha ~712).
- `Livros Fiscais/CONFXFIS.prw` — função `QryTribGen`, junções com `F23`, `F26` e `CIO` (linhas ~623 a ~642).

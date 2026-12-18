---
titulo: FISA160 — Regra de Cálculo de Documentos Fiscais (regra tributária, F2B)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: MenuDef (linha ~83)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: ModelDef (linha ~115)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: ViewDef (linha ~348)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: VALIDACAO (linha ~1004)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: VigIniFIm (linha ~1085)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: VldCodigo (linha ~1171)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FSA160Grava (linha ~1226)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: GravaF2B (linha ~1440)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: getF2B (linha ~1561)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: Fsa160Form (linha ~1589)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: GetFormval (linha ~2205)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: PreGrvCIN (linha ~2297)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FuncObrig (linha ~2391)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: RetPercDif (linha ~2503)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FSA160OPR (linha ~2533)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: delTRVers (linha ~2573)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: findTaxF2D (linha ~2640)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: GetChvMd5 (linha ~2672)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: X160TPREG (linha ~2864)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: validAddic (linha ~3924)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: xFisTpForm (linha ~526)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: XFISTREGRA (linha ~1605)"
tags: [configurador-tributos, fisa160, regra-tributaria, f2b, formula, vigencia]
---

# FISA160 — Regra de Cálculo de Documentos Fiscais (regra tributária, F2B)

## Para que serve

- Cadastra a regra tributária: o registro que diz qual tributo é calculado, com qual regra de base, qual regra de alíquota, para quais perfis, com qual escrituração, regra financeira, regra de apuração e guia. `[código]`
- Grava o cabeçalho na `F2B`, as fórmulas na `CIN` e, quando o ambiente tem as tabelas `CK2` e `CK5`, os dados adicionais de operação na `CK5`. `[código]`
- A visão de conjunto dos vínculos está em [[anatomia-da-regra-tributaria]].

## Como acessar

- [[fisa170]] → Regras Fiscais → Regras de Cálculo → "Regra de Cálculo - Documentos Fiscais" (nó 044), que chama `FISA160()`. `[código]`
- O browse dentro do FISA170 mostra só as versões ativas (`F2B_ALTERA == '2'` ou vazio). `[código]`
- Opções do menu: Visualizar, Incluir, Alterar, Excluir, Copiar, "Histórico de Alterações" (se existir `F2B_ALTERA`), "Aprovação de regras" (se existir `F2B_STATUS`) e "Carga Regras de Cálculo CBS/IBS", que chama `FISA160N` (ver [[fisa160n]]). `[código]`

## Tabelas e campos

### `F2B` — cabeçalho da regra

Os rótulos abaixo são os títulos que a `ViewDef` atribui aos campos e grupos. `[código]`

| Grupo na tela | Campo | Significado | Observação |
|---------------|-------|-------------|------------|
| Definição da Regra | `F2B_REGRA` | Código da regra | Só editável na inclusão |
| Definição da Regra | `F2B_DESC` | Descrição | Alterar só a descrição não gera nova versão |
| Definição da Regra | `F2B_VIGINI`, `F2B_VIGFIM` | Vigência inicial e final | Final vazia significa vigência em aberto |
| Definição da Regra | `F2B_TRIB`, `F2B_DTRIB` | Tributo e descrição | Código do tributo da `F2E` ([[fisa168]]) |
| Definição da Regra | `F2B_STATUS` | Status da regra | `1` em teste, `2` aprovada |
| Regras de Cálculo | `F2B_RBASE`, `F2B_DBASE` | Regra de base de cálculo | Código da `F27` ([[fisa161]]) |
| Regras de Cálculo | `F2B_RALIQ`, `F2B_DALIQ` | Regra de alíquota | Código da `F28` ([[fisa162]]) |
| Regras de Cálculo | `F2B_RFIN`, `F2B_DFIN` | Regra Financeira | Código da `FKK` ([[fina024rfi]]) |
| Regras de Cálculo | `F2B_RND` | Arredondamento | Ver domínio |
| Regras de Escrituração | `F2B_RAPUR`, `F2B_DAPUR` | Regra de Apuração | Código da `F2G` ([[fisa169]]) |
| Regras de Escrituração | `F2B_CODESC`, `F2B_DESESC` | Escrituração | Código da `CJ2` ([[fisa160j]]) |
| Regras Complementares | `F2B_RBASES` | Base de Cálculo Auxiliar | Segunda regra da `F27` |
| Regras Complementares | `F2B_MAXMIN` | Valor maior ou menor entre bases | Só habilita com base auxiliar preenchida |
| Regras Complementares | `F2B_RDBASE` | % total da base auxiliar ao comparar com a base principal | Só habilita com base auxiliar preenchida |
| Regras Complementares | `F2B_TRBMAJ` | Tributo para Majoração | Código de outra regra da `F2B` |
| Regras Complementares | `F2B_DEDDEP` | Dedução por Dependentes | Código da `CIV` ([[fisa160c]]) |
| Regras Complementares | `F2B_DEDPRO` | Tabela Progressiva | Código da `CIQ` ([[fisa160a]]) |
| Regras Complementares | `F2B_RGGUIA`, `F2B_DRGUIA` | Regra de geração da guia | Código da `CJ4` ([[fisa160l]]) |
| Definição dos Perfis | `F2B_PEROD` | Perfil de Origem/Destino | [[fisa163]] |
| Definição dos Perfis | `F2B_PERFPA` | Perfil de Participante | [[fisa164]] |
| Definição dos Perfis | `F2B_PERFOP` | Perfil de Operação | [[fisa165]] |
| Definição dos Perfis | `F2B_PERFPR` | Perfil de Produto | [[fisa166]] |
| Mensagens | `F2B_MSGCOD`, `F2B_MSGDES` | Grupo de mensagens | Só se o campo existir |
| Regra de Limitação de Tributo | `F2B_OPRMIN`, `F2B_VLRMIN`, `F2B_ACMIN` | Operador, valor manual e ação do limite mínimo | Valor manual só com operador `O:VAL_MANUAL` |
| Regra de Limitação de Tributo | `F2B_OPRMAX`, `F2B_VLRMAX`, `F2B_ACMAX` | Operador, valor manual e ação do limite máximo | Idem |
| Regra de Limitação de Tributo | `F2B_TPREGR`, `F2B_TBCONF`, `F2B_CONREG` | Tipo de Regra, Tributo para Consulta, Regra para Limitação | Campos de apoio para escolher o operador |
| (oculto) | `F2B_ID` | Identificador único (UUID) | Chave usada pela `CIN`, `CK5` e `F2D` |
| (oculto) | `F2B_ALTERA`, `F2B_DTALT`, `F2B_HRALT` | Controle de versão | `2` ativa, `1` histórica |
| (oculto) | `F2B_CHVMD5` | Hash do conteúdo da regra | Prefixo `CONFITRIB-` ou `CLASSTRIB-` |
| (oculto) | `F2B_FKKID` | — | Retirado da tela |

- A chave primária do modelo é filial + `F2B_ID` + `F2B_REGRA` + vigência inicial + vigência final. `[código]`
- Campos de regra de custo (`F2B_RCUSTO`, `F2B_DCUSTO`) entram na tela só quando o módulo de estoque tem regras de custo (`HasCustEst`). `[código]`
- Campos criados pelo cliente na `F2B` também são gravados: a rotina grava todo campo do modelo que não esteja na lista de campos padrão. `[código]`

### `CIN` — fórmulas da regra

Cada regra tem até seis registros na `CIN`, ligados por `CIN_IREGRA` = `F2B_ID` e diferenciados por `CIN_TREGRA`: `[código]`

| `CIN_TREGRA` | Conteúdo | Prefixo do código na `CIN` |
|--------------|----------|----------------------------|
| `6` | Base da regra | `BAS:` |
| `7` | Alíquota da regra | `ALQ:` |
| `8` | Valor do tributo (aba "Tributado") | `VAL:` |
| `11` | Valor isento (aba "Isento") | `ISE:` |
| `12` | Valor de outros (aba "Outros") | `OUT:` |
| `13` | Valor diferido | `DIF:` |

Os prefixos vêm de `xFisTpForm`, no fonte de fórmulas (ver [[fiscompfor]]). `[código]`

### `CK5` — dados adicionais de operação

- Ligada por `CK5_IDF2B` = `F2B_ID`. O conteúdo é digitado em um campo memo no formato `CODIGO:VALOR|`. `[código]`
- Cada código precisa existir na `CK2` com a chave tipo "3" + código; código repetido é bloqueado. `[código]`

## Regras e validações

### Código da regra (`VldCodigo`)

- Só pode ser digitado na inclusão. `[código]`
- Não pode conter `*`, `/`, `-`, `+`, `(` ou `)`. `[código]`
- Não pode conter espaço no meio. `[código]`
- Não pode ser um dos códigos de três letras já usados pelos tributos legados: `ICM`, `CPM`, `IPI`, `ICR`, `CMP`, `DIF`, `ICC`, `ISS`, `IRR`, `INS`, `PIS`, `COF`, `CSL`, `PS2`, `CF2`, `PS3`, `CF3`, `CPB`, `ZFI`, `ZFP`, `ZFC`, `FCP`, `FCM`, `FST`, `INP`, `PTG`. `[código]`
- O mesmo código pode existir mais de uma vez, desde que as vigências não se sobreponham. A duplicidade é barrada pela vigência, não pelo código. `[código]`

### Vigência (`VigIniFIm`)

A gravação é bloqueada com "Regra já cadastrada para a vigência informada" quando, entre as versões ativas da mesma filial e do mesmo `F2B_REGRA`, existe outra em que: `[código]`

- a data inicial informada cai dentro de uma vigência fechada ou depois do início de uma vigência em aberto;
- a data final informada cai dentro de uma vigência existente;
- a data final está vazia e já existe outra regra com data final vazia.

Na alteração, o próprio registro é desconsiderado. `[código]`

### Vínculos (`Fsa160Form`)

Ao sair de cada campo, a rotina só aceita o valor se: `[código]`

- `F2B_RBASE` e `F2B_RBASES` existirem na `F27` como versão ativa, e forem diferentes entre si;
- `F2B_RALIQ` existir na `F28` como versão ativa;
- `F2B_TRBMAJ` existir na `F2B` como versão ativa e for diferente da própria regra;
- `F2B_DEDDEP` existir na `CIV` como versão ativa;
- `F2B_DEDPRO` existir na `CIQ`;
- `F2B_CODESC` existir na `CJ2` como versão ativa.

### Campos exigidos em conjunto (`FuncObrig`)

- `F2B_RBASES` e `F2B_MAXMIN` devem ser preenchidos juntos: um sem o outro bloqueia a gravação. `[código]`
- Limpar a base auxiliar limpa `F2B_MAXMIN`. `[código]`

### Fórmula

- A fórmula padrão da aba "Tributado" só é montada quando base e alíquota estão preenchidas. `[código]`
- Formato montado: `( B:base * A:aliquota )`. Com base auxiliar, a base vira `MAIOR( B:base , B:auxiliar )` ou `MENOR( ... )`. Com tributo de majoração, a alíquota vira `( A:aliquota + ALQ:regra )`. Com percentual de diferimento na escrituração, o resultado é multiplicado por `I:PERC_DIFERIMENTO`. Com tabela progressiva, subtrai `I:DED_TAB_PROGRESSIVA`. `[código]`
- As fórmulas de "Isento" e "Outros" nascem com o padrão `BAS:` + código da regra. `[código]`
- Antes de gravar, a sintaxe das três fórmulas é verificada; erro bloqueia com "Erro de sintaxe da Fórmula". `[código]`
- O valor diferido é gravado como `(valor / I:PERC_DIFERIMENTO) - valor` quando a escrituração tem `CJ2_PERDIF` maior que zero; caso contrário, "0". `[código]`

### Status e aprovação

- Regra em produção (`F2B_STATUS` = `2`) não pode ter na fórmula operando que dependa de regra em teste; a gravação é bloqueada. `[código]`
- Detalhes em [[status-e-aprovacao-de-regras]].

### Gravação e versão (`FSA160Grava`, `GravaF2B`)

- Alteração só da descrição: grava direto, sem nova versão. `[código]`
- Alteração de qualquer outro campo ou fórmula: a rotina consulta a `F2D` pelo `F2B_ID` (`F2D_IDCAD`). `[código]`
  - Se a regra já foi usada em documento: marca o registro atual como histórico (`F2B_ALTERA` = `1`, com data e hora) e inclui um novo registro com novo `F2B_ID`.
  - Se nunca foi usada: sobrescreve o mesmo registro, mantendo o `F2B_ID`. Não fica histórico.
- Detalhes e comparação com as outras rotinas em [[vigencia-historico-e-bloqueios]].

### Exclusão

- Apaga as fórmulas da `CIN`, os dados adicionais da `CK5`, o registro da `F2B` e todas as versões históricas do mesmo código (`delTRVers`). `[código]`
- Não foi encontrada, neste fonte, verificação que impeça excluir regra já usada em documento. `[código]`

## Valores de domínio

| Campo | Código gravado | Significado | Origem |
|-------|----------------|-------------|--------|
| `F2B_RND` | `1` | Arredonda | `[código]` |
| `F2B_RND` | `2` | Trunca | `[código]` |
| `F2B_RND` | `3` | ABNT | `[código]` |
| `F2B_RND` | vazio | aceito pela validação | `[código]` |
| `F2B_STATUS` | `1` | Em teste | `[código]` |
| `F2B_STATUS` | `2` | Aprovada (em produção) | `[código]` |
| `F2B_MAXMIN` | `1` | Usa o MAIOR entre as bases | `[código]` |
| `F2B_MAXMIN` | outro valor preenchido | Usa o MENOR entre as bases | `[código]` |
| `F2B_TPREGR` | `01` | Operandos | `[código]` |
| `F2B_TPREGR` | `02` | Tributos Genéricos | `[código]` |
| `F2B_TPREGR` | `03` | Valor Manual | `[código]` |

Operandos aceitos como limite mínimo ou máximo: `[código]`

- tipo `01`: `O:VAL_MERCADORIA`, `O:VAL_ICMS`, `O:FRETE`, `O:DESCONTO`, `O:SEGURO`, `O:DESPESAS`;
- tipo `02`: fórmulas de base, valor, isento, outros ou diferido de outra regra (`CIN_TREGRA` 6, 8, 11, 12, 13);
- tipo `03`: `O:VAL_MANUAL`, com o valor digitado em `F2B_VLRMIN` ou `F2B_VLRMAX`.

Filtro do construtor de fórmulas (`CIN_FILTRO`), definido no fonte de fórmulas: `01` Valores de Origem, `02` Regra Base de Cálculo, `03` Regra de Alíquota, `04` Regras de URF, `05` Regras de Tributo, `06` Índices de Cálculo, `07` ID do Tributo (TOTVS_ID), `ZZ` Valor Manual e, quando existe `F2B_STATUS`, `Z1` Regras em teste. `[código]`

## Relação com a planilha modelo

| Coluna da planilha | Campo | Observação |
|--------------------|-------|------------|
| FILIAL | `F2B_FILIAL` | Gravado com `xFilial("F2B")` `[código]` |
| REGRA | `F2B_REGRA` | Ver restrições do código `[código]` |
| TRIBUTO | `F2B_TRIB` | Código do tributo ([[fisa168]]) `[código]` |
| BASE DE CALCULO, REDUCAO BC | `F2B_RBASE` | Aponta para a regra de base ([[fisa161]]) `[código]` |
| ALIQUOTA, REDUCAO ALQ | `F2B_RALIQ` | Aponta para a regra de alíquota ([[fisa162]]) `[código]` |
| MAJORACAO | `F2B_TRBMAJ` ou índice por NCM | Ver [[aliquota-ncm-mva-pauta-majoracao]] `[inferência]` — a planilha não diz qual dos dois mecanismos usa |
| Fórmula da memória de cálculo | `CIN_FORMUL` da `CIN` tipo `8` | Aba "Detalhamento da Fórmula de Cálculo" `[código]` |
| Regra financeira | `F2B_RFIN` | Código da `FKK` `[código]` |
| Código da Escrituração | `F2B_CODESC` | Código da `CJ2` ([[fisa160j]]) `[código]` |
| Regra de Apuração | `F2B_RAPUR` | Código da regra de apuração `[código]` |
| ORIGEM_DESTINO | `F2B_PEROD` | Código do perfil `[código]` |
| PARTICIPANTE | `F2B_PERFPA` | Código do perfil `[código]` |
| OPERACAO | `F2B_PERFOP` | Código do perfil `[código]` |
| PRODUTO | `F2B_PERFPR` | Código do perfil `[código]` |
| STATUS | `F2B_STATUS` | `[inferência]` — pelo nome da coluna; pode ser o status do mapeamento e não o do ERP |

## Pontos de atenção

- Digitar um código de tributo legado de três letras faz o campo recusar o valor sem mostrar mensagem própria. `[código]`
- Regra vinculada inexistente ou inativa também é recusada sem mensagem pela `Fsa160Form`. `[código]`
- A regra guarda os códigos das regras de base, alíquota e escrituração, não os IDs. Por isso, quando uma dessas regras ganha nova versão, a regra tributária passa a usar a versão ativa sem precisar ser regravada. `[inferência]` — deduzido de a `F2B` gravar código e de as fórmulas usarem `B:` e `A:` seguidos do código.
- Na fórmula de valor gravada na `CIN`, os primeiros termos são sempre substituídos por `(BAS:regra * ALQ:regra)`; só o restante da fórmula digitada é preservado. A exceção é a fórmula com um único operando `O:VALOR_INTEGRACAO`. `[código]`
- Regra nunca usada em documento é sobrescrita na alteração e não deixa histórico. `[código]`
- Excluir uma regra apaga também todo o histórico dela. `[código]`
- `F2B_TPREGR`, `F2B_TBCONF` e `F2B_CONREG` não são gravados pela `GravaF2B`: servem para escolher o operador que os botões copiam para `F2B_OPRMIN` e `F2B_OPRMAX`. `[inferência]` — deduzido de a função de gravação não atribuir esses campos e de estarem na lista de campos padrão ignorada pela gravação de campos do cliente.
- `F2B_VLRMIN` e `F2B_VLRMAX` são zerados quando o operador escolhido não é `O:VAL_MANUAL`. `[código]`

## A validar

- Quais campos da `F2B` são obrigatórios: a obrigatoriedade está no dicionário (SX3), não no fonte.
- Rótulos e códigos dos combos de `F2B_MAXMIN`, `F2B_ACMIN` e `F2B_ACMAX` (dicionário).
- Uso dos campos `F2B_ORIGEM` e `F2B_FKKID`, que aparecem na lista de campos padrão mas não são gravados por esta rotina.
- Consultas padrão (F3) de `F2B_TRIB`, `F2B_RAPUR`, `F2B_RFIN`, `F2B_RGGUIA` e dos quatro perfis: os vínculos com `F2E`, `F2G`, `FKK`, `CJ4` e `F20` foram deduzidos dos títulos dos campos e da árvore do [[fisa170]].
- Se o motor de cálculo trata regra sem perfil preenchido como "vale para todos".
- Comportamento da exclusão de regra já usada em documento (não há bloqueio no fonte lido).

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: MenuDef (linha ~83)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: ModelDef (linha ~115)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: ViewDef (linha ~348)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: VALIDACAO (linha ~1004)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: VigIniFIm (linha ~1085)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: VldCodigo (linha ~1171)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FSA160Grava (linha ~1226)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: GravaF2B (linha ~1440)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: getF2B (linha ~1561)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: Fsa160Form (linha ~1589)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: GetFormval (linha ~2205)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: PreGrvCIN (linha ~2297)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FuncObrig (linha ~2391)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: RetPercDif (linha ~2503)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FSA160OPR (linha ~2533)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: delTRVers (linha ~2573)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: findTaxF2D (linha ~2640)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: GetChvMd5 (linha ~2672)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: AddVlMin (linha ~2809)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: X160TPREG (linha ~2864)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FisLimCIN (linha ~2880)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: validAddic (linha ~3924)
- Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: xFisTpForm (linha ~526) — consultado para os prefixos
- Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: XFISTREGRA (linha ~1605) — consultado para o combo de filtro

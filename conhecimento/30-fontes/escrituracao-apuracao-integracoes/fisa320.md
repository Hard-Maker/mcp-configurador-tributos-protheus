---
titulo: FISA320 — Mensagens do Configurador (identificadores, grupos e mensagens decodificadas)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Mensagens/FISA320.prw :: FISA320, f320Filter, f320Return (linhas ~10 a ~62)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Mensagens/backoffice.fiscal.configurador.messages.message-identifier.tlpp :: messageIdentifier (linha ~21)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Mensagens/backoffice.fiscal.configurador.messages.message-identifier-adder.tlpp :: MessageIdentifierAdder (linha ~13)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Mensagens/backoffice.fiscal.configurador.messages.message-group.tlpp :: messageGroup (linha ~18)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Mensagens/backoffice.fiscal.configurador.messages.message-group-history.tlpp :: messageGroupHistory (linha ~18)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Mensagens/backoffice.fiscal.configurador.messages.message-group-decoder.tlpp :: MessageGroupDecoder (linha ~15)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Mensagens/backoffice.fiscal.configurador.messages.decoded-message.tlpp :: decodedMessage (linha ~19)"
  - "Fonte: Livros Fiscais/IMPXFIS.prw :: xFisAtuSF3 (linha ~4864)"
  - "Fonte: Livros Fiscais/backoffice.fiscal.taxconfiguratorintegration.tciclass.tlpp :: TCIWritten:setIdData (linha ~1919)"
  - "Fonte: Sped/TSS Motor Tributário/backoffice.tss.engine.tributes.tlpp :: TSSTCIntegration:ApplyTaxRule (linha ~241)"
  - "Fonte: Rdmake Padrao/expedicao/sped nf-e/nfesefaz.prw :: addMsgCfg (linha ~14535)"
tags: [configurador-tributos, mensagens, dados-adicionais, nfe, sped-fiscal]
---

# FISA320 — Mensagens do Configurador

Esta nota agrupa o fonte `FISA320.prw` e os seis fontes `backoffice.fiscal.configurador.messages.*.tlpp`, que juntos formam a "mensageria" do Configurador de Tributos.

## Para que serve

A mensageria permite que uma regra do Configurador leve um texto para um destino de obrigação acessória (por exemplo, a tag `infCpl` da NF-e ou um registro de observação do SPED Fiscal), com o texto montado no momento em que o documento fiscal é gravado. [código]

São quatro peças:

| Peça | O que é | Tabela | Fonte |
|---|---|---|---|
| Mensagem (texto codificado) | Texto com referências entre colchetes, como `[SIGLA:VALOR]`, que serão trocadas por valores do documento | `CJ8` | [[fisa178]] (nó "Cadastro de Mensagem") |
| Identificador de mensagem | O **destino** do texto: obrigação acessória + finalidade (tag ou registro) | `CK6` | `message-identifier.tlpp` |
| Grupo de mensagens | Conjunto de mensagens, cada uma com a finalidade do documento e seus destinos; é o que se vincula às regras | `CK7`, `CK9`, `CK8` | `message-group.tlpp` |
| Mensagem decodificada | O texto final, já com os valores, gravado por documento, item e tributo | `CKA`, `CJL` | `message-group-decoder.tlpp`, `decoded-message.tlpp` |

Atenção ao vocabulário: nesta rotina, "identificador" é o destino da mensagem, e não a variável usada dentro do texto. As variáveis do texto são resolvidas pela função `MensagRef`, documentada em [[fisxdescr]]; o resumo está em [[identificadores-de-mensagem]]. [código]

O fonte `FISA320.prw` em si não tem tela própria: a função `FISA320()` é vazia e existe para que a consulta padrão `CKA` consiga abrir a visão das mensagens decodificadas; o arquivo traz ainda os filtros e o retorno das consultas padrão `CKA` e `CJ82`. [código]

## Como acessar

- Árvore do [[fisa170]], pasta "Mensagens", com três nós: `048` Identificadores de Mensagens, `049` Grupos de Mensagens e `050` Mensagens Decodificadas. [código]
- Funções chamadas por nó (`FISA170.PRW :: FSA170FUNC`): [código]
  - `048` → `totvs.protheus.backoffice.fiscal.configurador.messages.messageidentifier.messageIdentifier`
  - `049` → `totvs.protheus.backoffice.fiscal.configurador.messages.messagegroup.messageGroup`, com filtro `CK7_ALTERA == '2'`
  - `050` → `totvs.protheus.backoffice.fiscal.configurador.messages.decodedmessage.decodedMessage`
- O texto da mensagem é cadastrado em outro nó, `045` "Cadastro de Mensagem", rotina [[fisa178]], tabela `CJ8`. [código]
- Todas as telas são MVC clássico (`FWMBrowse` + `MPFormModel`). Não há aplicativo PO-UI nem rota REST nesses fontes. [código]
- Pré-requisitos de dicionário verificados na abertura; se faltarem, a tela mostra "Dicionário desatualizado, verifique as atualizações do motor tributário fiscal": [código]
  - Identificadores: tabela `CK6`, campo `CK6_OBRACE` e existência de pelo menos uma das funções `IndMsgSpd` ou `IndMsgDFe`.
  - Grupos: tabelas `CK7`, `CK8`, `CK9` e campo `CK8_TIPO`.
  - Decodificadas: tabelas `CKA`, `CJL` e campo `CKA_CODIGO`.

## Tabelas e campos

A obrigatoriedade de cada campo é definida no dicionário (SX3) e não aparece nos fontes; o que os fontes impõem está em "Regras e validações".

### CK6 — Identificadores de mensagens (destinos)

| Campo | Significado |
|---|---|
| `CK6_CODIGO` | Código do identificador. Chave junto com a filial. [código] |
| `CK6_DESC` | Descrição do identificador. [código] |
| `CK6_OBRACE` | Obrigação acessória de destino (lista no dicionário; ver "Valores de domínio"). [código] |
| `CK6_FINALI` | Finalidade: a tag ou o registro de destino dentro da obrigação. As opções mudam conforme `CK6_OBRACE`. [código] |
| `CK6_ID` | Chave textual montada pela tela: descrição da opção de `CK6_OBRACE` + `_` + código de `CK6_FINALI`, em maiúsculas e com espaços trocados por `_`. Oculto na tela. [código] |
| `CK6_PROPRI` | Proprietário: `0` = Sistema, `1` = Usuário. Oculto na tela; toda inclusão manual grava `1`. [código] |

### CK7 — Grupos de mensagens (cabeçalho, com versões)

| Campo | Significado |
|---|---|
| `CK7_CODIGO` | Código do grupo. É este código que vai nos campos de vínculo das regras. [código] |
| `CK7_DESC` | Descrição do grupo. [código] |
| `CK7_ID` | Identificador único da versão do grupo (UUID). Oculto. [código] |
| `CK7_ALTERA` | `2` = versão vigente (não alterada); `1` = versão antiga, mantida como histórico. Oculto. [código] |
| `CK7_DTALT`, `CK7_HRALT` | Data e hora em que a versão foi substituída. Ocultos. [código] |

### CK9 — Mensagens do grupo

| Campo | Significado |
|---|---|
| `CK9_IDGRUP` | `CK7_ID` da versão do grupo. Oculto. [código] |
| `CK9_SEQUEN` | Sequência da mensagem no grupo; incremento automático, não editável, reordenada pelos botões de seta. [código] |
| `CK9_CODFIN` | Finalidade do documento em que a mensagem vale (1 a 6; ver domínio). [código] |
| `CK9_DESFIN` | Descrição da finalidade, preenchida pela validação. [código] |
| `CK9_CODMSG` | Código da mensagem; precisa existir em `CJ8` (índice 1). [código] |
| `CK9_DESMSG` | Descrição da mensagem (`CJ8_DESC`), preenchida pela validação. [código] |
| `CK9_CODIDE` | Não é preenchido pela gravação e fica oculto; o decodificador só lê linhas com este campo em branco. [código] |

### CK8 — Destinos da mensagem (identificadores por mensagem do grupo)

| Campo | Significado |
|---|---|
| `CK8_IDGRUP`, `CK8_CODFIN`, `CK8_CODMSG` | Chave que liga o destino à linha de `CK9`. Ocultos; herdados da mensagem. [código] |
| `CK8_CODIDE` | Código do identificador; precisa existir em `CK6`. [código] |
| `CK8_TIPO` | Em qual ponto de vínculo o destino é considerado: `1` perfil de operação, `2` regra de escrituração, `3` regra de cálculo. [código] |
| `CK8_DESIDE`, `CK8_OBRACE`, `CK8_FINALI`, `CK8_IDIDEN` | Descrição, obrigação, finalidade e `CK6_ID` do identificador, trazidos de `CK6` pela validação. [código] |

### CKA — Mensagens decodificadas (vínculo com o documento)

| Campo | Significado |
|---|---|
| `CKA_CODIGO` | Código sequencial da mensagem decodificada (numeração automática). [código] |
| `CKA_ID` | Id da decodificação: um UUID por gravação de documento. [código] |
| `CKA_IDGRUP` | `CK7_ID` do grupo usado. [código] |
| `CKA_IDMSGD` | `CJL_ID` do texto decodificado. [código] |
| `CKA_CODIDE` | Identificador (destino) da mensagem. [código] |
| `CKA_CODFIN` | Finalidade do documento (1 a 6). [código] |
| `CKA_ORIGEM` | De onde veio o grupo: `PER_OPERAC`, `REG_ESCRIT` ou `REG_CALCUL`. [código] |
| `CKA_IDTRIB` | Id do item do documento no motor (`IT_ID_LOAD_TRBGEN` ou, se vazio, `IT_ID_TRBGEN`); é o mesmo valor de `FT_IDTRIB`, `D1_IDTRIB`/`D2_IDTRIB` e `F2D_IDREL`. [código] |
| `CKA_TRIB` | Sigla do tributo do Configurador que disparou a mensagem. [código] |

### CJL — Texto das mensagens decodificadas

| Campo | Significado |
|---|---|
| `CJL_ID` | UUID do texto. [código] |
| `CJL_CODMSG` | Código da mensagem de origem (`CJ8`). [código] |
| `CJL_INDICE` | A mensageria de grupos grava sempre `04`. [código] |
| `CJL_MENSG` | Texto decodificado (memo). [código] |

A tabela `CJL` também recebe textos gravados pelas regras de ajuste de lançamento (`FISXDAGR`, em [[fisxdescr]]), com outros valores de `CJL_INDICE`. [código]

### Campos de vínculo em outras tabelas

| Campo | Onde se informa | Papel |
|---|---|---|
| `F2B_MSGCOD` | Regra de cálculo, [[fisa160]] | Código do grupo de mensagens da regra. [código] |
| `CJ2_MSGCOD` | Regra de escrituração, [[fisa160j]] | Código do grupo de mensagens da regra de escrituração. [código] |
| `CKC_MSGCOD` | Perfil de operação, [[fisa165]], grade com `CKC_CFOP`, `CKC_TPOPER`, `CKC_CODISS` | Grupo de mensagens por CFOP, tipo de operação e código de ISS do perfil. [código] |
| `F6_CODMSD` | Guia de recolhimento (`SF6`, rotina MATA960) | Código da mensagem decodificada (`CKA_CODIGO`) ligada à guia. [código] |

## Regras e validações

### Identificadores (CK6)

- Identificador com `CK6_PROPRI = 0` (Sistema) não pode ser alterado nem excluído: a pós-validação recusa qualquer operação diferente de inclusão, com a mensagem "Não é possível modificar Identificadores de Mensagem gerados pelo sistema". [código]
- Ao escolher a obrigação, a lista de `CK6_FINALI` é recarregada com as opções daquela obrigação; ao preencher os dois campos, `CK6_ID` é recalculado. [código]
- A tela só oferece em `CK6_OBRACE` as obrigações cuja função de opções existe no ambiente: `01` se existir `IndMsgSpd`, `03` se existir `IndMsgDFe`, `04` se existir `IndMsgCTe`; a quinta opção do dicionário é sempre mantida e a segunda é sempre retirada. [código]
- A função `validatePurpose` (para uso como validação de dicionário de `CK6_FINALI`) aceita apenas códigos que constem na união das listas de `IndMsgSpd`, `IndMsgDFe` e `IndMsgCTe`. [código]
- A carga inicial do [[fisa170]] (`x170Carga`) chama a classe `MessageIdentifierAdder`, que incluiria identificadores de sistema (`CK6_PROPRI = 0`) sem duplicar códigos; nesta release a lista do método `setMessages` está vazia (só há um exemplo comentado), portanto nenhum identificador é criado automaticamente. [código]

### Grupos (CK7, CK9, CK8)

- O grupo precisa ter pelo menos uma mensagem, e cada mensagem pelo menos um destino (as duas grades não são opcionais). [código]
- Não se repete o par finalidade + mensagem dentro do grupo, nem o mesmo identificador dentro de uma mensagem. [código]
- `CK9_CODFIN` precisa ser um código de 1 a 6; `CK9_CODMSG` precisa existir em `CJ8`; `CK8_CODIDE` precisa existir em `CK6`. [código]
- Antes de informar o destino é preciso ter informado finalidade e mensagem válidas ("Os dados da mensagem não foram informados"); antes de informar `CK8_TIPO` é preciso ter o identificador ("O código do identificador não foi informado"). [código]
- **Alteração gera nova versão.** A versão atual recebe `CK7_ALTERA = 1` com data e hora, e um novo conjunto `CK7`/`CK9`/`CK8` é gravado com outro `CK7_ID` e `CK7_ALTERA = 2`. O código do grupo não muda, por isso os vínculos nas regras continuam valendo. [código]
- A opção "Histórico de Alterações" lista todas as versões do mesmo `CK7_CODIGO` com status, data e hora, apenas para visualização. [código]
- A exclusão apaga `CK8`, `CK9` e `CK7` da versão posicionada. O fonte não verifica se o grupo está em uso por regra ou perfil. [código]
- Menu do grupo: Visualizar, Incluir, Alterar, Excluir, Copiar e Histórico de Alterações. [código]

### Decodificação na gravação do documento

1. A gravação dos livros fiscais (`IMPXFIS.prw :: xFisAtuSF3`) instancia `MessageGroupDecoder` quando a classe existe, as tabelas `CK6` a `CK9` existem e os campos `CKC_MSGCOD`, `CJ2_MSGCOD` e `F2B_MSGCOD` existem. Na inclusão do documento chama `decode`; na exclusão chama `delete`. [código]
2. `decode` exige que o motor [[matxfis]] esteja carregado (`MaFisFound('NF')`) e que os vetores de cabeçalho, itens e natureza não estejam todos vazios; caso contrário devolve erro "MATXFIS não está em uso" e nada grava. [código]
3. A finalidade é derivada do tipo da nota (`NF_TIPONF`): `N`→1, `D`→2, `B`→3, `I`→4, `P`→5, `C`→6. [código]
4. Para cada item e cada tributo do Configurador calculado no item (`IT_TRIBGEN`), o decodificador procura grupos de mensagens em três lugares: [código]
   - **Regra de escrituração**: `CJ2_MSGCOD` do registro cujo `CJ2_ID` é o da regra de escrituração aplicada ao tributo.
   - **Regra de cálculo**: `F2B_MSGCOD` do registro com `F2B_ALTERA = 2` e `F2B_REGRA` igual ao valor passado pelo decodificador (ver "Pontos de atenção").
   - **Perfil de operação**: `CKC_MSGCOD` das linhas de `CKC` do perfil aplicado ao tributo que casem com o CFOP do item (ou `TODOS`, desde que o CFOP conste no perfil em `F23`), com o tipo de operação do item (ou `TODOS`, conferido em `F26`) e com o código de ISS (ou `TODOS`, conferido em `CIO`).
5. Para cada grupo encontrado, são lidas apenas a versão vigente (`CK7_ALTERA = 2`), as mensagens cuja finalidade (`CK9_CODFIN`) é a do documento e os destinos cujo `CK8_TIPO` corresponde à origem do vínculo (1, 2 ou 3). [código]
6. O texto codificado (`CJ8_MENSG`) é convertido por `MensagRef` ([[fisxdescr]]) com os dados do item. Para o mesmo item e a mesma mensagem, o texto é decodificado uma vez e reaproveitado nos demais destinos. [código]
7. A gravação cria um registro em `CJL` (texto) e um em `CKA` por destino, todos com o mesmo `CKA_ID` da decodificação. [código]
8. Na exclusão do documento, o decodificador localiza os `FT_IDTRIB` do documento em `SFT` e apaga os registros de `CKA` e os textos `CJL` de índice `04` correspondentes. [código]

### Mensagens decodificadas (tela)

- O browse lista `CKA`; o menu tem apenas Visualizar e Alterar. Não há inclusão nem exclusão manual. [código]
- A tela mostra três blocos: dados da mensagem decodificada, origem (tributo e, lidos de `SFT` pelo `CKA_IDTRIB`, tipo de movimento, documento, série, cliente ou fornecedor, loja e item) e a mensagem. [código]
- Só o texto (`CJL_MENSG`) pode ser alterado; trocar o código da mensagem é recusado com "Campo não pode ser alterado". [código]
- Se o texto é usado por um único registro de `CKA`, a alteração regrava o mesmo `CJL`; se é compartilhado por mais de um, a alteração cria um novo `CJL` e redireciona apenas o registro alterado. [código]

### Onde o texto decodificado aparece

- **Consulta pelo integrador do Configurador**: a classe `TCIWritten` devolve, para cada item e tributo, o `id_decodificacao_mensagem` (`CKA_ID`) e a lista `dados_mensagens` filtrada pelo tributo. [código]
- **NF-e**: na montagem do XML (`nfesefaz.prw :: addMsgCfg`), para cada item com `D2_IDTRIB` ou `D1_IDTRIB` calculado pelo Configurador, as mensagens cujo identificador é de obrigação `03`, modelo `NFE` e finalidade igual ao tipo da nota são acrescentadas a `infAdFisco` ou a `infCpl`, conforme o destino do identificador; texto repetido não é acrescentado de novo. [código]
- **NFS-e e NFCom**: os fontes de transmissão `TSSnfsexmlenv.prw`, `TSSnfseXmlNac.prw`, `TSSNFSEXmlUni.prw` e `TSSNFComSefaz.tlpp` contêm a mesma leitura de `dados_mensagens`. [código]
- **Guia de recolhimento**: o campo `F6_CODMSD` só aparece na tela da guia (MATA960) quando a função `F320FILTER` existe; a consulta padrão `CKA` é filtrada pelo `CKA_IDTRIB` posicionado e o campo não aceita valor diferente do gravado. [código]

## Valores de domínio

**Finalidade do documento (`CK9_CODFIN`, `CK8_CODFIN`, `CKA_CODFIN`)** [código]

| Código | Descrição | Tipo da nota (`NF_TIPONF`) |
|---|---|---|
| `1` | Normal | `N` |
| `2` | Devolução | `D` |
| `3` | Beneficiamento | `B` |
| `4` | Complemento ICMS | `I` |
| `5` | Complemento IPI | `P` |
| `6` | Complemento Preço | `C` |

**Tipo do destino (`CK8_TIPO`) e origem (`CKA_ORIGEM`)** [código]

| `CK8_TIPO` | `CKA_ORIGEM` | Ponto de vínculo |
|---|---|---|
| `1` | `PER_OPERAC` | Perfil de operação (`CKC_MSGCOD`) |
| `2` | `REG_ESCRIT` | Regra de escrituração (`CJ2_MSGCOD`) |
| `3` | `REG_CALCUL` | Regra de cálculo (`F2B_MSGCOD`) |

**Proprietário do identificador (`CK6_PROPRI`)**: `0` = Sistema, `1` = Usuário. [código]

**Versão do grupo (`CK7_ALTERA`)**: `2` = vigente, `1` = alterada (histórico). [código]

**Obrigação acessória e finalidade do identificador (`CK6_OBRACE`, `CK6_FINALI`)**: ver [[identificadores-de-mensagem]].

## Relação com a planilha modelo

- Nenhuma das colunas da aba "Jornada Unificada" citadas no projeto (Regra de Apuração, Código da Escrituração, Livro/Incidência, Total NF/Duplicata, cClassTrib, CST, Indicador de Operação, CFOP) alimenta diretamente a mensageria. [inferência: os campos de mensagem são `F2B_MSGCOD`, `CJ2_MSGCOD` e `CKC_MSGCOD`, e nenhum corresponde a essas colunas]
- Se o mapeamento precisar registrar um texto legal por regra (por exemplo, fundamento de isenção ou de diferimento nos dados adicionais), o lugar no ERP é o grupo de mensagens vinculado à regra de escrituração ([[fisa160j]]), à regra de cálculo ([[fisa160]]) ou ao perfil de operação por CFOP ([[fisa165]]). [código]

## Pontos de atenção

- **Vínculo pela regra de cálculo.** O decodificador busca `F2B_MSGCOD` filtrando `F2B_REGRA` pelo conteúdo da referência `TG_IT_SIGLA` do item, que é a sigla do tributo, e não por um código de regra explícito (`message-group-decoder.tlpp :: processData`, linha ~561, e `getMessageGroupsForDecoding`, linha ~975). Se o código da regra for diferente da sigla do tributo, a consulta pode não encontrar o grupo. [inferência: leitura direta das duas linhas; não foi testado em ambiente]
- **Destino sem o tipo certo não gera mensagem.** Um grupo vinculado à regra de escrituração só produz texto para os destinos com `CK8_TIPO = 2`; o mesmo vale para perfil (`1`) e regra de cálculo (`3`). [código]
- **Finalidade precisa casar.** Mensagem cadastrada com finalidade `1` não sai em nota de devolução; é preciso outra linha com finalidade `2`. [código]
- **A mensagem é fotografada na gravação.** Alterar o grupo ou o texto em `CJ8` depois não muda documentos já gravados; para corrigir um documento usa-se a alteração em "Mensagens Decodificadas". [código]
- **Texto somado entre itens.** A decodificação é feita item a item (o decodificador passa um item por vez a `MensagRef`), então referências de valor trazem o valor daquele item. [código]
- **Dependência de outras equipes.** As opções de finalidade vêm de funções fora do Configurador (`IndMsgSpd` em `fisxfun.prx`, `IndMsgDFe` em `TSSConfig.prw`, `IndMsgCTe` do TMS); ambiente sem essas funções não oferece a obrigação correspondente. [código]

## A validar

- Rótulos das opções de `CK6_OBRACE` e de `CK8_TIPO` no dicionário (SX3). O fonte só mostra, em comentário de exemplo, `01=SPED Fiscal`, `02=EFD Contribuições`, `03=NF-e`, e usa `04` para CT-e; a quinta opção não é identificada.
- Como o SPED Fiscal consome as mensagens decodificadas de obrigação `01` (registros de observação): não foi localizada a leitura de `CKA`/`dados_mensagens` nos fontes do SPED Fiscal consultados (`SPEDFISCAL.PRW`, `SPEDXFUN.PRW`, `spedfiscalutil.tlpp`).
- Quem preenche `F6_CODMSD` na geração da guia: a função `getDecodedMessageCode` (busca `CKA_CODIGO` por id do item, tributo e identificador) existe, mas o chamador não foi localizado na pasta Livros Fiscais.
- Comportamento real do vínculo por regra de cálculo quando o código da regra difere da sigla do tributo (ver "Pontos de atenção").
- Opções devolvidas por `IndMsgCTe` (fonte do TMS, não lido).
- Se há verificação de uso do grupo, no dicionário ou em outra rotina, antes de permitir a exclusão.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Mensagens/FISA320.prw :: FISA320 (linha ~10), viewDef (linha ~21), f320Filter (linha ~32), f320Return (linha ~53)`
- `Livros Fiscais/Configurador de Tributos/Mensagens/backoffice.fiscal.configurador.messages.message-identifier.tlpp :: messageIdentifier (linha ~21), postValidation (linha ~127), setId (linha ~238), obraceComboValues (linha ~306), tagRegComboValues (linha ~340), validatePurpose (linha ~421)`
- `Livros Fiscais/Configurador de Tributos/Mensagens/backoffice.fiscal.configurador.messages.message-identifier-adder.tlpp :: MessageIdentifierAdder:setMessages (linha ~56), createMessages (linha ~80)`
- `Livros Fiscais/Configurador de Tributos/Mensagens/backoffice.fiscal.configurador.messages.message-group.tlpp :: messageGroup (linha ~18), menuDef (linha ~42), modelDef (linha ~63), updateMessageGroup (linha ~318), deleteMessageGroup (linha ~369), validateIdentifierCode (linha ~473), getPurposeOptions (linha ~560)`
- `Livros Fiscais/Configurador de Tributos/Mensagens/backoffice.fiscal.configurador.messages.message-group-history.tlpp :: messageGroupHistory (linha ~18)`
- `Livros Fiscais/Configurador de Tributos/Mensagens/backoffice.fiscal.configurador.messages.message-group-decoder.tlpp :: MessageGroupDecoder:getMessageGroupData (linha ~75), setPurposeCode (linha ~227), setIdentifierType (linha ~268), decode (linha ~357), processData (linha ~498), createDecodedMessage (linha ~645), getDecodedMessages (linha ~687), delete (linha ~784), getMessageGroupsForDecoding (linha ~867)`
- `Livros Fiscais/Configurador de Tributos/Mensagens/backoffice.fiscal.configurador.messages.decoded-message.tlpp :: decodedMessage (linha ~19), modelDef (linha ~59), updateDecodedMessage (linha ~220), validateFieldEdit (linha ~275), getDecodedMessageCode (linha ~299), validateMessageCode (linha ~337)`
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: MontaTree (linha ~436), FSA170FUNC (linhas ~762 a ~801), x170Carga (linha ~1014)`
- `Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISXDESCR.prw :: MensagRef (linha ~21), FISXDAGR (linha ~1096)`
- `Livros Fiscais/IMPXFIS.prw :: xFisAtuSF3 (linhas ~2462 e ~4864)`
- `Livros Fiscais/backoffice.fiscal.taxconfiguratorintegration.tciclass.tlpp :: TCIWritten:setIdData (linhas ~2056 e ~2208), getDecodedMessages (linha ~2786)`
- `Sped/TSS Motor Tributário/backoffice.tss.engine.tributes.tlpp :: TSSTCIntegration:ApplyTaxRule (linha ~286), GetTagsMsg (linha ~376), GetTpFinNF (linha ~414)`
- `Rdmake Padrao/expedicao/sped nf-e/nfesefaz.prw :: XmlNfeSef (linhas ~2740 e ~5345), addMsgCfg (linha ~14535)`
- `Livros Fiscais/mata960.prx :: ViewDef (linha ~118), IsF320Filter (linha ~498)`
- `Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW (linha ~145)`, `Regras de Calculos/FISA160.PRW (linha ~558)`, `Regras de Calculos/FISA160J.PRW (linha ~345)` — apenas para localizar os campos de vínculo.

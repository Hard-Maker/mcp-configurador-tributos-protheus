---
titulo: Identificadores de mensagem e referências de texto do Configurador
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Mensagens/backoffice.fiscal.configurador.messages.message-identifier.tlpp :: tagRegComboValues (linha ~340)"
  - "Fonte: Livros Fiscais/fisxfun.prx :: IndMsgSpd (linha ~6766)"
  - "Fonte: Sped/NFe/TSSConfig.prw :: IndMsgDFe (linha ~4367)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISXDESCR.prw :: Processar (linha ~61), LoadMSGhash (linha ~343)"
tags: [configurador-tributos, mensagens, referencia]
---

# Identificadores de mensagem e referências de texto do Configurador

Lista de consulta para a mensageria descrita em [[fisa320]]. São dois assuntos que costumam ser confundidos:

- **Identificador de mensagem** (`CK6`): o destino do texto, formado por obrigação acessória e finalidade.
- **Referência de texto**: a variável entre colchetes escrita dentro da mensagem (`CJ8_MENSG`), trocada por um valor do documento na decodificação.

## Identificador: obrigação acessória e finalidade

O identificador é cadastrado com `CK6_OBRACE` (obrigação) e `CK6_FINALI` (finalidade). As opções de finalidade vêm de uma função por obrigação. [código]

| `CK6_OBRACE` | Obrigação | Função que lista as finalidades | Opções de `CK6_FINALI` |
|---|---|---|---|
| `01` | EFD ICMS/IPI (SPED Fiscal) | `IndMsgSpd` | `1` = Observações do Lançamento Fiscal; `2` = Observação do Registro Analítico do Documento [código] |
| `03` | Documentos fiscais eletrônicos | `IndMsgDFe` | `1` = NFE - TAG infNFe/infAdic/infAdFisco; `2` = NFE - TAG infNFe/infAdic/infCpl; `3` = NFSE - TAG infNFSe/infoCompl/xInfComp; `4` = NFCOM - TAG infNFCom/infAdic/infAdFisco; `5` = NFCOM - TAG infNFCom/infAdic/infCpl [código] |
| `04` | CT-e | `IndMsgCTe` | Não lido (fonte do TMS). |

Como o texto da opção vira destino: a integração com o TSS quebra cada opção de `IndMsgDFe` em modelo (a palavra antes do primeiro espaço, por exemplo `NFE`) e destino (o trecho a partir de `TAG`), e a montagem do XML da NF-e compara o destino com `INFNFE/INFADIC/INFADFISCO` e `INFNFE/INFADIC/INFCPL`. [código]

O campo `CK6_ID` é montado pela tela como a descrição da opção de `CK6_OBRACE`, um `_` e o código da finalidade, em maiúsculas e com espaços trocados por `_`. [código]

## Referência de texto: sintaxe

- A mensagem é quebrada em palavras por espaço e quebra de linha. Só é tratada como referência a palavra que contém `[`, `:` e `]`, no formato `[PREFIXO:SUFIXO]`. [código]
- **Tributo do Configurador**: o prefixo é a sigla do tributo e o sufixo é um dos atributos da tabela abaixo. O decodificador procura o sufixo na família `TG` e localiza o tributo pela sigla entre os tributos calculados no item; se o tributo não foi calculado no item, a referência fica como está no texto. [código]
- Sufixo terminado em `NF` (por exemplo `BASENF`) lê o total do tributo no cabeçalho da nota, e não o valor do item. [código]
- **Referências do legado**: prefixos fixos (produto, TES, natureza, participante, nota, item e tributos do legado) são procurados diretamente na lista carregada por `LoadMSGhash`. A lista completa pertence a [[fisxdescr]]. [código]
- Valores numéricos são convertidos para texto sem formatação de máscara; número menor ou igual a zero vira `0`; data vira `AAAAMMDD`. [código]
- Quando a decodificação recebe mais de um item, as referências marcadas como somáveis são somadas entre os itens. Na mensageria de grupos o decodificador passa um item por vez. [código]

### Atributos do tributo do Configurador (família `TG`)

Uso: `[SIGLA:ATRIBUTO]`, em que `SIGLA` é a sigla do tributo cadastrado. A coluna "Soma" indica se o valor é somado quando há mais de um item. [código]

| Atributo | Conteúdo | Referência do motor | Soma |
|---|---|---|---|
| `BASENF` | Valor total da base de cálculo na nota | `TG_NF_BASE` | não |
| `VALORNF` | Valor total do tributo na nota | `TG_NF_VALOR` | não |
| `SIGLA` | Sigla do tributo | `TG_IT_SIGLA` | não |
| `DESCRICAO` | Descrição do tributo | `TG_IT_DESCRICAO` | não |
| `BASE` | Valor da base | `TG_IT_BASE` | sim |
| `ALIQUOTA` | Alíquota | `TG_IT_ALIQUOTA` | não |
| `VALOR` | Valor do tributo | `TG_IT_VALOR` | sim |
| `BASE_ORIGEM` | Valor da base de origem | `TG_LF_BASE_ORI` | sim |
| `CST` | Situação tributária do tributo | `TG_LF_CST` | não |
| `VALTRIB` | Valor tributado | `TG_LF_VALTRIB` | sim |
| `DIFERIDO` | Valor diferido | `TG_LF_DIFERIDO` | sim |
| `ISENTO` | Valor isento | `TG_LF_ISENTO` | sim |
| `MAJORADO` | Valor majorado | `TG_LF_MAJORADO` | sim |
| `NAO_TRIBUTADO` | Valor não tributado | `TG_LF_NAO_TRIBUTADO` | sim |
| `OUTROS` | Valor outros | `TG_LF_OUTROS` | sim |
| `PERC_DIFERIDO` | Percentual diferido | `TG_LF_PERC_DIFERIDO` | não |
| `PERC_MAJORACAO` | Percentual majorado | `TG_LF_PERC_MAJORACAO` | não |
| `PERC_REDUCAO` | Percentual de redução | `TG_LF_PERC_REDUCAO` | não |
| `PAUTA` | Valor da pauta | `TG_LF_PAUTA` | não |
| `MVA` | Margem de lucro | `TG_LF_MVA` | não |
| `AUX_MVA` | Margem de lucro auxiliar | `TG_LF_AUX_MVA` | não |
| `AUX_MAJORACAO` | Majoração auxiliar | `TG_LF_AUX_MAJORACAO` | não |

Exemplo fictício: com um tributo de sigla `XYZ`, o texto `Base [XYZ:BASE] aliquota [XYZ:ALIQUOTA] valor [XYZ:VALOR]` tem as três referências trocadas pelos valores do item. [inferência: aplicação direta da regra de prefixo e sufixo lida em `Processar`]

### Famílias de prefixo do legado

A mesma lista traz prefixos fixos para dados fora do Configurador. Os prefixos encontrados são: [código]

- Cadastros e documento: `SB` (produto), `TS` (TES), `NT` (natureza), `PR` (participante), `NF` (nota), `IT` (item).
- Tributos do legado: `ICM`, `ICR`, `CMP`, `DIF`, `ANTEC`, `FCP`, `FCM`, `FST`, `IPI`, `ISS`, `II`, `IRR`, `INS`, `CSL`, `PIS`, `COF`, `PS2`, `CF2`, `PS3`, `CF3`, `CIDE`, `CPB`, `SENAR`, `SEST`, `FUNRUR`, `AFRMM`, `FABOV`, `FACS`, `FAMAD`, `FASE`, `FETHAB`, `FUNDERSUL`, `FUNDESA`, `IMA`, `TPDP`, `FEEF`, `PROTEG`, `FUMIPQ`, `PRES`, `PRESST`, `PRESCG`, `ZF`, `ZFI`, `ZFP`, `ZFC`, `FRTAUT`, `ESTICM`.

Os sufixos de cada prefixo e o significado estão na nota [[fisxdescr]].

## A validar

- Rótulos das opções de `CK6_OBRACE` no dicionário (SX3) e existência de uma quinta opção, que a tela sempre mantém.
- Opções de finalidade do CT-e (`IndMsgCTe`).
- Se a palavra com pontuação colada (por exemplo `[XYZ:VALOR],`) é substituída corretamente: a troca compara o trecho até o `]`, mas o comportamento com caracteres antes do `[` não foi testado.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Mensagens/backoffice.fiscal.configurador.messages.message-identifier.tlpp :: setId (linha ~238), obraceComboValues (linha ~306), tagRegComboValues (linha ~340)`
- `Livros Fiscais/fisxfun.prx :: IndMsgSpd (linha ~6766)`
- `Sped/NFe/TSSConfig.prw :: IndMsgDFe (linha ~4367)`
- `Sped/TSS Motor Tributário/backoffice.tss.engine.tributes.tlpp :: TSSTCIntegration:GetTagsMsg (linha ~376)`
- `Rdmake Padrao/expedicao/sped nf-e/nfesefaz.prw :: addMsgCfg (linha ~14535)`
- `Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISXDESCR.prw :: MensagRef (linha ~21), Processar (linha ~61), AtuMensag (linha ~182), Converter (linha ~220), ConvResult (linha ~319), LoadMSGhash (linhas ~343 a ~900)`

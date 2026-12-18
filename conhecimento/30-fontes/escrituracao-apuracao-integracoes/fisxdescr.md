---
titulo: FISXDESCR — Conversor de referências e mensagens dos lançamentos
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISXDESCR.prw :: MensagRef (linha ~21)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISXDESCR.prw :: Processar (linha ~61)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISXDESCR.prw :: Converter (linha ~220)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISXDESCR.prw :: LoadMSGhash (linha ~343)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISXDESCR.prw :: FISXDAGR (linha ~968)"
  - "Fonte: Livros Fiscais/IMPXFIS.prw :: xFisAtuSF3 (linha ~4851)"
tags: [configurador-tributos, mensagens, ajuste-de-lancamento, referencias]
---

# FISXDESCR — Conversor de referências e mensagens dos lançamentos

## Para que serve

Biblioteca sem tela, listada no [[fisa170]] como "Conversor de Referências da Matxfis". Faz duas coisas: `[código]`

1. **Converte o texto de uma mensagem** ([[fisa178]]): troca cada referência `[PREFIXO:SUFIXO]` pelo valor correspondente do documento em cálculo (`MensagRef`).
2. **Gera as mensagens dos lançamentos** ([[fisa181]], [[calcodlan]]): depois de gravados os lançamentos do documento, converte as mensagens de cada código e grava o texto final em `CJL` (`FISXDAGR`).

## Como acessar

- `FISXDAGR` é chamada pela gravação dos livros fiscais (`IMPXFIS.prw :: xFisAtuSF3`), na inclusão e na exclusão do documento. `[código]`
- `MensagRef` é usada por `FISXDAGR` e pela mensageria de grupos ([[fisa320]]). `[código]`
- `LoadMSGhash` também alimenta os combos de [[fisa178]]. `[código]`

## Tabelas e campos

| Alias | Uso |
|---|---|
| `CJ8` | Lê o texto da mensagem (`CJ8_MENSG`) pelo identificador `[código]` |
| `CDA`, `CDV` | Recebem em `CDA_IDMSG` / `CDV_IDMSG` o identificador do conjunto de mensagens do lançamento `[código]` |
| `CJL` | Mensagens decodificadas: `CJL_ID` (conjunto), `CJL_CODMSG` (mensagem de origem), `CJL_INDICE`, `CJL_MENSG` (texto final) `[código]` |

## Regras e validações

**Conversão do texto** (`MensagRef` → `Processar`): `[código]`

- O texto é quebrado em palavras por espaço e quebra de linha; só é referência a palavra com `[`, `:` e `]`.
- Prefixo diferente de `TG` e par encontrado na lista: é referência do **legado**.
- Caso contrário, o sufixo é procurado na família `TG` e o prefixo é tomado como a **sigla do tributo do Configurador**, procurada entre os tributos calculados no item (ou no cabeçalho, se o sufixo termina em `NF`). Tributo não calculado: a referência fica como está.
- Com vários itens, referências somáveis (base, valor e similares) são somadas; as demais usam o primeiro item.
- Número vira texto sem máscara (zero ou negativo vira `0`); data vira `AAAAMMDD`.

**De onde vem o valor** (`Converter`), conforme o indicador da referência: `[código]`

| Indicador | Origem |
|---|---|
| `0` | Tributo do Configurador calculado no item ou na nota |
| `1` | Cadastro do produto |
| `2` | TES |
| `3` | Natureza |
| `4` | Motor fiscal (tributos do legado, participante, nota, item) |
| `5` | Cálculo especial (hoje só `[ZFI:VALOR_ICMS]`: desconto da Zona Franca menos PIS e COFINS) |

**Mensagens dos lançamentos** (`FISXDAGR`, inclusão): `[código]`

1. Recalcula a lista de lançamentos do documento e considera só os que vieram do Configurador (têm regra de cálculo).
2. Para cada um, gera um identificador e o grava no lançamento: em `CDV_IDMSG` se o lançamento é da tabela 5.2, senão em `CDA_IDMSG`.
3. Para cada uma das três mensagens do lançamento, lê o texto em `CJ8`, converte as referências e grava uma linha em `CJL` com o índice correspondente.

| Campo de [[fisa181]] | `CJL_INDICE` | Destino, pelo comentário do fonte |
|---|---|---|
| `CJA_CODCPL` (complemento) | `01` | Registro de observação do SPED ("Bloco X195") |
| `CJA_CODMSG` (lançamento) | `02` | Registro de ajuste por documento ("Bloco X197") |
| `CJA_TXTDSC` (descrição) | `03` | Registro 0460 |

Na **exclusão** do documento, apaga de `CJL` as linhas ligadas aos lançamentos do documento. `[código]`

## Valores de domínio

Lista de referências carregada por `LoadMSGhash`: 343 referências em 54 prefixos. `[código]`

| Prefixo | Assunto | Sufixos |
|---|---|---|
| `TG` (usar a sigla do tributo no lugar) | Tributo do Configurador | Ver [[identificadores-de-mensagem]] (22 atributos) |
| `SB` | Produto | `CODIGO`, `GRUPOTRIB`, `NCM`, `UNIDADE_MEDIDA`, `ORIGEM`, `CODIGO_ISS`, `CNAE`, `CHASSI`, `VLR_ULT_COMPRA`, `FATOR_CONVERSAO`, `ENQUAD_IPI`, `CEST`, `CODIGO_ATIVIDADE`, `ALIQUOTA_CPRB` |
| `TS` | TES | `CODIGO`, `CFOP`, `CFOP_EXTENDIDO`, `CFPS`, `SIT_TRIB_ICMS`, `SIT_TRIB_IPI`, `SIT_TRIB_PIS`, `SIT_TRIB_COF`, `SIT_TRIB_ISS`, `SIT_TRIB_SN`, `REDUCAO_ICMS`, `REDUCAO_IPI`, `REDUCAO_ICMSST`, `REDUCAO_ISS`, `REDUCAO_ANT_ICMS`, `REDUCAO_ICMS_COMP`, `RED_DESC_ICMS`, `PERC_DIFERIMENTO`, `LIVRO_ICMS`, `LIVRO_IPI`, `LIVRO_ISS`, `MOT_DESONE_ICMS`, `COD_BAS_CRED`, `ALIQ_MAJ_PIS`, `ALIQ_MAJ_COF`, `NAT_OPERACAO`, `ENQUAD_IPI` |
| `NT` | Natureza | `CODIGO`, `BASE_INSS`, `PERC_PIS`, `PERC_COF`, `PERC_CSL`, `BASE_SEST`, `PERC_SES`, `BASE_IR_CARRETEIRO`, `PERC_FUMIPEQ`, `PERC_INSS_PATRONAL` |
| `PR` | Participante | `CNPJ`, `CODIGO`, `TIPO`, `CLIENTE_ENTRADA`, `LOJA_ENTRADA`, `CLIENTE_FAT`, `LOJA_CLI_FAT`, `TIPO_CLI_FAT`, `NAT_CLI_FAT`, `CLIENTE_DESTINO`, `LOJA_DESTINO`, `UF_CLI_DESTINO` |
| `NF` | Cabeçalho da nota | `TIPO_NOTA`, `TIPO_OPERACAO`, `UF_ORIGEM`, `UF_DESTINO`, `NATUREZA`, `TIPO_COMPLEMENTO`, `MOEDA_NOTA`, `TAXA_MOEDA`, `SERIE_NF`, `ESPECIE`, `PESO_TOTAL_NF`, `UF_TRANSPORTADOR`, `COD_MUN_OPER`, `UF_PRES_ISS`, `MUN_SIGAMAT`, `DATA_EMISSAO`, `NUM_DEPENDENTES`, `NUM_PEDIDO`, `NF_DOC`, `TOTAL` e os totais `VALICM`, `VALIPI`, `VALPIS`, `VALPS2`, `VALPS3`, `VALCOF`, `VALCF2`, `VALCF3`, `VALISS`, `VALIRR`, `VALINS` |
| `IT` | Item | `CNAE`, `ITEM`, `CFOP`, `DESCONTO`, `FRETE`, `DESPESA`, `SEGURO`, `TOTAL`, `VALOR_MERC`, `VALOR_EMBALAGEM`, `VALOR_NAO_AGRG`, `PESO`, `LOTE`, `SUBLOTE` |
| `ICM` | ICMS próprio | `BASE`, `ALIQUOTA`, `VALOR`, `REDUCAO_BASE_ICMS`, `VALOR_ICMS_DIFERIDO`, `VALOR_DESONERADO`, `VALOR_SEM_DIFER`, `VALOR_DEDUZIDO`, `CLASSIFICACAO_FISCAL` e outros 10 |
| `ICR` | ICMS ST | `BASE`, `ALIQUOTA`, `VALOR`, `PAUTA`, `PERC_REDUCAO`, `MVA`, `CEST`, `SIT_TRIB_ICMS` e outros 4 |
| `CMP`, `DIF`, `ANTEC` | ICMS complementar, DIFAL, antecipação | base, alíquota, valores de origem e destino, percentuais |
| `FCP`, `FCM`, `FST` | FECP próprio, complementar e ST | base, alíquota e valor |
| `IPI` | IPI | `VALOR`, `BASE`, `ALIQUOTA`, `PAUTA`, `ENQUAD_IPI`, `SIT_TRIB_IPI` e outros 6 |
| `PS2`, `CF2` | PIS e COFINS apuração | `BASE`, `ALIQUOTA`, `VALOR`, pauta, majoração e `SIT_TRIB_PIS` / `SIT_TRIB_COF` |
| `PIS`, `COF`, `PS3`, `CF3` | PIS e COFINS retenção e ST | base, alíquota, valor e situação tributária |
| `ISS`, `INS`, `IRR`, `II`, `CSL`, `CIDE`, `CPB` | ISS, INSS, IRRF, II, CSLL, CIDE, CPRB | base, alíquota, valor e atributos próprios (ISS 11, INSS 22) |
| `ZF`, `ZFI`, `ZFP`, `ZFC` | Zona Franca | valor total, de ICMS, de PIS e de COFINS |
| `PRES`, `PRESST`, `PRESCG`, `ESTICM`, `FRTAUT` | Crédito presumido, estorno de crédito, frete autônomo | valores |
| `AFRMM`, `FABOV`, `FACS`, `FAMAD`, `FASE`, `FETHAB`, `FUNDERSUL`, `FUNDESA`, `IMA`, `SEST`, `TPDP`, `SENAR`, `FEEF`, `FUNRUR`, `PROTEG`, `FUMIPQ` | Fundos e contribuições | `BASE`, `ALIQUOTA`, `VALOR` (alguns com `VALOR_RETIDO`) |

## Relação com a planilha modelo

| Coluna da planilha | Relação |
|---|---|
| CST | Disponível em texto pela referência `[sigla:CST]`. `[código]` |
| cClassTrib, Indicador de Operação | **Não existem** como referência de mensagem: a família `TG` não tem atributo para eles. `[código]` |
| CFOP | Disponível por `[IT:CFOP]` (item) e `[TS:CFOP]` (TES). `[código]` |

## Pontos de atenção

- A lista de referências é fixa no fonte; não há cadastro para criar novas. `[código]`
- Um lançamento do Configurador sem nenhuma das três mensagens não gera linha em `CJL`. `[código]`
- `CJL` também recebe textos da mensageria de grupos ([[fisa320]]); os índices `01` a `03` aqui descritos são os dos lançamentos. `[inferência]` — a nota [[fisa320]] registra outros índices para os grupos.

## A validar

- Leitura de `CJL` pelo SPED Fiscal (quais registros usam cada índice): os fontes do SPED não foram lidos neste ponto; a correspondência acima vem só dos comentários.
- Lista completa dos sufixos abreviados na tabela ("e outros N") — consultar o fonte.
- Requisito de versão de servidor: a conversão só roda quando o indicador de versão passado pelo chamador é verdadeiro.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISXDESCR.prw` — `MensagRef` (linha ~21), `Processar` (linha ~61), `AtuMensag` (linha ~182), `Converter` (linha ~220), `RetConf` (linha ~289), `ConvResult` (linha ~319), `LoadMSGhash` (linhas ~343–910), `FindHash` (linha ~929), `FISXDAGR` (linha ~968).
- `Livros Fiscais/IMPXFIS.prw` — `xFisAtuSF3` (linha ~4851), chamada de `FISXDAGR`.
- `Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/CALCODLAN.PRW` — `BusCodLan` (linhas ~367–395), posições das mensagens no lançamento.

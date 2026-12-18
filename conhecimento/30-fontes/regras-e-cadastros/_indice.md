---
titulo: Índice — Regras e cadastros do Configurador de Tributos
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160F3.tlpp"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/backoffice.fiscal.configurator.profile.lookup.tlpp"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160H.prw"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160L.prw"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160M.prw"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA167.PRW"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA168.PRW"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.classification.registration.tlpp"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.indop.registration.tlpp"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.presumedcredit.registration.tlpp"
tags: [configurador-tributos, regras-e-cadastros, indice, planilha]
---

# Índice — Regras e cadastros do Configurador de Tributos

Esta pasta descreve **o que cada cadastro do Configurador aceita, exige e bloqueia**: a árvore do FISA170, a regra tributária, as regras de base, de alíquota e de escrituração e os cadastros de apoio. Perfis, fórmulas, motor de cálculo, apuração, simulador, mensagens e regras financeiras ficam em outras pastas.

Tudo o que está marcado como `[código]` foi lido nos fontes do release 12.1.2510. Combos, obrigatoriedade e títulos definidos só no dicionário de dados não aparecem nos fontes e estão listados em "Lacunas".

## Notas

### Conceitos

| Nota | Assunto |
|------|---------|
| [[anatomia-da-regra-tributaria]] | As peças da regra tributária, os vínculos por código, as fórmulas e a ordem de criação |
| [[vigencia-historico-e-bloqueios]] | Vigência, versão, exclusão e restrições de código em cada rotina |
| [[aliquota-ncm-mva-pauta-majoracao]] | Onde ficam alíquota fixa, alíquota por NCM, MVA, pauta e majoração, e os índices de fórmula |
| [[status-e-aprovacao-de-regras]] | Regra em teste e regra aprovada; aprovação encadeada |

### Rotinas

| Nota | Rotina | Nó no FISA170 | Tabelas |
|------|--------|---------------|---------|
| [[fisa170]] | Configurador de Tributos (árvore, carga inicial, saneamento) | raiz | — |
| [[fisa160]] | Regra de Cálculo - Documentos Fiscais (regra tributária) | 044 | `F2B`, `CIN`, `CK5` |
| [[fisa161]] | Regra de Base de Cálculo | 041 | `F27`, `CIN` |
| [[fisa162]] | Regra de Alíquota | 042 | `F28`, `CIN` |
| [[fisa160j]] | Regra de Escrituração | 043 | `CJ2`, `CK3` |
| [[fisa168]] | Tributo | 001 | `F2E`, `F2C` |
| [[fisa167]] | Unidade Ref. Fiscal | 002 | `F29`, `F2A`, `CIN` |
| [[fisa160a]] | Regra de Tabela Progressiva | 003 | `CIQ`, `CIR`, `CI2`, `CIN` |
| [[fisa160b]] | Regras por NCM | 004 | `CIS`, `CIT`, `CIU` |
| [[fisa160c]] | Dependentes | 005 | `CIV`, `CIN` |
| [[fisa160d]] | ISS (alíquotas por código de serviço) | 006 | `CIX`, `CIT`, `CIY` |
| [[fisa160i]] | CST | 007 | `CJ0`, `CJ1` |
| [[fisa160l]] | Guia de Escrituração | 008 | `CJ4` |
| [[fisa160m]] | Código da Receita | 009 | `CJ5`, `CJ6`, `CJ7` |
| [[taxclassification]] | Tabela cClassTrib-IBS/CBS | 011 | `CKB` |
| [[presumedcredit]] | Tabela Código Crédito Presumido IBS/CBS | 012 | `CJN` |
| [[taxindop]] | Tabela Códigos Indicadores de Operação | 013 | `CI1` |
| [[fisa160h]] | Histórico de alterações (tela comum) | — | lê `F2B`, `F27`, `F28`, `CIV`, `CJ2` |
| [[fisa160f3]] | Consulta de operandos do construtor de fórmulas e classe `FisLookup` | — | lê `CIN` |

### Notas relacionadas em outras pastas

- Motor de cálculo e fórmulas: [[operandos-de-formula]], [[enquadramento-de-regras]], [[aplicacao-de-base-aliquota-e-indices]], [[escrituracao-diferimento-e-parcela-reduzida]], [[devolucao-cst-e-escrituracao]].
- Rotinas fora desta pasta citadas pelas notas: perfis ([[fisa163]], [[fisa164]], [[fisa165]], [[fisa166]]), apuração ([[fisa169]], [[fisa173]], [[fisa176]]), carga de regras de IBS e CBS ([[fisa160n]]), fórmulas ([[fiscompfor]]) e regras financeiras ([[fina024rfi]], [[fina024tit]], [[fina024cal]], [[fina024ret]], [[fina024cum]], [[fina024vct]]).

## Coluna da planilha → rotina → tabela.campo → valores aceitos

### Aba "Jornada Unificada" — identificação

| Coluna | Rotina | Tabela.campo | Valores aceitos |
|--------|--------|--------------|-----------------|
| FILIAL | [[fisa160]] | `F2B.F2B_FILIAL` | Filial corrente da gravação `[código]` |
| REGRA | [[fisa160]] | `F2B.F2B_REGRA` | Sem `*`, `/`, `-`, `+`, `(`, `)` e sem espaço no meio; não pode ser sigla de três letras do legado; pode repetir em vigências que não se sobrepõem `[código]` |
| STATUS | [[fisa160]] | `F2B.F2B_STATUS` | `1` em teste, `2` aprovada `[código]`; regra em teste fica fora do cálculo, salvo no simulador (ver [[status-e-aprovacao-de-regras]]). A correspondência com a coluna da planilha é `[inferência]` |
| E/S, CFOP, DESC_OP | [[fisa165]] | Perfil de operação, ligado por `F2B.F2B_PERFOP` | Fora desta pasta `[inferência]` — único vínculo da regra que pode carregar CFOP |
| TRIBUTO | [[fisa168]] | `F2B.F2B_TRIB` → `F2E.F2E_TRIB` | Sigla cadastrada: as de fábrica (`ICMS`, `IPI`, `PIS`, `COF`, `ISS`, `IBSEST`, `IBSMUN`, `CBSFED`, `ISFED` e demais) ou as criadas pelo cliente `[código]` |

### Aba "Jornada Unificada" — regra de cálculo

| Coluna | Rotina | Tabela.campo | Valores aceitos |
|--------|--------|--------------|-----------------|
| BASE DE CALCULO | [[fisa161]] | `F27.F27_VALORI` e campos `F27_DESCON`, `F27_FRETE`, `F27_SEGURO`, `F27_DESPE`, `F27_ICMDES`, `F27_ICMRET` | Origem `01` Valor da Mercadoria, `02` Quantidade, `03` Valor Contábil, `04` Valor do Crédito Presumido, `05` Base de ICMS, `06` Base Original do ICMS, `07` Valor do ICMS, `08` Valor do Frete, `09` Valor da Duplicata, `10` Valor total do Item, `11` Fórmula Manual; nos campos de ajuste, `2` subtrai e `3` soma `[código]` |
| REDUCAO BC | [[fisa161]] | `F27.F27_REDBAS` e `F27.F27_TPRED` | Percentual não negativo; tipo `1` reduz antes das adições e deduções, `2` reduz depois `[código]` |
| ALIQUOTA (valor fixo) | [[fisa162]] | `F28.F28_VALORI` = `04`, `F28.F28_TPALIQ` = `1`, `F28.F28_ALIQ` | Número não negativo `[código]` |
| ALIQUOTA "ZERO" | [[fisa162]] | `F28.F28_VALORI` = `04`, `F28.F28_TPALIQ` = `1`, `F28.F28_ALIQ` = 0 | A fórmula recebe `O:ZERO` `[código]` |
| ALIQUOTA "REGRA NCM" | [[fisa162]] e [[fisa160b]] | `F28.F28_VALORI` = `08`; valor em `CIU.CIU_ALIQTR` | `[inferência]` — ligação pelo nome da opção "Alíquota do NCM" |
| REDUCAO ALQ | [[fisa162]] | `F28.F28_REDALI` (e `F28.F28_REDADC`) | 0 a 100 `[código]` |
| MAJORACAO | [[fisa160]] ou [[fisa160b]] | `F2B.F2B_TRBMAJ` (código de outra regra) ou `CIU.CIU_MAJORA` | `[inferência]` — a planilha não diz qual mecanismo representa; ver [[aliquota-ncm-mva-pauta-majoracao]] |
| Fórmula da memória de cálculo | [[fisa160]] | `CIN.CIN_FORMUL` do registro `VAL:` + código da regra (`CIN_TREGRA` = `8`) | Texto com operandos `O:`, `B:`, `A:`, `U:`, `I:`, `BAS:`, `ALQ:`, `VAL:` e operadores; sintaxe validada na gravação `[código]` |

Demais origens de alíquota (`F28.F28_VALORI`): `01` Alíquota do ICMS, `02` Alíquota do Crédito Presumido, `03` Alíquota do ICMS-ST, `05` URF, `06` Fórmula Manual, `07` Tabela Progressiva, `09` Pauta do NCM. `[código]`

### Aba "Jornada Unificada" — regra financeira, de título e de retenção

As regras financeiras são mantidas por fontes do módulo financeiro (`FINA024*`), fora desta pasta. A regra tributária só guarda o código em `F2B.F2B_RFIN`. `[código]` As correspondências abaixo foram deduzidas dos nomes dos campos e dos títulos vistos nesses fontes; os valores aceitos estão no dicionário.

| Coluna | Rotina | Tabela.campo | Valores aceitos |
|--------|--------|--------------|-----------------|
| Regra financeira (código) | [[fisa160]] | `F2B.F2B_RFIN` → `FKK.FKK_CODIGO` | Código existente `[código]` |
| Fato Gerador | [[fina024rfi]] | `FKK.FKK_FATGER` | `2` aparece no fonte como regime de caixa; demais valores não confirmados `[inferência]` |
| Carteira | [[fina024rfi]] | `FKK.FKK_CART` ("Aplica-se a Carteira") | Lacuna `[inferência]` |
| Vlr. Título | [[fina024cal]] | Regra de cálculo de títulos (`FKN`), ligada por `FKK.FKK_CODFKN` | Lacuna `[inferência]` |
| Parcelamento | [[fina024ret]] | `FKO.FKO_PARCTO` | Lacuna `[inferência]` |
| Dia Vcto, Base Vcto | [[fina024vct]] | `FKP.FKP_DIAVCT`, `FKP.FKP_BASEVC` | Lacuna `[inferência]` |
| Tipo Movimento | [[fina024tit]] | `FKL.FKL_TIPMOV` | `1` aparece no fonte como abatimento; demais valores não confirmados `[inferência]` |
| Participante, For/Cli + Loja | [[fina024tit]] | `FKL.FKL_PARTIC`, `FKL.FKL_RTPART`, `FKL.FKL_LOJA` | Lacuna `[inferência]` |
| Carteira (do título) | [[fina024tit]] | `FKL.FKL_CARTMV` | Lacuna `[inferência]` |
| Natureza, Tipo, Prefixo | [[fina024tit]] | `FKL.FKL_NATUR`, `FKL.FKL_TIPO`, `FKL.FKL_PREFIX` | Lacuna `[inferência]` |
| Cumulatividade, Período de Cumulatividade | [[fina024ret]] e [[fina024cum]] | `FKO.FKO_CODFKT` → `FKT` | Lacuna `[inferência]` |
| Vlr. Mín. Ret. | [[fina024ret]] | Não identificado | Lacuna |

### Aba "Jornada Unificada" — escrituração

| Coluna | Rotina | Tabela.campo | Valores aceitos |
|--------|--------|--------------|-----------------|
| Código da Escrituração | [[fisa160j]] | `F2B.F2B_CODESC` → `CJ2.CJ2_CODIGO` | Código de regra de escrituração ativa `[código]` |
| Regra de Apuração | [[fisa169]] | `F2B.F2B_RAPUR` → `F2G` | Código existente; cadastro fora desta pasta `[código]` |
| Livro/Incidência | [[fisa160j]] | `CJ2.CJ2_INCIDE` | `1` Tributado, `2` Isento, `3` Outros, `4` Tributado e Isento, `5` Tributado e Outros, `6` Isento e Outros, `7` Tributado, Isento e Outros, `8` Integração `[código]` |
| Total NF/Duplicata | [[fisa160j]] | `CJ2.CJ2_STOTNF` | `1` Sem Ação, `2` Subtrai somente do total da nota, `3` Subtrai do total da nota e da duplicata, `4` Subtrai somente do total da duplicata, `5` Soma somente no total da nota, `6` Soma no total da nota e da duplicata, `7` Soma somente no total da duplicata, `8` Gross up no total da duplicata, `9` Soma no total e não soma nas despesas acessórias `[código]` |
| % Diferimento | [[fisa160j]] | `CJ2.CJ2_PERDIF` | Percentual; maior que zero altera a fórmula da regra tributária `[código]` |
| Incidência da Parcela Reduzida | [[fisa160j]] | `CJ2.CJ2_IREDBS` | Lacuna: opções no dicionário `[código]` |
| cClassTrib | [[fisa160j]] e [[taxclassification]] | `CJ2.CJ2_CSTCCT` → `CKB.CKB_CSTCCT` | Código existente na `CKB`; não pode ser usado junto com CST `[código]` |
| CST | [[fisa160j]] e [[fisa160i]] | `CJ2.CJ2_CSTCAB` → `CJ0.CJ0_CODIGO`; `CJ2.CJ2_CST` → `CJ1.CJ1_CST` | Tabela e CST existentes; tabelas de fábrica `000001` ICMS, `000002` CSOSN, `000003` IPI, `000004` ISS, `000005` PIS, `000006` COFINS `[código]` |
| CST de devolução | [[fisa160j]] | `CJ2.CJ2_CSTDEV` → `CJ1.CJ1_CST` | CST da mesma tabela `[código]` |
| Incidência na devolução | [[fisa160j]] | `CJ2.CJ2_INCDEV` | Lacuna: opções no dicionário `[código]` |
| Indicador de Operação | [[fisa160j]] e [[taxindop]] | `CJ2.CJ2_INDOP` → `CI1.CI1_CODIGO` | Código existente na `CI1` `[código]` |

### Aba "Jornada Unificada" — perfis

| Coluna | Rotina | Tabela.campo | Valores aceitos |
|--------|--------|--------------|-----------------|
| ORIGEM_DESTINO (por UF) | [[fisa163]] | `F2B.F2B_PEROD` → `F20` tipo `01` | Código de perfil existente `[código]` |
| PARTICIPANTE | [[fisa164]] | `F2B.F2B_PERFPA` → `F20` tipo `02` | Código de perfil existente `[código]` |
| OPERACAO | [[fisa165]] | `F2B.F2B_PERFOP` → `F20` tipo `03` | Código de perfil existente `[código]` |
| PRODUTO | [[fisa166]] | `F2B.F2B_PERFPR` → `F20` tipo `04` | Código de perfil existente `[código]` |

### Aba "Regras por NCM"

| Coluna | Rotina | Tabela.campo | Valores aceitos |
|--------|--------|--------------|-----------------|
| NCM | [[fisa160b]] | `CIS.CIS_CODNCM` | Código de NCM; um cadastro por NCM `[código]` |
| TRIBUTO | [[fisa160b]] | `CIT.CIT_TRIB` | Ver "A validar" de [[fisa160b]] |
| ALIQUOTA | [[fisa160b]] | `CIU.CIU_ALIQTR` (`CIU_TIPO` = `4`) | Número `[código]` |
| MVA | [[fisa160b]] | `CIU.CIU_MARGEM` (`CIU_TIPO` = `1`) | Número `[código]` |
| PAUTA | [[fisa160b]] | `CIU.CIU_VLPAUT` e `CIU.CIU_UM` (`CIU_TIPO` = `2`) | Valor e unidade de medida; `**` para todas as unidades `[código]` |
| MAJORACAO | [[fisa160b]] | `CIU.CIU_MAJORA` (`CIU_TIPO` = `3`) | Percentual `[código]` |
| UF_ORIGEM | [[fisa160b]] | `CIU.CIU_UFORI` | UF ou `**` `[código]` |
| UF_DESTINO | [[fisa160b]] | `CIU.CIU_UFDEST` | UF ou `**` `[código]` |
| ORIG_PROD | [[fisa160b]] | `CIU.CIU_ORIGEM` | Origem do produto ou `*` `[código]` |
| TIPO_MOV, SITUAÇÃO, DESCRIÇÃO | — | Sem campo correspondente no cadastro por NCM | Lacuna |

Colunas sem correspondência na planilha, mas exigidas ou relevantes no ERP: vigência da regra (`F2B_VIGINI`, `F2B_VIGFIM`), vigência de cada linha por NCM (`CIU_VIGINI`, `CIU_VIGFIM`), códigos das regras de base e de alíquota (`F27_CODIGO`, `F28_CODIGO`), arredondamento (`F2B_RND`: `1` arredonda, `2` trunca, `3` ABNT) e tabela de CST (`CJ2_CSTCAB`). `[código]`

## Tabelas citadas

### Mantidas pelas rotinas desta pasta

| Alias | Descrição | Rotina que mantém |
|-------|-----------|-------------------|
| `F2B` | Regra tributária (regra de cálculo de documentos fiscais) | [[fisa160]] |
| `CK5` | Dados adicionais de operação da regra tributária | [[fisa160]] |
| `F27` | Regra de base de cálculo | [[fisa161]] |
| `F28` | Regra de alíquota | [[fisa162]] |
| `CJ2` | Regra de escrituração | [[fisa160j]] |
| `CK3` | Dados adicionais da regra de escrituração | [[fisa160j]] |
| `F2E` | Tributos | [[fisa168]] |
| `F2C` | IDs TOTVS dos tributos (carga do sistema) | [[fisa168]] |
| `F29` | Unidade de referência fiscal (cabeçalho) | [[fisa167]] |
| `F2A` | Valores da URF por mês e ano | [[fisa167]] |
| `CIQ` | Tabela progressiva (cabeçalho) | [[fisa160a]] |
| `CIR` | Faixas da tabela progressiva | [[fisa160a]] |
| `CI2` | Faixa especial da tabela progressiva (rendimento mensal e redutor máximo) | [[fisa160a]] |
| `CIS` | Regras por NCM (cabeçalho por NCM) | [[fisa160b]] |
| `CIT` | Tributos por NCM (`CIT_TIPO` = `1`) e por código de serviço (`CIT_TIPO` = `2`) | [[fisa160b]] e [[fisa160d]] |
| `CIU` | Valores por NCM e tributo: MVA, pauta, majoração e alíquota | [[fisa160b]] |
| `CIV` | Regra de dedução por dependentes | [[fisa160c]] |
| `CIX` | Alíquotas por código de serviço (cabeçalho) | [[fisa160d]] |
| `CIY` | Alíquota específica por município | [[fisa160d]] |
| `CJ0` | Tabelas de CST (cabeçalho com tributo e vigência) | [[fisa160i]] |
| `CJ1` | CST de cada tabela | [[fisa160i]] |
| `CJ4` | Regra de geração da guia de escrituração | [[fisa160l]] |
| `CJ5` | Regra de código da receita (cabeçalho por tributo) | [[fisa160m]] |
| `CJ6` | Código da receita por UF | [[fisa160m]] |
| `CJ7` | Modelos de documento da regra de código da receita | [[fisa160m]] |
| `CKB` | Códigos de classificação tributária IBS/CBS (cClassTrib) | [[taxclassification]] |
| `CI1` | Códigos indicadores de operação | [[taxindop]] |
| `CJN` | Códigos de crédito presumido IBS/CBS | [[presumedcredit]] |

### Lidas ou gravadas em conjunto com outras rotinas

| Alias | Descrição | Rotina que mantém |
|-------|-----------|-------------------|
| `CIN` | Fórmulas e operandos (base, alíquota, regra tributária, URF, índices) | Gravada pelas rotinas de regra por meio das funções de [[fiscompfor]] |
| `CK2` | Cadastro de dados adicionais (valida `CK5` e `CK3`) | Fora desta pasta |
| `F2D` | Tributos genéricos calculados por documento; consultada para decidir versão e bloquear exclusão | Motor de cálculo |
| `F20` | Perfis (tipos `01` origem e destino, `02` participante, `03` operação, `04` produto) | [[fisa163]] a [[fisa166]] |
| `F2G`, `F2H`, `F2N` | Regra de apuração, apuração e regra de título da apuração | [[fisa169]], [[fisa173]], [[fisa176]] |
| `FKK` | Regra financeira | [[fina024rfi]] |
| `FKL` | Regra de título | [[fina024tit]] |
| `FKN` | Regra de cálculo de títulos financeiros | [[fina024cal]] |
| `FKO` | Regra de retenção | [[fina024ret]] |
| `FKT` | Regra de cumulatividade | [[fina024cum]] |
| `FKP` | Regra de vencimento | [[fina024vct]] |
| `FKS`, `FKU`, `FKV` | Tabelas progressivas, valores acessórios e deduções do financeiro | [[fina024tpr]], [[fina024va]], [[fina024ded]] |
| `CJ8`, `CJ9`, `CJA` | Mensagens e regra de ajuste de lançamento | [[fisa178]], [[fisa181]] |
| `CK6`, `CK7`, `CK8`, `CK9`, `CKA` | Identificadores, grupos e mensagens decodificadas | Cadastros de mensagens, fora desta pasta |
| `CKD`, `CKG` | Regra e apuração de IPM | [[fisa322]], [[fisa325]] |
| `F0R` | Indicadores econômicos FCA | [[fisa121]] |
| `SYD` | NCM (valida exceção de NCM nas regras por NCM) | Cadastro padrão |
| `CCQ` | Códigos de serviço (valida `CIX_CODISS` quando é a consulta do campo) | Cadastro padrão |
| `SX5` | Tabelas genéricas: `60` códigos de serviço, `42` modelos de documento, `S2`, `SG`, `S3`, `S9` e `SX` CST | Dicionário |

## Lacunas

### Informação que está no dicionário, não nos fontes

- Opções dos combos: `CJ2_IREDBS`, `CJ2_INCDEV`, `CJ2_INCRBS`, `CJ2_DSTONF`, `CJ2_NLIVRO`, `CJ2_INCINT`, `CIV_TPDATA`, `CJ4_MODO`, `CJ4_CFVENC`, `CJ4_VTELA`, `CJ4_MAJSEP`, `CJ4_ORIDES`, `CJ4_IMPEXP`, `CJ4_IE`, `F28_TPALIQ` (texto) e todos os campos das regras financeiras.
- Obrigatoriedade dos campos. No fonte só são forçados como obrigatórios `CIR_ITEM`, `CIR_VALFIM`, `CIU_ITEM`, `CIT_ALIQ` (no cadastro por código de serviço), `CIY_ITEM`, `CJ6_ESTADO` e `CJ6_CODREC`.
- Tamanhos e máscaras dos campos, inclusive o tamanho dos códigos de regra e da sigla do tributo.
- Lista completa de campos de `CKB`, `CI1`, `CJN` e `F2A`.
- Textos de mensagens e títulos guardados em arquivos de tradução, que não acompanham os fontes.

### Planilha

- Colunas TIPO_MOV, SITUAÇÃO e DESCRIÇÃO da aba "Regras por NCM" não têm campo no cadastro por NCM.
- A coluna MAJORACAO pode corresponder a `F2B_TRBMAJ` ou a `CIU_MAJORA`.
- A coluna STATUS pode ser o status da regra no ERP ou um controle da própria planilha.
- A planilha cita opções de 1 a 8 para Total NF/Duplicata; o fonte tem nove.
- Faltam colunas para vigência, códigos das regras de base e de alíquota, arredondamento e tabela de CST.
- Todo o bloco de regra financeira, de título e de retenção: correspondências deduzidas por nome de campo, sem domínios.

### Notas que ainda não existem

- As rotinas financeiras (`FINA024*`) e o cadastro de indicadores econômicos FCA ([[fisa121]]) são citados por link, mas não têm nota no cofre. Enquanto não existirem, o bloco financeiro da planilha fica sem domínio documentado.

### Comportamento não confirmado

- Regra tributária e regra de escrituração podem ser excluídas sem verificação de uso; não se sabe se outro ponto do sistema impede.
- Onde o código de crédito presumido (`CJN`) é usado: nenhuma regra desta pasta aponta para ele.
- Qual valor `CIT_TRIB` recebe (sigla do tributo ou código da regra).
- Como o motor escolhe a linha da `CIU` e o município da `CIY`; ligação dos índices `I:MVA`, `I:MAJORACAO` e `I:ALQ_SERVICO` com os campos.
- Efeito de `F2E_IDTRIB` no cálculo e na integração com o legado; se o dicionário impede sigla de tributo duplicada.
- Se regra em teste é calculada em documentos reais.
- Caminho de menu do FISA170 no módulo fiscal.
- Layout dos arquivos de "Importa Tabela" de cClassTrib, indicador de operação e crédito presumido.
- O cadastro de crédito presumido indica versão 12.1.2610 no cabeçalho do fonte: confirmar se está disponível no 12.1.2510.

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160F3.tlpp
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/backoffice.fiscal.configurator.profile.lookup.tlpp
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160H.prw
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160L.prw
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160M.prw
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA167.PRW
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA168.PRW
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.classification.registration.tlpp
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.indop.registration.tlpp
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.presumedcredit.registration.tlpp
- Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw (consultado para prefixos, tipos de fórmula e lista de índices)
- Fonte: Financeiro/FINA024RFI.prw, Financeiro/FINA024TIT.prw, Financeiro/FINA024RET.prw, Financeiro/FINA024CUM.prw, Financeiro/FINA024CAL.prw e Adm/FINA024VCT.prw (consultados só para nomes de campos)

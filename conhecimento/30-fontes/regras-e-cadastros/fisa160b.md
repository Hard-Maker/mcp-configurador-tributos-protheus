---
titulo: FISA160B — Regras por NCM (CIS, CIT, CIU)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ModelDef (linha ~58)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ViewDef (linha ~234)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: PosVldCIU (linha ~559)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ChkOriDest (linha ~693)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ChkVigIni (linha ~719)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ChkVigFim (linha ~747)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ChkOriPrd (linha ~782)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ChkUndMed (linha ~812)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ChkCEST (linha ~837)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ChkExNcm (linha ~864)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: vldCIUExNcm (linha ~906)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: VldPosModel (linha ~951)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: VldCod (linha ~1064)"
tags: [configurador-tributos, fisa160b, ncm, mva, pauta, majoracao, aliquota, ciu]
---

# FISA160B — Regras por NCM (CIS, CIT, CIU)

## Para que serve

- Cadastra, por NCM e por tributo, os valores que variam conforme a mercadoria: margem de valor agregado (MVA), pauta, majoração e alíquota. `[código]`
- Cada valor tem UF de origem, UF de destino, origem do produto e vigência próprias. `[código]`
- É o cadastro que corresponde à aba "Regras por NCM" da planilha modelo. `[inferência]` — deduzido da correspondência entre as colunas da aba e os campos da `CIU`.

## Como acessar

- [[fisa170]] → Regras Fiscais → Cadastros → "Regras por NCM" (nó 004), que chama `FISA160B()`. O nó só existe quando o ambiente tem a tabela `CIN` e a função `FisExecNPI`. `[código]`
- Menu padrão: Visualizar, Incluir, Alterar, Excluir, Copiar. `[código]`

## Tabelas e campos

A tela tem três níveis: o NCM (`CIS`), os tributos do NCM (`CIT`) e, para cada tributo, até quatro abas de valores (`CIU`). `[código]`

### `CIS` — cabeçalho do NCM

| Campo | Significado | Observação |
|-------|-------------|------------|
| `CIS_CODNCM` | Código do NCM | Chave; só editável na inclusão `[código]` |
| `CIS_ID` | Identificador único | Gerado na inclusão `[código]` |

### `CIT` — tributos do NCM

| Campo | Significado | Observação |
|-------|-------------|------------|
| `CIT_TRIB` | Tributo | Não pode repetir dentro do mesmo NCM `[código]` |
| `CIT_TIPO` | Tipo do registro | `1` nesta rotina; `2` é usado por [[fisa160d]] `[código]` |
| `CIT_ID` | Identificador único | `[código]` |
| `CIT_IDNCM` | Vínculo com o cabeçalho | Recebe `CIS_ID` `[código]` |
| `CIT_NCM` | Código do NCM | Preenchido pela rotina `[código]` |

### `CIU` — valores por tributo

Campos comuns às quatro abas: `[código]`

| Campo | Significado | Observação |
|-------|-------------|------------|
| `CIU_ITEM` | Item | Obrigatório; numeração automática |
| `CIU_UFORI` | UF de origem | `**` significa todas as UFs |
| `CIU_UFDEST` | UF de destino | `**` significa todas as UFs |
| `CIU_ORIGEM` | Origem do Produto | `*` significa todas as origens |
| `CIU_VIGINI`, `CIU_VIGFIM` | Vigência da linha | Final vazia significa em aberto |
| `CIU_CEST` | Código CEST | Só se o campo existir |
| `CIU_EX_NCM` | Exceção do NCM (EX) | Campo da 12.1.2510 |
| `CIU_TIPO` | Tipo do valor | Preenchido pela aba; ver domínio |
| `CIU_ID`, `CIU_IDNCM`, `CIU_NCM`, `CIU_TRIB` | Identificador e vínculos | `CIU_IDNCM` recebe `CIT_ID` |

Campos específicos de cada aba: `[código]`

| Aba | `CIU_TIPO` | Campos de valor |
|-----|------------|-----------------|
| Margem de Valor Agregado | `1` | `CIU_MARGEM` (margem) e `CIU_MVAAUX` (Índice Auxiliar do MVA) |
| Pauta | `2` | `CIU_VLPAUT` (Valor da Pauta) e `CIU_UM` (Unidade de Medida do Produto) |
| Majoração | `3` | `CIU_MAJORA` (Percentual de Majoração) e `CIU_MJAUX` (Índice Auxiliar de Majoração) |
| Alíquota do Tributo | `4` | `CIU_ALIQTR` (alíquota) — aba existe só se o campo existir (12.1.2310 em diante) |

## Regras e validações

### Código do NCM (`VldCod`)

- Precisa existir no cadastro de NCM (`SYD`): "Código NCM inválido." `[código]`
- Não pode já existir na `CIS`: "Código NCM já cadastrado." `[código]`

### Conflito entre linhas da mesma aba (`PosVldCIU`)

Ao sair de uma linha, a rotina compara com as demais linhas não excluídas do mesmo tributo e da mesma aba. Há conflito, com a mensagem "Linha atual(Item: x) está em conflito de vigência com linha já cadastrada(Item: y)", quando todas as condições abaixo são verdadeiras ao mesmo tempo: `[código]`

1. UF de origem igual ou uma das duas é `**`, e UF de destino igual ou uma das duas é `**`;
2. as vigências se sobrepõem (a data inicial cai dentro da vigência da outra linha, a data final cai dentro dela, ou as duas linhas têm data final vazia);
3. origem do produto igual ou uma das duas é `*` — nas abas de pauta, majoração e alíquota, origem vazia em qualquer das duas linhas também conta como coincidente;
4. na aba de pauta, unidade de medida igual ou uma das duas é `**`;
5. CEST igual, ou uma linha com CEST e outra sem (quando o campo existe);
6. exceção do NCM igual, ou uma linha com exceção e outra sem (quando o campo existe).

### Exceção do NCM (`CIU_EX_NCM`)

- Aceita vazio, `**` seguido de espaço, ou um código de exceção existente na `SYD` para o NCM do cabeçalho. `[código]`
- Se alguma linha da aba tem exceção preenchida, as demais também precisam ter: misturar linha com e sem exceção é bloqueado. `[código]`

### Demais regras

- Todos os grids são opcionais: é possível gravar um NCM sem tributo ou um tributo sem valores. `[código]`
- Limite de 9.999.999 linhas por aba. `[código]`
- Na inclusão (e na cópia), a rotina gera novos identificadores para `CIS`, `CIT` e `CIU`. `[código]`
- A rotina não tem versão nem histórico; o controle no tempo é feito pela vigência de cada linha. `[código]`
- Não foi encontrada verificação que impeça excluir um NCM usado em cálculo. `[código]`

## Valores de domínio

| Campo | Código | Significado |
|-------|--------|-------------|
| `CIU_TIPO` | `1` | Margem de Valor Agregado `[código]` |
| `CIU_TIPO` | `2` | Pauta `[código]` |
| `CIU_TIPO` | `3` | Majoração `[código]` |
| `CIU_TIPO` | `4` | Alíquota do Tributo `[código]` |
| `CIT_TIPO` | `1` | Tributo de NCM (esta rotina) `[código]` |
| `CIT_TIPO` | `2` | Tributo de código de serviço ([[fisa160d]]) `[código]` |
| `CIU_UFORI`, `CIU_UFDEST` | `**` | Todas as UFs `[código]` |
| `CIU_ORIGEM` | `*` | Todas as origens de produto `[código]` |
| `CIU_UM` | `**` | Todas as unidades de medida `[código]` |
| `CIU_EX_NCM` | `**` | Aceito sem consulta ao cadastro de NCM `[código]` |

## Relação com a planilha modelo

Aba "Regras por NCM": `[código]` para os campos; a ligação com o nome da coluna é `[inferência]` pela semelhança de nomes.

| Coluna da planilha | Campo | Valores aceitos |
|--------------------|-------|-----------------|
| NCM | `CIS_CODNCM` | NCM existente na `SYD`; um registro por NCM |
| TRIBUTO | `CIT_TRIB` | Um por NCM, sem repetição |
| ALIQUOTA | `CIU_ALIQTR` na aba "Alíquota do Tributo" (`CIU_TIPO` = `4`) | Número |
| MVA | `CIU_MARGEM` na aba de MVA (`CIU_TIPO` = `1`) | Número |
| PAUTA | `CIU_VLPAUT` e `CIU_UM` na aba de pauta (`CIU_TIPO` = `2`) | Valor e unidade de medida |
| MAJORACAO | `CIU_MAJORA` na aba de majoração (`CIU_TIPO` = `3`) | Percentual |
| UF_ORIGEM | `CIU_UFORI` | Sigla da UF ou `**` |
| UF_DESTINO | `CIU_UFDEST` | Sigla da UF ou `**` |
| ORIG_PROD | `CIU_ORIGEM` | Código da origem do produto ou `*` |
| TIPO_MOV | — | Nenhum campo correspondente em `CIS`, `CIT` ou `CIU` |
| SITUAÇÃO | — | Nenhum campo correspondente em `CIS`, `CIT` ou `CIU` |
| DESCRIÇÃO | — | A rotina não grava descrição do NCM |

## Pontos de atenção

- Cada linha da planilha pode virar até quatro linhas na `CIU`, uma por aba, porque alíquota, MVA, pauta e majoração ficam em grids separados. `[código]`
- Uma linha com `**` em UF conflita com qualquer linha de UF específica na mesma vigência: não é possível ter uma regra geral e uma exceção por UF vigentes ao mesmo tempo com a mesma origem de produto, CEST e exceção. `[código]`
- Duas linhas com vigência final vazia e demais chaves coincidentes sempre conflitam: para trocar um valor, é preciso encerrar a vigência da linha anterior. `[código]`
- O cadastro só fornece os números. Para que sejam usados, a regra de alíquota precisa ter origem `08` (Alíquota do NCM) ou `09` (Pauta do NCM), ou a fórmula precisa citar o índice correspondente (ver [[aliquota-ncm-mva-pauta-majoracao]]). `[código]`
- O NCM é a chave do cadastro: não existe um registro por tributo com vários NCM, e sim um registro por NCM com vários tributos. `[código]`

## A validar

- Se `CIT_TRIB` recebe o código do tributo (`F2E_TRIB`) ou o código da regra (`F2B_REGRA`): a consulta do campo está no dicionário.
- Valores aceitos em `CIU_ORIGEM` (provável tabela de origem da mercadoria, dígitos 0 a 8) e formato de `CIU_MARGEM` (percentual ou índice).
- Papel de `CIU_MVAAUX` e `CIU_MJAUX` no cálculo.
- Onde ficam, no ERP, o tipo de movimento e a situação citados na planilha (colunas TIPO_MOV e SITUAÇÃO).
- Como o motor escolhe a linha quando NCM, UF, origem, CEST e exceção combinam com mais de uma linha, e se busca por NCM parcial.
- Ligação dos índices de fórmula `MVA`, `MAJORACAO`, `INDICE_AUXILIAR_MVA` e `INDICE_AUXILIAR_MAJORACAO` com os campos da `CIU`: os nomes constam na lista de índices do fonte de fórmulas, mas a leitura pelo motor não foi vista. Ver [[aliquota-ncm-mva-pauta-majoracao]] e [[fiscompfor]].

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ModelDef (linha ~58)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ViewDef (linha ~234)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: PosVldCIU (linha ~559)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ChkOriDest (linha ~693)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ChkVigIni (linha ~719)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ChkVigFim (linha ~747)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ChkOriPrd (linha ~782)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ChkUndMed (linha ~812)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ChkCEST (linha ~837)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ChkExNcm (linha ~864)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ChkEmptyExNcm (linha ~886)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: vldCIUExNcm (linha ~906)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: VldPosModel (linha ~951)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: VldCod (linha ~1064)

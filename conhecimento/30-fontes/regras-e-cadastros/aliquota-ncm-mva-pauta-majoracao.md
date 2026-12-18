---
titulo: Onde ficam alíquota por NCM, MVA, pauta e majoração
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: C162CBOX (linha ~377)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: ValidModel (linha ~427)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: FSA162Grava (linha ~540)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: Fsa162Form (linha ~751)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: Fsa161Form (linha ~634)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: GetFormval (linha ~2205)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ModelDef (linha ~58)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: PosVldCIU (linha ~559)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: ModelDef (linha ~59)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: FIndicesCalc (linha ~1343)"
tags: [configurador-tributos, aliquota, ncm, mva, pauta, majoracao, ciu, f28, planilha]
---

# Onde ficam alíquota por NCM, MVA, pauta e majoração

## Resumo

A regra de alíquota (`F28`) guarda apenas a alíquota fixa e a origem da alíquota. Alíquota por NCM, MVA, pauta e majoração são valores do cadastro de regras por NCM (`CIS`, `CIT`, `CIU`), separados por tributo, UF de origem e destino, origem do produto e vigência. A regra chega a esses valores por meio de índices de cálculo usados na fórmula (`I:ALIQ_NCM`, `I:PAUTA`, `I:MVA`, `I:MAJORACAO`). A aba "Regras por NCM" da planilha corresponde a esse cadastro; a coluna ALIQUOTA da aba "Jornada Unificada" corresponde à regra de alíquota.

## Como funciona

### Mapa: valor, cadastro e índice

| Valor | Onde o número é cadastrado | Como a regra passa a usá-lo | Índice na fórmula |
|-------|----------------------------|-----------------------------|-------------------|
| Alíquota fixa | `F28_ALIQ` ([[fisa162]]) | `F28_VALORI` = `04` | O próprio número, ou `O:ZERO` `[código]` |
| Alíquota por NCM | `CIU_ALIQTR`, aba "Alíquota do Tributo" (`CIU_TIPO` = `4`) de [[fisa160b]] | `F28_VALORI` = `08` | `I:ALIQ_NCM` `[código]` |
| Pauta | `CIU_VLPAUT` e `CIU_UM`, aba de pauta (`CIU_TIPO` = `2`) | `F28_VALORI` = `09` | `I:PAUTA` `[código]` |
| MVA | `CIU_MARGEM` e `CIU_MVAAUX`, aba de MVA (`CIU_TIPO` = `1`) | Fórmula manual | `I:MVA` e `I:INDICE_AUXILIAR_MVA` (ver nota abaixo) |
| Majoração por NCM | `CIU_MAJORA` e `CIU_MJAUX`, aba de majoração (`CIU_TIPO` = `3`) | Fórmula manual | `I:MAJORACAO` e `I:INDICE_AUXILIAR_MAJORACAO` (ver nota abaixo) |
| Majoração por outra regra | Alíquota de outra regra tributária | `F2B_TRBMAJ` ([[fisa160]]) | `ALQ:` + código da regra, somado à alíquota `[código]` |
| Alíquota por código de serviço | `CIT_ALIQ` e `CIY_ALIQ` ([[fisa160d]]) | Fórmula manual | `I:ALQ_SERVICO` (ver nota abaixo) |
| Tabela progressiva | Faixas de [[fisa160a]] | `F28_VALORI` = `07`; dedução por `F2B_DEDPRO` | `I:ALIQ_TAB_PROGRESSIVA` e `I:DED_TAB_PROGRESSIVA` `[código]` |
| URF | Valores por mês e ano de [[fisa167]] | `F28_VALORI` = `05` | `U:` + código da URF `[código]` |
| Redução de alíquota | `F28_REDALI` e `F28_REDADC` | Automático na regra de alíquota | `I:PERC_REDUCAO_ALIQ` e `I:PERC_REDUCAO_ADC` `[código]` |
| Redução de base | `F27_REDBAS` ([[fisa161]]) | Automático na regra de base | `I:PERC_REDUCAO_BASE` `[código]` |

Nota sobre MVA, majoração por NCM e alíquota de serviço: os nomes dos índices constam na lista de índices de cálculo do fonte de fórmulas ("Margem de Valor Agregado", "Percentual de Majoração de Alíquota", "Índice Auxiliar de MVA", "Índice Auxiliar de Majoração", "Alíquota da operação de Serviço"). `[código]` O prefixo `I:` e a leitura de cada índice estão em `Livros Fiscais/CONFXFIS.prw :: ValOperPri`: `I:MVA` devolve `1 + MVA/100` quando a MVA do item é maior que zero (senão zero); `I:MAJORACAO` e os dois índices auxiliares devolvem o valor dividido por 100 (sem divisão em fórmula de alíquota); `I:PAUTA` e `I:ALIQ_NCM` devolvem o valor como cadastrado; `I:ALQ_SERVICO` usa `CIT_ALIQ` e, se houver alíquota do município (`CIY_ALIQ`) maior que zero, ela substitui. `[código]` Ver [[operandos-de-formula]].

### MVA e majoração não têm opção pronta

- Nenhuma das origens de base (`F27_VALORI` `01` a `11`) nem de alíquota (`F28_VALORI` `01` a `09`) monta fórmula com MVA ou com majoração por NCM. `[código]`
- Para aplicar MVA é preciso escrever a fórmula: na regra de base com origem `11` (Fórmula Manual), na regra de alíquota com origem `06` ou diretamente na fórmula da regra tributária. `[inferência]` — deduzido de as rotinas lidas não citarem os índices `MVA` e `MAJORACAO` e de esses índices estarem disponíveis no construtor de fórmulas pelo filtro "Índices de Cálculo".

### Como o cadastro por NCM é organizado

- Cabeçalho por NCM (`CIS_CODNCM`); abaixo, os tributos (`CIT_TRIB`); abaixo de cada tributo, quatro grades de valores, uma por tipo. `[código]`
- Cada linha de valor tem UF de origem, UF de destino, origem do produto, vigência e, quando existem os campos, CEST e exceção de NCM. `[código]`
- `**` em UF significa todas as UFs; `*` em origem do produto significa todas as origens. `[código]`
- Duas linhas que se sobrepõem na mesma vigência entram em conflito e a gravação é barrada; uma linha geral (`**`) conflita com uma linha de UF específica. `[código]`

### Tipo de alíquota e pauta

- Origem `08` grava `F28_TPALIQ` = `1` (percentual) e origem `09` grava `F28_TPALIQ` = `2` (pauta), sem escolha do usuário. `[código]`
- Com origem `04`, alíquota zero só é aceita com `F28_TPALIQ` = `1`. `[código]`

## O que pode, o que deve e o que não pode

- **Pode:** usar uma única regra de alíquota com origem `08` para todos os NCM de um tributo, deixando o percentual de cada NCM no cadastro por NCM. `[inferência]` — deduzido de a regra guardar só a origem e o cadastro por NCM guardar o tributo e o valor.
- **Pode:** combinar majoração por outra regra (`F2B_TRBMAJ`) com a alíquota principal; a fórmula padrão soma as duas alíquotas. `[código]`
- **Deve:** cadastrar o valor por NCM antes de calcular com regra de origem `08` ou `09`. `[inferência]` — o comportamento do motor sem linha correspondente não foi lido; ver "A validar".
- **Deve:** encerrar a vigência da linha anterior para trocar o valor de um NCM. `[código]`
- **Não pode:** manter, para o mesmo tributo e tipo, uma linha geral e uma exceção por UF vigentes ao mesmo tempo com as demais chaves iguais. `[código]`
- **Não pode:** informar pauta zero em regra de alíquota de origem `04`. `[código]`

## Relação com a planilha modelo

### Aba "Jornada Unificada"

| Conteúdo | Como cadastrar |
|----------|----------------|
| ALIQUOTA com valor fixo | `F28_VALORI` = `04`, `F28_TPALIQ` = `1`, `F28_ALIQ` = valor `[código]` |
| ALIQUOTA "ZERO" | `F28_VALORI` = `04`, `F28_TPALIQ` = `1`, `F28_ALIQ` = 0 `[código]` |
| ALIQUOTA "REGRA NCM" | `F28_VALORI` = `08` e valores na aba "Regras por NCM" `[inferência]` — ligação pelo nome da opção "Alíquota do NCM" |
| REDUCAO ALQ | `F28_REDALI`, de 0 a 100 `[código]` |
| MAJORACAO | `F2B_TRBMAJ` (código de outra regra) ou `CIU_MAJORA` com fórmula usando `I:MAJORACAO` `[inferência]` — a planilha não informa qual dos dois mecanismos representa |

### Aba "Regras por NCM"

| Coluna | Campo | Valores aceitos |
|--------|-------|-----------------|
| NCM | `CIS_CODNCM` | Código de NCM `[código]` |
| TRIBUTO | `CIT_TRIB` | Ver "A validar" de [[fisa160b]] |
| ALIQUOTA | `CIU_ALIQTR` (`CIU_TIPO` = `4`) | Número `[código]` |
| MVA | `CIU_MARGEM` (`CIU_TIPO` = `1`) | Número `[código]` |
| PAUTA | `CIU_VLPAUT` e `CIU_UM` (`CIU_TIPO` = `2`) | Valor e unidade de medida; `**` para todas as unidades `[código]` |
| MAJORACAO | `CIU_MAJORA` (`CIU_TIPO` = `3`) | Percentual `[código]` |
| UF_ORIGEM | `CIU_UFORI` | Sigla da UF ou `**` `[código]` |
| UF_DESTINO | `CIU_UFDEST` | Sigla da UF ou `**` `[código]` |
| ORIG_PROD | `CIU_ORIGEM` | Código de origem do produto ou `*` `[código]` |
| TIPO_MOV, SITUAÇÃO, DESCRIÇÃO | Sem campo correspondente | Ver "A validar" |

Uma linha da planilha com ALIQUOTA, MVA, PAUTA e MAJORACAO preenchidas vira até quatro linhas na `CIU`, uma em cada grade. `[código]`

## A validar

- Colunas TIPO_MOV e SITUAÇÃO da aba "Regras por NCM": o cadastro por NCM não tem campo de tipo de movimento nem de situação. Podem ser colunas de controle da planilha ou informação que precisa ir para perfis.
- Linha da `CIU`: o motor não tem prioridade entre UF específica e `**` nem entre origem específica e `*`; a junção de `CONFXFIS.prw :: QryTribGen` traz toda linha que casar, e é a validação da tela (`PosVldCIU`) que impede duas linhas coincidentes. `[código]` Sem linha, o índice fica zero. `[inferência]` — junção opcional; confirmar em base de teste, assim como o efeito de linhas gravadas fora da tela.
- `CIU_MARGEM` é percentual (o motor aplica `1 + valor/100`). `[código]` O papel prático de `CIU_MVAAUX` e `CIU_MJAUX` nas fórmulas segue sem exemplo.
- Se a majoração da planilha deve ir para `F2B_TRBMAJ` ou para `CIU_MAJORA`.
- De qual município vem a `CIY_ALIQ` usada por `I:ALQ_SERVICO` (a leitura de `CIT_ALIQ`/`CIY_ALIQ` foi confirmada em `QryTribGen` e `ValOperPri`; o comentário do fonte fala em município de execução).

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: C162CBOX (linha ~377)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: ValidModel (linha ~427)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: FSA162Grava (linha ~540)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: Fsa162Form (linha ~751)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: Fsa161Form (linha ~634)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: GetFormval (linha ~2205)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: ModelDef (linha ~58)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: PosVldCIU (linha ~559)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: ModelDef (linha ~59)
- Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: FIndicesCalc (linha ~1343)

---
titulo: FISA161 — Regra de Base de Cálculo (F27)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: MenuDef (linha ~55)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: ModelDef (linha ~78)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: FSA161VORI (linha ~332)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: ValidModel (linha ~382)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: VldCod (linha ~456)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: FSA161Grava (linha ~497)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: GravaF27 (linha ~583)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: Fsa161Form (linha ~634)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: RetOperOri (linha ~755)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: AddOperComb (linha ~797)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: Fsa161AFor (linha ~851)"
tags: [configurador-tributos, fisa161, base-de-calculo, f27, formula]
---

# FISA161 — Regra de Base de Cálculo (F27)

## Para que serve

- Cadastra a regra que define de onde sai a base de cálculo do tributo, o que soma ou subtrai dela e se há redução. `[código]`
- Grava a regra na `F27` e a fórmula correspondente na `CIN` (tipo `1`, prefixo `B:`). `[código]`
- A regra é usada pela regra tributária nos campos `F2B_RBASE` e `F2B_RBASES` (ver [[fisa160]]). `[código]`

## Como acessar

- [[fisa170]] → Regras Fiscais → Regras de Cálculo → "Regra de Base de Cálculo" (nó 041), que chama `FISA161()`. `[código]`
- O browse mostra só as versões ativas (`F27_ALTERA == '2'`). `[código]`
- Menu: Visualizar, Incluir, Alterar, Excluir, Copiar e "Histórico de Alterações". `[código]`

## Tabelas e campos

### `F27` — regra de base de cálculo

| Campo | Significado | Observação |
|-------|-------------|------------|
| `F27_CODIGO` | Código da regra | Só editável na inclusão `[código]` |
| `F27_DESC` | Descrição | `[código]` |
| `F27_VALORI` | Valor de origem da base | Ver domínio `[código]` |
| `F27_DESCON` | Tratamento do desconto | Soma, subtrai ou sem ação `[código]` |
| `F27_FRETE` | Tratamento do frete | Idem `[código]` |
| `F27_SEGURO` | Tratamento do seguro | Idem `[código]` |
| `F27_DESPE` | Tratamento das despesas | Idem `[código]` |
| `F27_ICMDES` | Tratamento do ICMS desonerado | Idem `[código]` |
| `F27_ICMRET` | Tratamento do ICMS retido | Idem `[código]` |
| `F27_REDBAS` | Percentual de redução de base | Não aceita valor negativo `[código]` |
| `F27_TPRED` | Tipo de redução | Só habilita com redução maior que zero e origem diferente de `11` `[código]` |
| `F27_UM`, `F27_UMDESC` | Unidade de medida | Só habilita com origem `02` ou `11` `[código]` |
| `F27_ID` | Identificador único | Chave usada pela `CIN` e pela `F2D` `[código]` |
| `F27_ALTERA`, `F27_DTALT`, `F27_HRALT` | Controle de versão | `2` ativa, `1` histórica `[código]` |
| `F27_CHVMD5` | Hash da regra | Só se o campo existir `[código]` |

### `CIN` — fórmula da base

- Um registro por versão da regra, com `CIN_TREGRA` = `1`, `CIN_IREGRA` = `F27_ID` e código `B:` + `F27_CODIGO`. `[código]`

## Regras e validações

### Código (`VldCod`)

- Bloqueia código que já exista como versão ativa: "Código já cadastrado!". `[código]`
- Não aceita `*`, `/`, `-`, `+`, `(`, `)` nem espaço no meio do código. `[código]`

### Montagem automática da fórmula (`Fsa161Form`)

Com origem de `01` a `10`, a fórmula é remontada a cada mudança de campo, nesta ordem: `[código]`

1. operando de origem, com prefixo `O:` (por exemplo `O:VAL_MERCADORIA`);
2. se `F27_TPRED` = `1`, a origem é multiplicada por `I:PERC_REDUCAO_BASE` antes das adições e deduções;
3. cada campo de adição ou dedução com valor `2` entra subtraindo e com valor `3` entra somando o operando correspondente (`O:DESCONTO`, `O:FRETE`, `O:SEGURO`, `O:DESPESAS`, `O:ICMS_DESONERADO`, `O:ICMS_RETIDO`);
4. se `F27_TPRED` = `2`, o conjunto todo é multiplicado por `I:PERC_REDUCAO_BASE` depois das adições e deduções.

Com origem `11` (Fórmula Manual), os campos de adição e dedução ficam desabilitados e a fórmula é digitada no construtor. O botão de edição de fórmula muda a origem para `11` e devolve os campos de adição e dedução ao valor inicial. `[código]`

### Ao gravar (`ValidModel`)

- Origem diferente de `11` com `F27_REDBAS` maior que zero exige `F27_TPRED`: "Por favor, informe o Tipo de Redução." `[código]`
- Origem `11` com `F27_REDBAS` maior que zero e fórmula sem o operando `PERC_REDUCAO_BASE`: a rotina zera o percentual sozinha, sem avisar. `[código]`
- Origem `11` com `F27_REDBAS` zero e fórmula contendo `PERC_REDUCAO_BASE`: bloqueia com "Por favor, informe percentual de redução". `[código]`
- A sintaxe da fórmula é verificada; erro bloqueia a gravação. `[código]`

### Versão (`FSA161Grava`)

- Toda alteração gera nova versão: o registro atual vira histórico (`F27_ALTERA` = `1`, com data e hora) e um novo registro é incluído com novo `F27_ID`. Não há exceção para alteração só de descrição. `[código]`

### Exclusão

- Bloqueada quando o `F27_ID` já consta na `F2D` (tributos calculados em documento): "Esta regra já foi utilizada na gravação dos tributos genéricos e não poderá ser excluída!". `[código]`
- A verificação olha só o ID da versão posicionada. `[código]`

## Valores de domínio

### `F27_VALORI` — origem da base

| Código | Opção | Operando na fórmula |
|--------|-------|---------------------|
| `01` | Valor da Mercadoria | `O:VAL_MERCADORIA` |
| `02` | Quantidade | `O:QUANTIDADE` |
| `03` | Valor Contábil | `O:VAL_CONTABIL` |
| `04` | Valor do Crédito Presumido | `O:VAL_CRED_PRESU` |
| `05` | Base de ICMS | `O:BASE_ICMS` |
| `06` | Base Original do ICMS | `O:BASE_ORIG_ICMS` |
| `07` | Valor do ICMS | `O:VAL_ICMS` |
| `08` | Valor do Frete | `O:FRETE` |
| `09` | Valor da Duplicata | `O:VAL_DUPLICATA` |
| `10` | Valor total do Item | `O:TOTAL_ITEM` |
| `11` | Fórmula Manual | (digitada) |

Lista e operandos definidos em `FSA161VORI` e `RetOperOri`. A opção `11` só existe quando o ambiente tem a tabela `CIN`. `[código]`

### Campos de adição e dedução (`F27_DESCON`, `F27_FRETE`, `F27_SEGURO`, `F27_DESPE`, `F27_ICMDES`, `F27_ICMRET`)

| Código | Efeito na fórmula |
|--------|-------------------|
| `2` | Subtrai o operando `[código]` |
| `3` | Soma o operando `[código]` |
| outro valor | Não entra na fórmula `[código]` |

### `F27_TPRED` — tipo de redução

| Código | Efeito |
|--------|--------|
| `1` | Reduz antes das adições e deduções `[código]` |
| `2` | Reduz depois das adições e deduções `[código]` |

## Relação com a planilha modelo

| Coluna da planilha | Campo | Valores aceitos |
|--------------------|-------|-----------------|
| BASE DE CALCULO | `F27_VALORI` e campos de adição e dedução | Códigos `01` a `11`; `2` subtrai, `3` soma `[código]` |
| REDUCAO BC | `F27_REDBAS` e `F27_TPRED` | Percentual maior ou igual a zero; tipo `1` ou `2` `[código]` |
| Fórmula da memória de cálculo (parte da base) | `CIN_FORMUL` da `CIN` tipo `1` | Texto da fórmula `[código]` |

## Pontos de atenção

- Alterar uma regra de base troca o `F27_ID`. Os documentos já calculados continuam apontando para o ID antigo. `[inferência]` — deduzido de a exclusão consultar a `F2D` pelo ID.
- Como a exclusão só verifica o ID da versão ativa, uma regra cuja versão atual nunca foi usada pode ser excluída mesmo que versões antigas tenham sido usadas. `[inferência]` — deduzido de o teste usar apenas `F27->F27_ID` do registro posicionado.
- O fonte desta rotina não diz se `F27_REDBAS` é o percentual que se retira da base ou o percentual que permanece: a fórmula apenas multiplica a base pelo índice `I:PERC_REDUCAO_BASE`. `[código]`

## A validar

- Rótulos do combo dos campos de adição e dedução e o significado do valor `1` (o fonte só trata `2` e `3`).
- Rótulos do combo de `F27_TPRED` no dicionário.
- Como o motor converte `F27_REDBAS` no índice `PERC_REDUCAO_BASE` (por exemplo, se 30 significa reduzir 30% ou manter 30%). Ver [[fiscompfor]].
- Obrigatoriedade dos campos (dicionário).
- Papel de `F27_UM` no cálculo por quantidade.

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: MenuDef (linha ~55)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: ModelDef (linha ~78)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: FSA161VORI (linha ~332)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: ValidModel (linha ~382)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: VldCod (linha ~456)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: FSA161Grava (linha ~497)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: GravaF27 (linha ~583)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: Fsa161Form (linha ~634)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: RetOperOri (linha ~755)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: AddOperComb (linha ~797)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: Fsa161AFor (linha ~851)

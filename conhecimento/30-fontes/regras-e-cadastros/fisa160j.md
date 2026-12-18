---
titulo: FISA160J — Regra de Escrituração (CJ2)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: ModelDef (linha ~84)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: ViewDef (linha ~230)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: VldCod (linha ~741)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: VldCST (linha ~783)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: FSA160JGrv (linha ~821)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: GravaCJ2 (linha ~940)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: RemCJ2Hist (linha ~1097)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: x160JTotDp (linha ~1314)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: F160JVIG (linha ~1423)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: FSA160JINC (linha ~1469)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: VldIndOp (linha ~1501)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: FSA160JCCTExiste (linha ~1571)"
tags: [configurador-tributos, fisa160j, escrituracao, cj2, cst, cclasstrib, incidencia]
---

# FISA160J — Regra de Escrituração (CJ2)

## Para que serve

- Cadastra como o tributo é escriturado: incidência (tributado, isento, outros), efeito no total da nota e da duplicata, percentual de diferimento, CST ou cClassTrib, dados de devolução e indicador de operação. `[código]`
- Grava a regra na `CJ2` e, quando existem as tabelas `CK2` e `CK3`, os dados adicionais na `CK3`. `[código]`
- A regra é usada pela regra tributária no campo `F2B_CODESC` (ver [[fisa160]]). `[código]`

## Como acessar

- [[fisa170]] → Regras Fiscais → Regras de Cálculo → "Regra de Escrituração" (nó 043), que chama `FISA160J()`. O nó só existe quando o ambiente tem a tabela `CIN` e a função `FisExecNPI`. `[código]`
- O browse mostra só as versões ativas (`CJ2_ALTERA == '2'`). `[código]`
- O menu inclui "Histórico de Alterações" (`FSA160JHist`). `[código]`

## Tabelas e campos

### `CJ2` — regra de escrituração

| Grupo na tela | Campo | Título ou significado | Disponibilidade |
|---------------|-------|-----------------------|-----------------|
| Definição da Regra de Escrituração | `CJ2_CODIGO` | Código da regra | Campo-chave `[código]` |
| Definição da Regra de Escrituração | `CJ2_DESCR` | Descrição | `[código]` |
| Incidência | `CJ2_INCIDE` | Incidência | Ver domínio `[código]` |
| Incidência | `CJ2_STOTNF` | Total da Nota | Ver domínio `[código]` |
| Incidência | `CJ2_PERDIF` | Percentual de Diferimento | `[código]` |
| Incidência | `CJ2_IREDBS` | Incidencia Parcela Reduzida | `[código]` |
| Incidência | `CJ2_INCINT` | Incidência da integração | Só habilita com `CJ2_INCIDE` = `8`; campo da 12.1.2510 `[código]` |
| Incidência | `CJ2_NLIVRO` | Número do livro | Campo da 12.1.2510 `[código]` |
| Código de Classificação Tributária IBS e CBS | `CJ2_CSTCCT` | Código de classificação tributária (cClassTrib) | Campo da 12.1.2510 `[código]` |
| Código de Classificação Tributária IBS e CBS | `CJ2_CCT` | Parte final do código de classificação | Preenchido automaticamente quando vazio `[código]` |
| Código de Classificação Tributária IBS e CBS | `CJ2_CCTVIG` | Vigência Class Trib | Data inicial do registro da `CKB` `[código]` |
| Código de Classificação Tributária IBS e CBS | `CJ2_DESCCT` | Descrição da classificação | `[código]` |
| Código da Situação Tributária | `CJ2_CSTCAB`, `CJ2_DCBCST` | Tabela CST e descrição | Código da `CJ0` ([[fisa160i]]) `[código]` |
| Código da Situação Tributária | `CJ2_CST`, `CJ2_DESCST` | CST e descrição | Deve existir na `CJ1` da tabela informada `[código]` |
| Dados de devolução | `CJ2_CSTDEV`, `CJ2_DCSTDE` | CST de devolução e descrição | Deve existir na `CJ1` da tabela informada `[código]` |
| Dados de devolução | `CJ2_INCDEV` | Incidência na devolução | Campo da 12.1.2510 `[código]` |
| Dados de devolução | `CJ2_INCRBS` | Incidência da parcela reduzida na devolução | Campo da 12.1.2510 `[inferência]` — significado deduzido do nome e do grupo; o título vem do dicionário |
| Dados de devolução | `CJ2_DSTONF` | Efeito no total da nota na devolução | Campo da 12.1.2510 `[inferência]` — idem |
| Indicador de Operação | `CJ2_INDOP` | Indicador de operação | Código da `CI1` ([[taxindop]]); campo da 12.1.2510 `[código]` |
| Mensagens | `CJ2_MSGCOD`, `CJ2_MSGDES` | Grupo de mensagens | Só se o campo existir `[código]` |
| (oculto) | `CJ2_ID` | Identificador único | Chave usada pela `CK3` `[código]` |
| (oculto) | `CJ2_ALTERA`, `CJ2_DTALT`, `CJ2_HRALT` | Controle de versão | `2` ativa, `1` histórica `[código]` |
| (oculto) | `CJ2_CHVMD5` | Hash da regra | Só se o campo existir `[código]` |

"Campo da 12.1.2510" significa que o fonte testa a existência do campo com `fisExtCmp('12.1.2510', ...)` antes de usá-lo. `[código]`

### `CK3` — dados adicionais da escrituração

- Ligada por `CK3_IDCJ2` = `CJ2_ID`. O conteúdo é digitado em memo no formato `CODIGO:VALOR|`; cada código é validado na `CK2` com a chave tipo "1" + código. `[código]`

## Regras e validações

- **Código duplicado:** na inclusão, bloqueia quando já existe versão ativa com o mesmo `CJ2_CODIGO`: "Código da Regra de Escrituração já cadastrada". `[código]`
- **CST ou cClassTrib, nunca os dois:** `CJ2_CSTCAB` só habilita com `CJ2_CSTCCT` vazio, e `CJ2_CSTCCT` só habilita com `CJ2_CSTCAB` vazio. `[código]`
- **CST depende da tabela:** `CJ2_CST` e `CJ2_CSTDEV` só habilitam com `CJ2_CSTCAB` preenchido e `CJ2_CSTCCT` vazio. Informar CST sem tabela gera "Por favor, informe primeiro o código da tabela de CST". `[código]`
- **CST válido:** `CJ2_CST` e `CJ2_CSTDEV` precisam existir na `CJ1` para a tabela informada; caso contrário, "Código de CST inválido". `[código]`
- **Indicador de operação:** `CJ2_INDOP` preenchido precisa existir na `CI1`; caso contrário, "Indicador de Operação inválido". `[código]`
- **Derivação do `CJ2_CCT`:** se `CJ2_CSTCCT` está preenchido, `CJ2_CCT` está vazio e o código tem três ou mais caracteres, a rotina grava em `CJ2_CCT` os três últimos caracteres do código, desde que a combinação exista na `CKB`. `[código]`
- **Vigência do cClassTrib:** ao digitar o código sem usar a consulta, o gatilho busca a data inicial mais recente da `CKB` para aquele código (`F160JVIG`). `[código]`
- **Versão:** toda alteração gera nova versão. O registro atual vira histórico (`CJ2_ALTERA` = `1`, com data e hora) e um novo é incluído com novo `CJ2_ID`. `[código]`
- **Exclusão:** apaga a regra, os dados adicionais e, fisicamente, todo o histórico do mesmo código (`RemCJ2Hist`). Não foi encontrada verificação de uso da regra antes de excluir. `[código]`
- **Sem validação final de modelo:** a rotina não tem pós-validação além das validações de campo. `[código]`

## Valores de domínio

### `CJ2_INCIDE` — incidência

| Código | Opção |
|--------|-------|
| `1` | Tributado |
| `2` | Isento |
| `3` | Outros |
| `4` | Tributado e Isento |
| `5` | Tributado e Outros |
| `6` | Isento e Outros |
| `7` | Tributado, Isento e Outros |
| `8` | Integração |

Lista definida em `FSA160JINC`. `[código]`

### `CJ2_STOTNF` — efeito no total da nota e da duplicata

| Código | Opção |
|--------|-------|
| `1` | Sem Ação |
| `2` | Subtrai somente do total da nota |
| `3` | Subtrai do total da nota e da duplicata |
| `4` | Subtrai somente do total da duplicata |
| `5` | Soma somente no total da nota |
| `6` | Soma no total da nota e da duplicata |
| `7` | Soma somente no total da duplicata |
| `8` | Gross up no total da duplicata |
| `9` | Soma no total e não soma nas despesas acessórias |

Lista definida em `x160JTotDp`. `[código]`

## Relação com a planilha modelo

| Coluna da planilha | Campo | Valores aceitos |
|--------------------|-------|-----------------|
| Código da Escrituração | `CJ2_CODIGO` (referenciado por `F2B_CODESC`) | Código único entre as versões ativas `[código]` |
| Livro/Incidência | `CJ2_INCIDE` | `1` a `8` `[código]` |
| Total NF/Duplicata | `CJ2_STOTNF` | `1` a `9` `[código]` |
| % Diferimento | `CJ2_PERDIF` | Percentual; maior que zero altera a fórmula da regra tributária `[código]` |
| Incidência da Parcela Reduzida | `CJ2_IREDBS` | Campo identificado pelo título da tela `[código]`; valores aceitos não estão no fonte (ver A validar) |
| cClassTrib | `CJ2_CSTCCT` | Código existente na `CKB` ([[taxclassification]]) `[código]` |
| CST | `CJ2_CSTCAB` + `CJ2_CST` | Tabela da `CJ0` e CST da `CJ1` ([[fisa160i]]) `[código]` |
| CST de devolução | `CJ2_CSTDEV` | CST da `CJ1` da mesma tabela `[código]` |
| Incidência na devolução | `CJ2_INCDEV` | Campo do grupo "Dados de devolução" `[código]`; valores aceitos não estão no fonte (ver A validar) |
| Indicador de Operação | `CJ2_INDOP` | Código existente na `CI1` ([[taxindop]]) `[código]` |

## Pontos de atenção

- A planilha modelo cita opções de 1 a 8 para Total NF/Duplicata, mas o fonte da 12.1.2510 tem nove opções: a `9` é "Soma no total e não soma nas despesas acessórias". `[código]`
- A linha precisa escolher entre CST e cClassTrib: a tela não permite preencher os dois grupos na mesma regra. `[código]`
- O percentual de diferimento da escrituração muda a fórmula da regra tributária que a utiliza: a fórmula de valor passa a multiplicar por `I:PERC_DIFERIMENTO` e a regra ganha fórmula de valor diferido. `[código]`
- O código da regra não passa pela validação de caracteres proibidos (`*`, `/`, `-`, `+`, parênteses, espaço) que existe nas outras regras. `[código]`
- Excluir uma regra de escrituração apaga também o histórico dela, sem checar se alguma regra tributária a utiliza. `[código]`

## A validar

- Opções dos combos de `CJ2_IREDBS`, `CJ2_INCDEV`, `CJ2_INCRBS`, `CJ2_DSTONF`, `CJ2_NLIVRO` e `CJ2_INCINT`: estão no dicionário, não no fonte.
- Títulos exatos de `CJ2_INCRBS`, `CJ2_DSTONF` e `CJ2_NLIVRO`.
- Obrigatoriedade dos campos (dicionário).
- Se `CJ2_CODIGO` pode ser editado na alteração: o fonte marca o campo como chave, mas não define a regra de edição como nas outras rotinas.
- Como o motor usa cada opção de `CJ2_INCIDE` e de `CJ2_STOTNF` na gravação dos livros.
- Composição do código de classificação tributária (três primeiros caracteres como CST e três últimos como classificação): deduzida da derivação de `CJ2_CCT`, não confirmada.

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: ModelDef (linha ~84)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: ViewDef (linha ~230)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: VldCod (linha ~741)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: VldCST (linha ~783)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: FSA160JGrv (linha ~821)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: GravaCJ2 (linha ~940)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: RemCJ2Hist (linha ~1097)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: FSA160JHist (linha ~1268)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: x160JTotDp (linha ~1314)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: F160JVIG (linha ~1423)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: FSA160JINC (linha ~1469)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: VldIndOp (linha ~1501)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: FSA160JCCTExiste (linha ~1571)

---
titulo: Gramática, validação e compilação das fórmulas
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisFormula.PRW :: xFisSYard (linha ~96)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisFormula.PRW :: FisChkForm (linha ~313)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: xForCheck (linha ~309)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: xFisSintaxe (linha ~921)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: GravaCIN (linha ~432)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: xFisExecNPI (linha ~3743)"
tags: [configurador-tributos, motor-de-calculo, formula, gramatica, npi, validacao]
---

# Gramática, validação e compilação das fórmulas

## Resumo

Uma fórmula do Configurador é uma expressão com operandos, as quatro operações (`+`, `-`, `*`, `/`), parênteses e as funções `MAIOR` e `MENOR`, escrita com os elementos separados por espaço e gravada na tabela `CIN` (`CIN_FORMUL`). [código]
Ao salvar, a fórmula é validada (caracteres, parênteses, sequência, existência dos operandos e dependência circular) e convertida para notação polonesa inversa (`CIN_FNPI`), que é o que o motor executa com uma pilha. [código]
Cada regra de base, de alíquota e de tributo tem a sua fórmula; a regra de tributo tem ainda fórmulas opcionais de isento e de outros. [código]

## Como funciona

### Elementos

- **Operandos**: letras, dígitos e os caracteres `_`, `:` e `,`. A lista e o significado estão em [[operandos-de-formula]]. [código]
- **Operadores**: `+`, `-`, `*`, `/`. Multiplicação e divisão têm precedência sobre soma e subtração. [código]
- **Parênteses**: `(` e `)`, para agrupar. [código]
- **Constantes**: números, com vírgula como separador decimal. [código]
- **Funções**: `MAIOR` e `MENOR`, seguidas de parêntese com dois operandos. [código]
- Na gravação os elementos ficam separados por espaço (a tela acrescenta cada elemento com um espaço). [código]

### Sequência aceita

A validação de sintaxe percorre os elementos e aceita: [código]

- começar por operando, `(` ou `MAIOR`/`MENOR`;
- depois de operando: operador ou `)` — dois operandos seguidos só como argumentos de `MAIOR`/`MENOR`;
- depois de operador: operando ou `(`;
- depois de `(`: `(`, operando ou `MAIOR`/`MENOR`;
- depois de `)`: operador ou `)`;
- depois de `MAIOR`/`MENOR`: `(`;
- não terminar em operador nem em `(`.

### Validação ao confirmar (ordem)

1. Caracteres e parênteses (`FisChkForm`): mensagens "Caracteres inválidos, por favor verifique:", "Expressão contém fechamento de parenteses indevido..." e "Numero de aberturas de parenteses deve ser igual o de fechamentos.". [código]
2. Conversão para notação polonesa inversa (`xFisSYard`). [código]
3. Retirada do prefixo `ORI:` para conferir o operando base. [código]
4. Existência: cada operando precisa existir na `CIN` em versão vigente (`CIN_ALTERA` = `0`); operadores, números, `MAIOR`/`MENOR` e operandos `T:` são aceitos sem essa busca. [código]
5. Sintaxe (sequência acima). [código]
6. Dependência circular: a fórmula não pode depender, direta ou indiretamente, de si mesma ("Dependência circular em …"); também é bloqueado o operando `T:` que aponte para o ID do próprio tributo. [código]
7. Fórmula vazia é recusada ("Expressão vazia!"), salvo onde o campo é opcional. [código]

O botão de validação mostra o resultado de uma execução de teste e a expressão convertida; nesse teste operandos não numéricos valem zero. [código]

### Gravação (`CIN`)

| Campo | Conteúdo |
|---|---|
| `CIN_ID` | identificador único da versão da fórmula |
| `CIN_CODIGO` | prefixo + código da regra (ex.: `VAL:` + código da regra de tributo) — é o nome do operando |
| `CIN_TREGRA` | tipo do operando (`0` origem, `1` base, `2` alíquota, `4` URF, `6` base do tributo, `7` alíquota do tributo, `8` valor do tributo, `9` índice, `11` isento, `12` outros, `13` diferido) |
| `CIN_REGRA`, `CIN_IREGRA` | código e ID da regra dona da fórmula |
| `CIN_FORMUL` | fórmula como digitada |
| `CIN_FNPI`, `CIN_FNPI_M` | fórmula convertida (o campo memo existe a partir da 12.1.2410) |
| `CIN_ALTERA` | `0` versão vigente; `1` versão antiga |
| `CIN_DESCR`, `CIN_FILTRO`, `CIN_ORITRB` | descrição, filtro usado na tela, origem (`01` própria operação; `02` nota referenciada) |

Todas as linhas: [código]. Os operandos de sistema (`O:` e `I:`) são carregados automaticamente na `CIN`. [código]

### Execução

- O motor separa a fórmula convertida por espaços e usa uma pilha: operando empilha o seu valor; operador desempilha dois valores e empilha o resultado. [código]
- Operando composto (`B:`, `A:`, `BAS:`, `ALQ:`, `VAL:`…) é resolvido executando a fórmula dele, recursivamente. [código]
- Valores já calculados no mesmo ciclo são reaproveitados de um cache em memória. [código]
- O resultado final negativo é substituído por zero. [código]
- Não localizei, no executor do motor, proteção contra divisão por zero. [código]

### Arredondamento

Base e valor são arredondados conforme o campo `F2B_RND` da regra de tributo; a alíquota não é arredondada (ver [[arredondamento-dos-tributos]]). [código]

## O que pode, o que deve e o que não pode

- **Deve**: separar os elementos por espaço e usar apenas operandos existentes; o caminho seguro é montar a fórmula pelos botões da tela. [código]
- **Deve**: usar parênteses para garantir a ordem desejada entre somas e multiplicações. [código]
- **Pode**: referenciar outra regra de base, de alíquota ou de tributo, em qualquer nível, desde que não haja ciclo. [código]
- **Não pode**: usar funções além de `MAIOR`/`MENOR`, condicionais (`SE`), potência, comparação ou texto. [código]
- **Não pode**: começar a fórmula por operador (por exemplo, sinal negativo isolado) nem terminar por operador. [código]
- **Não pode**: usar ponto como separador decimal de constante. [inferência: o conjunto de caracteres aceitos inclui a vírgula e não o ponto]

## Relação com a planilha modelo

- A memória de base da planilha já está no formato da gramática (somas e subtrações entre parênteses); para virar fórmula do sistema falta trocar cada nome pelo operando com prefixo (ver [[operandos-de-formula]]). [inferência: comparação do exemplo descrito com a gramática]
- A coluna "fórmula" `(Base * Alíquota)` é a fórmula de valor da regra de tributo. [inferência]
- Condições do tipo "se consumidor final então soma IPI" não cabem na fórmula: viram regras distintas com perfis distintos. [código]

## A validar

- Forma exata de escrita dos dois argumentos de `MAIOR`/`MENOR` (o comentário do fonte usa `MAIOR(A, B)`; a validação aceita dois operandos consecutivos).
- Comportamento em divisão por zero na execução real.
- Tamanho máximo da fórmula (campo memo a partir da 12.1.2410).

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisFormula.PRW :: FisExecNPI (linha ~6), xFisSYard (linha ~96), PesoOperador (linha ~290), FisChkForm (linha ~313), listOper (linha ~384), operType (linha ~418), isRegTrib (linha ~458).
- Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: xForBtnAct (linha ~142), xForCheck (linha ~309), GravaCIN (linha ~432), xFisTpForm (linha ~526), xFisFDep (linha ~823), xFisSintaxe (linha ~921), FORMCARG (linha ~1123), FsOriTrb (linha ~2004).
- Fonte: Livros Fiscais/CONFXFIS.prw :: xFisExecNPI (linha ~3743), NPIxREF (linha ~4361), MapOperForm (linha ~5564), ExecMaxMin (linha ~7110).

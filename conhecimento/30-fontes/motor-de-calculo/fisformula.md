---
titulo: FisFormula — Verificação, conversão e classificação de fórmulas
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisFormula.PRW :: FisExecNPI (linha ~6)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisFormula.PRW :: xFisSYard (linha ~96)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisFormula.PRW :: FisChkForm (linha ~313)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisFormula.PRW :: operType (linha ~418)"
tags: [configurador-tributos, motor-de-calculo, formula, npi, validacao]
---

# FisFormula — Verificação, conversão e classificação de fórmulas

## Para que serve

Biblioteca de apoio às fórmulas, sem tela: verifica caracteres e parênteses, converte a fórmula digitada para notação polonesa inversa, executa uma fórmula de teste e classifica operandos. É usada pelo componente de fórmulas ([[fiscompfor]]). [código]
A execução real das fórmulas no cálculo do documento **não** está aqui: está no motor (`CONFXFIS.prw`, função `xFisExecNPI`). [código]

## Como acessar

Não tem menu. Funções chamadas por outros fontes: [código]

| Função | Papel |
|---|---|
| `FisChkForm` | verificação de caracteres e parênteses |
| `xFisSYard` | conversão da fórmula digitada para a forma de execução |
| `FisExecNPI` | execução de teste (botão de validação) |
| `listOper` | lista os operandos de uma fórmula (todos, só primários ou só compostos) |
| `operType` | classifica um operando como primário ou composto |
| `isRegTrib` | diz se o operando é de regra de tributo e devolve o código da regra |

## Tabelas e campos

- `CIN`: lida por `operType` para classificar o operando pelo tipo (`CIN_TREGRA`). [código]

## Regras e validações

- **Caracteres aceitos em operandos**: letras, dígitos, `_`, `:` e `,`. Os espaços são retirados antes da verificação. [código]
- **Parênteses**: fechamento sem abertura correspondente e quantidades diferentes de aberturas e fechamentos são erro. [código]
- **Mensagens**: "Expressão contém fechamento de parenteses indevido...", "Caracteres inválidos, por favor verifique:", "Numero de aberturas de parenteses deve ser igual o de fechamentos.". [código]
- **Conversão**: algoritmo de pátio de manobras, com `*` e `/` de peso 2 e `+` e `-` de peso 1; parênteses alteram a ordem. [código]
- **Execução de teste**: separa por espaço, usa pilha, converte cada operando em número (vírgula como decimal) e trata operando não numérico como zero. [código]
- **Classificação**: operando é composto quando o tipo na `CIN` é `1`, `2`, `6`, `7`, `8`, `11`, `12`, `13` ou `14`; nos demais casos é primário. O resultado fica em cache durante a sessão. [código]
- **Operando de tributo**: reconhecido pelos prefixos `BAS:`, `ALQ:`, `VAL:`, `ISE:`, `OUT:`, `DIF:` ou pelo formato `T:<tipo>:<ID>`. [código]

## Valores de domínio

- Operadores: `+`, `-`, `*`, `/`. [código]
- Parâmetro de `listOper`: `0` todos; `1` primários; `2` compostos. [código]

## Relação com a planilha modelo

- Sem relação direta. Define o que é uma fórmula bem formada; a memória de base e a fórmula da planilha precisam respeitar esses limites (ver [[gramatica-de-formulas]]). [inferência: a planilha descreve fórmulas que serão digitadas no componente]

## Pontos de atenção

- O resultado mostrado pelo botão de validação vem de `FisExecNPI` e não do motor: operandos valem zero, então serve só para conferir a estrutura da fórmula. [código]
- O ponto não está entre os caracteres aceitos; constante decimal usa vírgula. [código]

## A validar

- Tratamento de `MAIOR`/`MENOR` na conversão (como os dois argumentos ficam na forma convertida).
- Na execução de teste, o ramo de erro de fórmula malformada está sem tratamento (anotação de pendência no fonte); confirmar o que a tela exibe nesse caso.

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisFormula.PRW :: FisExecNPI (linha ~6), xFisSYard (linha ~96), PesoOperador (linha ~290), FisChkForm (linha ~313), listOper (linha ~384), operType (linha ~418), isRegTrib (linha ~458).
- Fonte: Livros Fiscais/CONFXFIS.prw :: xFisExecNPI (linha ~3743) — executor usado no cálculo real.

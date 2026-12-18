---
titulo: Arredondamento dos tributos do Configurador
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisTgArred (linha ~3458)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: TGAjuArred (linha ~3633)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: CalcABNT (linha ~11702)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: AddTrbGen (linha ~1202)"
  - "Fonte: Livros Fiscais/IMPXFIS.prw (trecho ~6464–6468)"
tags: [configurador-tributos, motor-de-calculo, arredondamento, truncamento, abnt]
---

# Arredondamento dos tributos do Configurador

## Resumo

O arredondamento é definido **por regra de tributo**, no campo `F2B_RND`: `1` arredonda, `2` trunca, `3` arredonda pela regra ABNT; campo vazio equivale a `1`. [código]
Só a **base** e o **valor** do tributo passam por arredondamento; a alíquota é mantida como calculada. [código]
Nas opções `1` e `2` o motor controla a sobra de centavos entre os itens do documento, para o total do tributo fechar. [código]

## Como funciona

- O arredondamento dos tributos genéricos é executado dentro do arredondamento geral do item (`MaItArred`), que chama `FisTgArred`; a quantidade de casas decimais é a mesma do item (duas casas no Brasil, segundo o comentário do fonte). [código]
- Momento: logo depois de cada base e de cada valor calculados pela fórmula, e novamente ao final do cálculo do item. [código]
- **Opção `1` (arredonda)**: o valor é truncado nas casas decimais e a fração restante é acumulada por tributo no documento; quando o acumulado alcança meio centavo, o item recebe um centavo a mais. Num item isolado, o efeito é o arredondamento usual (fração igual ou maior que meio centavo sobe). [código]
- **Opção `2` (trunca)**: o valor é truncado; a fração só é acumulada e devolvida em centavos se o controle de sobra do sistema estiver ligado (`MV_SOBRA`). [código]
- **Opção `3` (ABNT NBR 5891)**: fração menor que meio mantém; maior que meio sobe; exatamente meio sobe se o último dígito mantido for ímpar e mantém se for par. Não há acúmulo de sobra. [código]
- Com o controle de sobra desligado, o acumulado é zerado a cada item. [código]
- `MV_RNDPREC` define a precisão intermediária usada antes do truncamento (padrão 10; valores menores que 3 são tratados como 10). [código]
- Itens excluídos do documento têm a sua fração descontada do acumulado. [código]

Valores de escrituração (isento, outros, diferido) não passam por esta rotina; o fonte da escrituração tem uma anotação de pendência sobre arredondamento dos valores do livro. [código]

## O que pode, o que deve e o que não pode

- **Deve**: conferir o campo de arredondamento da regra quando o valor do tributo diverge em um centavo do XML de referência. [inferência: é o único ponto de configuração de arredondamento por regra localizado]
- **Pode**: usar regra de arredondamento diferente por tributo. [código]
- **Não pode**: configurar casas decimais por regra; a quantidade de casas é a do item. [código]
- **Não pode**: esperar arredondamento da alíquota. [código]

## Relação com a planilha modelo

- A planilha descrita não tem coluna de arredondamento; o padrão do motor para campo vazio é arredondar (`1`). Divergências de centavos contra o XML devem ser tratadas no campo `F2B_RND` da regra. [inferência: ausência de coluna na descrição da planilha; padrão lido no código]

## A validar

- Interação entre o arredondamento da regra e os parâmetros legados de arredondamento por tributo quando o valor é copiado para os campos legados.
- Arredondamento dos valores de isento, outros e diferido gravados em `CJ3`.
- Quantidade de casas decimais efetiva em cada rotina (depende do dicionário do campo de valor).

## Fontes

- Fonte: Livros Fiscais/CONFXFIS.prw :: AddTrbGen (linha ~1202; leitura de `F2B_RND` em ~1253–1256).
- Fonte: Livros Fiscais/CONFXFIS.prw :: FisTgArred (linha ~3458), TGAjuArred (linha ~3633), TgSaveDec (linha ~3720), CalcABNT (linha ~11702).
- Fonte: Livros Fiscais/CONFXFIS.prw :: xFisExecNPI (linha ~3743; chamadas de `MaItArred` em ~3920, ~3952, ~4002).
- Fonte: Livros Fiscais/matxfis.prx :: MaItArred (chamada de `FisTgArred` em ~8241).
- Fonte: Livros Fiscais/IMPXFIS.prw (trecho ~6464–6468) — indicadores de arredondamento das referências `TG_IT_BASE`, `TG_IT_ALIQUOTA` e `TG_IT_VALOR`.

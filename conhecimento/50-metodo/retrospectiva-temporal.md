---
titulo: Retrospectiva temporal — quanto o histórico antecipa
tipo: metodo
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Método da equipe — levantamento do piloto de ICMS (dezembro de 2026)"
  - "Implementação: motor/retrospectiva.py"
tags: [metodo, retrospectiva, validacao]
---

# Retrospectiva temporal — quanto o histórico antecipa

## Resumo

A retrospectiva divide o lote por uma data de corte, usa o que veio antes para sugerir o que veio depois e mede o acerto. Serve para saber onde o histórico basta e onde ele engana. É uma simulação dentro do próprio lote; não substitui a [[validacao-independente]].

## Desenho

1. Escolher a data de corte. O histórico é tudo o que foi emitido antes dela; o teste é o restante. A série fica congelada durante o teste.
2. Para cada chave, olhar os valores distintos do histórico:
   - um único valor: sugerir esse valor;
   - nenhum (chave nova) ou mais de um (histórico ambíguo): não sugerir.
3. Comparar a sugestão com o valor do XML no período de teste.

## Chaves

| Chave | Composição |
| --- | --- |
| A | Movimento, NCM, UF de origem, UF de destino e origem da mercadoria. |
| B | Chave A mais o código do produto. |

## Alvos

| Alvo | Quem entra |
| --- | --- |
| Alíquota | NF-e com `pICMS` positivo, chave completa e NCM diferente de `00000000`. Pressupõe que há incidência: o teste não prevê se o item é tributado. |
| CST | Um recorte de operação por vez (um CFOP, um percurso), só itens com CST. |

## Indicadores

- **Cobertura** = itens com sugestão ÷ itens elegíveis.
- **Concordância** = sugestões iguais ao XML ÷ itens com sugestão.
- Sempre separar: iguais, diferentes, chave nova e histórico ambíguo.
- Sempre recortar pela classe real (por CST, por alíquota). A classe menos frequente é olhada primeiro.

## Como ler

- Concordância alta com cobertura baixa: o método acerta quando fala, mas fala pouco.
- Acrescentar o produto à chave aumenta as sugestões e pode aumentar os erros: o mesmo produto muda de tratamento conforme o participante, a finalidade ou a vigência.
- Poucas ocorrências de uma classe não autorizam liberar aquele cenário, mesmo que todas tenham acertado.
- Adotar o valor mais frequente esconde exatamente os casos que precisam de regra própria.

## Limites

- O teste reproduz repetição do XML. Não estabelece confiança fiscal.
- Foi feito no mesmo lote que orientou o desenvolvimento do método.

## Fontes

- Método consolidado pela equipe, sem dados de cliente. Ver [[estados-da-evidencia]].

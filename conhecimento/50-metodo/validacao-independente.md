---
titulo: Validação independente antes de autorizar o preenchimento
tipo: metodo
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Método da equipe — levantamento do piloto de ICMS (dezembro de 2026)"
tags: [metodo, validacao, homologacao]
---

# Validação independente antes de autorizar o preenchimento

## Resumo

Gerar uma planilha preenchida só é autorizado depois de um teste em que o método não viu a resposta. Reproduzir o lote que orientou o desenvolvimento não prova nada sobre o lote seguinte.

## Os quatro passos

1. **Reservar o gabarito.** Obter o modelo em branco e uma cópia aprovada, com responsável, vigência e exceções. Escolher outra competência. Congelar código, instruções e conjunto de regras antes de abrir o novo lote.
2. **Separar o que pode ser visto.** Para transcrever um valor, usar a tag de origem. Para prever um CST, ocultar o próprio CST e os campos que revelam a resposta, como o benefício derivado. Disponibilizar só os dados que existiriam no momento da decisão.
3. **Comparar por campo e por cenário.** Abrir o gabarito só depois de salvar a proposta. Contar valores, linhas e células erradas, respostas sem fonte, omissões e sugestões indevidas. Separar acertos de abstenções e recortar por CST, movimento e perfil.
4. **Definir o aceite.** Fiscal e gestão acordam amostra, custo do erro e limites por classe. Conflitos críticos bloqueiam. Testar a preservação de fórmulas, listas, zeros à esquerda e células protegidas. Só então autorizar uma cópia para revisão humana.

## Por que a média engana

Uma cobertura global alta pode esconder a falha concentrada numa classe pequena. Se quase todos os itens de um CST raro ficam sem regra compatível, o indicador global continua bonito e o cenário continua errado. Por isso os resultados são sempre recortados por classe, e a classe menos frequente é olhada primeiro.

## O que o teste no próprio lote consegue dizer

- Que a extração e a aritmética são reproduzíveis.
- Quais linhas da planilha têm evidência e quais não têm.
- Onde o histórico é ambíguo.

E o que não consegue: que a regra está correta, que vale para outro período ou que vale para outro cliente.

## Fontes

- Método consolidado pela equipe, sem dados de cliente. Ver [[retrospectiva-temporal]] e [[estados-da-evidencia]].

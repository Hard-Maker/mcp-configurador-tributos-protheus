---
titulo: Estados da evidência — Observado, Sugerido e Pendente Fiscal
tipo: metodo
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Método da equipe — levantamento do piloto de ICMS (dezembro de 2026)"
  - "Prompt de analista fiscal da equipe, ver [[prompt-analista-fiscal]]"
tags: [metodo, evidencia, validacao]
---

# Estados da evidência — Observado, Sugerido e Pendente Fiscal

## Resumo

Todo valor proposto para a planilha carrega um estado. O estado diz quanto se pode confiar nele e o que o assistente deve fazer. Não existe percentual mínimo homologado: concordância com o histórico mede repetição no XML, não confiança fiscal por célula.

## Os três estados

| Estado | Evidência mínima | Conduta do assistente |
| --- | --- | --- |
| Observado | Tag identificada por item, ou célula de um arquivo específico. | Mostrar valor, origem e contexto, sem generalizar. |
| Sugerido | Procedimento validado e compatível com filial, operação, período e perfil. | Justificar a proposta e pedir revisão da aplicação. |
| Pendente Fiscal | Falta confirmação, há conflito, ou o exemplo não permite distinguir hipóteses. | Deixar o valor proposto em branco e fazer uma pergunta específica. |

Eles correspondem às três coisas que o [[prompt-analista-fiscal]] manda separar: informação identificada no XML, interpretação fiscal e ponto que precisa de validação.

## A marca VALIDAR

Quando o XML diverge da regra fiscal que parece aplicável, o cenário do XML é mantido no mapeamento e a observação da linha recebe um texto curto com VALIDAR. Exemplos de redação:

- `NCM: [NCM] | REDUÇÃO DE BC DE [PERCENTUAL] PARA CARGA EFETIVA DE [PERCENTUAL]. [BASE LEGAL/VALIDAR].`
- `XML EMITIDO COM CFOP [CFOP] PARA DESTINATÁRIO NÃO CONTRIBUINTE (indIEDest=9). VALIDAR POSSÍVEL RECLASSIFICAÇÃO PARA CFOP [CFOP CORRETO].`
- `VALIDAR ENQUADRAMENTO E CÁLCULO DO BENEFÍCIO.`

## O que cada proposta registra

Versão do modelo, aba, célula, valor original, valor proposto, estado, referência do item que sustenta, justificativa, pergunta ao Fiscal, responsável e data da decisão.

## Quando o valor fica em branco

- Duas alíquotas para a mesma chave e nenhum critério conhecido que as separe.
- Mesmo produto com mais de um CST e nenhuma condição anterior ao cálculo que explique.
- Benefício informado (`cBenef`) cujo cálculo não fecha com a base legal.
- Chave nova, sem histórico.
- Campo que depende de cadastro interno do ERP que não foi recebido (CFOP de entrada, código interno do produto, perfil de participante).

## Ciclo de uma correção

1. Guardar a sugestão inicial, a condição que faltou e o resultado aprovado.
2. Criar um caso de teste sem identificação do cliente.
3. Repetir os testes anteriores.
4. Decisão sem responsável ou sem vigência não é usada: pedir o complemento.

## Fontes

- Método consolidado pela equipe, sem dados de cliente. Ver também [[validacao-independente]].

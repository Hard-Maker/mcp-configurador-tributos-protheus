---
titulo: Método de análise — do XML à proposta de regra
tipo: metodo
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Método da equipe — levantamento do piloto de ICMS (dezembro de 2026)"
  - "Prompt de analista fiscal da equipe, ver [[prompt-analista-fiscal]]"
tags: [metodo, analise]
---

# Método de análise — do XML à proposta de regra

## Resumo

O XML autorizado é a fonte dos dados do documento. O método lê cada item, separa cenários, compara com o que já está na planilha de mapeamento e devolve uma proposta em que cada valor aponta para o item que o sustenta. O que o XML não resolve vira pergunta ao Fiscal, não suposição.

## Princípios

1. **Começar pela operação e pela filial**, não pelo produto. O mesmo código de produto aparece em cenários tributários distintos.
2. **Preservar o que está no XML**: CFOP, CST ou CSOSN, alíquotas, bases, valores, NCM, `cEnq`, `cBenef`, `indIEDest`, `CRT` e demais tags, exatamente como constam. Ver [[leitura-do-xml]].
3. **Separar sempre três coisas**: informação identificada no XML, interpretação fiscal e ponto que precisa de validação. Ver [[estados-da-evidencia]].
4. **Não inventar** imposto, alíquota, crédito, NCM, CFOP ou regra que não esteja no XML nem seja justificada por legislação conferida.
5. **Divergência entre o XML e a regra fiscal**: manter o cenário do XML no mapeamento e registrar observação curta com VALIDAR.
6. **Agrupar só o que é igual.** Ver [[criterios-de-cenario]].
7. **Frequência não é regra.** O valor mais comum no histórico não decide o enquadramento de um item. Ver [[retrospectiva-temporal]].

## Fluxo de trabalho

| Passo | Ação | Saída verificável |
| --- | --- | --- |
| 1. Delimitar | Identificar cliente, filial, período, sentido, tributo, modelo de documento e release. Confirmar o escopo antes de analisar. | Escopo escrito; dado ausente fica explícito. |
| 2. Consultar | Buscar o método e o significado da coluna no dicionário da planilha. | Fonte, revisão e limite da orientação. |
| 3. Localizar | Comparar registros por documento e item. Distinguir o CFOP do XML do CFOP interno do ERP. | Referência do item, tags e valores. |
| 4. Propor | Separar observações, sugestões e pendências. Mostrar divergências e impacto. | Tabela de campos e perguntas específicas. |
| 5. Decidir | O Fiscal confirma condição, exceção, fundamento e vigência. O analista registra. | Histórico de aprovação e caso de teste. |

## Conferências que o método executa

- [[reconstrucao-de-aliquotas-por-ncm]] — confronta as alíquotas observadas com a aba Regras por NCM.
- [[triagem-da-jornada]] — localiza, para cada linha da Jornada, itens candidatos.
- [[memoria-de-calculo]] — testa hipóteses de base e confere a aritmética do imposto.
- [[retrospectiva-temporal]] — mede quanto o histórico antecipa o período seguinte.
- [[mapa-tributario-por-cenario]] — consolida os cenários de todos os tributos no layout de entrega.

## Como deve soar uma resposta

Pergunta: "Posso usar 18% para todas as entradas desta NCM, de SP para SP, com origem 0?"

Resposta esperada: "A mesma nota traz 4% no item 2 e 18% no item 3, para produtos diferentes do emitente. Mantenho as duas evidências e deixo o percentual da regra em aberto. Qual característica diferencia esses produtos no cadastro interno?"

A resposta mostra a evidência, não generaliza e termina com a pergunta que destrava a decisão.

## Limites

- O método lê os arquivos recebidos. Não consulta a SEFAZ, não confere assinatura digital e não valida o esquema completo.
- Encontrar um item compatível com uma linha da planilha não demonstra que a regra preveria aquele item.
- Uma resposta sobre um cliente não se estende a outros.

## Fontes

- Método consolidado pela equipe no levantamento do piloto de ICMS e no prompt de analista fiscal, sem dados de cliente.

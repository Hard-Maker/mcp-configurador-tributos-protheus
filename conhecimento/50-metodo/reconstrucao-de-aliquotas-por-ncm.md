---
titulo: Reconstrução das alíquotas por NCM
tipo: metodo
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-21
fontes:
  - "Método da equipe — levantamento do piloto de ICMS (dezembro de 2026)"
  - "Implementação: motor/conferir.py"
tags: [metodo, icms, ncm, aliquota]
---

# Reconstrução das alíquotas por NCM

## Resumo

Esta nota trata da conferência de uma aba pronta, só para o ICMS. Como a aba é levantada, com todos os tributos, está em [[levantamento-de-regras-por-ncm]].

A conferência confronta as alíquotas de ICMS observadas nos XMLs com a aba Regras por NCM da planilha. Para cada linha da aba, responde: há item que a sustenta? Para cada combinação observada, responde: ela está na aba? Chave com mais de uma alíquota vira pendência, não média.

## Chave de comparação

`sentido + NCM + UF de origem + UF de destino + origem da mercadoria`, acrescida da **alíquota observada**. A alíquota entra na chave para que dois percentuais na mesma combinação apareçam como duas evidências, e não como erro de uma delas.

Correspondência com a aba: `TIPO_MOV`, `N.C.M`, `UF_ORIGEM`, `UF_DESTINO`, `ORIG_PROD` e `ALIQUOTA`. Ver [[dicionario-regras-por-ncm]].

## Qual alíquota usar

Só o `pICMS` do item. Não substituir por `pICMSST`, `pST` nem `pCredSN`.

| Situação do `pICMS` | Tratamento |
| --- | --- |
| Positivo | Entra na reconstrução. |
| Zero informado | Fica como zero explícito na evidência; não gera linha de alíquota. |
| Tag ausente | Fica ausente. Não se infere alíquota zero. |

Itens com CSOSN são identificados pelo regime antes de qualquer sugestão.

## Recorte

1. Só NF-e de modelo 55. NFC-e não tem UF de destino e é separada por modelo.
2. NCM `00000000` é retirada e listada para revisão de classificação.
3. Entrada de emissão própria com finalidade de devolução (`finNFe` 4) é separada, para rever a finalidade.

Esse recorte é uma hipótese sobre como a aba foi montada. Antes de adotá-lo em outro cliente, confirme com quem fez o mapeamento.

## Resultados possíveis

| Resultado | Significado | Conduta |
| --- | --- | --- |
| Linha com evidência | Há ao menos um item com a mesma chave e a mesma alíquota. | Observado. Guardar itens, documentos e período. |
| Linha sem evidência | Nenhum item no lote. | Não é erro da linha: pode ser outro período. Perguntar. |
| Combinação extra | Observada nos XMLs e fora da aba. | Classificar o contexto (modelo, devolução, NCM zerada, outro) e perguntar o escopo. |
| Conflito de alíquota | Mesma chave com mais de um percentual. | Manter todas as alternativas. Pendente Fiscal: qual característica do produto separa os percentuais? |

## Cuidados

- **Linha sustentada por um único período.** Se a evidência de uma linha está toda num mês, um teste limitado ao mês seguinte a deixa sem suporte. Registrar primeira e última data de cada linha.
- **Linha não é volume.** Contar linhas de configuração, itens e documentos são três medidas diferentes.
- **Ter evidência não é estar aprovada.** A situação da linha na planilha continua sendo a que o Fiscal registrou.

## Fontes

- Método consolidado pela equipe, sem dados de cliente. Ver [[leitura-do-xml]] e [[estados-da-evidencia]].

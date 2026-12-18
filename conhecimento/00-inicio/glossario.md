---
titulo: Glossário
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Método da equipe — vocabulário do levantamento do piloto de ICMS (dezembro de 2026)"
tags: [glossario]
---

# Glossário

Termos usados nas notas e nas conversas do projeto. O enquadramento de cada operação depende de confirmação pelo Fiscal.

## Operação e documento

| Termo | Como interpretar neste projeto |
| --- | --- |
| FISA170 | Rotina do Configurador de Tributos do Protheus. Ver [[fisa170]]. |
| TES | Tipo de Entrada e Saída. Cadastro tradicional que também calcula impostos; por isso é preciso conferir de onde veio o imposto de cada item. |
| NF-e, NFC-e, CT-e, NFS-e | Nota fiscal eletrônica (modelo 55), nota de consumidor (modelo 65), conhecimento de transporte e nota de serviço. |
| CFOP | Código Fiscal de Operações e Prestações. O código usado pelo fornecedor na venda difere do que o destinatário registra na entrada. |
| NCM e `cProd` | A NCM classifica a mercadoria. O `cProd` é o código do produto adotado por quem emitiu a nota. |
| CST e CSOSN | Código de Situação Tributária e Código de Situação da Operação no Simples Nacional. Guardar o regime e os zeros à esquerda. |
| ICMS próprio, ST, DIFAL, FCP | ICMS da operação, substituição tributária, diferencial de alíquotas e fundo de combate à pobreza. São regras distintas. |
| IPI, PIS, COFINS | Tributos federais lidos por item, cada um com CST próprio. |
| IBS, CBS, IS | Tributos da reforma tributária, com CST e `cClassTrib` próprios, independentes do ICMS. |

## Evidência

| Termo | Como interpretar neste projeto |
| --- | --- |
| `vBC`, `pRedBC`, `pICMS`, `vICMS` | Base de cálculo, percentual de redução da base, alíquota e valor do ICMS no item. |
| `cBenef` | Código de benefício fiscal informado no item. A presença do código não comprova o enquadramento. |
| `orig` | Origem da mercadoria (0 a 8). Não confundir com UF de origem. |
| `indIEDest`, `indFinal`, `CRT` | Indicador de inscrição estadual do destinatário, indicador de consumidor final e regime tributário do emitente. |
| `finNFe` | Finalidade da nota: 1 normal, 2 complementar, 3 ajuste, 4 devolução. |
| Tag ausente | Informação que não veio no XML. Não equivale a zero. |
| Observado, Sugerido, Pendente Fiscal | Estados de cada campo proposto. Ver [[estados-da-evidencia]]. |
| VALIDAR | Marca curta, na observação da linha, de ponto que o Fiscal precisa confirmar. |
| Cenário | Combinação de campos de parametrização que gera uma linha no mapa tributário. Ver [[criterios-de-cenario]]. |
| Gabarito | Resultado revisto e aprovado, com responsável e vigência. |
| Abstenção | Caso em que o método deixou de sugerir um valor. |

## Configurador e automação

| Termo | Como interpretar neste projeto |
| --- | --- |
| Regra tributária | Cadastro que liga tributo, base, alíquota, perfis, escrituração e vigência. Ver [[fisa160]]. |
| Perfil | Delimita as operações de uma regra: origem e destino, participante, operação e produto. |
| Candidato | Linha da planilha que passou pelos filtros que puderam ser conferidos com os dados disponíveis. |
| Jornada Unificada | Aba da planilha de mapeamento com uma linha por regra. Ver [[dicionario-jornada-unificada]]. |
| Regras por NCM | Aba da planilha com alíquota por NCM, UFs e origem do produto. Ver [[dicionario-regras-por-ncm]]. |
| MCP | Model Context Protocol: padrão que permite a um assistente descobrir e chamar ferramentas. |
| Skill | Conjunto de instruções e scripts que um assistente carrega para executar uma tarefa. |
| Motor | Scripts Python deste repositório que leem XMLs e planilhas e produzem as evidências. |

## Fontes

- Vocabulário consolidado pela equipe no levantamento do piloto de ICMS, sem dados de cliente.

---
titulo: cClassTrib — importação da tabela e uso na regra de escrituração
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56863390239891 — Como importar a tabela cClassTrib no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863390239891 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56863206728467 — Gravação da tabela CJ3 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863206728467 (atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: artigo 56892177261331 — IBS Municipal no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892177261331 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56893277038355 — CBS/IBS Regular cClasstrib 200022 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893277038355 (atualizado em 2026-12-04, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, reforma-tributaria, cclasstrib, cst, escrituracao, cj3]
---

# cClassTrib — importação da tabela e uso na regra de escrituração

## Pergunta

Como carregar a tabela de classificação tributária (cClassTrib) no Protheus e onde ela é usada?

## Resposta curta

A tabela é baixada do portal da NF-e, salva em CSV e importada no FISA170 em Regras Fiscais > Cadastros > Tabela cClassTrib - IBS/CBS `[FAQ]`. O cClassTrib e o CST de IBS e CBS são informados na regra de escrituração; sem regra de escrituração vinculada à regra de cálculo, a tabela CJ3 não é gravada e o XML fica sem esses dados `[FAQ]`. A escolha do código é decisão da área fiscal `[FAQ]`.

## Detalhes

### Importação (artigo 56863390239891)

1. Atualizar o ambiente e executar o `UPDDISTR` `[FAQ]`.
2. Baixar a tabela no portal nacional da NF-e (Documentos > Diversos) `[FAQ]`.
3. Salvar como "CSV (separado por vírgulas)" `[FAQ]`.
4. No FISA170: Regras Fiscais > Cadastros > Tabela cClassTrib - IBS/CBS, e importar o arquivo `[FAQ]`.
5. Criar as regras de escrituração que usam os códigos `[FAQ]`.

Colunas obrigatórias, com os nomes exatos: "CST-IBS/CBS", "Descrição CST-IBS/CBS", "cClassTrib" e "Descrição cClassTrib" `[FAQ]`. Se faltar alguma, o sistema alerta e não importa `[FAQ]`.

- A tabela oficial sofre atualizações; a importação precisa ser refeita quando ela mudar `[FAQ]`.
- Versão citada: a partir da 12.1.2410 `[FAQ]`.

### Uso

- O cClassTrib fica na regra de escrituração do tributo (IBSEST, IBSMUN, CBSFED) `[FAQ]`.
- A gravação por item é na tabela CJ3, nos campos `CJ3_CST` e `CJ3_CCT`; `CJ3_CCT` só é preenchido para IBS e CBS `[FAQ]`.
- A CJ3 só é gravada quando a regra de cálculo tem regra de escrituração vinculada `[FAQ]`. Ver [[onde-o-calculo-do-configurador-e-gravado]].
- O parâmetro `MV_CSTGXML` lista os CST de IBS e CBS que levam grupos ao XML; conteúdo padrão citado: 000/200/210/220/510/550/830 `[FAQ]`. Ver [[parametros-mv-citados-nos-artigos]].
- A definição do cClassTrib de cada operação cabe ao fiscal da empresa, com apoio do portal da SVRS `[FAQ]`.

### Códigos vistos nos exemplos

| cClassTrib | CST | Situação do exemplo |
|---|---|---|
| 000001 | 000 | Tributação integral `[FAQ]` |
| 200022 | 200 | Venda para a Zona Franca, alíquota reduzida a zero `[FAQ]` |
| 410004 | 410 | Operação isenta de ICMS, CFOP 5915, modo híbrido `[FAQ]` |
| 410999 | 410 | Operação isenta, 100% Configurador `[FAQ]` |
| 410031 | 410 | Devolução em 2026 de nota de 2025 sem IBS e CBS `[FAQ]` |
| 515001 | — | Diferimento parcial `[FAQ]` |

Detalhes de cada um em [[ibs-cbs-exemplos-por-cclasstrib]].

### Para a planilha

- As colunas "cClassTrib" e "CST" das linhas de IBS e CBS pertencem à regra de escrituração; uma regra de cálculo com cClassTrib diferente exige regra de escrituração diferente `[inferência]` — deduzido de o código ficar na CJ2.
- Antes de preencher, conferir se o código existe na tabela importada no ambiente; um artigo pede essa conferência explicitamente para o 410031 `[FAQ]`.

## Quando não se aplica

- O nome do campo de cClassTrib na regra de escrituração (CJ2) não aparece em texto; só o campo de gravação `CJ3_CCT`.
- Os artigos não trazem a tabela completa de cClassTrib nem regra de escolha por CFOP ou NCM.
- O CST do exemplo de diferimento (515001) não está em texto.

## Fontes

- Central de Atendimento TOTVS, artigo 56863390239891 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863390239891 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56863206728467 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863206728467 — atualizado em 2026-12-05, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892177261331 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892177261331 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56893277038355 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893277038355 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigos 56892853818131 (atualizado em 2026-12-04) e 56863198470163 (2026-12-09) — `CJ3_CCT` e conferência do cadastro — acesso em 2026-12-17.

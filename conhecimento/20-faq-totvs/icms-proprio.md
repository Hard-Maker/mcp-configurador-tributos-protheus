---
titulo: Como parametrizar o ICMS próprio (com e sem crédito)
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56892013122835 — Como calcular o ICMS próprio em operações de entrada e saída — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892013122835 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56867227541395 — Como calcular ICMS e não creditar — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867227541395 (atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: artigo 56892031392915 — Documento de entrada com redução de base para consumo — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892031392915 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56520938233875 — Difal EC/87 base dupla com IBS/CBS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520938233875 (atualizado em 2026-10-17, acesso em 2026-12-17)"
  - "FAQ: artigo 56892853818131 — Como calcular o ICMS ST — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892853818131 (atualizado em 2026-12-04, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, icms, parametrizacao]
---

# Como parametrizar o ICMS próprio (com e sem crédito)

## Pergunta

Quais cadastros são necessários para o ICMS próprio ser calculado pelo Configurador em entradas e saídas, e como fazer o imposto ser calculado sem gerar crédito?

## Resposta curta

A sequência é: tributo, perfis de produto e participante (mais operação e origem/destino), regra de base, regra de alíquota, regra de escrituração e, por fim, a Regra de Cálculo - Documentos Fiscais que amarra tudo `[FAQ]`. A alíquota costuma vir da regra por NCM (`I:ALIQ_NCM`) `[FAQ]`. Crédito ou não crédito é decidido pela regra de escrituração (incidência e CST) `[FAQ]`.

## Detalhes

### Ordem de cadastro (artigo 56892013122835)

1. FISA170 > Regras Fiscais > Tributo `[FAQ]`.
2. Regras Fiscais > Perfis: perfil de produto e perfil de participante `[FAQ]`.
3. Regras de Cálculo Documento Fiscal > Regra de Base de Cálculo `[FAQ]`.
4. Regra de Alíquota `[FAQ]`.
5. Regra de Escrituração `[FAQ]`.
6. Regra de Cálculo - Documentos Fiscais `[FAQ]`.
7. Teste: pedido de venda no MATA410 e documento de entrada no MATA103 `[FAQ]`.

Cenário do artigo: `MV_ESTADO` = SP, cliente em MG, fornecedor em SP `[FAQ]`. Na TES, só o CFOP é validado `[FAQ]`.

### Valores usados nos exemplos de ICMS tributado

| Cadastro | Valor nos exemplos |
|---|---|
| Regra de base | `O:VAL_MERCADORIA` `[FAQ]`; variação com acessórios: `O:VAL_MERCADORIA - O:DESCONTO + O:FRETE + O:SEGURO` `[FAQ]`; variação com despesas: `... + O:SEGURO + O:DESPESAS` `[FAQ]` |
| Regra de alíquota | `I:ALIQ_NCM` (alíquota da regra por NCM) `[FAQ]` ou informada manualmente (exemplos: 17%, 18%) `[FAQ]` |
| Regra por NCM | Alíquota por tributo, UF de origem, UF de destino e origem do produto (exemplo: SP para MG, origem 0, 12%) `[FAQ]` |
| Regra de escrituração | Incidência = tributado; CST = 00 `[FAQ]` |
| XML resultante | Grupo ICMS00, `modBC` 3, `vBC` 1000.00, `pICMS` 12.0000, `vICMS` 120.00 `[FAQ]` |

### Calcular e não creditar

- A tomada de crédito depende da configuração tributária; os créditos são tratados no FISA170, com regras de escrituração distintas por incidência e CST (exemplo do artigo: CST 40 isento, CST 41 isento, CST 00 tributado) `[FAQ]`.
- Entrada para consumo com base reduzida: CFOP 1556, TES com `F4_CONSUMO` = sim ou outros; o ICMS é calculado (1.000,00 × 60% = 400,00; × 17% = 68,00) e não gera crédito `[FAQ]`.
- No exemplo de entrada com DIFAL, a escrituração do ICMS usa incidência = outros e CST 90 `[FAQ]`.

### Para a planilha

| Coluna da "Jornada Unificada" | Como os exemplos preenchem |
|---|---|
| Base | Fórmula com operandos `O:` `[FAQ]` |
| Alíquota | "REGRA NCM" corresponde a `I:ALIQ_NCM`; alíquota fixa corresponde a "informada manualmente" `[inferência]` — deduzido da equivalência entre as opções da planilha e os dois modos usados nos artigos |
| Incidência no livro | Tributado, isento ou outros `[FAQ]` |
| CST | 00 na saída tributada; 90, 40 ou 41 conforme o caso `[FAQ]` |

## Quando não se aplica

- O artigo principal de ICMS próprio traz os campos apenas em imagem; os valores da tabela acima vêm dos exemplos de outros artigos (DIFAL, ICMS-ST, FECP).
- O "exemplo representativo" do artigo de não creditamento está só em imagem; o artigo não diz qual combinação de incidência e CST leva o valor para cada coluna do livro.
- Não foi localizado artigo sobre ICMS de contribuinte do Simples Nacional; ver [[simples-nacional-o-que-a-central-diz]].

## Fontes

- Central de Atendimento TOTVS, artigo 56892013122835 — "Como calcular o ICMS próprio em operações de entrada e saída?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892013122835 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56520981901587.
- Central de Atendimento TOTVS, artigo 56867227541395 — "Como calcular ICMS e não creditar?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867227541395 — atualizado em 2026-12-05, acesso em 2026-12-17. Versão anterior: artigo 56520989887763.
- Central de Atendimento TOTVS, artigo 56892031392915 — "Como lançar documento de entradas com redução de base para consumo no fisa170?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892031392915 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigos 56520938233875 (atualizado em 2026-10-17), 56892853818131 (2026-12-04), 56893547750419 (2026-12-04), 57811137807635 (2026-11-22) e 56863648448659 (2026-12-04) — exemplos de base, alíquota e escrituração do ICMS — acesso em 2026-12-17.

---
titulo: Códigos de ajuste (C195/C197), reflexo na apuração e crédito presumido
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56889490250259 — SPED Fiscal - Registros C195 e C197 via Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56889490250259 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56891545929235 — Reflexo sobre o Diferencial de alíquotas calculado pelo Configurador — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891545929235 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56867215265427 — Como configurar o código de reflexo — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867215265427 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56892027871635 — Como configurar o crédito presumido — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892027871635 (atualizado em 2026-12-04, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, sped-fiscal, c195, c197, ajuste-lancamento, credito-presumido]
---

# Códigos de ajuste (C195/C197), reflexo na apuração e crédito presumido

## Pergunta

Como fazer um tributo do Configurador gerar os registros C195 e C197 do SPED Fiscal, refletir na apuração do ICMS e tratar o crédito presumido?

## Resposta curta

Pela pasta "Regra de Ajustes de Lançamento" do FISA170: cadastra-se a mensagem (C195) e a regra de ajuste de lançamento, que liga um código de lançamento da tabela 5.3 a uma regra tributária e define de onde vêm base, alíquota e valor (C197) `[FAQ]`. No documento, o código aparece na aba de lançamentos de apuração e daí segue para a apuração do ICMS e para o SPED `[FAQ]`. O crédito presumido é um tributo próprio, com regra de cálculo própria, ligado a um código de ajuste `[FAQ]`.

## Detalhes

### Pré-requisitos

- Perfis de produto, operação, participante e origem/destino cadastrados, e todas as regras de cálculo dos tributos envolvidos `[FAQ]`.
- Versão citada: a partir da 12.1.2310 `[FAQ]`.

### Regra de ajuste de lançamento (artigo 56889490250259)

| Aba | Campo | Conteúdo |
|---|---|---|
| Lançamento | Tabela de Lançamento | Tabela 5.3 `[FAQ]` |
| Lançamento | Código de Lançamento | Código que deve sair no C197 `[FAQ]` |
| Lançamento | Início da vigência | Data de início do código `[FAQ]` |
| Lançamento | Regra Tributária | Regra de cálculo criada para a necessidade `[FAQ]` |
| Lançamento | Tipo de Mensagem | Período, nota ou item `[FAQ]` |
| Lançamento | Operação | Entrada, saída ou devolução `[FAQ]` |
| Lançamento | UF da operação | Origem ou destino `[FAQ]` |
| Valores | Base, Alíquota, Valor, Valor Outros | Origem de cada valor `[FAQ]` |
| Mensagens | Código Mensagem de Complemento | Mensagem do C195 `[FAQ]` |

Passos: cadastrar a mensagem; cadastrar a regra de ajuste; escriturar o documento; conferir o código na aba "Lançamento de Apuração" do documento; gerar o SPED Fiscal `[FAQ]`.

### Reflexo do diferencial de alíquotas (artigo 56891545929235, SP com fornecedor em MG)

| Código de lançamento | Regra de cálculo usada | Fórmula descrita |
|---|---|---|
| SP10090718 | ICMS (regra 000041) | Valor da mercadoria × 12% `[FAQ]` |
| SP40090207 | CMP3 (regra 000043) | (Valor da mercadoria − ICMS) / 0,82 × 18% `[FAQ]` |

- O tributo CMP3 é um imposto auxiliar, criado só para calcular o valor do diferencial somado ao ICMS, e não tem ID de tributo amarrado `[FAQ]`.
- O resultado aparece na aba de lançamentos de apuração do documento de entrada e na apuração do ICMS `[FAQ]`.

### Código de reflexo com crédito presumido (artigo 56867215265427)

- Exemplo: `MV_ESTADO` = SC; código de lançamento SC10000003; crédito presumido de 9% `[FAQ]`.
- Sequência: configurações no FISA170, cadastro de mensagem, regra de ajuste de lançamento, nota de saída, apuração do ICMS e SPED Fiscal `[FAQ]`.
- Versão citada: a partir da 12.1.2210 `[FAQ]`.

### Crédito presumido (artigo 56892027871635)

- Sequência: tributo, quatro perfis, regra de base, regra de alíquota, regra de escrituração e regra de cálculo `[FAQ]`.
- Memória: mercadoria 1.064,00; IPI 34,58; ICMS sobre 1.098,58 a 18% = 197,74; crédito presumido 1.064,00 × 9% = 95,76 `[FAQ]`.
- O crédito presumido é gravado na SF3 `[FAQ]`.
- Na TES, conferir `F4_AGREGCP` (agrega crédito presumido) = não `[FAQ]`.
- O exemplo de sub-apuração da Central usa justamente um caso de crédito presumido em SC `[FAQ]`. Ver [[apuracao-sub-apuracao-e-contabilizacao]].

### cBenef

- O código de benefício do XML usa a mesma estrutura (cadastro de mensagem e regra de ajuste de lançamento) `[FAQ]`. Ver [[icms-isencao-e-cbenef]] e [[icms-reducao-de-base-de-calculo]].

### Para a planilha

- A aba "Jornada Unificada" não tem coluna para código de ajuste; quando a operação exige C197, reflexo na apuração ou cBenef, é preciso um cadastro complementar (CJ8, CJ9 e CJA) fora das colunas atuais `[inferência]` — deduzido de a regra de ajuste ser cadastro separado da regra de cálculo.
- A coluna "regra de apuração" não foi encontrada em nenhum artigo lido; não confundir com a regra de ajuste de lançamento `[inferência]`.

## Quando não se aplica

- As telas dos três artigos estão em imagem; os nomes técnicos dos campos de CJ9 e CJA não aparecem em texto.
- Só há exemplo com a tabela 5.3; os artigos de cBenef citam a tabela 5.2.
- Foi localizado e não lido: "Reflexo para Diferencial de alíquotas no RJ" (56891586876435), que trata do FECP sobre o DIFAL.
- Não foi localizado artigo sobre crédito presumido de IBS e CBS no Protheus.

## Fontes

- Central de Atendimento TOTVS, artigo 56889490250259 — "SPED FISCAL - Registros C195 e C197 via Configurador de Tributos (FISA170)" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56889490250259 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56891545929235 — "Como configurar o reflexo sobre o Diferencial de alíquotas calculado pelo Configurador de Tributos?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891545929235 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56520972149395.
- Central de Atendimento TOTVS, artigo 56867215265427 — "Como configurar o código de reflexo?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867215265427 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892027871635 — "Como configurar o credito presumido?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892027871635 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56521015273363.

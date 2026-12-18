---
titulo: ICMS-ST — MVA, pauta, FCP-ST e GNRE
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56892853818131 — Como calcular o ICMS ST — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892853818131 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56892022622995 — Como configurar o ICMS ST com FECP ST — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892022622995 (atualizado em 2026-12-06, acesso em 2026-12-17)"
  - "FAQ: artigo 56892072803091 — ICMS ST pauta e FECP ST separados para vendas internas no DF — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892072803091 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56892144995859 — ICMS ST com IPI base dupla Consumidor Final — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892144995859 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56857291983763 — Como gerar GNRE pelo FISA170 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56857291983763 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, icms-st, mva, pauta, fcp, gnre]
---

# ICMS-ST — MVA, pauta, FCP-ST e GNRE

## Pergunta

Como parametrizar o ICMS por substituição tributária no Configurador, com MVA ou pauta, com FCP-ST, e como gerar a GNRE?

## Resposta curta

São duas regras de cálculo para o mesmo item: o ICMS próprio e o ICMS-ST. O NCM sujeito a ST precisa ter o ICMS próprio com CST 10, senão o XML não sai correto `[FAQ]`. A base do ST usa o índice de MVA da regra por NCM (`I:MVA`), a alíquota vem do NCM e a escrituração do ST soma no total da nota e na duplicata `[FAQ]`. FCP-ST é um tributo separado, e o ST recebe uma regra complementar depois que o FCP-ST é criado `[FAQ]`.

## Detalhes

### Exemplo com MVA (artigo 56892853818131)

Cenário: `MV_ESTADO` = SP, cliente em SP (tipo solidário), ICMS 18%, ICMS-ST 18%, MVA 37,93%, perfil de operação com CFOP 5401 `[FAQ]`.

| Cadastro | ICMS próprio | ICMS-ST |
|---|---|---|
| Regra de base | `O:VAL_MERCADORIA − O:DESCONTO + O:FRETE + O:SEGURO` `[FAQ]` | `(O:VAL_MERCADORIA + O:DESPESAS + O:FRETE) × I:MVA` `[FAQ]` |
| Regra de alíquota | `I:ALIQ_NCM` `[FAQ]` | A mesma `[FAQ]` |
| Regra de escrituração | Incidência = tributado; CST 10 `[FAQ]` | Incidência = tributado; CST 10; total NF = soma no total da nota e duplicata `[FAQ]` |
| Perfis | Origem/destino 000002; participante TODOS; operação CFOP 5401; produto específico `[FAQ]` | Os mesmos `[FAQ]` |

Memória: base ST 1.379,30; 1.379,30 × 18% = 248,27; 248,27 − 180,00 = 68,27; total da nota 1.068,27 `[FAQ]`.

XML do exemplo (grupo ICMS10): `modBC` 3, `vBC` 1000.00, `pICMS` 18.0000, `vICMS` 180.00, `modBCST` 4, `pMVAST` 37.9300, `vBCST` 1379.30, `pICMSST` 18.0000, `vICMSST` 68.27 `[FAQ]`.

### ICMS-ST com FCP-ST (artigo 56892022622995)

- Cenário: venda interna em MG, NCM 33059000, CEST 2002200, ICMS 25%, ICMS-ST 25%, FCP-ST 2%, CFOP 5910 `[FAQ]`.
- Regra por NCM com ICMS 25%, ICMS-ST 25% e FCPST 2% `[FAQ]`.
- A MVA é cadastrada na regra por NCM, vinculada ao CEST (CEST 2002200 com MVA 34,55), junto com o FCP-ST `[FAQ]`.
- Perfil de operação específico para o CFOP 5910 `[FAQ]`.
- FCP-ST e ICMS-ST têm regras de cálculo próprias, com os mesmos perfis do ICMS `[FAQ]`.

### ST por pauta com FCP-ST separado (artigo 56892072803091, venda interna no DF)

| Passo | Conta |
|---|---|
| ICMS próprio | 119,52 × 20% = 23,90 `[FAQ]` |
| FCP próprio | 119,52 × 2% = 2,39 `[FAQ]` |
| ICMS-ST pauta | 171,84 × 20% = 34,37; 34,37 − 23,90 = 10,47 `[FAQ]` |
| FCP-ST | 171,84 × 2% = 3,44; 3,44 − 2,39 = 1,05 `[FAQ]` |

- Quatro regras: ICMS, FECP do ICMS (mesma base do ICMS), ICMS-ST pauta (alíquota 20%) e FECP-ST (mesma base do ST pauta, alíquota 2%) `[FAQ]`.
- O valor da pauta fica nas Regras por NCM `[FAQ]`.
- TES do exemplo: calcula ICMS = não; livro fiscal ICMS = não; CFOP 5403; CST 10; agrega valor = sim; agrega solidário = não `[FAQ]`.

### ST com IPI e base dupla para consumidor final (artigo 56892144995859)

- Cenário: SP para RJ, CFOP 6401, CST 10, ICMS 12%, IPI 6,5%, ICMS-ST 20%, FCPST 2% `[FAQ]`.
- Memória: 3.412,18 + IPI 221,79 = 3.633,97; ICMS 436,06; (3.633,97 − 436,06) / 0,78 = 4.099,88; × 22% = 901,97; − 436,06 = 465,91 `[FAQ]`.
- Ordem: regras de IPI, ICMS, ICMSST e FCPST; depois de criar o FCPST, incluir a regra complementar no ICMSST, no detalhamento da fórmula, aba Tributo `[FAQ]`.
- O FCPST do exemplo não tem regra de escrituração `[FAQ]`.
- Versão citada: a partir da 12.1.2310 `[FAQ]`.

### GNRE (artigo 56857291983763)

- Configurar a guia de escrituração e o código de receita e vinculá-los na regra de cálculo do ICMSST `[FAQ]`.
- No pedido de venda, "Gera GNRE = sim" `[FAQ]`.
- Para gerar o título da guia na SE2 é preciso configurar o financeiro `[FAQ]`. Ver [[regra-financeira-vinculo-com-a-regra-fiscal]].

### Para a planilha

| Aba | Coluna | Origem nos exemplos |
|---|---|---|
| Regras por NCM | MVA | Regra por NCM, por CEST `[FAQ]` |
| Regras por NCM | Pauta | Regras por NCM `[FAQ]` |
| Regras por NCM | Alíquota, UF origem, UF destino, origem | Regra por NCM, uma linha por tributo `[FAQ]` |
| Jornada Unificada | Total NF/duplicata | ST soma no total da nota e na duplicata `[FAQ]` |
| Jornada Unificada | CST | 10 no ICMS próprio e no ST `[FAQ]` |

## Quando não se aplica

- No artigo 56892853818131 o texto escreve a base do ST como "1.000,00 × 37,93% = 1.379,30"; o valor só fecha como 1.000,00 × 1,3793, ou seja, `I:MVA` atua como fator de agregação `[inferência]` — deduzido do número.
- No exemplo de GNRE a passagem de 1.000,00 para 1.379,30 com "39,73%" também não fecha; é erro de digitação do artigo.
- As regras de cálculo e as fórmulas finais estão em imagem em todos os artigos.
- Foi localizado e não lido: "Como gerar os tributos da GNRE sem parcelamento" (56857102166547).

## Fontes

- Central de Atendimento TOTVS, artigo 56892853818131 — "Como calcular o ICMS ST?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892853818131 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56520981946899.
- Central de Atendimento TOTVS, artigo 56892022622995 — "Como configurar o ICMS ST com FECP ST no Configurador de Tributos?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892022622995 — atualizado em 2026-12-06, acesso em 2026-12-17. Versão anterior: artigo 56521018573203.
- Central de Atendimento TOTVS, artigo 56892072803091 — "Como configurar o ICMS ST pauta e FECP ST separados para vendas internas no DF?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892072803091 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56520982587539.
- Central de Atendimento TOTVS, artigo 56892144995859 — "Como calcular ICMS ST com IPI base dupla Consumidor Final no Fisa170?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892144995859 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56520951166739.
- Central de Atendimento TOTVS, artigo 56857291983763 — "Como gerar GNRE pelo Fisa170?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56857291983763 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56520980337811.

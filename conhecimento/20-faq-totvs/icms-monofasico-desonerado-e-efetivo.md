---
titulo: ICMS monofásico (CST 61), ICMS desonerado e ICMS efetivo
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56892048023699 — ICMS monofásico no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892048023699 (atualizado em 2026-12-06, acesso em 2026-12-17)"
  - "FAQ: artigo 56892587962899 — ICMS desonerado com base dupla — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892587962899 (atualizado em 2026-12-10, acesso em 2026-12-17)"
  - "FAQ: artigo 56890587771667 — ICMS efetivo no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56890587771667 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56893277038355 — CBS/IBS Regular cClasstrib 200022 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893277038355 (atualizado em 2026-12-04, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, icms, monofasico, desonerado, icms-efetivo]
---

# ICMS monofásico (CST 61), ICMS desonerado e ICMS efetivo

## Pergunta

Como o Configurador trata três casos especiais de ICMS: monofásico de combustíveis, ICMS desonerado e ICMS efetivo?

## Resposta curta

O monofásico usa o ID TOTVS STMONO, que não é ICMS próprio e não cria livro de ICMS sozinho; para escriturar é preciso um segundo tributo de ICMS com alíquota zero `[FAQ]`. O desonerado com base dupla é calculado por fórmula e depende de campos da TES (situação tributária 20 e motivo de desoneração) `[FAQ]`. O ICMS efetivo é configurado com regra por NCM e perfis e grava `FT_BICEFET`, `FT_PICEFET` e `FT_VICEFET` `[FAQ]`.

## Detalhes

### ICMS monofásico (artigo 56892048023699)

| Item | Valor |
|---|---|
| ID TOTVS | STMONO `[FAQ]` |
| Cenário | `MV_ESTADO` = MG; 50 unidades a 4,43 = 221,50 `[FAQ]` |
| TES | Calcula ICMS = não; livro fiscal ICMS = não; CST 61; CFOP 5949 `[FAQ]` |
| Gravação | CD2 `[FAQ]` |

- O STMONO não é ICMS próprio e não cria o livro fiscal automaticamente `[FAQ]`.
- Para ter o livro de ICMS: criar um tributo específico vinculado ao ID 000021, com base igual ao valor da mercadoria, alíquota zero e os mesmos perfis `[FAQ]`.
- Versão citada no artigo: "a partir da release 12.1.27" `[FAQ]`.

### ICMS desonerado com base dupla (artigo 56892587962899, exemplo de GO)

- Fórmula citada: vICMSDeson = Preço da NF × (1 − (alíquota × (1 − percentual de redução))) / (1 − alíquota) − Preço da NF `[FAQ]`.
- Exemplo: 1.000,00, redução de 40%; 600,00 / 0,88 = 681,82; × 12% = 81,82 `[FAQ]`.
- TES: CFOP 5106; situação tributária do ICMS = 20; motivo de desoneração = 9 `[FAQ]`.
- Perfil de operação 000050 `[FAQ]`.

### Desoneração em venda para a Zona Franca (artigo 56893277038355, modo híbrido)

- O ICMS vem da TES: base 907,50 × 7% = 63,53 `[FAQ]`.
- XML: grupo ICMS40, CST 40, `vICMSDeson` 63.53, `motDesICMS` 7, `indDeduzDeson` 1; PIS e COFINS com CST 06 `[FAQ]`.
- IBS e CBS da mesma nota saem com cClassTrib 200022 `[FAQ]`. Ver [[ibs-cbs-exemplos-por-cclasstrib]].

### ICMS efetivo (artigo 56890587771667)

- Cliente com `A1_TIPO` = consumidor final `[FAQ]`.
- Produto com NCM e origem iguais aos usados no Configurador `[FAQ]`.
- Cadastros: regra por NCM e perfis `[FAQ]`.
- Gravação: `FT_BICEFET` (base), `FT_PICEFET` (alíquota) e `FT_VICEFET` (valor) `[FAQ]`.

### Para a planilha

- Operação com CST 61 pede duas linhas na aba "Jornada Unificada": a do STMONO e a do ICMS de alíquota zero, que existe só para gerar o livro `[inferência]` — deduzido da orientação do artigo.
- Desoneração depende de campos da TES que continuam valendo com o Configurador; ver [[campos-da-tes-que-permanecem]] `[inferência]`.

## Quando não se aplica

- O artigo do monofásico traz a conta "50 × 0,95 = 47,28", que não fecha (50 × 0,95 = 47,50); o valor da alíquota específica por unidade deve ser conferido na legislação vigente.
- As regras de base, alíquota e escrituração dos três artigos estão em imagem.
- Foram localizados e não lidos: devolução de STMONO (56867238092819), complemento de STMONO (56867239792659), diesel com CST 15 (56846175848979), gasolina com CST 15 (56521015864211) e crédito com CST 61 (56867291540371).
- O artigo de SUFRAMA (56892065677331) é apenas um índice de links para o TDN.

## Fontes

- Central de Atendimento TOTVS, artigo 56892048023699 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892048023699 — atualizado em 2026-12-06, acesso em 2026-12-17. Versão anterior: artigo 56521015826067.
- Central de Atendimento TOTVS, artigo 56892587962899 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892587962899 — atualizado em 2026-12-10, acesso em 2026-12-17. Versão anterior: artigo 56520963544723.
- Central de Atendimento TOTVS, artigo 56890587771667 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56890587771667 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56520998853011.
- Central de Atendimento TOTVS, artigo 56893277038355 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893277038355 — atualizado em 2026-12-04, acesso em 2026-12-17.

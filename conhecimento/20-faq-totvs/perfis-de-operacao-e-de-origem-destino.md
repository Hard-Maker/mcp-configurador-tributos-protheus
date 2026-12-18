---
titulo: Perfis de operação e de origem/destino — CFOP, tipo de operação, código de serviço e perfis padrão
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56892136462483 — Como garantir o cálculo correto do tributo na nota fiscal — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892136462483 (atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: artigo 56892036843411 — Como calcular IPI no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892036843411 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56857315409299 — Como configurar o cálculo do CBS/IBS no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56857315409299 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56892129961363 — Como calcular o ISS utilizando o Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892129961363 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56863071981971 — Configurador de Tributos (CFGTRIB) na Importação — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863071981971 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, perfil-operacao, perfil-origem-destino, cfop]
---

# Perfis de operação e de origem/destino — CFOP, tipo de operação, código de serviço e perfis padrão

## Pergunta

O que o perfil de operação e o perfil de origem/destino precisam conter para a regra enquadrar, e quais perfis já vêm prontos?

## Resposta curta

O perfil de operação é conferido em três pontos: CFOP (igual ao da TES), tipo de operação (TODOS, se não houver restrição) e código de serviço (igual ao `B1_CODISS` do produto, quando houver) `[FAQ]`. O perfil de origem/destino define as UFs da nota `[FAQ]`. A rotina já traz perfis prontos: 000002 (todas as UFs), 000050 (padrão do sistema) e 000051 (todos os CFOPs) `[FAQ]`.

## Detalhes

### Perfil de operação

- Na primeira vez em que a rotina é aberta, já existe uma lista de perfis de operação; pode-se usar um existente ou criar outro `[FAQ]`.
- O CFOP do perfil precisa ser o mesmo da TES; caso contrário o cálculo não aparece no documento `[FAQ]`.
- Tipo de operação: preencher apenas se for preciso especificar; do contrário, "TODOS" `[FAQ]`. Ele vem da TES Inteligente; ver [[tes-inteligente-e-mesmo-cfop-para-fins-diferentes]].
- Código de serviço: quando o produto tem `B1_CODISS`, o mesmo código deve estar na aba Código de Serviço do perfil de operação, junto com o CFOP da nota `[FAQ]`. Ver [[iss-e-aliquota-por-municipio]].
- Os exemplos criam perfis específicos por CFOP (5910, 5401, 6108, 5915/6915) ou por grupo de CFOPs (perfil 000056 com 2556/2551, de consumo) `[FAQ]`.

### Perfis prontos citados

| Código | Descrição nos artigos | Onde aparece |
|---|---|---|
| 000002 | Perfil de origem/destino com todas as UFs `[FAQ]` | IBS e CBS, ICMS-ST, DIFAL |
| 000050 | Perfil de operação "padrão do sistema" `[FAQ]` | DIFAL base dupla, ICMS desonerado |
| 000051 | Perfil de operação "TODOS OS CFOPS" `[FAQ]` | IBS e CBS, carga automática |
| TPP001 | Perfis de produto e de participante "todos", usados nos exemplos da carga de IBS e CBS `[FAQ]` | IBS e CBS híbrido |

### Perfil de origem/destino

- Define a origem e o destino da nota `[FAQ]`.
- Exemplos combinam um perfil amplo para tributos federais (todas as UFs) com um perfil restrito para ICMS (operações internas, ou "SP para MG") `[FAQ]`.
- Na importação, a UF de origem é "EX (Exterior)" `[FAQ]`.
- A tabela do perfil (F21) guarda código, UF de origem e UF de destino (`F21_CODIGO`, `F21_UFORI`, `F21_UFDEST`), conforme o comando exibido num log de erro reproduzido pela Central `[FAQ]`. Ver [[erros-e-mensagens-conhecidas]].

### Para a planilha

- A coluna "perfil de operação" precisa carregar o CFOP da linha; se a linha vale para qualquer CFOP, o perfil 000051 é a referência usada pela TOTVS `[inferência]` — deduzido dos exemplos.
- A coluna "perfil origem/destino por UF" pode usar o 000002 quando o tributo não varia por UF (federais, IBS e CBS de teste) `[inferência]`.
- Os códigos 000002, 000050 e 000051 devem ser confirmados no ambiente antes do uso, porque os artigos não dizem se são criados por carga em toda instalação `[inferência]`.

## Quando não se aplica

- As telas dos perfis estão quase todas em imagem; os nomes dos campos do perfil de operação (F23, F26, CIO) não aparecem em texto.
- Não foi localizado artigo que explique a regra de desempate quando dois perfis de operação cobrem o mesmo CFOP.

## Fontes

- Central de Atendimento TOTVS, artigos 56892136462483, 56892036843411, 56857315409299, 56892129961363 e 56863071981971 — endereço padrão https://centraldeatendimento.totvs.com/hc/pt-br/articles/NUMERO — atualizados em 2026-12-05, 2026-12-09, 2026-12-09, 2026-12-04 e 2026-12-09, acesso em 2026-12-17.
- Exemplos complementares: artigos 56520999067795, 56892587962899, 56863648448659, 56892805100051, 56892015642387 e 56867249772179, citados nas notas de cada assunto e em [[_indice]].

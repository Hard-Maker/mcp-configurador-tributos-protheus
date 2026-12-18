---
titulo: Importador XML e documento de entrada — quando o Configurador carrega os impostos
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56893953126163 — Importador XML x Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893953126163 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56892013122835 — Como calcular o ICMS próprio em operações de entrada e saída — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892013122835 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56892031392915 — Documento de entrada com redução de base para consumo — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892031392915 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56892029312659 — Diferencial de alíquotas base dupla no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892029312659 (atualizado em 2026-12-04, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, importador-xml, documento-entrada, cfop-entrada, comxcol]
---

# Importador XML e documento de entrada — quando o Configurador carrega os impostos

## Pergunta

Em que momento o Configurador calcula os impostos de um XML de entrada importado, e que papel tem o CFOP de entrada?

## Resposta curta

No monitor do Importador XML (COMXCOL), os impostos do Configurador são carregados quando o CFOP de entrada (`DT_CODCFEN`) é incluído ou alterado, desde que fornecedor e produto se enquadrem nos perfis `[FAQ]`. Informar a TES (`DT_TES`) com `F4_CF` preenchido também dispara a carga `[FAQ]`. Na classificação, os impostos são mantidos enquanto o `D1_CF` não for alterado `[FAQ]`. A regra enquadra pelo CFOP de entrada, não pelo CFOP do XML do fornecedor `[inferência]` — deduzido de o gatilho ser o campo de CFOP de entrada.

## Detalhes

### Comportamento no monitor (artigo 56893953126163)

1. Acesso: Miscelânea > Importador de XML > monitor (rotina COMXCOL) `[FAQ]`.
2. Ao incluir ou alterar o CFOP de entrada (`DT_CODCFEN`), o sistema carrega os impostos se fornecedor e produto se enquadram em regra do Configurador `[FAQ]`.
3. O documento classificado e a pré-nota já saem com os impostos carregados `[FAQ]`.
4. Na classificação da pré-nota, os impostos são mantidos se o `D1_CF` não for alterado `[FAQ]`.
5. Ao informar a TES (`DT_TES`) cuja `F4_CF` esteja preenchida, os impostos também são carregados; digitar o CFOP em seguida recarrega, porque a regra é específica do CFOP `[FAQ]`.

- Exemplo do artigo: regra de ICMS com 50% (valor do exemplo) para os CFOPs 1111 e 2111 `[FAQ]`.
- Pré-requisito: tributos configurados no FISA170 `[FAQ]`.
- Versão citada: "a partir da versão 12" `[FAQ]`.

### Documento de entrada digitado (MATA103)

- O teste de regra de entrada é feito no MATA103 `[FAQ]`.
- Na TES, o CFOP é a única informação validada pelo Configurador; ver [[campos-da-tes-que-permanecem]] `[FAQ]`.
- Exemplos de entrada lidos:

| Operação | CFOP | Tributos no Configurador | Observação |
|---|---|---|---|
| Compra para consumo com redução de base | 1556 | ICMS | Calculado sem crédito; `F4_CONSUMO` = sim ou outros `[FAQ]` |
| Compra interestadual para consumo | 1556 | ICMS e CMP | Diferencial gravado em `F3_ICMSCOM` `[FAQ]` |
| Compra interestadual de importado para consumo | 2556 | ICMS, IPI, CMP e FCPCMP | Perfil de operação com 2556 e 2551 `[FAQ]` |
| Importação | 3xxx | Tributos de integração do SIGAEIC | Ver [[importacao-sigaeic-operandos-de-integracao]] `[FAQ]` |

- Códigos de ajuste do documento de entrada aparecem na aba de lançamentos de apuração `[FAQ]`. Ver [[codigos-de-ajuste-c195-c197-reflexo-e-credito-presumido]].

### Para a ferramenta

- Ao ler um XML de compra, a ferramenta precisa converter o CFOP do emitente (5xxx, 6xxx) no CFOP de entrada (1xxx, 2xxx) antes de procurar a regra, porque o perfil de operação da regra de entrada é cadastrado com o CFOP de entrada `[inferência]` — deduzido dos exemplos (1556, 2556, 1111, 2111) e do gatilho em `DT_CODCFEN`.
- A conversão de CFOP não é descrita em nenhum artigo; é regra a definir no projeto (tabela de/para) `[inferência]`.
- Os valores de imposto do XML do fornecedor não são citados como entrada do cálculo: o Configurador recalcula pela regra. A exceção documentada é a importação, com operandos de integração `[inferência]` — deduzido da comparação entre os dois artigos.

## Quando não se aplica

- As telas do monitor estão em imagem; o artigo não lista quais tributos aparecem em cada pasta do documento.
- Não foi localizado artigo sobre CT-e de entrada, NFS-e tomada ou nota de devolução de cliente pelo Importador XML com o Configurador.
- Leituras indicadas pelo artigo e não feitas: TDN "IX14 - Importador XML x Configurador de Tributos" e "Operandos de Integração" (pageId 932351237).
- As rotinas em que o Configurador atua estão em [[onde-o-configurador-atua-menu-e-rotinas]].

## Fontes

- Central de Atendimento TOTVS, artigo 56893953126163 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893953126163 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892013122835 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892013122835 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892031392915 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892031392915 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892029312659 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892029312659 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56863648448659 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863648448659 — atualizado em 2026-12-04, acesso em 2026-12-17 (leitura parcial).

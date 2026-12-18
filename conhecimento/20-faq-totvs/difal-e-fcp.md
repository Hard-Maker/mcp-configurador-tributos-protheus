---
titulo: DIFAL (saída a não contribuinte e entrada para consumo) e FCP
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56520947326355 — DIFAL EC/87 com FECP no FISA170 base simples — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520947326355 (atualizado em 2026-10-17, acesso em 2026-12-17)"
  - "FAQ: artigo 56520938233875 — Difal EC/87 base dupla no FISA170 com IBS/CBS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520938233875 (atualizado em 2026-10-17, acesso em 2026-12-17)"
  - "FAQ: artigo 56520999067795 — Como calcular o Difal EC/87 com base dupla — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520999067795 (atualizado em 2026-10-17, acesso em 2026-12-17)"
  - "FAQ: artigo 56892029312659 — Diferencial de alíquotas base dupla no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892029312659 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56863648448659 — Diferencial de alíquotas base dupla sem deduzir o ICMS próprio — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863648448659 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56893547750419 — Como calcular FECP nas operações com ICMS no FISA170 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893547750419 (atualizado em 2026-12-04, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, difal, fcp, icms, diferencial-aliquota]
---

# DIFAL (saída a não contribuinte e entrada para consumo) e FCP

## Pergunta

Como parametrizar o diferencial de alíquotas e o fundo de combate à pobreza no Configurador, em base simples e em base dupla?

## Resposta curta

Cada parcela é um tributo com regra própria: `DIFAL` na saída interestadual a consumidor final, `CMP` na entrada para uso e consumo e `FCPCMP` para o FCP do diferencial; o FCP do ICMS próprio também é um tributo à parte `[FAQ]`. As alíquotas ficam na regra por NCM por par de UFs `[FAQ]`. A base dupla é escrita como fórmula na regra de base, dividindo por (1 − alíquota interna) `[FAQ]`. O FCP deve ser criado antes, porque o DIFAL é alterado depois para considerá-lo `[FAQ]`.

## Detalhes

### Saída — base simples com FCP (artigo 56520947326355)

- Cenário: `MV_ESTADO` = PR; cliente no RJ, consumidor final, `A1_CONTRIB` = não; CFOP 5102; CST 00 `[FAQ]`.
- Tributos: ICMS, DIFAL e FCPCMP `[FAQ]`.
- Regra por NCM, PR para RJ, origem 0: ICMS 12%, DIFAL 20%, FCPCMP 2% `[FAQ]`.
- Memória: ICMS 1.000 × 12% = 120,00; DIFAL 1.000 × 22% − 120,00 = 100,00; FCP 1.000 × 2% = 20,00 `[FAQ]`.
- Ordem: criar a regra do FCP e, depois, alterar a do DIFAL `[FAQ]`.
- `MV_PPDIFAL` com 100/0 de 2019 em diante `[FAQ]`.
- Versão citada: a partir da 12.1.2310 `[FAQ]`.

### Saída — base dupla (artigos 56520938233875 e 56520999067795)

Cenário de SP para MG, consumidor final, CFOP 6108 `[FAQ]`.

| Cadastro | Valor |
|---|---|
| Base do DIFAL | `( O:VAL_MERCADORIA - VAL:` regra do ICMS `) / ( 1 - ` alíquota interna de 18% `/100 )` `[FAQ]` |
| Alíquota | `I:ALIQ_NCM` `[FAQ]` |
| Escrituração | Incidência = tributado; CST 00 `[FAQ]` |
| Fórmula do valor (aba Tributado da regra de cálculo) | `( base × alíquota ) − VAL:` valor do ICMS `[FAQ]` |
| Perfil de origem/destino | SP para MG `[FAQ]` |

Memória: 1.000,00 − 120,00 = 880,00; 880,00 / 0,82 = 1.073,17; × 18% = 193,17; − 120,00 = 73,17 `[FAQ]`.

XML (grupo ICMSUFDest): `vBCUFDest` 1073.17, `pICMSUFDest` 18.0000, `pICMSInter` 12.00, `pICMSInterPart` 100, `vICMSUFDest` 73.17, `vICMSUFRemet` 0 `[FAQ]`.

Outro exemplo, de SP para o DF (7% e 20%): base do ICMS 29,90 / 0,80 = 37,38; ICMS 2,62; 37,38 × 20% = 7,48; DIFAL 4,86 `[FAQ]`.

### Entrada — diferencial de alíquota para consumo (artigo 56892029312659)

- Cenário: `MV_ESTADO` = SP; fornecedor em MG; CFOP 1556; TES com material de consumo = sim `[FAQ]`.
- Tributos: ICMS e CMP; regra por NCM de MG para SP, origem 0: ICMS 12%, CMP 18% `[FAQ]`.
- Memória igual à da saída: 880,00 / 0,82 = 1.073,17; × 18% = 193,17 − 120,00 = 73,17 `[FAQ]`.
- Depois de salvar, alterar o detalhamento de cálculo da regra `[FAQ]`.
- O valor é gravado em `F3_ICMSCOM` `[FAQ]`.

### Entrada — base dupla sem deduzir o ICMS próprio (artigo 56863648448659)

- Cenário: `MV_ESTADO` = AL; fornecedor na PB; produto de origem 1; CFOP 2556; TES com calcula ICMS = não e livro fiscal ICMS = não `[FAQ]`.
- Tributos: ICMS, IPI, CMP e FCPCMP; regra por NCM: ICMS 4%, IPI 5,2%, CMP 19%, FCPCMP 1% `[FAQ]`.
- Perfil de operação 000056 com os CFOPs de consumo 2556 e 2551 `[FAQ]`.
- Base do ICMS = mercadoria + frete + IPI; escrituração com incidência = outros e CST 90 `[FAQ]`.
- Base dupla: `(O:VAL_MERCADORIA + O:FRETE + IPI) / (1 - A:000002 / 100)`, em que `A:` referencia uma regra de alíquota `[FAQ]`.
- Memória: 164,41 / 0,80 = 205,51; × 20% = 41,10; − 6,58 = 34,52; FCP 205,51 × 1% = 2,06 `[FAQ]`.

### FCP do ICMS próprio (artigo 56893547750419)

- Cenário: `MV_ESTADO` = RJ, cliente no RJ, CFOP 5102 `[FAQ]`.
- Regra por NCM, RJ para RJ: ICMS 20% e FCP 2% (o artigo grafa o tributo como FECPIC e FECPIP) `[FAQ]`.
- Base do FCP igual à do ICMS; alíquota `I:ALIQ_NCM`; escrituração igual à do ICMS; perfis iguais `[FAQ]`.
- O exemplo vale para qualquer estado, ajustando a alíquota `[FAQ]`.

### Para a planilha

- DIFAL de saída, diferencial de entrada e FCP são linhas distintas da aba "Jornada Unificada" (um tributo por linha), todas com os mesmos perfis do ICMS da operação `[inferência]` — deduzido de cada parcela ter regra de cálculo própria.
- Na aba "Regras por NCM", cada tributo tem sua linha por par de UFs e origem do produto; a alíquota do DIFAL é a diferença (20%) na base simples e a interna cheia (18%) na base dupla `[FAQ]`.

## Quando não se aplica

- Os artigos 56520999067795 e 56863648448659 foram lidos parcialmente (o corpo excede o limite de leitura); as etapas finais não foram vistas.
- Os três artigos de 2026-10-17 não têm republicação identificada; os valores de `MV_PPDIFAL` vão só até 2024 ou 2025.
- Foram localizados e não lidos: DIFAL com redução de base pelo Convênio 52/91 (56865043510163 e 56892255733139), DIFAL de entrada base dupla para o RJ (56891592752531) e DIFAL base dupla consumidor final para o RJ (58204078254739).

## Fontes

- Central de Atendimento TOTVS, artigo 56520947326355 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520947326355 — atualizado em 2026-10-17, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56520938233875 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520938233875 — atualizado em 2026-10-17, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56520999067795 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520999067795 — atualizado em 2026-10-17, acesso em 2026-12-17 (leitura parcial).
- Central de Atendimento TOTVS, artigo 56892029312659 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892029312659 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56521003060115.
- Central de Atendimento TOTVS, artigo 56863648448659 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863648448659 — atualizado em 2026-12-04, acesso em 2026-12-17 (leitura parcial). Versão anterior: artigo 56520979653779.
- Central de Atendimento TOTVS, artigo 56893547750419 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893547750419 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56520992493331.

---
titulo: ID TOTVS, cadastro de tributos e siglas usadas nos artigos
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56867239800339 — Como cadastrar ID Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867239800339 (atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: artigo 56521002658451 — Como excluir um cadastro de tributo padrão — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56521002658451 (atualizado em 2026-10-17, acesso em 2026-12-17)"
  - "FAQ: artigo 56867698620179 — Impostos do Configurador não integrados no TAF — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867698620179 (atualizado em 2026-11-23, acesso em 2026-12-17)"
  - "FAQ: artigo 56892559419795 — PISRET e COFRET é o mesmo que PIS e COFINS na regra financeira — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892559419795 (atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: artigo 56863071981971 — Configurador de Tributos (CFGTRIB) na Importação — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863071981971 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, id-totvs, idtrib, tributo, f2c, f2e]
---

# ID TOTVS, cadastro de tributos e siglas usadas nos artigos

## Pergunta

O que é o ID TOTVS do tributo, quando ele precisa ser informado e que códigos de tributo os artigos usam?

## Resposta curta

O ID TOTVS é um código fixo, gerado pela TOTVS, que faz o "de/para" entre um tributo genérico (com código livre do usuário) e um tributo real conhecido `[FAQ]`. Só precisa ser preenchido quando o valor do tributo tem de aparecer em obrigação acessória, como o SPED Fiscal; sem ele o tributo também não é enviado ao TAF `[FAQ]`. A tabela de IDs (F2C) não aceita manutenção `[FAQ]`.

## Detalhes

### Regras do cadastro

- Não é possível dar manutenção na tabela F2C (Tributos De/Para); os IDs são únicos da TOTVS `[FAQ]`.
- É permitido incluir novos tributos, com ou sem ID TOTVS `[FAQ]`.
- O campo fica na seção "Identificador - ID TOTVS", campo "Id. Tributo" `[FAQ]`.
- Novos IDs são divulgados pela TOTVS em comunicados e documentação `[FAQ]`.
- Tributos padrão, criados automaticamente (o exemplo é o IRF), não podem ser excluídos em definitivo: a exclusão só os oculta, e eles voltam ao reabrir a rotina `[FAQ]`.

### Efeitos do ID TOTVS

- Tributo com ID TOTVS padrão é reconhecido como imposto do legado nas rotinas fiscais `[FAQ]`.
- Integração com o TAF: o Extrator Fiscal só leva o tributo se ele estiver vinculado ao ID TOTVS `[FAQ]`.
- Na Regra de Cálculo - Documentos Fiscais de retenção de PIS e COFINS, o campo Tributo (`F2B_TRIB`) deve ser `PISRET` ou `COFRET`, que estão vinculados ao ID TOTVS `[FAQ]`.
- Na regra financeira a lógica é outra: a retenção só é reconhecida com as siglas exatas `PIS` e `COF`; qualquer outra sigla é tratada como tributo novo `[FAQ]`. Ver [[retencoes-na-nota-pcc-inss-irrf]].

### IDs e siglas que aparecem nos artigos

| Sigla usada | ID TOTVS citado | Contexto |
|---|---|---|
| `IBSEST` | 000060 | IBS estadual `[FAQ]` |
| `IBSMUN` | 000061 | IBS municipal `[FAQ]` |
| `CBSFED` | 000062 | CBS federal `[FAQ]` |
| `EICICM` | 000021 | ICMS na importação `[FAQ]` |
| `EICIPI` | 000022 | IPI na importação `[FAQ]` |
| `EICPIS` | 000015 | PIS na importação `[FAQ]` |
| `EICCOF` | 000016 | COFINS na importação `[FAQ]` |

- O artigo de importação diz que os códigos de tributo (`EIC...`) são sugestões; o ID é o que identifica o tributo real `[FAQ]`.
- O artigo de ICMS monofásico manda criar um tributo específico vinculado ao "ID000021" para gerar o livro de ICMS `[FAQ]`.
- Outras siglas usadas nos exemplos, sem ID informado em texto: `ICMS`, `ICMSST`, `DIFAL`, `CMP`, `FCPCMP`, `FCPST`, `FECPIC`, `IPI`, `PIS`, `COF`, `PISRET`, `COFRET`, `STMONO`, `CBSREG`, `IBSERG`, `IBSMRG` `[FAQ]`.

### Para a planilha

- A coluna "tributo" da aba "Jornada Unificada" deve usar o código do tributo cadastrado no ambiente; como o código é livre, a ferramenta precisa resolver a sigla pelo ID TOTVS, e não pelo nome `[inferência]` — deduzido de os artigos tratarem as siglas como sugestões e o ID como identificador fixo.

## Quando não se aplica

- Os artigos lidos não trazem a tabela completa de IDs TOTVS; ela precisa vir do fonte ou do TDN.
- Não foi localizado artigo que cite ID ou sigla do Imposto Seletivo (IS).

## Fontes

- Central de Atendimento TOTVS, artigo 56867239800339 — "Como cadastrar ID Tributos?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867239800339 — atualizado em 2026-12-05, acesso em 2026-12-17. Versão anterior: artigo 56520980657427.
- Central de Atendimento TOTVS, artigo 56521002658451 — "Como excluir um cadastro de tributo padrão no Configurador de Tributos?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56521002658451 — atualizado em 2026-10-17, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56867698620179 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867698620179 — atualizado em 2026-11-23, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892559419795 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892559419795 — atualizado em 2026-12-05, acesso em 2026-12-17. Versão anterior: artigo 56521404435347.
- Central de Atendimento TOTVS, artigo 56863071981971 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863071981971 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Artigo 56892048023699 (ICMS monofásico), citado em [[icms-monofasico-desonerado-e-efetivo]].

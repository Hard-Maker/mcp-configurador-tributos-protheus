---
titulo: Cadastro de tributos, tributo genérico e ID TOTVS
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Perguntas e Respostas - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Perguntas+e+Respostas+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Glossário - Nomenclaturas utilizadas no Configurador de Tributos e Classificação Tributária by Systax — https://tdn.totvs.com/pages/releaseview.action?pageId=893426939 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Operandos de Integração — https://tdn.totvs.com/pages/releaseview.action?pageId=932351237 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Configurador de Tributos - Regras Financeiras — https://tdn.totvs.com/display/public/PROT/Configurador+de+Tributos+-+Regras+Financeiras (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculos no Configurador de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=676039354 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, tributo, id-totvs, tributo-generico, legado]
---

# Cadastro de tributos, tributo genérico e ID TOTVS

## Resumo

Todo tributo calculado pelo Configurador precisa existir no Cadastro de Tributo (tabela `F2E`). O ponto central é o ID TOTVS: um tributo com ID TOTVS é reconhecido como tributo "conhecido" (legado) e escriturado nos campos já existentes de `SF3`/`SFT`; um tributo sem ID TOTVS é um "tributo genérico" e fica só no livro próprio do Configurador (`CJ3`). Essa diferença decide onde o valor aparece nos livros, nas obrigações acessórias e nos documentos eletrônicos.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Campos do cadastro de tributo

| Campo | Significado | Valores |
|---|---|---|
| Tributo | Nome ou sigla que identifica o tributo `[TDN]` | Livre |
| Esfera | Esfera tributária `[TDN]` | Federal, Estadual, Municipal `[TDN]` |
| Espécie | Tipo de tributo `[TDN]` | Imposto, Contribuição, Fundo, Taxa `[TDN]` |
| ID TOTVS | Código de numeração fixa, gerado automaticamente pelo Protheus, que faz o "De/Para" entre o tributo genérico de código livre e um tributo real conhecido `[TDN]` | Lista fechada da TOTVS (tabela `F2C`) `[TDN]` |

- A Esfera só precisa ser preenchida quando o valor do tributo genérico tem de ser demonstrado em alguma obrigação acessória, como o SPED Fiscal (informação de página referente à 12.1.2310). `[TDN]`
- O cadastro de tributo vem com uma carga inicial contendo os tributos calculados pelo legado. `[TDN]`

### ID TOTVS e destino da escrituração

- Tributo com ID TOTVS: a escrituração vai para os campos já existentes das tabelas de livro fiscal (`SF3`/`SFT`). `[TDN]`
- Tributo sem ID TOTVS (genérico): a escrituração vai só para o Livro Fiscal do Configurador (`CJ3`) e não aparece em `SF3`/`SFT`. `[TDN]`
- O ID TOTVS é o que permite recuperar o valor do tributo nas obrigações acessórias. `[TDN]`
- O glossário registra que o ID TOTVS se aplica aos tributos legados e também a tributos como o ICMS Monofásico. `[TDN]`

### IDs TOTVS citados nos trechos lidos

| ID | Tributo |
|---|---|
| `000021` | ICMS `[TDN]` |
| `000022` | IPI `[TDN]` |
| `000056` | ICMS-ST `[TDN]` |
| `000063` | IS - Imposto Seletivo `[TDN]` |
| não obtido | IBS Crédito Presumido `[TDN]` |
| não obtido | CBS Crédito Presumido `[TDN]` |
| não obtido | CBS Regular - CBS antes de aplicação dos benefícios `[TDN]` |

- Os IDs são usados em operandos de fórmula no formato `T:BAS:000021` (base do ICMS) e `T:ALQ:000021` (alíquota do ICMS). `[TDN]` Ver [[formulas-e-operandos]].

### Tributos com cálculo documentado

O TDN mantém páginas de exemplo de cálculo pelo Configurador para: Difal (base simples, base dupla e regra de MS), ICMS-ST, ICMS monofásico, ICMS com IPI na base, crédito presumido de ICMS, diferimento, ICMS desonerado, IPI de comércio não atacadista, PIS/COFINS (importação, ISS na base em transporte), ISS com código de serviço por perfil de operação, retenções na fonte em serviços (INSS, IRRF, ISS, PIS, COFINS e CSLL), CIDE, fundos estaduais (FACS, FETHAB), complemento de imposto, e CBS/IBS. `[TDN]` A lista com o que cada página demonstra está em [[exemplos-de-calculo-documentados]].

## O que pode, o que deve e o que não pode

- Deve: amarrar um ID TOTVS ao tributo legado cadastrado no Configurador, para garantir a gravação nas tabelas de documento e livro fiscal. `[TDN]`
- Pode: criar tributo sem ID TOTVS; ele será genérico, com escrituração apenas em `CJ3`. `[TDN]`
- Não pode: dentro da fórmula de um tributo com determinado ID (exemplo `000021`), vincular variáveis que referenciem esse mesmo ID. `[TDN]`
- Deve: nas regras financeiras, informar a sigla do tributo legado (por exemplo PIS) na aba Tributos, porque elas não têm amarração por ID TOTVS. `[TDN]` Ver [[regras-financeiras]].
- Não pode: usar operandos de integração em tributo sem ID TOTVS (`F2C_CODIGO`); eles só funcionam em tributos legados. `[TDN]` Ver [[operandos-de-integracao]].

## Relação com a planilha modelo

- Coluna TRIBUTO (abas "Jornada Unificada" e "Regras por NCM"): corresponde ao código/sigla do Cadastro de Tributo (`F2E`), que é o tributo informado na regra de cálculo (`F2B`). `[inferência]` — o TDN descreve o campo Tributo; a ligação com a coluna é dedução pelo nome.
- A ferramenta precisa saber, para cada tributo da planilha, se ele tem ID TOTVS: isso muda onde conferir o resultado (`SF3`/`SFT` ou `CJ3`). `[inferência]` — deduzido da regra de destino da escrituração.

## A validar

- Lista completa de IDs TOTVS (em especial IBS estadual, IBS municipal, CBS, PIS, COFINS, ISS, Difal, FECP e retenções): os trechos só trouxeram os quatro códigos da tabela acima.
- Nomes técnicos dos campos de `F2E` (sigla, esfera, espécie, ID).
- O que muda, campo a campo, em `SD1`/`SD2`/`SFT` quando um tributo legado passa a ser calculado pelo Configurador.
- Trecho que afirma que as deduções de PIS, COFINS, ICMS, DIFAL, FECP, FCPDIF e ISS são subtraídas das bases de IBS/CBS, calculadas pelo legado ou pelo Configurador: a página exata não foi identificada.

## Fontes

- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Perguntas e Respostas - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Perguntas+e+Respostas+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: Glossário - Nomenclaturas utilizadas no Configurador de Tributos e Classificação Tributária by Systax — https://tdn.totvs.com/pages/releaseview.action?pageId=893426939 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Operandos de Integração — https://tdn.totvs.com/pages/releaseview.action?pageId=932351237 (acesso em 2026-12-17, via trechos de busca)
- TDN: Configurador de Tributos - Regras Financeiras — https://tdn.totvs.com/display/public/PROT/Configurador+de+Tributos+-+Regras+Financeiras (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculos no Configurador de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=676039354 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)

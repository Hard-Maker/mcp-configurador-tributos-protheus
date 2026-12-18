---
titulo: Regra de escrituração (CJ2)
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Perguntas e Respostas - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Perguntas+e+Respostas+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo de ICMS Monofásico com mais de uma incidência de escrituração — https://tdn.totvs.com/pages/releaseview.action?pageId=889121120 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo de ICMS Monofásico Lei Complementar 192/2022 — https://tdn.totvs.com/pages/releaseview.action?pageId=765332384 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Regra por NCM - Margem de Valor Agregado e Alíquota do Tributo — https://tdn.totvs.com/pages/releaseview.action?pageId=942052674 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Guia para adequações à Reforma Tributária - Escritórios de Advocacia — https://tdn.totvs.com/pages/releaseview.action?pageId=928942962 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Adequação do Configurador de Tributos aos Códigos de Classificação Tributária do IBS, CBS e IS — https://tdn.totvs.com/pages/releaseview.action?pageId=962623217 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Indicadores da Operação (IndOp) — https://tdn.totvs.com/pages/releaseview.action?pageId=1016684365 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - ICMS Desonerado deduzido do Total do Documento Fiscal — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+ICMS+Desonerado+deduzido+do+Total+do+Documento+Fiscal (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Pacotes de Atualização - Fiscal — https://tdn.totvs.com/pages/releaseview.action?pageId=525823851 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, escrituracao, cst, livro-fiscal, total-da-nota, diferimento]
---

# Regra de escrituração (CJ2)

## Resumo

A Regra de Escrituração (tabela `CJ2`) define como o tributo é levado ao livro fiscal: incidência (tributado, isento, outros), CST, efeito no total da nota e da duplicata, diferimento e tratamento da parcela reduzida e da devolução. A documentação a compara ao cadastro de TES nos campos de livro e CST. Ela é amarrada à regra de cálculo pelo campo "Escrituração" (`F2B_CODESC`); sem ela, o Protheus usa os dados do TES. Também é nela que ficam o cClassTrib, o CST de IBS/CBS/IS e o Indicador de Operação.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Vínculo e destino

- Caminho citado: Regra de Cálculo Documento Fiscal → Regra de Escrituração, dentro do Configurador. `[TDN]`
- A regra é amarrada na Regra de Cálculo - Documentos Fiscais pelo campo "Escrituração" (`F2B_CODESC`). `[TDN]`
- As regras de escrituração são usadas para a gravação da tabela `CJ3` (livro fiscal do Configurador). `[TDN]`
- Quando a regra tem incidência configurada na `CJ2`, a gravação nas tabelas `SFT` e `SF3` é o comportamento padrão. `[TDN]`
- Isso vale para tributo com ID TOTVS; tributo genérico, sem ID TOTVS, é escriturado só na `CJ3`. `[TDN]` Ver [[cadastro-de-tributos-e-id-totvs]].

### Incidência

| Código | Opção | Observação |
|---|---|---|
| 1 | Tributado `[TDN]` | |
| 2 | Isento `[TDN]` | |
| 3 | Outros `[TDN]` | |
| 4 | Tributado e Isento `[TDN]` | Só em parte das páginas |
| 5 | Tributado e Outros `[TDN]` | Só em parte das páginas |
| 6 | Isento e Outros `[TDN]` | Só em parte das páginas |
| 7 | Tributado, Isento (texto cortado no trecho) `[TDN]` | Só em parte das páginas |

- A maioria das páginas lista apenas as opções 1 a 3; a página de Regra por NCM lista sete. `[TDN]`
- Existe página de exemplo para ICMS monofásico com mais de uma incidência de escrituração. `[TDN]`

### Total da Nota (campo `CJ2_STOTNF`)

Define o comportamento do imposto no total da nota. `[TDN]`

| Código | Opção |
|---|---|
| 1 | Sem Ação `[TDN]` |
| 2 | Subtrai somente do total da nota `[TDN]` |
| 3 | Subtrai do total da nota e duplicata `[TDN]` |
| 4 | Subtrai somente do total da duplicata `[TDN]` |
| 5 | Soma somente do total da nota `[TDN]` |
| 6 | Soma do total da nota e da duplicata `[TDN]` |
| 7 | Soma somente no total da duplicata `[TDN]` |
| 8 | Gross up no total da duplicata `[TDN]` |

- Um pacote fiscal de 15/12/2025 incluiu nova opção em `CJ2_STOTNF`: soma no total sem somar em despesas acessórias. `[TDN]`

### Diferimento e parcela reduzida

- O percentual de diferimento é informado em campo próprio da regra de escrituração. `[TDN]`
- Incidência Parcela Reduzida, para o caso de redução de base: 1 - Isento; 2 - Outros. `[TDN]`
- Exemplo (ICMS monofásico com recolhimento diferido, CST 53): 1.000 litros, alíquota de 0,9456 e percentual de diferimento de 33,33% na regra de escrituração resultam em ICMS diferido de 315,17. `[TDN]`

### CST

- A regra tem o campo CST (`CJ2_CST`) e o campo "CST Devol.", que recebe o CST a ser usado em caso de devolução. `[TDN]`
- A Tabela CST da regra deve receber o CST do tributo cadastrado. `[TDN]`
- As tabelas de CST do Configurador são `CJ0` (cabeçalho) e `CJ1` (item). `[TDN]`
- Sem regra de escrituração com CST, o CST gravado nos documentos é o do TES. `[TDN]`

### Campos da Reforma Tributária

- Os campos Class Trib (`CJ2_CSTCCT`) e Tabela CST (`CJ2_CSTCAB`) determinam quais seções são usadas na regra; com a classificação de IBS/CBS, os campos CST (`CJ2_CST`) e CST Devol ficam habilitados para edição. `[TDN]` Ver [[cclasstrib-e-cst-ibs-cbs]].
- O campo Indic. Opera (`CJ2_INDOP`) liga a regra a um código da tabela de Indicadores de Operação (`CI1`). `[TDN]` Ver [[indicador-de-operacao-indop]].

### Correção registrada

- Um pacote fiscal de 17/02/2025 corrigiu o caso em que regra com incidência Isento não gravava os livros. `[TDN]`

## O que pode, o que deve e o que não pode

- Deve: amarrar uma regra de escrituração à regra de cálculo quando o tributo precisa de CST, incidência e efeito no total diferentes dos do TES. `[inferência]` — deduzido da regra de que, sem regra de escrituração, valem os dados do TES.
- Deve: para deixar de escriturar um tributo do Configurador em certa operação, desvincular ou ajustar a regra de escrituração (`F2B_CODESC`), e não alterar o TES. `[TDN]`
- Pode: deixar a regra de cálculo sem regra de escrituração; nesse caso valem Livro Fiscal, CST e efeito no Total da Nota do TES do documento. `[TDN]`
- Não pode: esperar gravação em `SF3`/`SFT` de tributo sem ID TOTVS; ele é escriturado só em `CJ3`. `[TDN]`

## Relação com a planilha modelo

| Coluna (Jornada Unificada) | Campo no ERP | Valores aceitos |
|---|---|---|
| Código da Escrituração | `F2B_CODESC` na regra de cálculo; código da regra na `CJ2` `[TDN]` | Código de regra existente |
| Livro/Incidência | Campo Incidência da `CJ2` `[TDN]` | 1 - Tributado, 2 - Isento, 3 - Outros; opções 4 a 7 conforme a versão `[TDN]` |
| Total NF/Duplicata | `CJ2_STOTNF` `[TDN]` | 1 a 8, conforme a tabela acima `[TDN]` |
| % Diferimento | Percentual de diferimento da `CJ2` `[TDN]` | Percentual |
| Incidência da Parcela Reduzida | Incidência Parcela Reduzida `[TDN]` | 1 - Isento, 2 - Outros `[TDN]` |
| cClassTrib | `CJ2_CSTCCT` `[TDN]` | Código da tabela cClassTrib (`CKB`) `[TDN]` |
| CST | `CJ2_CST` `[TDN]` | CST da tabela vinculada |
| CST de devolução | "CST Devol." `[TDN]` | CST |
| Indicador de Operação | `CJ2_INDOP` `[TDN]` | Código da tabela `CI1` `[TDN]` |
| Incidência na devolução | Não identificado na `CJ2`; ver A validar | |
| Regra de Apuração | Fica na regra de cálculo (`F2B_RAPUR`), não na `CJ2` `[TDN]` | Ver [[apuracao-de-tributos-genericos]] |

- As opções 1 a 8 do Total NF/Duplicata da planilha coincidem com a lista de `CJ2_STOTNF` obtida. `[inferência]` — comparação entre a descrição da planilha ("opções de 1 a 8") e a lista do TDN.

## A validar

- Lista de incidências vigente na 12.1.2510 (3 ou 7 opções) e texto completo da opção 7.
- Código numérico da nova opção de `CJ2_STOTNF` incluída em 15/12/2025 e se ela está no pacote aplicado ao ambiente.
- Nomes técnicos dos campos de incidência, percentual de diferimento, incidência da parcela reduzida e CST de devolução.
- Campo da planilha "Incidência na devolução": a página de Documento Referenciado cita, para devoluções na apuração, as opções "sem ação", "débito" ou "crédito", a serem vinculadas à regra de cálculo; não ficou claro se é campo da regra de escrituração ou da regra de apuração.
- Rotina que mantém a `CJ2` (material de terceiros cita `FISA160J`).

## Fontes

- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Perguntas e Respostas - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Perguntas+e+Respostas+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo de ICMS Monofásico com mais de uma incidência de escrituração — https://tdn.totvs.com/pages/releaseview.action?pageId=889121120 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo de ICMS Monofásico Lei Complementar 192/2022 — https://tdn.totvs.com/pages/releaseview.action?pageId=765332384 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Regra por NCM - Margem de Valor Agregado e Alíquota do Tributo — https://tdn.totvs.com/pages/releaseview.action?pageId=942052674 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)
- TDN: Guia para adequações à Reforma Tributária - Escritórios de Advocacia — https://tdn.totvs.com/pages/releaseview.action?pageId=928942962 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Adequação do Configurador de Tributos aos Códigos de Classificação Tributária do IBS, CBS e IS — https://tdn.totvs.com/pages/releaseview.action?pageId=962623217 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Indicadores da Operação (IndOp) — https://tdn.totvs.com/pages/releaseview.action?pageId=1016684365 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - ICMS Desonerado deduzido do Total do Documento Fiscal — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+ICMS+Desonerado+deduzido+do+Total+do+Documento+Fiscal (acesso em 2026-12-17, via trechos de busca)
- TDN: Pacotes de Atualização - Fiscal — https://tdn.totvs.com/pages/releaseview.action?pageId=525823851 (acesso em 2026-12-17, via trechos de busca)

---
titulo: Rastreabilidade do cálculo — IDTRIB, tabelas de resultado e conferência
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Objeto de Negócio - fiscal.sv.fis.conftrib.tlpp - Listagem de Conferência de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=821584784 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Release 12.1.2410 - Expedição em Outubro/2024 — https://tdn.totvs.com/pages/releaseview.action?pageId=836052340 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Pacotes de Atualização - Fiscal — https://tdn.totvs.com/pages/releaseview.action?pageId=525823851 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo de ICMS Monofásico Lei Complementar 192/2022 — https://tdn.totvs.com/pages/releaseview.action?pageId=765332384 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: DT - Criação e Persistência do Campo CJ3_CCT na CJ3 — https://tdn.totvs.com/pages/releaseview.action?pageId=960033383 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Protheus 12.1.2610 - Destaques do release - Backoffice — https://tdn.totvs.com/display/public/PROT/Protheus+12.1.2610+-+Destaques+do+release+-+Backoffice (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, rastreabilidade, idtrib, f2d, cj3, conferencia]
---

# Rastreabilidade do cálculo — IDTRIB, tabelas de resultado e conferência

## Resumo

O resultado do cálculo do Configurador fica em tabelas próprias: `F2D` guarda os tributos calculados por item, ligada às notas pelos campos `D1_IDTRIB` e `D2_IDTRIB`, e `CJ3` é o livro fiscal do Configurador. Para conferência, a documentação cita os relatórios `FISR160` (tributos por documento fiscal) e `FISR160A` (conferência de escrituração) e o objeto Smart View "Listagem de Conferência de Tributos". O encadeamento completo dos campos de ID não foi obtido no TDN.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Tabelas de resultado

| Tabela | Conteúdo |
|---|---|
| `F2D` | Tributos genéricos calculados; liga-se às notas pelos campos `D1_IDTRIB` e `D2_IDTRIB` `[TDN]` |
| `CJ3` | Livro Fiscal do Configurador de Tributos; recebe a escrituração dos tributos sem ID TOTVS `[TDN]` |
| `SF3` / `SFT` | Recebem, nos campos já existentes, a escrituração dos tributos com ID TOTVS `[TDN]` |
| `F2F` | Títulos de tributos vinculados a notas `[TDN]` |
| `F2J` | Resumo da apuração por regra `[TDN]` |

- Campos citados da `F2D`: base, alíquota, valor, MVA, majoração, pauta e a alíquota majorada (`F2D_ALQMAJ`). `[TDN]`
- Na `CJ3`, os campos `CJ3_CST` e `CJ3_CCT` são preenchidos automaticamente no lançamento do documento com o CST e o cClassTrib da regra de escrituração. `[TDN]`
- Documentos integrados por rotina automática com operandos de integração também gravam em `F2D` e `CJ3`. `[TDN]`

### Relatórios e consultas

| Recurso | Função |
|---|---|
| `FISR160` | Relatório de tributos genéricos por documento fiscal `[TDN]` |
| `FISR160A` | Conferência de escrituração `[TDN]` |
| Smart View "Listagem de Conferência de Tributos" (`fiscal.sv.fis.conftrib.tlpp`) | Lista notas de entrada e de saída que têm cálculo de tributos pelo Configurador `[TDN]` |

- O objeto Smart View exige o Smart View configurado no ambiente. `[TDN]`
- Campos do objeto: da `F2B`, código do tributo, código da regra e descrição da regra; da `F2D`, base, alíquota, valor, MVA, majoração e valor de pauta; da `SFT`, número, série, espécie, cliente/fornecedor e CFOP. `[TDN]`
- Parâmetros de seleção: intervalo de datas, intervalo de filiais, intervalo de códigos de tributo e tipo de nota (entrada, saída ou todas). `[TDN]`
- O objeto consta das notas do release 12.1.2410; um pacote de 14/03/2025 ajusta o cálculo exibido por ele. `[TDN]`
- No release 12.1.2610, o Conciliador foi ajustado com os novos campos do Configurador. `[TDN]`

### Diagnóstico

- Para entender por que uma regra não enquadrou, usa-se o Diagnóstico do simulador. `[TDN]` Ver [[simulador-e-diagnostico]].

## O que pode, o que deve e o que não pode

- Deve: procurar em `CJ3`, e não em `SF3`/`SFT`, a escrituração de tributo sem ID TOTVS. `[TDN]`
- Pode: conferir por documento, com base, alíquota, valor e regra aplicada, pelo objeto Smart View ou pelo `FISR160`. `[TDN]`
- Não pode: conferir tributo do Configurador apenas pelos campos de imposto de `SD1`/`SD2`; o detalhe do cálculo está na `F2D`. `[inferência]` — deduzido de a `F2D` ser a tabela dos tributos calculados e de a ligação com o item ser feita por ID.

## Relação com a planilha modelo

- Para validar uma linha da "Jornada Unificada" depois de parametrizada, o caminho é: item da nota (`D1_IDTRIB` ou `D2_IDTRIB`) → `F2D` (base, alíquota, valor, MVA, majoração, pauta) → regra (`F2B_REGRA`). `[inferência]` — montado a partir dos campos citados; o encadeamento exato de chaves não foi lido no TDN.
- As colunas BASE DE CALCULO, ALIQUOTA, MAJORACAO, MVA e PAUTA têm contraparte direta nos campos de resultado da `F2D`, o que permite comparar o valor esperado da planilha com o calculado. `[inferência]` — deduzido da lista de campos do objeto Smart View.

## A validar

- Encadeamento de chaves: um artigo da Central de Atendimento diz que o ID de `D1_IDTRIB`/`D2_IDTRIB` é localizado no campo `F2D_IDREL` e que a regra é achada em `F2B_REGRA`; material de terceiros cita `FT_IDTRIB` na `SFT` e `CJ3_IDTGEN` na `CJ3`. Nada disso foi confirmado no TDN.
- Campo da `F2D` com a sigla do tributo (a Central de Atendimento cita `F2D_TRIB`) e índices da tabela.
- Parâmetros e layout do `FISR160` e do `FISR160A`; a Central de Atendimento lista data inicial, data final, filiais e tributo, e exige registros em `F2D` e `CJ3`.
- Se a `F2D` guarda a memória de cálculo (fórmula resolvida) ou apenas os valores finais.
- Campos de ID em pedido de venda, pedido de compra e outros documentos antes da nota.

## Fontes

- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: Objeto de Negócio - fiscal.sv.fis.conftrib.tlpp - Listagem de Conferência de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=821584784 (acesso em 2026-12-17, via trechos de busca)
- TDN: Release 12.1.2410 - Expedição em Outubro/2024 — https://tdn.totvs.com/pages/releaseview.action?pageId=836052340 (acesso em 2026-12-17, via trechos de busca)
- TDN: Pacotes de Atualização - Fiscal — https://tdn.totvs.com/pages/releaseview.action?pageId=525823851 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo de ICMS Monofásico Lei Complementar 192/2022 — https://tdn.totvs.com/pages/releaseview.action?pageId=765332384 (acesso em 2026-12-17, via trechos de busca)
- TDN: DT - Criação e Persistência do Campo CJ3_CCT na CJ3 — https://tdn.totvs.com/pages/releaseview.action?pageId=960033383 (acesso em 2026-12-17, via trechos de busca)
- TDN: Protheus 12.1.2610 - Destaques do release - Backoffice — https://tdn.totvs.com/display/public/PROT/Protheus+12.1.2610+-+Destaques+do+release+-+Backoffice (acesso em 2026-12-17, via trechos de busca)

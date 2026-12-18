---
titulo: Apuração dos tributos calculados pelo Configurador
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Perguntas e Respostas - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Perguntas+e+Respostas+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - ICMS-MS - Diferencial de Alíquotas - Operações entre contribuintes e não contribuintes — https://tdn.totvs.com/pages/releaseview.action?pageId=795100716 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, apuracao, tributo-generico, titulo]
---

# Apuração dos tributos calculados pelo Configurador

## Resumo

Os tributos genéricos têm apuração própria no Configurador, feita pela rotina `FISA173`. Um tributo só entra nessa apuração se ao menos uma de suas regras de cálculo tiver uma Regra de Apuração vinculada no campo `F2B_RAPUR`. O título resultante é gerado conforme a Regra de Título da Apuração (`FISA176`). Os trechos lidos não descrevem o tratamento de saldo credor, débitos e créditos nem os parâmetros de período.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Cadastros e rotinas

| Item | Função |
|---|---|
| `FISA169` | Cadastro da regra de apuração `[TDN]` |
| `FISA173` | Apuração dos tributos genéricos `[TDN]` |
| `FISA176` | Regra de Título da Apuração `[TDN]` |
| `F2G` | Tabela da regra de apuração `[TDN]` |
| `F2J` | Tabela de resumo da apuração por regra `[TDN]` |
| `CJM` | Tabela de controle de estorno de ICMS `[TDN]` |

### Vínculo com a regra de cálculo

- O campo "Regra de Apuração" (`F2B_RAPUR`) da regra de cálculo recebe a regra que define como os valores do tributo são demonstrados e calculados na apuração dos tributos genéricos. `[TDN]`
- Para que um tributo seja listado na apuração, pelo menos uma de suas variações (regra de cálculo) deve ter uma regra de apuração vinculada. `[TDN]`
- Se o tributo não aparece, basta vincular uma regra de apuração em uma ou mais regras de cálculo e processar a apuração novamente. `[TDN]`

### Título da apuração

- O título é gerado a partir da regra ligada ao tributo na rotina "Regra de Título da Apuração" (`FISA176`), que define fornecedor, natureza, vencimento e prefixo. `[TDN]`
- Ao gerar título pela apuração de tributos genéricos, havendo regra financeira atrelada, o sistema grava a sigla TG (tributo genérico) no início da numeração do título. `[TDN]`

### Devolução na apuração

- Para devoluções, a página de Documento Referenciado cita as opções sem ação, débito ou crédito na apuração, a serem vinculadas à regra de cálculo de documentos. `[TDN]`
- No fluxo de documento referenciado, a regra de apuração deve estar definida e as apurações geradas pelo Configurador antes de testar o fluxo de pedido de venda. `[TDN]`

### Onde ficam os valores

- Tributos genéricos, sem ID TOTVS, são escriturados no Livro Fiscal do Configurador (`CJ3`); tributos com ID TOTVS vão para `SF3`/`SFT`. `[TDN]`

## O que pode, o que deve e o que não pode

- Deve: vincular regra de apuração em pelo menos uma regra de cálculo do tributo para que ele seja apurado. `[TDN]`
- Deve: reprocessar a apuração depois de vincular a regra. `[TDN]`
- Pode: vincular a mesma regra de apuração em várias regras de cálculo do tributo. `[TDN]`
- Não pode: esperar que tributo sem regra de apuração vinculada apareça na listagem. `[TDN]`

## Relação com a planilha modelo

- Coluna "Regra de Apuração" (bloco de escrituração da "Jornada Unificada"): corresponde ao campo `F2B_RAPUR` da regra de cálculo, com código de regra cadastrada em `FISA169` (`F2G`). `[TDN]`
- Linha da planilha sem "Regra de Apuração" significa tributo fora da apuração dos tributos genéricos, a menos que outra linha do mesmo tributo a tenha. `[inferência]` — deduzido da regra "ao menos uma variação com regra de apuração".
- Coluna "Incidência na devolução": possível correspondência com a opção de devolução na apuração (sem ação, débito, crédito). `[inferência]` — os valores coincidem em natureza, mas o campo não foi identificado.

## A validar

- Campos da regra de apuração (`F2G`) e seus valores.
- Tratamento de débito, crédito, estorno, saldo credor e transporte de saldo entre períodos.
- Parâmetros da `FISA173` (período, filiais, consolidação) e relatório de conferência da apuração (material de terceiros cita `FISR161`).
- Se tributos com ID TOTVS (ICMS, IPI) calculados pelo Configurador continuam sendo apurados pelas rotinas legadas (`MATA953`, `MATA954`) ou pela `FISA173`.
- Como a apuração de IBS e CBS é tratada.
- Uso da tabela `CJM` (citada em página de Difal de MS).

## Fontes

- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Perguntas e Respostas - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Perguntas+e+Respostas+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - ICMS-MS - Diferencial de Alíquotas - Operações entre contribuintes e não contribuintes — https://tdn.totvs.com/pages/releaseview.action?pageId=795100716 (acesso em 2026-12-17, via trechos de busca)

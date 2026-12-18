---
titulo: Tabela de Códigos de Crédito Presumido IBS/CBS (CJN)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.presumedcredit.registration.tlpp :: presumedCredit (linha ~16)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.presumedcredit.registration.tlpp :: menuDef (linha ~41)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.presumedcredit.registration.tlpp :: modelDef (linha ~63)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.presumedcredit.registration.tlpp :: viewDef (linha ~90)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.presumedcredit.registration.tlpp :: validateIdentifierCode (linha ~117)"
tags: [configurador-tributos, credito-presumido, ibs, cbs, cjn, reforma-tributaria]
---

# Tabela de Códigos de Crédito Presumido IBS/CBS (CJN)

## Para que serve

- Mantém a tabela de códigos de crédito presumido do IBS e da CBS, com data inicial de validade. `[código]`

## Como acessar

- [[fisa170]] → Regras Fiscais → Cadastros → "Tabela Código Crédito Presumido IBS/CBS" (nó 012). `[código]`
- Menu: visualizar, incluir, alterar, excluir, copiar e "Importa Tabela". A importação é feita por outra rotina, fora deste escopo. `[código]`

## Tabelas e campos

Tabela `CJN`, descrita como "Códigos de Crédito Presumido IBS/CBS". Campos citados no fonte: `[código]`

| Campo | Significado | Observação |
|-------|-------------|------------|
| `CJN_CODCRE` | Código do crédito presumido | Só editável na inclusão `[código]` |
| `CJN_DTINI` | Data inicial | Só editável na inclusão `[código]` |

Os demais campos vêm do dicionário e não são citados no fonte do cadastro. `[código]`

## Regras e validações

- **Duplicidade:** bloqueia o mesmo código com a mesma data inicial. `[código]`
- **Código e data inicial fixos:** não podem ser alterados depois da inclusão. `[código]`
- **Sem versão:** a alteração grava direto no registro. `[código]`

## Relação com a planilha modelo

- A planilha modelo não tem coluna para código de crédito presumido. `[inferência]` — deduzido da lista de colunas da planilha.

## Pontos de atenção

- Dentro dos fontes de regras e cadastros, a `CJN` só é citada no próprio cadastro e na árvore do [[fisa170]]. A regra tributária ([[fisa160]]) e a regra de escrituração ([[fisa160j]]) não têm campo que aponte para ela. `[código]`
- O cabeçalho de documentação do fonte indica a versão 12.1.2610, posterior ao release desta base. `[código]`
- Existem tributos de fábrica próprios para o crédito presumido de IBS e de CBS (`IBSCRP` e `CBSCRP`, ver [[fisa168]]). A relação entre eles e este cadastro não aparece nos fontes lidos. `[código]`

## A validar

- Onde o código de crédito presumido é informado e consumido (documento fiscal, XML, apuração): não está nos fontes deste escopo.
- Lista completa de campos da `CJN` (dicionário) e layout do arquivo de "Importa Tabela".
- Se a tabela `CJN` existe no dicionário do release 12.1.2510.

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.presumedcredit.registration.tlpp :: presumedCredit (linha ~16)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.presumedcredit.registration.tlpp :: menuDef (linha ~41)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.presumedcredit.registration.tlpp :: modelDef (linha ~63)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.presumedcredit.registration.tlpp :: viewDef (linha ~90)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.presumedcredit.registration.tlpp :: validateIdentifierCode (linha ~117)

---
titulo: Tabela cClassTrib IBS/CBS — cadastro de classificação tributária (CKB)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.classification.registration.tlpp :: taxClassification (linha ~16)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.classification.registration.tlpp :: menuDef (linha ~41)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.classification.registration.tlpp :: modelDef (linha ~63)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.classification.registration.tlpp :: viewDef (linha ~89)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.classification.registration.tlpp :: validateIdentifierCode (linha ~116)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: getInitCST (linha ~1386)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: F160JVIG (linha ~1423)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: FSA160JCCTExiste (linha ~1571)"
tags: [configurador-tributos, cclasstrib, ibs, cbs, ckb, reforma-tributaria]
---

# Tabela cClassTrib IBS/CBS — cadastro de classificação tributária (CKB)

## Para que serve

- Mantém a tabela de códigos de classificação tributária do IBS e da CBS (cClassTrib), com data inicial e final de validade. `[código]`
- A regra de escrituração aponta para um código desta tabela em `CJ2_CSTCCT` (ver [[fisa160j]]). `[código]`

## Como acessar

- [[fisa170]] → Regras Fiscais → Cadastros → "Tabela cClassTrib-IBS/CBS" (nó 011). `[código]`
- Menu: visualizar, incluir, alterar, excluir, copiar e "Importa Tabela". A importação é feita por outra rotina, fora deste escopo. `[código]`

## Tabelas e campos

Tabela `CKB`, descrita como "Códigos classificação tributária IBS/CBS". Campos citados nos fontes lidos: `[código]`

| Campo | Significado | Observação |
|-------|-------------|------------|
| `CKB_CSTCCT` | Classificação tributária | Só editável na inclusão `[código]` |
| `CKB_DTINI` | Data inicial | Só editável na inclusão; a regra de escrituração guarda a maior data inicial do código em `CJ2_CCTVIG` `[código]` |
| `CKB_DTFIM` | Data final | `[código]` |
| `CKB_CCT` | Código CCT, de três caracteres | A regra de escrituração confere se o par classificação + CCT existe `[código]` |
| `CKB_DESCST` | Descrição exibida na regra de escrituração | Lida pelo código e pela vigência `[código]` |

Os demais campos da tabela vêm do dicionário e não são citados no fonte do cadastro. `[código]`

## Regras e validações

- **Chave única:** na inclusão e na alteração, com a data inicial preenchida, a rotina bloqueia um registro com o mesmo código, data inicial e data final de outro já existente ("Registro já informado."). `[código]`
- **Código e data inicial fixos:** não podem ser alterados depois da inclusão. `[código]`
- **Sem versão:** a alteração grava direto no registro. `[código]`
- **Exclusão:** não foi encontrada verificação de uso do código em regras de escrituração. `[código]`

## Relação com a planilha modelo

| Coluna da planilha | Campo | Valores aceitos |
|--------------------|-------|-----------------|
| cClassTrib | `CJ2_CSTCCT`, que aponta para `CKB_CSTCCT` | Código existente na `CKB` e vigente; ver regras em [[fisa160j]] `[código]` |

Quando a regra de escrituração usa cClassTrib, os campos de CST tradicionais (`CJ2_CSTCAB`, `CJ2_CST`) não podem ser preenchidos (ver [[fisa160j]]). `[código]`

## Pontos de atenção

- A tabela não vem carregada pela carga do [[fisa170]]: precisa da opção "Importa Tabela" ou de inclusão manual. `[inferência]` — a carga inicial lida não grava a `CKB`; a rotina de importação está fora deste escopo.
- A checagem de duplicidade compara código, data inicial e data final juntos: o mesmo código com outra data final não é barrado por esta validação. `[código]`

## A validar

- Formato de `CKB_CSTCCT` e o que exatamente `CKB_CCT` guarda (os nomes sugerem CST e cClassTrib, mas o fonte não descreve o conteúdo), além da lista completa de campos (dicionário).
- Origem e layout do arquivo usado por "Importa Tabela".
- Se a chave única do dicionário impede o mesmo código com períodos sobrepostos.

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.classification.registration.tlpp :: taxClassification (linha ~16)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.classification.registration.tlpp :: menuDef (linha ~41)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.classification.registration.tlpp :: modelDef (linha ~63)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.classification.registration.tlpp :: viewDef (linha ~89)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.classification.registration.tlpp :: validateIdentifierCode (linha ~116)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: getInitCST (linha ~1386)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: F160JVIG (linha ~1423)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: FSA160JCCTExiste (linha ~1571)

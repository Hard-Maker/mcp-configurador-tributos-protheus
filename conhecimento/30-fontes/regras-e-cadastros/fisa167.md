---
titulo: FISA167 — Unidade de Referência Fiscal (F29, F2A)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA167.PRW :: FISA167 (linha ~23)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA167.PRW :: ModelDef (linha ~62)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA167.PRW :: F167GrvCIN (linha ~189)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA167.PRW :: VldCodigo (linha ~230)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA167.PRW :: FSA167F29 (linha ~272)"
tags: [configurador-tributos, fisa167, urf, f29, f2a]
---

# FISA167 — Unidade de Referência Fiscal (F29, F2A)

## Para que serve

- Cadastra unidades de referência fiscal (URF): um código com descrição e uma lista de valores por mês e ano. `[código]`
- A URF é usada pela regra de alíquota com origem `05` (campos `F28_URF` e `F28_UFRPER`, ver [[fisa162]]). `[código]`
- Na inclusão, grava também um registro na `CIN` (tipo `4`, código `U:` + código da URF) para uso em fórmulas. `[código]`

## Como acessar

- [[fisa170]] → Regras Fiscais → Cadastros → "Unidade Ref. Fiscal" (nó 002), que chama `FISA167()`. `[código]`
- A rotina exige as tabelas `F29` e `F2A` no dicionário. `[código]`

## Tabelas e campos

| Tabela | Campo | Significado | Observação |
|--------|-------|-------------|------------|
| `F29` | `F29_CODIGO` | Código da URF | Só editável na inclusão `[código]` |
| `F29` | `F29_DESC` | Descrição | Replicada na `CIN` `[código]` |
| `F29` | `F29_ID` | Identificador único | Chave usada pela `CIN` `[código]` |
| `F2A` | `F2A_URF` | Código da URF | Preenchido pelo vínculo com `F29_CODIGO` `[código]` |
| `F2A` | `F2A_MES`, `F2A_ANO` | Mês e ano do valor | A combinação não pode repetir `[código]` |

## Regras e validações

- **Código duplicado:** "Código de URF já cadastrado!". `[código]`
- **Caracteres do código:** não aceita `*`, `/`, `-`, `+`, `(`, `)` nem espaço no meio. `[código]`
- **Um valor por mês e ano:** o grid não aceita duas linhas com o mesmo `F2A_MES` e `F2A_ANO`. `[código]`
- **Sem versão:** a alteração grava direto; na `CIN` só a descrição é atualizada. `[código]`
- **Exclusão:** não foi encontrada verificação de uso da URF por regras de alíquota. `[código]`

## Relação com a planilha modelo

- A planilha modelo não tem coluna específica para URF. Uma alíquota em URF precisa ser cadastrada como regra de alíquota com `F28_VALORI` = `05`. `[inferência]` — deduzido da lista de colunas da planilha e das origens de alíquota de [[fisa162]].

## A validar

- Nome do campo de valor da `F2A` (o fonte não o cita) e obrigatoriedade dos campos.
- Qual mês e ano o motor usa para buscar o valor da URF (emissão, entrada ou competência).

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA167.PRW :: FISA167 (linha ~23)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA167.PRW :: ModelDef (linha ~62)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA167.PRW :: F167GrvCIN (linha ~189)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA167.PRW :: VldCodigo (linha ~230)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA167.PRW :: FSA167F29 (linha ~272)

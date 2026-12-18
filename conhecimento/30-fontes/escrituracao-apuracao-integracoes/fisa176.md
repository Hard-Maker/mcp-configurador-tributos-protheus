---
titulo: FISA176 — Regra de título da apuração
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA176.PRW :: FISA176 (linha ~19)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA176.PRW :: ModelDef (linha ~58)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA176.PRW :: ViewDef (linha ~89)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA176.PRW :: ValidModel (linha ~141)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW :: FSA173TIT (linha ~386)"
tags: [configurador-tributos, apuracao, titulo-financeiro, guia-de-recolhimento]
---

# FISA176 — Regra de título da apuração

## Para que serve

Diz, **por tributo**, qual regra financeira será usada para gerar o título do saldo devedor da apuração e, opcionalmente, qual regra de guia de recolhimento será usada. É lida por [[fisa173]] na geração do título. `[código]`

## Como acessar

- Árvore do [[fisa170]]: Regras Fiscais → Apuração → **Regra de Título da Apuração** (nó `061`, alias `F2N`). `[código]`
- Função: `FISA176()`, browse MVC com menu padrão. Modelo publicado como REST (`PUBLISH MODEL REST NAME FISA176`). `[código]`

## Tabelas e campos

Tabela `F2N` (mantida por esta rotina): `[código]`

| Campo | Significado | Grupo na tela |
|---|---|---|
| `F2N_FILIAL` | Filial | — |
| `F2N_TRIB` | Código do tributo | Definição da Regra |
| `F2N_DTRIB` | Descrição do tributo | Definição da Regra |
| `F2N_RTIT` | Código da regra financeira (tabela `FKK`) usada para gerar o título | Regras de Título |
| `F2N_DTIT` | Descrição da regra financeira | Regras de Título |
| `F2N_RGGUIA` | Código da regra de guia (tabela `CJ4`) | Regra para Guia de Recolhimento (só se o campo existir no dicionário) |
| `F2N_DRGUIA` | Descrição da regra de guia | Regra para Guia de Recolhimento |
| `F2N_FKKID` | Identificador interno da regra financeira | Fora da tela |

Chave primária do modelo: `F2N_FILIAL + F2N_TRIB + F2N_RTIT`. `[código]`

## Regras e validações

- **Um registro por tributo**: na inclusão, se já existe registro para o tributo na filial, a gravação é bloqueada ("Código de Tributo já cadastrado"); na alteração, o bloqueio ocorre se o tributo informado já pertence a outro registro. `[código]`
- Na geração do título ([[fisa173]]): sem registro em `F2N` para o tributo, ou com `F2N_RTIT` vazio, o título não é gerado; a regra financeira precisa estar vigente e ativa na data-base (quando existe a função `FinFKKVig`). `[código]`
- A guia só é gerada pela apuração quando `F2N_RGGUIA` está preenchido, a regra existe em `CJ4` e `CJ4_MODO = "2"`. `[código]`

## Relação com a planilha modelo

A planilha não tem coluna para esta configuração. Ela é por tributo (não por CFOP) e só é necessária para os tributos cuja apuração deve gerar título ou guia. `[inferência]` — `F2N` tem chave por tributo e é lida apenas em `FSA173TIT`.

## Pontos de atenção

- A regra financeira (`FKK`) é cadastro do Financeiro (nó "Regra Financeira" da árvore do [[fisa170]], rotina `FINA024RFI`); a regra de guia (`CJ4`) é o cadastro `FISA160L` (nó "Guia de Escrituração"). `[código]`
- Os campos de guia só aparecem se `F2N_RGGUIA` e `F2N_DRGUIA` existirem no dicionário. `[código]`

## A validar

- Consultas padrão e validações de existência de `F2N_TRIB`, `F2N_RTIT` e `F2N_RGGUIA` (ficam no dicionário, não no fonte).

## Fontes

- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA176.PRW` — `FISA176` (linha ~19), `ModelDef` (linha ~58), `ViewDef` (linha ~89), `ValidModel` (linha ~141).
- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW` — `FSA173TIT` (linha ~386).
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW` — nó `061` (linha ~806).

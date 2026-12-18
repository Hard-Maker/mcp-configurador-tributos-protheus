---
titulo: FISA169 — Regra de apuração
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA169.PRW :: FISA169 (linha ~19)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA169.PRW :: ModelDef (linha ~58)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA169.PRW :: ViewDef (linha ~92)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA169.PRW :: FSA169CARG (linha ~136)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175RegrAp (linha ~355)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA324.PRW :: Fisa324CRD (linha ~783)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: nó 062 da árvore (linha ~812) e carga inicial (linha ~971)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: ViewDef, campo F2B_RAPUR (linha ~588)"
tags: [configurador-tributos, apuracao, regra-de-apuracao]
---

# FISA169 — Regra de apuração

## Para que serve

Cadastra as **regras de apuração** dos tributos do Configurador: cada regra diz se o valor do tributo calculado em uma saída, em uma entrada e em uma devolução vira **débito**, **crédito** ou **nada** na apuração do tributo. `[código]`

A regra de apuração é vinculada à regra de cálculo do tributo pelo campo `F2B_RAPUR` (cadastro em [[fisa160]]). É esse vínculo que a apuração ([[fisa173]], processada por [[fisa175]]) lê para classificar cada movimento. `[código]`

O conceito completo, com o efeito de cada opção, está em [[regra-de-apuracao]].

## Como acessar

- Árvore do [[fisa170]]: Regras Fiscais → Apuração → **Regra de Apuração** (nó `062`, alias `F2G`). `[código]`
- Função: `FISA169()`. Abre um browse MVC sobre `F2G` com o menu padrão (incluir, alterar, excluir, visualizar). `[código]`
- O modelo é publicado como REST (`PUBLISH MODEL REST NAME FISA169`), isto é, fica disponível pelo serviço genérico de modelos MVC do framework. `[código]`
- Se a tabela `F2G` não existir no dicionário, a rotina avisa que o dicionário está desatualizado e não abre. `[código]`

## Tabelas e campos

Tabela `F2G` — Regras de apuração (mantida por esta rotina). `[código]`

| Campo | Significado | Observação |
|---|---|---|
| `F2G_FILIAL` | Filial | Parte da chave |
| `F2G_ID` | Identificador interno (UUID) | Gerado pelo sistema; fica fora da tela |
| `F2G_CODIGO` | Código da regra de apuração | Só pode ser digitado na inclusão; é o valor gravado em `F2B_RAPUR` |
| `F2G_DESCRI` | Descrição | |
| `F2G_SAIDA` | O que fazer com o tributo das **saídas** | Ver Valores de domínio |
| `F2G_ENTRAD` | O que fazer com o tributo das **entradas** | Ver Valores de domínio |
| `F2G_DEVOL` | Como tratar **devoluções** | Ver Valores de domínio |

Chave primária do modelo: `F2G_FILIAL + F2G_ID + F2G_CODIGO`. `[código]`

Na tela os campos aparecem em dois grupos: "Definição da Regra" (`F2G_CODIGO`, `F2G_DESCRI`) e "Regras de Movimentação" (`F2G_SAIDA`, `F2G_ENTRAD`, `F2G_DEVOL`). `[código]`

A obrigatoriedade de cada campo vem do dicionário (SX3) e não aparece no fonte.

## Regras e validações

- `F2G_CODIGO` só é editável na inclusão (propriedade `WHEN` restrita à operação de inclusão). `[código]`
- O fonte não tem validação de modelo própria: não há bloqueio, neste fonte, para excluir uma regra de apuração já usada em regra de cálculo. `[código]`
- **Carga inicial** (`FSA169CARG`, chamada ao abrir o [[fisa170]]): cria as duas regras padrão se o código ainda não existir na filial. `[código]`

| Código | Descrição | `F2G_SAIDA` | `F2G_ENTRAD` | `F2G_DEVOL` |
|---|---|---|---|---|
| `000001` | TRIBUTO NÃO CUMULATIVO | `2` (debita) | `3` (credita) | `2` (contrapartida) |
| `000002` | TRIBUTO CUMULATIVO | `2` (debita) | `1` (sem ação) | `2` (contrapartida) |

## Valores de domínio

`F2G_SAIDA` e `F2G_ENTRAD` — interpretados em `x175RegrAp`; os rótulos constam do comentário de `Fisa324CRD`: `[código]`

| Valor gravado | Significado | Efeito na apuração |
|---|---|---|
| `1` | Sem ação | O movimento é ignorado |
| `2` | Debita | O valor do tributo entra como débito |
| `3` | Credita | O valor do tributo entra como crédito |

`F2G_DEVOL`: `[código]`

| Valor gravado | Efeito na apuração |
|---|---|
| `2` | Contrapartida: a devolução é tratada conforme a operação original (devolução de venda segue a configuração de **saída**; devolução de compra segue a de **entrada**) e o valor vai para a coluna de devoluções (estorno) |
| qualquer outro | A devolução é ignorada pela apuração |

O rótulo dos demais valores de `F2G_DEVOL` está no dicionário, não no fonte (ver A validar).

## Relação com a planilha modelo

| Coluna da planilha | Campo | Valores aceitos |
|---|---|---|
| Regra de Apuração | `F2B_RAPUR` (em [[fisa160]]), que aponta para `F2G_CODIGO` | Código existente em `F2G`. Padrão de fábrica: `000001` (Tributo Não Cumulativo) e `000002` (Tributo Cumulativo); o cliente pode criar outros |

- O texto da planilha ("000001 - Tributo Não Cumulativo") é código + descrição; no ERP grava-se só o código. `[inferência]` — `F2B_RAPUR` é comparado diretamente com `F2G_CODIGO` nas consultas da apuração.
- Como escolher: tributo que gera crédito nas entradas usa uma regra com `F2G_ENTRAD = 3` (padrão `000001`); tributo que só é devido nas saídas usa uma regra com `F2G_ENTRAD = 1` (padrão `000002`). `[inferência]` — decorre da tabela de carga inicial e de `x175RegrAp`.

## Pontos de atenção

- Regra de cálculo sem regra de apuração (`F2B_RAPUR` vazio ou apontando para código inexistente) **não entra na apuração**, e o tributo sequer aparece para seleção no assistente da apuração se nenhuma regra dele tiver vínculo. `[código]` — as consultas de [[fisa175]] usam junção interna entre `F2B` e `F2G`.
- As regras padrão são criadas por filial (`xFilial("F2G")`), conforme o compartilhamento da tabela. `[código]`
- Com a regra `000002` (cumulativo), tributos calculados em notas de entrada não geram crédito nem débito: ficam fora da apuração. `[código]`
- A apuração do IPM ([[fisa325]]) também lê `F2G_ENTRAD` e `F2G_SAIDA`, mas não trata devolução. `[código]`

## A validar

- Rótulos do combo de `F2G_DEVOL` (o fonte só trata o valor `2`) e confirmação dos rótulos de `F2G_SAIDA`/`F2G_ENTRAD` no SX3 do ambiente.
- Se `F2B_RAPUR` é obrigatório em [[fisa160]] e se há consulta padrão/validação de existência em `F2G`.
- Se existe, fora deste fonte, bloqueio de exclusão de regra de apuração em uso (integridade referencial via SX9).

## Fontes

- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA169.PRW` — `FISA169` (linha ~19), `ModelDef` (linha ~58), `ViewDef` (linha ~92), `FSA169CARG` (linha ~136).
- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW` — `x175RegrAp` (linha ~355), `x175Query` (linha ~178).
- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA175WIZ.PRW` — `x175WTRB` (linha ~312).
- `Livros Fiscais/Configurador de Tributos/Apuracao/IPM/FISA324.PRW` — `Fisa324CRD` (linha ~783, comentário com o de-para dos valores).
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW` — nó `062` (linha ~812), chamada de `FSA169CARG` (linha ~971).
- `Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW` — campo `F2B_RAPUR` na view (linha ~588) e na gravação (linha ~1475).

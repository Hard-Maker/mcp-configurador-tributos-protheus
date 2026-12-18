---
titulo: FISA160M — Regra para geração do Código da Receita (CJ5, CJ6, CJ7)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160M.prw :: ModelDef (linha ~59)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160M.prw :: ViewDef (linha ~149)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160M.prw :: VldCod (linha ~213)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160M.prw :: CodRec (linha ~265)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160M.prw :: FSA160MPOS (linha ~342)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160M.prw :: ValidForm (linha ~367)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160M.prw :: PosVldCJ6 (linha ~408)"
tags: [configurador-tributos, fisa160m, codigo-da-receita, guia, cj5, cj6, cj7]
---

# FISA160M — Regra para geração do Código da Receita (CJ5, CJ6, CJ7)

## Para que serve

- Cadastra, por tributo, o código de receita da guia para cada UF e para quais modelos de documento a regra vale. `[código]`
- A função `CodRec` devolve código da receita, detalhamento, referência e, se o campo existir, `CJ6_COBREC`, a partir da regra tributária, da UF e do modelo do documento. `[código]`

## Como acessar

- [[fisa170]] → Regras Fiscais → Cadastros → "Código da Receita" (nó 009), que chama `FISA160M()`. O nó só existe quando o ambiente tem a tabela `CIN` e a função `FisExecNPI`. `[código]`

## Tabelas e campos

| Tabela | Campo | Significado | Observação |
|--------|-------|-------------|------------|
| `CJ5` | `CJ5_CODIGO` | Código do Tributo | Chave; só editável na inclusão `[código]` |
| `CJ7` | `CJ7_ESPECI` | Modelo do Documento | Não pode repetir; aceita `TODOS` `[código]` |
| `CJ7` | `CJ7_CODIGO` | Vínculo com o cabeçalho | Recebe `CJ5_CODIGO` `[código]` |
| `CJ6` | `CJ6_ESTADO` | UF | Obrigatório; não pode repetir `[código]` |
| `CJ6` | `CJ6_CODREC` | Código da receita | Obrigatório `[código]` |
| `CJ6` | `CJ6_DETALH` | Detalhamento da receita | `[código]` |
| `CJ6` | `CJ6_REF` | Referência | Ver domínio `[código]` |
| `CJ6` | `CJ6_COBREC` | Devolvido pela busca do código da receita | Só se o campo existir `[código]` |
| `CJ6` | `CJ6_ID`, `CJ6_CODIGO` | Identificador e vínculo com o cabeçalho | `[código]` |

## Regras e validações

- **O código é o tributo:** `CJ5_CODIGO` precisa existir no cadastro de tributos (`F2E`, [[fisa168]]). `[código]`
- **Um cadastro por tributo:** código já existente na `CJ5` é bloqueado ("Código já cadastrado!" no campo e "Registro já cadastrado" na gravação). `[código]`
- **Sem espaço no código.** `[código]`
- **Os dois grids são obrigatórios:** é preciso ao menos um modelo de documento e ao menos uma UF. `[código]`
- **Conflito de modelos:** não pode haver duas linhas com o mesmo modelo, nem uma linha `TODOS` junto com outra linha qualquer. `[código]`
- **Busca (`CodRec`):** localiza o cadastro cujo `CJ5_CODIGO` é o tributo (`F2B_TRIB`) da regra tributária ativa informada; aceita a linha da UF informada ou a linha com UF `**`, e o modelo informado ou `TODOS`. A linha da UF específica tem preferência sobre `**`. `[código]`
- **Sem vigência e sem versão.** `[código]`

## Valores de domínio

| Campo | Código | Significado |
|-------|--------|-------------|
| `CJ6_REF` | `1` | Mensal `[código]` |
| `CJ6_REF` | `2` | 1ª Quinzena `[código]` |
| `CJ6_REF` | `3` | 2ª Quinzena `[código]` |
| `CJ6_REF` | `4` | 1º Decêndio `[código]` |
| `CJ6_REF` | `5` | 2º Decêndio `[código]` |
| `CJ6_REF` | `6` | 3º Decêndio `[código]` |
| `CJ6_ESTADO` | `**` | Todas as UFs `[código]` |
| `CJ7_ESPECI` | `TODOS` | Todos os modelos de documento `[código]` |

A descrição do modelo vem da tabela genérica `42` do `SX5`. `[código]`

## Relação com a planilha modelo

- A planilha modelo não tem coluna para código da receita. `[inferência]` — deduzido da lista de colunas da planilha.

## A validar

- Quem chama `CodRec` e em que momento (geração da guia), fora deste escopo.
- Significado e opções de `CJ6_COBREC`.
- Se a tela valida `**` em `CJ6_ESTADO` ou se o valor depende só da consulta do campo.

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160M.prw :: ModelDef (linha ~59)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160M.prw :: ViewDef (linha ~149)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160M.prw :: VldCod (linha ~213)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160M.prw :: CodRec (linha ~265)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160M.prw :: FSA160MPOS (linha ~342)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160M.prw :: ValidForm (linha ~367)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160M.prw :: PosVldCJ6 (linha ~408)

---
titulo: FISA160C — Regra por Dependentes (CIV)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW :: MenuDef (linha ~44)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW :: ModelDef (linha ~66)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW :: ViewDef (linha ~103)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW :: FSA160CGrv (linha ~149)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW :: GravaCIV (linha ~202)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW :: VldCod (linha ~236)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW :: FSA160CHist (linha ~276)"
tags: [configurador-tributos, fisa160c, dependentes, civ, deducao]
---

# FISA160C — Regra por Dependentes (CIV)

## Para que serve

- Cadastra a regra de dedução por dependentes: um valor por dependente e o critério de data usado para buscar o saldo de dependentes. `[código]`
- Grava a regra na `CIV` e um registro na `CIN` (tipo `9`, descrito como "(Dedução por Dependentes)") para uso em fórmulas. `[código]`
- A regra é usada pela regra tributária no campo `F2B_DEDDEP` (ver [[fisa160]]). `[código]`

## Como acessar

- [[fisa170]] → Regras Fiscais → Cadastros → "Dependentes" (nó 005), que chama `FISA160C()`. O nó só existe quando o ambiente tem a tabela `CIN` e a função `FisExecNPI`. `[código]`
- O browse mostra só as versões ativas (`CIV_ALTERA == '2'`). `[código]`
- O menu inclui "Histórico de Alterações" (`FSA160CHist`). `[código]`

## Tabelas e campos

| Campo | Significado | Observação |
|-------|-------------|------------|
| `CIV_CODDEP` | Código da Regra | Chave; só editável na inclusão `[código]` |
| `CIV_DESCR` | Descrição | `[código]` |
| `CIV_VALDEP` | Valor por dependente | `[código]` |
| `CIV_TPDATA` | Data a ser considerada na busca de saldo por dependentes | Opções no dicionário `[código]` |
| `CIV_ID` | Identificador único | Novo a cada versão `[código]` |
| `CIV_ALTERA`, `CIV_DTALT`, `CIV_HRALT` | Controle de versão | `2` ativa, `1` histórica `[código]` |

## Regras e validações

- **Código duplicado:** bloqueia código que já exista como versão ativa: "Código já cadastrado!". `[código]`
- **Caracteres do código:** não aceita `*`, `/`, `-`, `+`, `(`, `)` nem espaço no meio. `[código]`
- **Versão:** toda alteração gera nova versão. O registro atual vira histórico (`CIV_ALTERA` = `1`, com data e hora) e um novo é incluído com novo `CIV_ID`, junto com novo registro na `CIN`. `[código]`
- **Exclusão:** apaga o registro posicionado da `CIV` e o registro da `CIN`. Não foi encontrada verificação de uso da regra antes de excluir. `[código]`
- A rotina não tem validação final de modelo: só as validações do campo de código. `[código]`

## Relação com a planilha modelo

- A planilha modelo não tem coluna para dedução por dependentes. `[inferência]` — deduzido da lista de colunas da planilha.

## Pontos de atenção

- Na alteração, a chamada que deveria marcar a fórmula antiga como alterada recebe o prefixo `I:` no lugar do tipo `9`. O efeito disso sobre a `CIN` não foi confirmado. `[código]`
- A exclusão remove só a versão ativa; as versões históricas da `CIV` não são apagadas por esta rotina. `[código]`

## A validar

- Opções do combo `CIV_TPDATA` (dicionário).
- De onde o motor tira a quantidade de dependentes do participante.
- Efeito, na `CIN`, da chamada de alteração com o prefixo no lugar do tipo.
- Obrigatoriedade dos campos (dicionário).

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW :: MenuDef (linha ~44)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW :: ModelDef (linha ~66)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW :: ViewDef (linha ~103)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW :: FSA160CGrv (linha ~149)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW :: GravaCIV (linha ~202)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW :: VldCod (linha ~236)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW :: FSA160CHist (linha ~276)

---
titulo: FISA160F3 — Consulta específica de operandos e classe FisLookup
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160F3.tlpp :: FISA160F3 (linha ~17)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160F3.tlpp :: FISA160DESC (linha ~72)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160F3.tlpp :: FISA160F3R (linha ~100)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/backoffice.fiscal.configurator.profile.lookup.tlpp :: FisLookup:New (linha ~51)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/backoffice.fiscal.configurator.profile.lookup.tlpp :: FisLookup:Show (linha ~77)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/backoffice.fiscal.configurator.profile.lookup.tlpp :: FisLookup:BuildTempTable (linha ~118)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/backoffice.fiscal.configurator.profile.lookup.tlpp :: FisLookup:BuildInterface (linha ~208)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: xFisTPCIN (linha ~1558)"
tags: [configurador-tributos, fisa160f3, consulta, operando, formula, cin]
---

# FISA160F3 — Consulta específica de operandos e classe FisLookup

## Para que serve

- `FISA160F3` é a consulta (F3) do campo `CIN_CONSUL`, usado no montador de fórmulas para escolher o operando que entra na fórmula. `[código]`
- A classe `FisLookup` (arquivo `backoffice.fiscal.configurator.profile.lookup.tlpp`) é o componente genérico que executa a consulta e mostra a tela de escolha. `[código]`
- Nenhum dos dois grava dados. `[código]`

## Como acessar

- Não aparece na árvore do [[fisa170]]. É acionada pela lupa do campo de consulta de operandos na aba de fórmula de [[fisa160]], [[fisa161]] e [[fisa162]]. `[código]`
- As três rotinas só usam esta consulta quando o ambiente tem a consulta `CIN4T2` no dicionário, as funções deste fonte e a classe `FisLookup` compiladas; sem isso vale a consulta padrão anterior. `[código]`

## Tabelas e campos

- Lê a `CIN` e mostra `CIN_CODIGO`, `CIN_TREGRA` e `CIN_DESCR`. `[código]`
- Devolve o `CIN_CODIGO` escolhido, isto é, o operando já com o prefixo (por exemplo `B:` + código da regra de base). `[código]`

## Regras e validações

- **Filtro por tipo:** só lista operandos dos tipos que correspondem à opção escolhida em `CIN_FILTRO` (ver domínio). `[código]`
- **Filtro por tributo:** quando o campo `CIN_TRIB` do montador está preenchido, lista só os operandos daquela regra. `[código]`
- **Só fórmulas vigentes:** lista apenas registros com `CIN_ALTERA` = `0`, não excluídos, da filial corrente. `[código]`
- **Título da tela:** "Regras do Configurador" seguido da descrição da opção de filtro. `[código]`
- **Sem interface:** em execução sem tela, a classe não abre a janela de escolha. `[código]`

## Valores de domínio

Relação entre a opção de `CIN_FILTRO` e os tipos de registro da `CIN` listados: `[código]`

| `CIN_FILTRO` | Significado | Tipos da `CIN` (`CIN_TREGRA`) | Prefixo do operando |
|--------------|-------------|-------------------------------|---------------------|
| `01` | Valores de Origem | `0` | `O:` |
| `02` | Regra Base de Cálculo | `1` | `B:` |
| `03` | Regra de Alíquota | `2` | `A:` |
| `04` | Regras de URF | `4` | `U:` |
| `05` | Regras de Tributo (aprovadas) | `6`, `7`, `8`, `11`, `12`, `13` | `BAS:`, `ALQ:`, `VAL:`, `ISE:`, `OUT:`, `DIF:` |
| `06` | Índices de Cálculo | `9` | `I:` |
| `07` | ID do Tributo (TOTVS_ID) | `11` | — |
| `Z1` | Regras em teste | os mesmos de `05` | os mesmos de `05` |
| `ZZ` | Valor Manual | — | — |

A função de conversão também trata os códigos `08` (tipo `12`) e `09` (tipo `13`), que não aparecem na lista de opções do combo. `[código]`

## Pontos de atenção

- A opção `Z1` só existe quando a `F2B` tem o campo `F2B_STATUS`, e some da lista quando a regra em edição já está aprovada (ver [[status-e-aprovacao-de-regras]]). `[código]`
- A classe `FisLookup` é genérica: recebe uma consulta com parâmetros, copia o resultado para uma tabela temporária e mostra um browse com pesquisa. Pode ser reutilizada por outras telas do configurador. `[código]`

## A validar

- Como o tipo `11` atende ao mesmo tempo a opção `07` (ID do tributo) e o prefixo `ISE:` das regras de tributo.
- Outras telas que usam `FisLookup` (o namespace cita perfis; os fontes de perfil estão fora deste escopo).

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160F3.tlpp :: FISA160F3 (linha ~17)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160F3.tlpp :: FISA160DESC (linha ~72)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160F3.tlpp :: FISA160F3R (linha ~100)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/backoffice.fiscal.configurator.profile.lookup.tlpp :: FisLookup:New (linha ~51)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/backoffice.fiscal.configurator.profile.lookup.tlpp :: FisLookup:Show (linha ~77)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/backoffice.fiscal.configurator.profile.lookup.tlpp :: FisLookup:BuildTempTable (linha ~118)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/backoffice.fiscal.configurator.profile.lookup.tlpp :: FisLookup:BuildInterface (linha ~208)
- Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: xFisTPCIN (linha ~1558)
- Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: xFisTpForm (linha ~526)
- Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: XFISTREGRA (linha ~1605)

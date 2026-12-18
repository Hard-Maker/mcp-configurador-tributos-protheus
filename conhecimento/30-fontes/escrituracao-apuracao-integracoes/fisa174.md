---
titulo: FISA174 — Tela da apuração, ajustes manuais e saldos (FISA174, FISA174AJU, FISA174DET)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA174.PRW :: FISA174 (linha ~18)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA174.PRW :: ViewDef (linha ~104)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA174.PRW :: LoadResumo (linha ~425)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA174.PRW :: x174Ajuste (linha ~551)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA174AJU.PRW :: ModelDef (linha ~72)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA174DET.PRW :: FISA174DET (linha ~16)"
tags: [configurador-tributos, apuracao, ajuste-de-apuracao, saldo-credor]
---

# FISA174 — Tela da apuração, ajustes manuais e saldos

## Para que serve

Três fontes que formam a **tela de resultado da apuração** dos tributos do Configurador: `[código]`

- `FISA174` — tela com as abas Débitos, Créditos e Resumo de uma apuração (`F2H`).
- `FISA174AJU` — cadastro dos **ajustes manuais** de débito e de crédito da apuração (`F2M`).
- `FISA174DET` — browse genérico de consulta, usado para mostrar os saldos credores (`F2I`) e os títulos gerados (`SE1`/`SE2`).

Não confundir estes ajustes manuais da apuração do Configurador com os **códigos de ajuste de lançamento** do SPED: aqueles são tratados em [[fisa181]] e [[codigos-de-ajuste-e-cbenef]].

## Como acessar

- Não tem nó próprio na árvore do [[fisa170]]. É aberta por [[fisa173]], nas opções Visualizar (`FISA174('1', ...)`) e Editar (`FISA174('2', ...)`), recebendo o ID da apuração. `[código]`
- Botões da tela: "Ajustes de Débito", "Ajustes de Crédito" e "Saldos Credores". O duplo clique nas linhas `003` e `009` do resumo abre os ajustes; nas linhas `005`, `006` e `012` abre os saldos credores. `[código]`
- Os três modelos são publicados como REST (`PUBLISH MODEL REST NAME FISA174`, `FISA174AJU`, `FISA174DET`). `[código]`

## Tabelas e campos

A tela lê `F2H` (cabeçalho), `F2J` com `F2B` (valores por regra de cálculo) e `F2K` (resumo); as grades são estruturas temporárias, sem tabela própria. `[código]`

**Abas Débitos e Créditos** — uma linha por regra de cálculo, com: código da regra (`F2B_REGRA`), descrição (`F2B_DESC`), valor tributado (`F2J_VLTRIB` somado) e devoluções (`F2J_VLDEV` somado); a última linha é o total. Na aba Débitos a coluna de devoluções chama-se "Devoluções (Estorno de Débito)"; na aba Créditos, "Devoluções (Estorno de Crédito)". `[código]`

**Aba Resumo** — linhas e campo de origem em `F2K`: `[código]`

| Linha | Descrição na tela | Campo |
|---|---|---|
| `001` | Débitos por saída | `F2K_OPTRIB` |
| `002` | Estornos de crédito | `F2K_ESTCRD` |
| `003` | Ajustes de débito | `F2K_AJUDEB` |
| `004` | Total de débitos (A) | `F2K_TOTDEB` |
| `005` | Saldo credor transportado do período anterior (B) | `F2K_SLDANT` |
| `006` | Saldo credor do período anterior utilizado (C) | `F2K_SLDUTI` |
| `007` | Créditos por entrada | `F2K_OPCRED` |
| `008` | Estornos de débito | `F2K_ESTDEB` |
| `009` | Ajustes de crédito | `F2K_AJUCRD` |
| `010` | Total de créditos (D) | `F2K_TOTCRD` |
| `011` | Saldo devedor (A − C − D) | `F2K_SLDDEV` |
| `012` | Saldo credor a transportar para o próximo período | `F2K_SLDATU` |

**Ajustes manuais** — tabela `F2M` (mantida por `FISA174AJU`): `[código]`

| Campo | Significado | Observação |
|---|---|---|
| `F2M_FILIAL` | Filial | Sempre a filial corrente; a seleção de filial do browse é desligada |
| `F2M_ID` | Identificador do ajuste | Fora da tela |
| `F2M_IDRAPU` | ID do resumo da apuração (`F2K_ID`) | Preenchido automaticamente; fora da tela |
| `F2M_TPAJUS` | Tipo do ajuste | Preenchido conforme o botão usado; não editável |
| `F2M_DESCRI` | Descrição do ajuste | Citado no relatório `FISR161` |
| `F2M_VALOR` | Valor do ajuste | Somado por tipo no resumo |

## Regras e validações

- No modo de **visualização** o cadastro de ajustes só oferece "Visualizar"; no modo de **edição** oferece incluir, alterar e excluir. `[código]`
- O tipo do ajuste é definido pelo botão ou pela linha do resumo que abriu o cadastro e não pode ser alterado. `[código]`
- Ao fechar o cadastro de ajustes em modo de edição, o resumo é recalculado (`x175ResApu`) e a tela é atualizada. `[código]`
- As grades de débitos e créditos não aceitam inclusão, exclusão nem alteração de linha. `[código]`
- A edição é bloqueada em [[fisa173]] quando a apuração já tem título gerado. `[código]`
- `FISA174AJU` não tem validação própria de valor ou de descrição no fonte; o que houver vem do dicionário. `[código]`

## Valores de domínio

| Campo | Valor | Significado |
|---|---|---|
| Parâmetro `cOp` de `FISA174` | `1` | Visualizar |
| | `2` | Editar |
| `F2M_TPAJUS` | `1` | Ajuste de débito (soma no total de débitos) |
| | `2` | Ajuste de crédito (soma no total de créditos) |

`[código]`

## Relação com a planilha modelo

Nenhuma coluna da planilha alimenta esta tela. Ela mostra o resultado, por regra de cálculo, do que a coluna **Regra de Apuração** determinou ([[regra-de-apuracao]]). `[inferência]` — a tela não tem parâmetros de configuração.

## Pontos de atenção

- Os ajustes manuais desta tela são apenas valores com descrição, por apuração; não carregam código de ajuste da tabela do SPED nem são gerados pelas regras de ajuste de lançamento. `[código]` — o modelo de `F2M` não referencia outras tabelas neste fonte.
- A aba Débitos é carregada com os registros de `F2J_TIPO = 1` e a aba Créditos com `F2J_TIPO = 2`, separados por filial processada. `[código]`

## A validar

- Lista completa de campos de `F2M` no dicionário (o fonte só cita os da tabela acima).
- Se o modelo REST publicado de `FISA174` funciona fora da tela: o modelo depende de variáveis privadas criadas pela função `FISA174` (ID da apuração e modo), o que sugere que não. `[inferência]`

## Fontes

- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA174.PRW` — `FISA174` (linha ~18), `ModelDef` (linha ~55), `ViewDef` (linha ~104), `CriaCampos` (linha ~283), `LoadCrdDeb` (linha ~362), `LoadResumo` (linha ~425), `FSA174CLICK` (linha ~496), `x174Ajuste` (linha ~551), `Lin2F2K` (linha ~654), `x174Saldos` (linha ~744).
- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA174AJU.PRW` — `MenuDef` (linha ~45), `ModelDef` (linha ~72), `ViewDef` (linha ~110).
- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA174DET.PRW` — `FISA174DET` (linha ~16), `ModelDef` (linha ~61).
- `Livros Fiscais/Configurador de Tributos/Relatorios/FISR161.PRW` — uso de `F2M_DESCRI` e `F2M_VALOR` (linha ~118).

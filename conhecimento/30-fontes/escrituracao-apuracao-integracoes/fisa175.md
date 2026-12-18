---
titulo: FISA175 — Processamento da apuração e assistente de parâmetros (FISA175, FISA175WIZ)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175Processa (linha ~37)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175Query (linha ~178)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175RegrAp (linha ~355)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175ResApu (linha ~436)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175AtuSts (linha ~838)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175WIZ.PRW :: x175WEstru (linha ~173)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175WIZ.PRW :: x175WTRB (linha ~312)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175WIZ.PRW :: x175WValid (linha ~448)"
tags: [configurador-tributos, apuracao, processamento]
---

# FISA175 — Processamento da apuração e assistente de parâmetros

## Para que serve

`FISA175` é o **motor da apuração** dos tributos do Configurador: lê os tributos calculados (`F2D`), interpreta a regra de apuração de cada regra de cálculo e grava as tabelas de resultado. `FISA175WIZ` é o **assistente** que coleta período, filiais e tributos. Nenhum dos dois tem tela de cadastro: são chamados por [[fisa173]]. `[código]`

## Como acessar

- Não há nó na árvore do [[fisa170]]. A opção "Processar" de [[fisa173]] chama `FISA175WIZ()` e depois `x175Processa(aFil, aParams)`. `[código]`
- Parâmetros devolvidos pelo assistente, na ordem: data inicial, data final, seleciona filiais (`1`/`2`), tributos selecionados separados por `|`. `[código]`

## Tabelas e campos

Leitura: `F2D` (tributo calculado por item), `SFT` (livro fiscal por item), `F2B` (regra de cálculo), `F2E` (tributo), `F2G` (regra de apuração), `F2M` (ajustes manuais). Gravação: `F2H`, `F2I`, `F2J`, `F2K` (descritas em [[fisa173]]). `[código]`

Campos que sustentam o processamento: `[código]`

| Campo | Papel |
|---|---|
| `F2D_IDREL` | Liga o tributo calculado ao item do livro (`FT_IDTRIB`) |
| `F2D_TRIB` | Código da regra de cálculo que gerou o valor (comparado com `F2B_REGRA`) |
| `F2D_VALOR` | Valor do tributo, somado na apuração |
| `F2D_DTEXCL` | Se preenchido, o registro é ignorado |
| `FT_ENTRADA` | Data que define o período |
| `FT_TIPOMOV` | `E` entrada, `S` saída |
| `FT_TIPO` | `D` identifica devolução |
| `F2B_TRIB` | Tributo da regra; filtra pelos tributos selecionados |
| `F2B_RAPUR` | Código da regra de apuração (`F2G_CODIGO`) |
| `F2B_ALTERA` | Registros com valor `1` são descartados (quando o campo existe) |

## Regras e validações

**Assistente** (`FISA175WIZ`): `[código]`

- Data inicial e data final são obrigatórias, e a final não pode ser menor que a inicial.
- Pelo menos um tributo deve ser marcado.
- A lista de tributos só traz tributos (`F2E`) que tenham ao menos uma regra de cálculo (`F2B`) com regra de apuração existente (`F2G`).
- "Seleciona Filiais" vem com `2` (Não) por padrão.

**Processamento** (`x175Processa`), em transação única: `[código]`

1. Para cada tributo, cria o cabeçalho `F2H` do período (status inicial `4`) e copia para `F2I` os saldos credores com saldo final positivo da apuração anterior mais recente do mesmo tributo (a de maior data final anterior à data inicial informada), preservando a data de origem.
2. Para cada filial selecionada, executa a consulta de movimentos e, para cada grupo, chama `x175RegrAp` para decidir débito (`1`) ou crédito (`2`). Se a regra devolve vazio, o grupo é ignorado.
3. Grava ou acumula em `F2J` por apuração + regra de cálculo + tipo: o valor vai para `F2J_VLTRIB`, ou para `F2J_VLDEV` quando a nota é devolução.
4. Consolida cada apuração em `F2K` (`x175ResApu`) e define o status (`x175AtuSts`).

**Consolidação** (`x175ResApu`): `[código]`

- Linhas de débito: valor tributado soma em "débitos por saída"; devoluções somam em "estornos de débito".
- Linhas de crédito: valor tributado soma em "créditos por entrada"; devoluções somam em "estornos de crédito".
- Ajustes `F2M` do tipo `1` somam em "ajustes de débito"; do tipo `2`, em "ajustes de crédito".
- Total de débitos = débitos por saída + estornos de crédito + ajustes de débito. Total de créditos = créditos por entrada + estornos de débito + ajustes de crédito.
- Saldos anteriores são consumidos contra o total de débitos, em ordem de data de origem, e cada linha de `F2I` é atualizada com o utilizado e o saldo final.
- Se (total de débitos − saldo utilizado − total de créditos) for positivo, é o saldo devedor; senão, apura-se o saldo credor a transportar, e o crédito excedente do próprio período é gravado como nova linha de `F2I` com data de origem igual à data final da apuração.
- A consolidação é refeita a cada alteração de ajustes manuais; o saldo credor gerado pela própria apuração é apagado e regravado.

**Status** (`x175AtuSts`): saldo devedor → `1`, ou `2` se já há título em `F2L`, ou `5` se além disso foi contabilizado; saldo credor → `3`; sem saldo → `4`. `[código]`

## Valores de domínio

| Item | Valor | Significado |
|---|---|---|
| Seleciona Filiais (assistente) | `1` | Sim — abre a seleção de filiais |
| | `2` | Não — processa só a filial corrente (padrão) |
| Retorno de `x175RegrAp` / `F2J_TIPO` | `1` | Débito |
| | `2` | Crédito |
| | vazio | Movimento ignorado |

`[código]`

## Relação com a planilha modelo

| Coluna da planilha | Como a apuração usa |
|---|---|
| Regra de Apuração | `F2B_RAPUR` da regra de cálculo; decide o lado (débito/crédito) e se a regra entra na apuração |
| CFOP, CST, cClassTrib, Livro/Incidência | **Não são lidos** pela apuração do Configurador: ela soma `F2D_VALOR` por regra de cálculo, sem olhar CFOP ou CST |

`[código]` — conferido na consulta `"F2D"` de `x175Query`, que não referencia campos de CFOP, CST ou de escrituração.

## Pontos de atenção

- **O período é o da data de entrada no livro** (`FT_ENTRADA`), não o da emissão. `[código]`
- Tributo calculado cujo item não tenha registro em `SFT` com o mesmo `FT_IDTRIB` dentro do período não é apurado. `[inferência]` — a junção com `SFT` é externa, mas sem `FT_TIPOMOV` a regra de apuração devolve vazio.
- O cabeçalho só é criado (e a apuração só é consolidada) quando ainda não existe `F2H` para tributo + período; por isso o reprocessamento em [[fisa173]] exclui a apuração anterior antes de chamar o processamento. `[código]`
- Os registros de `F2J` são gravados na filial em processamento; o cabeçalho, os saldos e o resumo, na filial corrente (centralizadora). `[código]`
- O valor apurado é sempre o **valor do tributo** (`F2D_VALOR`); base e alíquota não participam. `[código]`
- Existe no assistente um parâmetro "Processamento: Centralizado/Individualizado" comentado no fonte, isto é, inativo. `[código]`

## A validar

- Como `F2D_DTEXCL` é preenchido (cancelamento ou exclusão de nota) — gravação fora dos fontes lidos; ver [[matxfis]].
- Comportamento quando a mesma regra de cálculo tem mais de um registro ativo em `F2B` com o mesmo `F2B_REGRA` na filial (por exemplo, versões por vigência): a junção por código poderia multiplicar valores. Não confirmado; depende de como [[fisa160]] versiona a regra.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW` — `x175Processa` (linha ~37), `x175Query` (linha ~178), `x175RegrAp` (linha ~355), `x175ResApu` (linha ~436), `x175GrvF2H` (linha ~602), `x175GrvF2J` (linha ~647), `x175GrvF2K` (linha ~696), `x175GrvF2I` (linha ~747), `x175Saldo` (linha ~795), `x175AtuSts` (linha ~838).
- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA175WIZ.PRW` — `FISA175WIZ` (linha ~21), `x175WEstru` (linha ~173), `x175WGetPar` (linha ~229), `x175WTRB` (linha ~312), `x175WValid` (linha ~448).

---
titulo: Regra de apuração — cumulativo, não cumulativo e o caminho do valor até o título
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA169.PRW :: FSA169CARG (linha ~136)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175Processa (linha ~37)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175Query (linha ~178)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175RegrAp (linha ~355)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175ResApu (linha ~436)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW :: FSA173TIT (linha ~386)"
tags: [configurador-tributos, apuracao, regra-de-apuracao, cumulativo, nao-cumulativo]
---

# Regra de apuração

## Resumo

A regra de apuração (`F2G`, cadastro [[fisa169]]) é o que transforma o valor de tributo calculado pelo Configurador em **débito ou crédito** na apuração do período. Ela é vinculada à regra de cálculo por `F2B_RAPUR` ([[fisa160]]). De fábrica existem duas: `000001` — tributo não cumulativo (saída debita, entrada credita) e `000002` — tributo cumulativo (saída debita, entrada não faz nada). A apuração ([[fisa173]] + [[fisa175]]) soma os valores por regra, aplica saldo credor anterior e ajustes manuais, e o saldo devedor pode virar título financeiro e guia de recolhimento.

## Como funciona

**1. De onde vêm os valores.** A apuração lê a tabela `F2D` (tributos genéricos calculados por item de documento), ligada ao livro fiscal por item (`SFT`) pelo identificador `FT_IDTRIB = F2D_IDREL`, e só considera itens cuja data de entrada no livro (`FT_ENTRADA`) cai no período. Linhas de `F2D` marcadas como excluídas (`F2D_DTEXCL` preenchido) ficam fora. `[código]`

**2. Qual regra vale.** O valor é ligado à regra de cálculo por `F2D_TRIB = F2B_REGRA`, a regra ao tributo por `F2B_TRIB = F2E_TRIB`, e a regra de cálculo à regra de apuração por `F2B_RAPUR = F2G_CODIGO`. Todas essas junções são internas: sem regra de apuração vinculada, o valor não é apurado. Registros de `F2B` com `F2B_ALTERA = '1'` são descartados. `[código]` Esses registros são as versões anteriores de regras que foram alteradas. `[inferência]` — o comentário da consulta equivalente da apuração do IPM diz "somente a regra válida"; a manutenção do campo está em [[fisa160]].

**3. Débito ou crédito.** Para cada grupo (filial, tipo de movimento, tipo de nota, regra), `x175RegrAp` decide: `[código]`

| Movimento (`FT_TIPOMOV`) | Tipo da nota (`FT_TIPO`) | Campo consultado em `F2G` | Resultado |
|---|---|---|---|
| Saída (`S`) | normal | `F2G_SAIDA` | `2` → débito; `3` → crédito; `1` → ignora |
| Entrada (`E`) | normal | `F2G_ENTRAD` | `2` → débito; `3` → crédito; `1` → ignora |
| Entrada (`E`) | devolução (`D`) — devolução de venda | `F2G_DEVOL = 2` e então `F2G_SAIDA` | mesmo lado da saída original, gravado como valor de devolução |
| Saída (`S`) | devolução (`D`) — devolução de compra | `F2G_DEVOL = 2` e então `F2G_ENTRAD` | mesmo lado da entrada original, gravado como valor de devolução |

O valor de devolução não soma no mesmo total da operação: vira **estorno**. Devolução de uma operação que debitou vira "estorno de débito" (soma nos créditos); devolução de uma operação que creditou vira "estorno de crédito" (soma nos débitos). `[código]`

**4. Resumo da apuração** (`x175ResApu`, gravado em `F2K`): `[código]`

- Total de débitos = débitos das operações + estornos de crédito + ajustes de débito.
- Total de créditos = créditos das operações + estornos de débito + ajustes de crédito.
- O saldo credor de períodos anteriores (`F2I`) é consumido contra o total de débitos, do mais antigo para o mais novo.
- Saldo devedor = total de débitos − saldo anterior utilizado − total de créditos, quando positivo; caso contrário apura-se saldo credor a transportar.
- O saldo credor gerado no período é gravado em `F2I` com data de origem igual ao fim do período e será transportado para a apuração seguinte do mesmo tributo.

**5. Título, contabilização e guia.** Com saldo devedor, a opção de gerar título em [[fisa173]] usa a regra financeira indicada para o tributo em [[fisa176]] (`F2N_RTIT`) e, se houver regra de guia (`F2N_RGGUIA`) com modo de geração pela apuração, cria também a guia de recolhimento (`SF6`). `[código]`

**O que significam "cumulativo" e "não cumulativo" aqui.** São apenas os nomes das duas regras de fábrica. A diferença efetiva é um campo: `F2G_ENTRAD = 3` (credita) na `000001` e `F2G_ENTRAD = 1` (sem ação) na `000002`. O cliente pode cadastrar outras combinações (por exemplo uma regra em que a entrada debita). `[código]`

## O que pode, o que deve e o que não pode

- **Deve**: toda regra de cálculo cujo tributo precisa ser apurado, gerar título ou guia pela apuração tem de ter `F2B_RAPUR` preenchido com um código existente em `F2G`. `[código]`
- **Pode**: deixar a regra sem efeito na apuração para um dos lados (valor `1`), criar regras de apuração próprias, apurar várias filiais em uma apuração centralizada na filial corrente. `[código]`
- **Não pode / não acontece**:
  - Valor de tributo sem item correspondente em `SFT` no período não é apurado (a junção com `SFT` traz o tipo de movimento; sem ele a regra de apuração devolve vazio). `[inferência]` — a junção é externa (`LEFT JOIN`) com o filtro de data na cláusula de junção, e `x175RegrAp` só reconhece `E` ou `S`.
  - A apuração não distingue CFOP, CST nem produto: tudo o que a regra de cálculo gerou em `F2D` no período entra, pelo lado definido na regra de apuração. `[código]`
  - Devolução com `F2G_DEVOL` diferente de `2` não entra. `[código]`

## Relação com a planilha modelo

- Coluna **Regra de Apuração** → `F2B_RAPUR` → código de `F2G` (`000001`, `000002` ou outro cadastrado). Na planilha aparece "código - descrição"; no ERP vale o código. `[inferência]` — o campo é comparado com `F2G_CODIGO`.
- Efeito prático por linha da planilha (cada linha é uma regra de um tributo para um CFOP):
  - Linha de **saída** com `000001` ou `000002`: o valor vira débito. `[código]`
  - Linha de **entrada** (CFOP 1/2/3xxx) com `000001`: o valor vira crédito. Com `000002`: o valor não entra na apuração. `[código]`
  - Linha de **devolução**: segue o lado da operação original e aparece como estorno. `[código]`
- A regra de apuração é da **regra de cálculo** (uma por regra `F2B`), não do CFOP. Se a planilha tiver, para o mesmo tributo, linhas com regras de apuração diferentes, serão necessárias regras de cálculo distintas. `[inferência]` — `F2B_RAPUR` é campo de cabeçalho da regra.

## A validar

- Se regras de cálculo "informativas" (que não devem ser recolhidas) devem ficar sem regra de apuração ou com uma regra de apuração toda "sem ação" — o efeito na apuração é o mesmo, mas pode haver validação de obrigatoriedade em [[fisa160]].
- Comportamento com notas canceladas ou excluídas: depende de `F2D_DTEXCL` ser preenchido e de o item sair de `SFT`; a gravação desses campos está fora dos fontes lidos (ver [[matxfis]]).
- Como a apuração do Configurador convive com as apurações legadas (ICMS, IPI, PIS/COFINS, EFD) para tributos que existem nos dois mundos; nos fontes lidos só há a função `F173ChkGNRE`, criada para evitar guia e título em duplicidade com a apuração de ICMS (FISA153).

## Fontes

- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA169.PRW` — `FSA169CARG` (linha ~136).
- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW` — `x175Processa` (linha ~37), `x175Query` caso `"F2D"` (linha ~190), `x175RegrAp` (linha ~355), `x175ResApu` (linha ~436).
- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW` — `FSA173TIT` (linha ~386), `F173ChkGNRE` (linha ~1053).
- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA176.PRW` — `ModelDef` (linha ~58).

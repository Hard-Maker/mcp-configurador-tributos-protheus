---
titulo: FISA173 — Apuração dos tributos genéricos
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW :: MenuDef (linha ~47)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW :: FSA173PROC (linha ~138)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW :: FSA173EDIT (linha ~285)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW :: FSA173EXCL (linha ~318)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW :: FSA173TIT (linha ~386)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW :: DelApur (linha ~621)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW :: GravaGNRE (linha ~994)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW :: x175AtuSts (linha ~838)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: legenda de F2H_STATUS (linha ~579)"
tags: [configurador-tributos, apuracao, titulo-financeiro, guia-de-recolhimento]
---

# FISA173 — Apuração dos tributos genéricos

## Para que serve

É a rotina de **apuração periódica** dos tributos calculados pelo Configurador. A partir dela o usuário processa a apuração de um ou mais tributos para um período, consulta e ajusta o resultado, e gera o **título financeiro**, a **contabilização** e a **guia de recolhimento** do saldo devedor. `[código]`

O cálculo em si é feito por [[fisa175]]; a tela de resultado é [[fisa174]]; a regra que define débito e crédito é a de [[fisa169]] (conceito em [[regra-de-apuracao]]); a regra de título e de guia por tributo é a de [[fisa176]].

## Como acessar

- Árvore do [[fisa170]]: Regras Fiscais → Apuração → **Apuração dos Tributos Genéricos** (nó `063`, alias `F2H`). `[código]`
- Função: `FISA173()`. Abre um browse sobre `F2H`, um registro por tributo e período apurado. `[código]`
- Opções do menu: `[código]`

| Opção | Função | Observação |
|---|---|---|
| Processar | `FSA173PROC` | Abre o assistente de parâmetros (`FISA175WIZ`) e processa |
| Visualizar | `FSA173VIS` | Abre [[fisa174]] em modo de consulta |
| Editar | `FSA173EDIT` | Abre [[fisa174]] para lançar ajustes manuais |
| Excluir | `FSA173EXCL` | Exclui a apuração e, se houver, título e guia |
| Gerar Título Financeiro e Guia de Recolhimento | `FSA173TIT("1")` | Só aparece se existir a função do Financeiro `FGrvImpFi` |
| Gerar Título Financeiro/Contabilização e Guia de Recolhimento | `FSA173TIT("2")` | Idem |
| Contabilizar Título Gerado | `FSA173TIT("3")` | Idem |
| Visualizar Título Gerado | `FSA173VTIT` | Idem |
| Relatório de Conferência de Apuração | `FISR161` | Só aparece se a função existir |

## Tabelas e campos

Tabelas gravadas pela apuração (a rotina [[fisa175]] grava; esta rotina exclui): `[código]`

| Alias | Conteúdo | Campos citados no fonte |
|---|---|---|
| `F2H` | Cabeçalho da apuração: um registro por tributo e período | `F2H_FILIAL`, `F2H_ID` (UUID), `F2H_TRIB` (código do tributo, `F2E_TRIB`), `F2H_DTINI`, `F2H_DTFIN`, `F2H_STATUS` |
| `F2I` | Saldos credores da apuração (transportados e gerados) | `F2I_ID`, `F2I_IDAPUR`, `F2I_TPSLD`, `F2I_SLDINI`, `F2I_SLDUTI`, `F2I_SLDFIN`, `F2I_DTORI` |
| `F2J` | Valores apurados por regra de cálculo e por lado (débito/crédito) | `F2J_ID`, `F2J_IDAPUR`, `F2J_RAPUR` (ID da regra de apuração), `F2J_RTRIB` (ID da regra de cálculo), `F2J_TIPO`, `F2J_VLTRIB`, `F2J_VLDEV` |
| `F2K` | Resumo da apuração (as 12 linhas da aba Resumo) | `F2K_ID`, `F2K_IDAPUR`, `F2K_OPTRIB`, `F2K_ESTCRD`, `F2K_AJUDEB`, `F2K_TOTDEB`, `F2K_SLDANT`, `F2K_SLDUTI`, `F2K_OPCRED`, `F2K_ESTDEB`, `F2K_AJUCRD`, `F2K_TOTCRD`, `F2K_SLDDEV`, `F2K_SLDATU` |
| `F2L` | Vínculo da apuração com o título financeiro gerado | `F2L_ID`, `F2L_IDAPUR`, `F2L_CHVFK7` (chave do título na `FK7`), `F2L_RFIN` (regra financeira usada) |
| `F2M` | Ajustes manuais de débito e de crédito (ver [[fisa174]]) | `F2M_ID`, `F2M_IDRAPU` (ID do resumo `F2K`), `F2M_TPAJUS`, `F2M_DESCRI`, `F2M_VALOR` |

Tabelas lidas ou gravadas em outros módulos: `F2N` (regra de título e guia por tributo, [[fisa176]]), `CJ4` (regra de guia, cadastro `FISA160L`), `FK7`/`SE1`/`SE2` (título financeiro), `SF6` (guia de recolhimento, via modelo `MATA960`), `SX5` tabela `09` chave `FIS` (lote contábil). `[código]`

## Regras e validações

**Processar** (`FSA173PROC`): `[código]`

1. O assistente pede data inicial, data final, se seleciona filiais e quais tributos apurar (detalhes em [[fisa175]]).
2. Se já existe apuração de algum dos tributos em período que contenha a data inicial ou a data final informada, o sistema lista os tributos e pergunta se deve reprocessar.
3. No reprocessamento, se a apuração anterior tem título: verifica se o título pode ser excluído (funções do Financeiro `FaCanDelCR`/`FaCanDelCP`). Havendo título com baixa, **o reprocessamento é interrompido**. Sem baixa, pede confirmação e exclui os títulos; se a apuração estava contabilizada (status `5`), estorna a contabilização antes.
4. Exclui a apuração anterior (todas as tabelas e as guias) e processa de novo.
5. Com "Seleciona Filiais = Sim" abre a seleção de filiais (`MatFilCalc`); caso contrário processa só a filial corrente. A apuração fica gravada na filial corrente, que funciona como centralizadora.
6. Ao final, se apenas um tributo foi selecionado, abre direto a tela de edição.

**Editar** (`FSA173EDIT`): bloqueada quando a apuração já tem título (status `2` ou `5`). A edição roda em transação: quando a tela devolve `1`, a transação é desarmada e os ajustes lançados são desfeitos; caso contrário o status é recalculado. `[código]` O retorno `1` corresponde ao cancelamento da tela. `[inferência]` — é o comportamento padrão de `FWExecView` e condiz com o comentário do fonte ("caso contrário deverá fazer rollback").

**Excluir** (`FSA173EXCL`): pede confirmação; se há título sem baixa, pede segunda confirmação e exclui o título; se há título com baixa, **não exclui**. Estorna a contabilização quando o status é `5`. A exclusão apaga fisicamente (comando `DELETE`) os registros de `F2I`, `F2J`, `F2M`, `F2K`, `F2L` e `F2H` da apuração, e exclui pelo modelo `MATA960` as guias `SF6` cujo `F6_IDNF` é o ID da apuração. `[código]`

**Gerar título** (`FSA173TIT`): `[código]`

- Só gera com status `1` (saldo devedor, sem título). Para os demais status mostra aviso: sem saldo devedor (status `3` e `4`), título já gerado (`2`), título já gerado e contabilizado (`5`).
- Exige regra de título cadastrada para o tributo em [[fisa176]] (`F2N_RTIT`); sem ela avisa e não gera. Se a função `FinFKKVig` existir, exige também que a regra financeira esteja vigente e ativa na data-base.
- Valor do título = saldo devedor do resumo (`F2K_SLDDEV`). O título é criado pela função do Financeiro `FGrvImpFi`, com origem `FISA173` e histórico "tributo - DE data inicial A data final".
- Guia: se o tributo tem regra de guia em [[fisa176]] (`F2N_RGGUIA`), a regra existe em `CJ4` e `CJ4_MODO = "2"`, grava uma guia em `SF6` (`GravaGNRE`) com o mesmo número do título, tipo de imposto `E`, valor do saldo devedor, UF de `MV_ESTADO`, mês e ano de referência da data-base, `F6_IDNF` = ID da apuração e vencimento no primeiro dia útil do mês seguinte (ou a data devolvida por `xFisDtGnre`, se existir). Com `CJ4_VTELA = "1"` a guia abre para conferência.
- Título criado: grava o vínculo em `F2L` e muda o status para `2`. Na opção com contabilização, executa o lançamento padrão `767` e o status vai para `5`.
- A opção "Contabilizar Título Gerado" só atua em apuração com status `2`.
- O estorno de contabilização (na exclusão e no reprocessamento) usa o lançamento padrão `768`.

## Valores de domínio

`F2H_STATUS` — calculado por `x175AtuSts`; rótulos na legenda do browse em [[fisa170]]: `[código]`

| Valor | Significado |
|---|---|
| `1` | Saldo devedor — não gerou título |
| `2` | Saldo devedor — título gerado |
| `3` | Saldo credor |
| `4` | Sem saldos (também é o status inicial ao criar o cabeçalho) |
| `5` | Título gerado e contabilizado |

`F2J_TIPO`: `1` = débito; `2` = crédito. `[código]`

`F2M_TPAJUS`: `1` = ajuste de débito; `2` = ajuste de crédito. `[código]`

`F2I_TPSLD`: o fonte só grava e lê o valor `1` (saldo credor). `[código]`

## Relação com a planilha modelo

- A planilha não tem coluna que alimente esta rotina diretamente; ela consome o que a coluna **Regra de Apuração** definiu em cada regra de cálculo (`F2B_RAPUR`, ver [[fisa169]]). `[inferência]` — a rotina não tem cadastro próprio de parâmetros por regra.
- Para que a apuração de um tributo da planilha gere título e guia, falta à planilha a informação da **regra de título da apuração** por tributo ([[fisa176]]): é configuração por tributo, não por linha/CFOP. `[inferência]` — `F2N` tem um registro por tributo.

## Pontos de atenção

- A apuração é por **tributo** (`F2E_TRIB`), somando todas as regras de cálculo daquele tributo que tenham regra de apuração. `[código]`
- A verificação de apuração já existente testa se a data inicial **ou** a data final informada cai dentro de uma apuração gravada. Um período novo que englobe por inteiro uma apuração antiga (começa antes e termina depois) não é detectado por esse teste. `[inferência]` — leitura da condição da consulta `"F2H"` em `x175Query`.
- Títulos gerados ficam com origem `FISA173` e podem ser a pagar (`SE2`) ou a receber (`SE1`), conforme o que o Financeiro gravar na `FK7`. `[código]`
- A exclusão das tabelas da apuração é física, não lógica. `[código]`
- Os botões de título só existem se o ambiente tiver a função `FGrvImpFi` (Financeiro com regras financeiras `FKK`). `[código]`

## A validar

- Composição real do índice 1 de `F2H`: os comentários do fonte divergem entre si (`F2H_FILIAL+F2H_TRIB+DTOS(F2H_DTINI)+...` em um ponto, `F2H_FILIAL+DTOS(F2H_DTINI)+DTOS(F2H_DTFIN)+F2H_TRIB+F2H_ID` em outro) e a função `F173ChkGNRE` pesquisa por filial + data inicial + tributo.
- Rótulos de `CJ4_MODO` (o fonte só mostra que `2` é o modo em que a guia nasce na apuração) — cadastro `FISA160L`.
- Tipo, prefixo, natureza e vencimento do título: são definidos pela regra financeira (`FKK`) e por `FGrvImpFi`, fora dos fontes lidos.
- Configuração dos lançamentos padrão `767` e `768` no ambiente.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA173.PRW` — `FISA173` (linha ~21), `MenuDef` (linha ~47), `FSA173PROC` (linha ~138), `FSA173VIS` (linha ~267), `FSA173EDIT` (linha ~285), `FSA173EXCL` (linha ~318), `FSA173TIT` (linha ~386), `x173GetFil` (linha ~537), `DelTAb` (linha ~594), `DelApur` (linha ~621), `DelGuia` (linha ~652), `ChkApur` (linha ~697), `x173PrcF2L` (linha ~729), `DelTit` (linha ~755), `x173Contab` (linha ~817), `x173PosTit` (linha ~872), `FSA173VTIT` (linha ~915), `x173VisTit` (linha ~939), `GravaGNRE` (linha ~994), `F173ChkGNRE` (linha ~1053).
- `Livros Fiscais/Configurador de Tributos/Apuracao/FISA175.PRW` — `x175Query` caso `"F2H"` (linha ~270), `x175AtuSts` (linha ~838).
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW` — legenda de `F2H_STATUS` (linha ~579), nó `063` (linha ~818).
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA160L.prw` — campos `CJ4_MODO` e `CJ4_VTELA` (linhas ~79 e ~168).
- `Livros Fiscais/Configurador de Tributos/Relatorios/FISR161.PRW` — campos de `F2M` usados no relatório (linha ~118).

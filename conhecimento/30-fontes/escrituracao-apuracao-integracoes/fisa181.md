---
titulo: FISA181 — Regra de Ajuste de Lançamento
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISA181.PRW :: ModelDef (linha ~60)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISA181.PRW :: ViewDef (linha ~143)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISA181.PRW :: XTabelaLanc (linha ~483)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISA181.PRW :: VldCodLan (linha ~689)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: MontaTree (linha ~426) e FSA170FUNC (linha ~767)"
tags: [configurador-tributos, ajuste-de-lancamento, codigo-de-ajuste, sped-fiscal, cbenef]
---

# FISA181 — Regra de Ajuste de Lançamento

## Para que serve

Cadastra a ligação entre uma **regra de cálculo** do Configurador e os **códigos de lançamento** que ela deve gerar no documento fiscal: códigos de ajuste da apuração, valores declaratórios, ajustes por documento e ajustes de IPI. `[código]` É o que substitui, para tributos calculados pelo Configurador, a amarração de códigos de lançamento que no legado fica na TES. `[inferência]` — a geração do Configurador roda antes da leitura dos lançamentos da TES e os dois caminhos convivem ([[calcodlan]]).

Cada linha diz: para a regra de cálculo X, gerar o código Y da tabela Z, com tal valor, em tal tipo de operação, com tais mensagens. A geração em si está em [[calcodlan]]; a visão de conjunto, incluindo cBenef, em [[codigos-de-ajuste-e-cbenef]].

## Como acessar

Árvore do [[fisa170]], pasta **Regra de Ajuste de Lançamento** → item **Regra de Ajuste de Lançamento** (nó `046`). O fonte do [[fisa170]] lista a rotina como "Regras de Lançamento". `[código]` A rotina exige as tabelas `CJ9` e `CJA` no dicionário; sem elas avisa "Dicionário desatualizado". `[código]` O modelo é publicado como recurso REST (`FISA181`). `[código]`

Tela: cabeçalho da regra e três abas sobre a mesma grade de itens — **Lançamentos**, **Valores** e **Mensagens**. `[código]`

## Tabelas e campos

**`CJ9` — cabeçalho da regra de ajuste** `[código]`

| Campo | Título na tela | Observação |
|---|---|---|
| `CJ9_CODREG` | Código da Regra de Ajuste | Só editável na inclusão |
| `CJ9_DESCR` | Descrição da Regra de Ajuste de Lançamento | |
| `CJ9_VIGINI`, `CJ9_VIGFIM` | Data início e fim da vigência da regra | |
| `CJ9_ID` | (oculto) | Identificador interno; liga os itens ao cabeçalho |

**`CJA` — itens (um por código de lançamento)** `[código]`

| Aba | Campo | Título na tela | Observação |
|---|---|---|---|
| Lançamentos | `CJA_CODTAB` | Tabela de Lançamento | Obrigatório; ver domínio |
| Lançamentos | `CJA_CODLAN` | Código de Lançamento | Obrigatório; consulta e validação mudam conforme a tabela |
| Lançamentos | `CJA_VIGINI`, `CJA_VIGFIM` | Início e fim da vigência do lançamento | Início obrigatório |
| Lançamentos | `CJA_REGCAL` | Regra Tributária | Obrigatório; regra de cálculo que dispara o lançamento |
| Lançamentos | `CJA_GUIA` | Gera Guia | Opcional; regra de guia (`CJ4`) |
| Lançamentos | `CJA_TITULO` | Gera Título | Opcional; regra financeira (`FKK`) |
| Lançamentos | `CJA_TITGUI` | Modo Agrp. Guia e Título | Opcional |
| Lançamentos | `CJA_GERMSG` | Tipo de Mensagem | Opcional; ver domínio |
| Lançamentos | `CJA_OPER` | Operação | Opcional; ver domínio |
| Lançamentos | `CJA_CNTRL` | UF da Operação | Opcional; ver domínio |
| Valores | `CJA_NFBASE` | Imprime Base | Obrigatório |
| Valores | `CJA_NFALIQ` | Imprime Alíquota | Obrigatório |
| Valores | `CJA_VALOR` | Considera Valor | Qual valor do tributo vira o valor do lançamento |
| Valores | `CJA_VLOUTR` | Considera Valor Outros | Idem, para o campo "outros valores" |
| Mensagens | `CJA_CODMSG` | Cód Msg. Lançamento | Mensagem de [[fisa178]] |
| Mensagens | `CJA_CODCPL` | Cód Msg. de Complemento | Mensagem de [[fisa178]] |
| Mensagens | `CJA_TXTDSC` | Cód Msg Descrição | Mensagem de [[fisa178]] |

Tabelas consultadas para validar o código: `CDO`, `CDY`, `CC6`, `CCK`. `[código]`

## Regras e validações

- Não pode haver duas regras com o mesmo código e vigência sobreposta ("Regra já cadastrada para a vigência informada"). `[código]`
- O código da regra não aceita os caracteres `* / - + ( )` nem espaço, e não pode repetir código já existente. `[código]`
- Trocar a tabela de lançamento limpa o código e as datas de vigência da linha; trocar a regra tributária limpa "Considera Valor" e "Considera Valor Outros". `[código]`
- O código de lançamento precisa existir na tabela correspondente; se não existir, o campo é limpo. `[código]`
- `CJA_GUIA` só aceita código existente em `CJ4`; `CJA_TITULO`, em `FKK`; as três mensagens, em `CJ8`. `[código]`

## Valores de domínio

**`CJA_CODTAB` — Tabela de Lançamento** `[código]`

| Valor | Rótulo na tela | Tabela validada | Consulta |
|---|---|---|---|
| `01` | Tabela 5.1.1 | `CDO` (`CDO_CODAJU`) | `CDO` |
| `02` | Tabela 5.2 | `CDY` (`CDY_CODAJU`) | `CDY` |
| `03` | Tabela 5.3 | `CC6` (`CC6_CODLAN`) | `CC6` |
| `04` | Tabela IPI 4.5.4 | `CCK` (`CCK_CODAJU`) | `AJCCK` |

Correspondência com o SPED Fiscal: 5.1.1 são os ajustes da apuração do ICMS; 5.2, as informações adicionais e valores declaratórios; 5.3, os ajustes provenientes de documento fiscal; 4.5.4, os ajustes da apuração do IPI. `[inferência]` — numeração das tabelas do leiaute do SPED Fiscal; o fonte só traz os rótulos.

**`CJA_GERMSG` — Tipo de Mensagem:** `01` Cód. Lanc. Período; `02` Cód. Lanc. por Nota; `03` Cód. Lanc. por Item. `[código]`

**`CJA_OPER` — Operação:** `01` Entrada; `02` Saída; `03` Devolução. Vazio vale para todas. `[código]`

**`CJA_CNTRL` — UF da Operação:** `01` UF Origem; `02` UF Destino. Vazio não confere UF. `[código]`

**`CJA_VALOR` e `CJA_VLOUTR`:** o cálculo lê os três primeiros caracteres — `BAS` base, `ALQ` alíquota, `VAL` valor do tributo, `ISE` isento, `OUT` outros, `DIF` diferido. `[código]` — lido em [[calcodlan]]; a lista de opções da tela vem do dicionário.

## Relação com a planilha modelo

| Coluna da planilha | Relação |
|---|---|
| (regra de cálculo) | `CJA_REGCAL` aponta para a regra de cálculo de cada linha da planilha que tenha benefício, ajuste ou valor declaratório. `[código]` |
| cClassTrib / CST | Não têm relação com esta rotina; vêm da regra de escrituração ([[integracao-xml-nfe-ibs-cbs-is]]). `[código]` |
| (sem coluna) Código de ajuste / cBenef | A planilha citada no projeto não tem coluna para código de ajuste. Operações com benefício de ICMS (isenção, redução, diferimento, crédito presumido) precisam de uma linha em `CJA` além da regra de cálculo. `[inferência]` — colunas informadas no briefing do projeto; ver [[codigos-de-ajuste-e-cbenef]]. |

## Pontos de atenção

- O vínculo é pela **regra de cálculo**, não pelo tributo: duas regras do mesmo tributo podem gerar códigos diferentes. `[código]`
- O controle de UF compara a UF da operação com os **dois primeiros caracteres do código de lançamento**. Para a tabela `04` (IPI) o controle de UF é ignorado. `[código]` — em [[calcodlan]].
- Regra e linha têm vigências independentes (`CJ9` e `CJA`); as duas precisam cobrir a data de emissão. `[código]`

## A validar

- Opções de `CJA_VALOR`, `CJA_VLOUTR`, `CJA_NFBASE`, `CJA_NFALIQ` e `CJA_TITGUI` no dicionário.
- Onde `CJA_GUIA`, `CJA_TITULO` e `CJA_TITGUI` são consumidos (geração de guia e título por lançamento): não localizado nos fontes lidos.
- Uso da tabela `04` (IPI): um comentário do fonte a chama de "reservado".
- Rotinas que mantêm `CDO`, `CDY`, `CC6` e `CCK` (cadastros de códigos do SPED, fora deste recorte).

## Fontes

- `Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISA181.PRW` — `FISA181` (linha ~21), `ModelDef` (linha ~60), `ViewDef` (linha ~143), `VALIDACAO` (linha ~322), `VldCodigo` (linha ~442), `XTabelaLanc` (linha ~483), `X181ChgF3` (linha ~503), `CboxTpMsg` (linha ~556), `CboxOper` (linha ~647), `CboxUF` (linha ~663), `VldCodLan` (linha ~689), `existCodAju` (linha ~728).
- `Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW` — lista de rotinas (linha ~255), `MontaTree` (nós `045` e `046`, linhas ~424–426), `FSA170FUNC` (linhas ~762–771).
- `Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/CALCODLAN.PRW` — `BusCodLan` (linha ~207), para o significado dos campos.

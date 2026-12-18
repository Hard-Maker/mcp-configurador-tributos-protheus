---
titulo: CALCODLAN — Geração dos códigos de lançamento do Configurador
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/CALCODLAN.PRW :: RetCodAp (linha ~18)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/CALCODLAN.PRW :: BusCodLan (linha ~207)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/CALCODLAN.PRW :: ExecCja (linha ~419)"
  - "Fonte: Livros Fiscais/IMPXFIS.prw :: xMaFisAjIt (linha ~8856)"
  - "Fonte: Livros Fiscais/IMPXFIS.prw :: xFisCDA (linhas ~2028 e ~2163)"
tags: [configurador-tributos, ajuste-de-lancamento, codigo-de-ajuste, sped-fiscal, cda, cdv]
---

# CALCODLAN — Geração dos códigos de lançamento do Configurador

## Para que serve

É a biblioteca que, na gravação do documento fiscal, transforma as regras de [[fisa181]] em **lançamentos** do documento. Para cada tributo do Configurador calculado no item, procura as linhas de `CJA` daquela regra de cálculo e monta um lançamento com código, base, alíquota, valor e mensagens. `[código]` Não tem tela.

## Como acessar

Chamada pelo motor de livros fiscais: `IMPXFIS.prw :: xMaFisAjIt` chama `RetCodAp` uma vez por documento e `BusCodLan` uma vez por item, **antes** de ler os lançamentos da TES. `[código]` A gravação fica em `xFisCDA`. `[código]`

## Tabelas e campos

| Alias | Papel |
|---|---|
| `CJ9`, `CJA` | Regras de ajuste de lançamento ([[fisa181]]); lidas `[código]` |
| `CDY` | Cadastro de códigos da tabela 5.2; dá a descrição (`CDY_DESCR`) e o tipo de lançamento (`CDY_TPLANC`) `[código]` |
| `CC6`, `CDO` | Cadastros de códigos das tabelas 5.3 e 5.1.1; lido o indicador de substituição (`CC6_SUBST`, `CDO_SUBST`) `[código]` |
| `CDA` | Lançamentos do documento (por item); gravada por `xFisCDA` `[código]` |
| `CDV` | Lançamentos da tabela 5.2 (valores declaratórios) do documento; gravada por `xFisCDA` `[código]` |

Campos gravados a partir do Configurador: `CDA_CODLAN` / `CDV_CODAJU` (código), `CDA_REGCAL` / `CDV_REGCAL` (regra de cálculo de origem), `CDA_VLOUTR`, `CDA_CODMSG`, `CDA_CODCPL`, `CDA_TXTDSC`, `CDA_OPBASE`, `CDA_OPALIQ`, `CDA_AGRLAN` (e os equivalentes em `CDV`), `CDA_ORIGEM`, `CDA_TPLANC`, `CDA_IFCOMP`, `CDV_TPLANC`, `CDV_PCLANC`. `[código]`

## Regras e validações

**Pré-requisito** (`ExecCja`): o mecanismo só liga se existirem no dicionário os campos de `CJ9`, `CJA` e os campos novos de `CDA` e `CDV` (entre eles `CDA_REGCAL`, `CDA_AGRLAN`, `CDV_REGCAL`, `CDV_AGRLAN`). E só roda se o documento tiver algum tributo calculado pelo Configurador. `[código]`

**Carga das regras** (`RetCodAp`): `[código]`

- reúne as siglas de todos os tributos do Configurador presentes nos itens do documento;
- busca as linhas de `CJA` cuja regra tributária (`CJA_REGCAL`) esteja nessa lista, com `CJ9` e `CJA` vigentes na **data de emissão** (vigência final vazia vale como aberta);
- guarda o resultado em memória, indexado pela regra.

A "sigla" comparada com `CJA_REGCAL` é o código da regra de cálculo (`F2B_REGRA`). `[inferência]` — o campo se chama "Regra Tributária" em [[fisa181]], e a apuração liga o tributo do item à regra por esse mesmo código ([[regra-de-apuracao]]); a montagem da sigla no motor não foi lida.

**Geração por item** (`BusCodLan`), para cada tributo do item e cada linha de `CJA` da regra: `[código]`

1. **Controle de operação** (`CJA_OPER`): `01` só em entrada que não seja devolução; `02` só em saída que não seja devolução; `03` só em devolução; vazio, sempre.
2. **Controle de UF** (`CJA_CNTRL`), exceto para a tabela `04`: `01` exige que a UF de origem seja igual aos dois primeiros caracteres do código de lançamento; `02`, a UF de destino; vazio, não confere.
3. **Valor do lançamento** (`CJA_VALOR`) e **outros valores** (`CJA_VLOUTR`): conforme os três primeiros caracteres — `BAS` base do tributo, `ALQ` alíquota, `VAL` valor, `ISE` valor isento do livro, `OUT` valor outros do livro, `DIF` valor diferido do livro.
4. O lançamento **só é gerado se o valor ou o "outros valores" for maior que zero**.
5. Base e alíquota do lançamento são sempre as do tributo; `CJA_NFBASE` e `CJA_NFALIQ` seguem junto como indicadores.

**Classificação do lançamento.** `[código]`

| `CJA_CODTAB` | Origem gravada (`CDA_ORIGEM`) | Tipo (`CDA_TPLANC`) | Tabela de destino |
|---|---|---|---|
| `01` (5.1.1) | `2` | `1` | `CDA` |
| `02` (5.2) | `4` | `1` | `CDV` |
| `03` (5.3) | `1` | `2` | `CDA` |
| `04` (IPI 4.5.4) | `3` | `1` | `CDA` |

- Todo lançamento do Configurador leva a marca `CONFIG` na informação complementar e "calculado pelo sistema" (`1`). `[código]`
- Um código que já veio do Configurador para o item **não é repetido** quando o mesmo código também está amarrado à TES. `[código]`
- Se o código da tabela 5.2 tem tipo de lançamento `1` (crédito presumido), o percentual do lançamento recebe a alíquota do tributo. `[código]` Tipos, segundo o comentário do fonte: `1` crédito presumido, `2` isenção, `3` redução de base de cálculo. `[código]`
- **Substituição dentro do período:** em saída com documento de origem, se o código tem `CC6_SUBST` ou `CDO_SUBST` igual a `2` e a nota original é do mesmo mês, o lançamento do documento original é excluído de `CDA` quando o novo é gravado. `[código]`

**Mensagens.** As três mensagens da linha (`CJA_TXTDSC`, `CJA_CODCPL`, `CJA_CODMSG`) seguem com o lançamento; depois da gravação, [[fisxdescr]] troca as referências pelo valor do documento e grava o texto final em `CJL`. `[código]` Pelos comentários do fonte, destinam-se respectivamente ao registro 0460 e aos registros de observação e de ajuste por documento do SPED. `[código]` — comentário "Bloco 0460", "Bloco X195", "Bloco X197".

## Valores de domínio

Ver [[fisa181]] para `CJA_CODTAB`, `CJA_OPER`, `CJA_CNTRL`, `CJA_GERMSG`, `CJA_VALOR` e `CJA_VLOUTR`.

## Relação com a planilha modelo

| Coluna da planilha | Relação |
|---|---|
| CFOP | O CFOP do item é copiado para o lançamento (`CDV_CFOP`), mas não é critério de geração. `[código]` |
| Livro/Incidência | As opções `ISE`, `OUT` e `DIF` leem os valores que a regra de escrituração jogou em isento, outros e diferido. Um ajuste de isenção só nasce se a escrituração do tributo colocar valor em "isento". `[código]` |
| Regra (código) | É a chave da geração (`CJA_REGCAL`). `[inferência]` — ver acima. |

## Pontos de atenção

- Benefício sem valor não gera lançamento: se a regra de escrituração não levar valor à coluna escolhida em `CJA_VALOR`, nada é gravado, e o cBenef dependente desse lançamento também não aparece ([[codigos-de-ajuste-e-cbenef]]). `[código]` para a condição; `[inferência]` para o efeito no cBenef — o XML lê `CDA`/`CDV`.
- A vigência é testada pela data de emissão do documento. `[código]`
- O simulador devolve esses lançamentos em `lancamentos_por_item` ([[fisa170a]]), o que permite conferir o código sem gravar documento. `[código]`

## A validar

- Composição exata da sigla do tributo no item (`TG_IT_SIGLA`) no motor ([[matxfis]]).
- Leitura de `CDA`/`CDV` pelo SPED Fiscal e pela apuração de ICMS para os lançamentos de origem `CONFIG` (fontes do SPED não lidos neste ponto).
- Efeito de `CJA_NFBASE` e `CJA_NFALIQ` ("Imprime Base", "Imprime Alíquota") na escrituração.
- Efeito de `CJA_GERMSG` / `CDA_AGRLAN` (período, nota ou item) na geração dos registros.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/CALCODLAN.PRW` — `RetCodAp` (linha ~18), `BusCodLan` (linha ~207), `ExecCja` (linha ~419), `CheckCDADocOriginal` (linha ~483), `DeleteCDAOrig` (linha ~525).
- `Livros Fiscais/IMPXFIS.prw` — `xMaFisAjIt` (linhas ~8856–8874), `xFisCDA` (linhas ~2028, ~2085–2124, ~2163–2220) — consultado para entender chamada e gravação.
- `Livros Fiscais/matxdef.ch` — posições do tributo genérico no item (linha ~2955).

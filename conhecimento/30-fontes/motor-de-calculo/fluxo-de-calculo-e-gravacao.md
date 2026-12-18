---
titulo: Fluxo do cálculo do item — do acionamento à gravação
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/matxfis.prx :: MaFisIni (linha ~423)"
  - "Fonte: Livros Fiscais/matxfis.prx :: MaFisRecal (linha ~3282)"
  - "Fonte: Livros Fiscais/matxfis.prx :: MaFisTG (linha ~13791)"
  - "Fonte: Livros Fiscais/IMPXFIS.prw :: xFisTrbGen (linha ~8433)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisTribGen (linha ~101)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisGrvTrbGen (linha ~2012)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisGrvCJ3 (linha ~2115)"
tags: [configurador-tributos, motor-de-calculo, fluxo, gravacao, f2d, cj3, idtrib]
---

# Fluxo do cálculo do item — do acionamento à gravação

## Resumo

O Configurador é acionado de dentro do recálculo fiscal do item (`MaFisRecal`, em `MATXFIS`), **depois** do cálculo legado: enquadra as regras, calcula, escritura, e então devolve os valores aos tributos legados correspondentes. [código]
O motor propriamente dito está no fonte `CONFXFIS.prw`; `IMPXFIS.prw` só tem funções de passagem (`xFis…`). [código]
Na gravação do documento, cada item recebe um ID que liga o item (`D1_IDTRIB`, `D2_IDTRIB`, `FT_IDTRIB`) aos tributos calculados (`F2D`) e à escrituração (`CJ3`). [código]

## Como funciona

### 1. Preparação pela rotina chamadora

- A rotina verifica se pode usar tributos genéricos com `ChkTrbGen(alias, campo)` — por exemplo `ChkTrbGen("SD1","D1_IDTRIB")` na entrada e `ChkTrbGen("SD2","D2_IDTRIB")` na saída — e passa o resultado como parâmetro 33 de `MaFisIni`. [código]
- `MaFisIni` registra no cabeçalho fiscal: se há regra `F2B` na filial (`NF_TEMF2B`), se a rotina está preparada (`NF_CALCTG`), se o participante consta em algum perfil de participante (`NF_PERF_PART`) e se devem ser consideradas regras em teste (`NF_F2B_TESTE`, parâmetro 37, usado pelo simulador). [código]
- Cada item recebe, ao ser criado em memória, um identificador único (`IT_ID_TRBGEN`). [código]

### 2. Recálculo do item (`MaFisRecal`)

A cada alteração de campo do item ou do cabeçalho:

1. Executa o cálculo legado do campo alterado. [código]
2. Se há regra `F2B` e o item não é apenas carregado de um documento gravado, chama o Configurador (`xFisTrbGen` → `FisTribGen`). [código]
3. Arredonda base e valor dos tributos genéricos. [código]
4. Refaz totais e dependentes se alguma regra de escrituração altera total ou duplicata. [código]
5. Reexecuta as funções legadas dos tributos que o Configurador passou a cobrir, ou deixou de cobrir, para copiar os valores para os campos legados. [código]
6. Recalcula IBS/CBS (dependem dos valores legados finais) e trata o IR progressivo. [código]

### 3. Dentro do Configurador (`FisTribGen`)

1. **Documento com origem** (devolução, beneficiamento, nota de crédito de retorno, com item de origem informado): carrega os tributos da nota original e proporcionaliza (ver [[devolucao-cst-e-escrituracao]]). [código]
2. **Demais documentos**: se o campo alterado é um dos que definem o enquadramento, refaz a consulta de regras (ver [[enquadramento-de-regras]]) e monta um tributo genérico por regra enquadrada. [código]
3. Calcula cada tributo (`FisCalcTG`): fórmula de valor, que resolve base, alíquota e os tributos de que depende (ver [[aplicacao-de-base-aliquota-e-indices]]). [código]
4. Escritura cada tributo (`FisLivroTG`), se houver regra de escrituração (ver [[escrituracao-diferimento-e-parcela-reduzida]]). [código]
5. Valida limites mínimo/máximo (podendo remover o tributo) e anexa os dados adicionais da regra de escrituração. [código]

Outros modos de chamada: alteração manual de base, alíquota ou valor de um tributo genérico recalcula só aquele tributo e os seus dependentes; alteração de campo que não muda o enquadramento recalcula todos os tributos já enquadrados sem refazer a consulta. [código]

A ordem de cálculo entre tributos não depende do cadastro: quando a fórmula de um tributo cita outro (`VAL:`, `BAS:`, `ALQ:`), o motor calcula o citado na hora. [código]

### 4. Gravação do documento

- Para cada item, a rotina chama `MaFisTG(1, alias, item)` e grava o retorno em `D1_IDTRIB` (entrada) ou `D2_IDTRIB` (saída). [código]
- `MaFisTG` marca como excluídos os registros anteriores do mesmo ID, grava `F2D` (um registro por regra com base, valor, dedução ou valor zero) e, se gravou algo, grava `CJ3` (um registro por regra com regra de escrituração). [código]
- O retorno é o ID do item quando ao menos uma regra foi gravada; caso contrário, vazio. [código]
- Na geração do livro fiscal, `FT_IDTRIB` recebe o ID do item quando ele tem tributo genérico enquadrado; no reprocessamento dos livros é mantido o ID já existente e o `CJ3` é regravado. [código]
- Exclusão ou cancelamento: `MaFisTG(2,,,ID)` preenche a data de exclusão em `F2D_DTEXCL` e `CJ3_DTEXCL`; os registros não são apagados (há exceção para apagar quando o livro fiscal correspondente não existe mais). [código]

### 5. Carga de documento gravado

Na visualização, alteração ou reprocessamento, `MaFisIniNF` informa o ID gravado no item (`D1_IDTRIB`/`D2_IDTRIB`) e o motor recarrega os tributos de `F2D`/`CJ3` com as regras usadas na época (`FisLoadTG`), sem reenquadrar. [código]

### Tabelas e campos de resultado

| Tabela | Campo | Conteúdo |
|---|---|---|
| `SD1` / `SD2` | `D1_IDTRIB` / `D2_IDTRIB` | ID do item; liga a `F2D_IDREL` |
| `SFT` | `FT_IDTRIB` | ID do item; liga a `CJ3_IDTGEN` |
| `F2D` | `F2D_ID`, `F2D_IDREL`, `F2D_TABELA` | ID do registro, ID do item, alias de origem (`SD1`/`SD2`) |
| `F2D` | `F2D_TRIB`, `F2D_IDCAD`, `F2D_IDTGEN` | código da regra, ID da regra `F2B`, ID TOTVS do tributo |
| `F2D` | `F2D_BASE` / `F2D_BASQTD`, `F2D_ALIQ`, `F2D_VALOR` | base em valor ou em quantidade, alíquota, valor |
| `F2D` | `F2D_IDBASE`, `F2D_IDALIQ`, `F2D_IFBAS`, `F2D_IFALQ`, `F2D_IFVAL` | versões das regras de base e alíquota e das fórmulas usadas |
| `F2D` | `F2D_MVA`, `F2D_AUXMVA`, `F2D_PAUTA`, `F2D_MAJORA`, `F2D_AUXMAJ`, `F2D_ALIQTR` | índices usados |
| `F2D` | `F2D_TRBMAJ`, `F2D_VALMAJ`, `F2D_ALQMAJ`, `F2D_DEDDEP`, `F2D_VALURF`, `F2D_RFIN`, `F2D_DTEXCL` | majoração, dedução, URF, regra financeira, exclusão |
| `CJ3` | `CJ3_IDESCR`, `CJ3_IDF2D`, `CJ3_IDRESC`, `CJ3_IDTGEN`, `CJ3_TRIB` | chaves e código da regra |
| `CJ3` | `CJ3_CST`, `CJ3_CSTCAB`, `CJ3_CCT`, `CJ3_NLIVRO`, `CJ3_INDOP` | CST, tabela de CST, classificação, livro, indicador |
| `CJ3` | `CJ3_VLTRIB`, `CJ3_VLISEN`, `CJ3_VLOUTR`, `CJ3_VLNTRI`, `CJ3_VLDIFE`, `CJ3_VLMAJO` | colunas de valor |
| `CJ3` | `CJ3_PEMAJO`, `CJ3_PEDIFE`, `CJ3_PEREDU`, `CJ3_BASORI`, `CJ3_PREDAL`, `CJ3_ALIQOR`, `CJ3_REDADC` | percentuais, base e alíquota originais |
| `CJ3` | `CJ3_PAUTA`, `CJ3_MVA`, `CJ3_AUXMVA`, `CJ3_AUXMAJ`, `CJ3_ALIQTR`, `CJ3_DTEXCL` | índices e exclusão |

Todas as linhas: [código]. Títulos financeiros gerados por regra (tabela `F2F`) e guias não foram detalhados aqui.

## O que pode, o que deve e o que não pode

- **Deve**: a rotina de lançamento precisa estar preparada (dicionário com `F2D` e campo `IDTRIB`); em rotina não preparada o Configurador não roda, mesmo com regras cadastradas. [código]
- **Pode**: alterar manualmente base, alíquota e valor de um tributo genérico na aba de tributos genéricos do documento; o motor recalcula os dependentes. [código]
- **Não pode**: esperar que alterar uma regra mude documentos já gravados; a carga usa as versões de regra gravadas em `F2D`/`CJ3`. [código]
- **Não pode**: apagar `F2D`/`CJ3` para "limpar" um documento cancelado; o padrão é marcar a data de exclusão. [código]

## Relação com a planilha modelo

- A planilha define regras; este fluxo mostra onde conferir o resultado de cada linha depois de um lançamento de teste: `F2D` (base, alíquota, valor por regra) e `CJ3` (CST e colunas do livro). [inferência: uso prático das tabelas de resultado]
- Para validar uma linha da planilha, lançar um documento que a enquadre e conferir `F2D_TRIB` igual ao código da regra, com `F2D_BASE`, `F2D_ALIQ` e `F2D_VALOR` esperados. [inferência]

## A validar

- Lista completa de rotinas preparadas: confirmei `MATA103`, `MATA461`, `MATA910` e `MATA920`; no fonte principal do pedido de venda (`MATA410`) não localizei a chamada. Outras rotinas (pedido de compra, orçamento, loja, cupom) não foram verificadas.
- Geração de títulos de tributos genéricos (`F2F`, `xFisF2F`, `xFisTitTG`) e guias: fora desta leitura.
- Detalhe do reprocessamento dos livros (`MATA930`) com tributos genéricos.

## Fontes

- Fonte: Livros Fiscais/matxfis.prx :: MaFisIni (linha ~423), MaFisRecal (linha ~3282; chamada do Configurador em ~5722–5769), MaFisIniNF (linha ~6152), MaFisTG (linha ~13791), AtuTrbLeg (linha ~13998), xRecReforma (linha ~15573).
- Fonte: Livros Fiscais/IMPXFIS.prw :: xFisAtuSF3 (linha ~2375; gravação de `FT_IDTRIB` em ~4124), xFisTrbGen (linha ~8433), xFisGrvTrbGen (linha ~8502), xFisDelTrbGen (linha ~8521), ChkTrbGen (linha ~8545), xFisGrvCJ3 (linha ~13973).
- Fonte: Livros Fiscais/CONFXFIS.prw :: FisTribGen (linha ~101), AddTrbGen (linha ~1202), FisCalcTG (linha ~1633), FisLoadTG (linha ~1686), FisGrvTrbGen (linha ~2012), FisGrvCJ3 (linha ~2115), FisDelTrbGen (linha ~2200), FisChkTG (linha ~2248), FisLivroTG (linha ~7637), FisXDelCJ3 (linha ~7812).
- Fonte: Gestão de Suprimentos/Gestão de Compras/mata103.prw :: A103NFiscal (linha ~426), a103Grava (linhas ~16825, ~17416).
- Fonte: Materiais/mata461.prx :: MaPvl2Sd2 (linha ~6026), MaNfs2Nfs2 (linha ~10774).
- Fonte: Livros Fiscais/mata910.prw :: A910Grava (linhas ~1818, ~1944); Livros Fiscais/mata920.prw :: A920Grava (linhas ~2275, ~2364).

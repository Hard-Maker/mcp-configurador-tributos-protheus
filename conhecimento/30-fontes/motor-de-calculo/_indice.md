---
titulo: Índice — Motor de cálculo e fórmulas do Configurador de Tributos
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/CONFXFIS.prw"
  - "Fonte: Livros Fiscais/matxfis.prx"
  - "Fonte: Livros Fiscais/IMPXFIS.prw"
  - "Fonte: Livros Fiscais/matxdef.ch"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisFormula.PRW"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FISA160K.prw"
tags: [configurador-tributos, motor-de-calculo, indice]
---

# Índice — Motor de cálculo e fórmulas do Configurador de Tributos

Esta pasta descreve **como o ERP calcula** a partir das regras do Configurador: acionamento, enquadramento, fórmulas, escrituração, gravação e convivência com a TES. Os cadastros de regras e perfis, a apuração, o simulador e o importador ficam em outras pastas.

O motor está no fonte `Livros Fiscais/CONFXFIS.prw`; `IMPXFIS.prw` só repassa as chamadas e `matxfis.prx` aciona o motor dentro do recálculo do item. [código]

## Notas

### Conceitos

| Nota | Assunto |
|---|---|
| [[fluxo-de-calculo-e-gravacao]] | Do acionamento pelo documento à gravação em `F2D`, `CJ3` e nos campos `IDTRIB` |
| [[enquadramento-de-regras]] | Como a regra é escolhida (quatro perfis, filial, vigência); mais de uma regra; nenhuma regra |
| [[configurador-x-tes-legado]] | Quando o Configurador substitui a TES, convivência por tributo e roteiro de diagnóstico |
| [[operandos-de-formula]] | Prefixos e lista completa de operandos; significado de `VAL:IPI` |
| [[gramatica-de-formulas]] | Gramática, validação, conversão e execução das fórmulas |
| [[aplicacao-de-base-aliquota-e-indices]] | Ordem do cálculo: base, redução, alíquota, MVA, pauta, majoração, limites |
| [[escrituracao-diferimento-e-parcela-reduzida]] | Incidência, diferimento, parcela reduzida, CST, total da nota e duplicata |
| [[arredondamento-dos-tributos]] | Arredondar, truncar ou ABNT por regra; controle de sobra |
| [[ibs-cbs-is-no-calculo]] | Tratamentos específicos de IBS, CBS e IS |
| [[devolucao-cst-e-escrituracao]] | Devolução: espelhamento da nota de origem, CST e incidência de devolução |

### Rotinas

| Nota | Assunto |
|---|---|
| [[fisa160k]] | Acertos fiscais dos tributos genéricos (ajuste de `CJ3` a partir do livro) |
| [[fiscompfor]] | Componente de fórmulas: tela, validação e gravação na `CIN` |
| [[fisformula]] | Verificação, conversão e classificação de fórmulas |

Notas de outras pastas citadas aqui: [[fisa160]] (regra de tributo), [[fisa161]] (regra de base), [[fisa162]] (regra de alíquota), [[fisa160j]] (regra de escrituração).

## Coluna da planilha → como o motor usa

Aba "Jornada Unificada":

| Coluna da planilha | Onde fica no ERP | Como o motor usa |
|---|---|---|
| Tributo / regra | `F2B_REGRA` (código), `F2B_TRIB` → `F2E_IDTRIB` | Código da regra vira o nome dos operandos `BAS:`/`ALQ:`/`VAL:` e o `F2D_TRIB`; o ID TOTVS decide qual tributo legado é substituído |
| Perfil origem/destino (UF) | `F2B_PEROD` → `F21_UFORI`, `F21_UFDEST` | Filtro obrigatório, por igualdade, com as UFs do documento |
| Perfil de participante | `F2B_PERFPA` → `F22` | Filtro obrigatório por tipo, código e loja, ou `TODOS`; participante fora de todo perfil desliga o Configurador no documento |
| Perfil de operação (CFOP) | `F2B_PERFOP` → `F23_CFOP` (e `F26`, `CIO`) | Filtro obrigatório por CFOP; tipo de operação e código de ISS quando o item os tem |
| Perfil de produto | `F2B_PERFPR` → `F24_CDPROD`, `F25_ORIGEM` | Filtro obrigatório por produto ou `TODOS` e pela origem do produto |
| Vigência | `F2B_VIGINI`, `F2B_VIGFIM` | Comparada com a data de emissão |
| Base (memória) | fórmula da regra de base (`F27` + `CIN` tipo `1`) | Executada ao resolver `BAS:<regra>`; cada nome da memória é um operando `O:` ou de tributo |
| `VAL:IPI` na base | operando de tributo | Valor da regra de código `IPI` no mesmo item; zero se essa regra não estiver enquadrada |
| Redução de base | `F27_REDBAS` + `I:PERC_REDUCAO_BASE` | Fator 1 − %/100 na posição em que estiver na fórmula; gera base original e parcela reduzida |
| Alíquota (valor fixo) | regra de alíquota (`F28_ALIQ` / constante na fórmula) | Resultado de `ALQ:<regra>`; dividida por 100 na fórmula de valor |
| Alíquota "REGRA NCM" | `I:ALIQ_NCM` + `CIU` tipo `4` | Alíquota buscada por NCM, UF origem/destino, origem do produto e vigência |
| Alíquota "ZERO" | `O:ZERO` | Zero, com marca que mantém o tributo gravado e sob posse do Configurador |
| Redução de alíquota | `F28_REDALI` + `I:PERC_REDUCAO_ALIQ` | Fator 1 − %/100; alíquota original guardada no livro |
| Majoração | `I:MAJORACAO` + `CIU` tipo `3`, ou `F2B_TRBMAJ` | Percentual por NCM na fórmula, ou tributo de majoração escriturado como valor majorado |
| Fórmula `(Base * Alíquota)` | fórmula de valor (`CIN` tipo `8`) | Executada primeiro; resolve base, alíquota e tributos citados; resultado negativo vira zero |
| CST | `CJ2_CST`, `CJ2_CSTCAB` | Gravado em `CJ3_CST` e no CST legado do item |
| Incidência no livro | `CJ2_INCIDE` | Define colunas tributado/isento/outros em `CJ3` e a coluna do livro legado |
| Diferimento | `CJ2_PERDIF` (+ `I:PERC_DIFERIMENTO`) | Preenche a coluna diferido; só reduz o valor se o operando estiver na fórmula |
| Parcela reduzida | `CJ2_IREDBS` | Parcela da redução de base em isento (`1`) ou outros (`2`, padrão) |
| CST de devolução | `CJ2_CSTDEV` | CST do tributo quando a devolução espelha a nota de origem |

Aba "Regras por NCM":

| Coluna da planilha | Onde fica no ERP | Como o motor usa |
|---|---|---|
| NCM | `CIU_NCM` | Comparado com o NCM do item (não filtra a regra de tributo) |
| Tributo | `CIU_TRIB` | Precisa ser o tributo da regra enquadrada |
| UF origem / UF destino | `CIU_UFORI`, `CIU_UFDEST` | Igualdade ou `**` (todas) |
| Origem do produto | `CIU_ORIGEM` | Igualdade ou `*` |
| Alíquota | `CIU_ALIQTR` (tipo `4`) | Operando `I:ALIQ_NCM` |
| MVA | `CIU_MARGEM` (tipo `1`) | Operando `I:MVA` = 1 + %/100; zero se não houver |
| Pauta | `CIU_VLPAUT` (tipo `2`) | Operando `I:PAUTA`; casada também pela unidade de medida |
| Majoração | `CIU_MAJORA` (tipo `3`) | Operando `I:MAJORACAO` |
| Vigência | `CIU_VIGINI`, `CIU_VIGFIM` | Comparada com a data de emissão |

Correspondência entre colunas e campos: [inferência: pelos nomes das colunas descritos na tarefa; a planilha não foi lida]. Uso pelo motor: [código].

## Tabelas (aliases) citadas

| Alias | Conteúdo | Papel no motor |
|---|---|---|
| `F2B` | regra de tributo | ponto de partida do enquadramento |
| `F2E` | tributo (com `F2E_IDTRIB`) | liga a regra ao ID TOTVS |
| `F2C` | IDs TOTVS de tributos | referência dos IDs |
| `F21` | perfil de origem/destino | filtro |
| `F22` | perfil de participante | filtro |
| `F23`, `F26`, `CIO` | perfil de operação: CFOP, tipo de operação, código de ISS | filtro |
| `F24`, `F25` | perfil de produto: produto, origem | filtro |
| `F27` | regra de base | base, redução, unidade |
| `F28` | regra de alíquota | alíquota, redução, URF |
| `F2A` | valores de URF | operando `U:` |
| `CIN` | fórmulas e operandos | fórmulas executadas |
| `CIU` | regras por NCM (MVA, pauta, majoração, alíquota) | índices `I:` |
| `CIY`, `CIT` | alíquota de serviço por município e por lei complementar | `I:ALQ_SERVICO` |
| `CJ2` | regra de escrituração | CST, incidência, diferimento, total |
| `CK2`, `CK3`, `CK4` | dados adicionais da escrituração | anexados ao item |
| `CI6`, `CI7` | política para documentos com origem (12.1.2610) | zera ou omite tributo em devolução |
| `F2D` | tributos genéricos calculados por item | resultado do cálculo |
| `CJ3` | livro dos tributos genéricos | resultado da escrituração |
| `F2F` | títulos de tributos genéricos | não detalhado |
| `SD1`, `SD2` | itens de entrada e de saída | `D1_IDTRIB`, `D2_IDTRIB` |
| `SFT`, `SF3` | livro fiscal por item e por documento | `FT_IDTRIB` |

Todas as linhas: [código].

## Campos de resultado

- Item do documento: `D1_IDTRIB`, `D2_IDTRIB`. [código]
- Livro fiscal: `FT_IDTRIB`. [código]
- `F2D`: `F2D_ID`, `F2D_IDREL`, `F2D_TABELA`, `F2D_TRIB`, `F2D_IDCAD`, `F2D_IDTGEN`, `F2D_BASE`, `F2D_BASQTD`, `F2D_ALIQ`, `F2D_VALOR`, `F2D_IDBASE`, `F2D_IDALIQ`, `F2D_IFBAS`, `F2D_IFALQ`, `F2D_IFVAL`, `F2D_MVA`, `F2D_AUXMVA`, `F2D_PAUTA`, `F2D_MAJORA`, `F2D_AUXMAJ`, `F2D_ALIQTR`, `F2D_TRBMAJ`, `F2D_VALMAJ`, `F2D_ALQMAJ`, `F2D_DEDDEP`, `F2D_DEDSIM`, `F2D_VALURF`, `F2D_RFIN`, `F2D_DTEXCL`, `F2D_ORIGEM` (12.1.2610). [código]
- `CJ3`: `CJ3_IDESCR`, `CJ3_IDF2D`, `CJ3_IDRESC`, `CJ3_IDTGEN`, `CJ3_TRIB`, `CJ3_CST`, `CJ3_CSTCAB`, `CJ3_CCT`, `CJ3_NLIVRO`, `CJ3_INDOP`, `CJ3_VLTRIB`, `CJ3_VLISEN`, `CJ3_VLOUTR`, `CJ3_VLNTRI`, `CJ3_VLDIFE`, `CJ3_VLMAJO`, `CJ3_PEMAJO`, `CJ3_PEDIFE`, `CJ3_PEREDU`, `CJ3_BASORI`, `CJ3_PREDAL`, `CJ3_ALIQOR`, `CJ3_REDADC`, `CJ3_PAUTA`, `CJ3_MVA`, `CJ3_AUXMVA`, `CJ3_AUXMAJ`, `CJ3_ALIQTR`, `CJ3_DTEXCL`. [código]
- Campos legados do item que recebem valores de regra (em memória): base, alíquota, valor, redução, pauta e CST de ICMS, IPI, ICMS-ST, PIS, COFINS e ISS (ver [[configurador-x-tes-legado]]). [código]

## Lacunas

Não confirmado ou não localizado — tratar como pendência, não como fato:

1. **Duplicidade por regra de NCM**: dois registros `CIU` do mesmo tipo aplicáveis ao item (UF específica e `**`, ou vigências sobrepostas) podem duplicar a linha da regra na consulta; não localizei tratamento.
2. **Duas regras do mesmo tributo**: o motor calcula as duas; qual alimenta o campo legado depende da ordem de retorno do banco. Falta teste em base.
3. **Parâmetros `MV_`**: não localizei parâmetro que ligue ou desligue a substituição da TES; a ativação é por dicionário, existência de regras e perfil de participante.
4. **Planilha modelo**: não foi lida; as correspondências de colunas são inferência a partir dos nomes informados.
5. **Rotinas preparadas**: confirmadas `MATA103`, `MATA461`, `MATA910`, `MATA920`; pedido de venda e demais rotinas não verificados.
6. **Gravação nos campos legados de `SD1`/`SD2`/`SFT`**: li a cópia para as referências em memória, não a gravação campo a campo; funções de DIFAL, FECP, INSS, IR, CSLL e demais não foram lidas em detalhe.
7. **Diferimento de 100% no ICMS**: efeito final sobre o valor a recolher não confirmado.
8. **`MAIOR`/`MENOR`**: forma exata de escrita dos argumentos.
9. **Limites mínimo/máximo**: ações configuráveis (`F2B_ACMAX`/`F2B_ACMIN`) não detalhadas.
10. **IBS/CBS/IS**: significado dos IDs `000064`–`000066` e `000073`–`000076`; tratamento do IS; fontes de integração da reforma (`taxconfiguratoridentifier`, `tciclass`) não lidos; critério de gravação com valor zero marcado como temporário.
11. **Devolução**: formato de `CJ2_CST` + `CJ2_CCT` na comparação com `410031`; comportamento com `CJ2_CSTDEV` vazio; política `CI6`/`CI7` (12.1.2610).
12. **Não lidos**: títulos e guias (`F2F`), tabela progressiva e dedução por dependentes em detalhe, estorno de crédito por última aquisição, dados adicionais (`CK2`–`CK4`) em detalhe, `FISXDESCR.prw`, reprocessamento dos livros.
13. **Divisão por zero** na execução de fórmula: sem proteção localizada.
14. **Documentação oficial**: nenhuma página do TDN foi consultada nesta pasta; tudo vem da leitura dos fontes.

## Fontes

- Fonte: Livros Fiscais/CONFXFIS.prw — motor (enquadramento, cálculo, escrituração, gravação, carga, devolução).
- Fonte: Livros Fiscais/matxfis.prx — acionamento (`MaFisIni`, `MaFisRecal`, `MaFisTG`, `AtuTrbLeg`, `xRecReforma`, `MaFisEspOri`).
- Fonte: Livros Fiscais/IMPXFIS.prw — funções de passagem, gravação de `FT_IDTRIB`, `RetLFLeg`, `lCfgGeraLivro`.
- Fonte: Livros Fiscais/matxdef.ch — referências `TG_*`, `RE_*`, `NF_*`, `IT_*` e IDs `TRIB_ID_*`.
- Fonte: Livros Fiscais/FISXICMS.prw, FISXIPI.PRW, FISXICMSST.PRW, FISXPIS.prw, FISXISS.prw — cópia para os campos legados.
- Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw, FisFormula.PRW, FISA160K.prw.
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.taxconfigurator.taxoperandintegrator.class.tlpp — operandos de integração.
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW, FISA162.PRW, FISA160J.PRW — consultados só para listas de opções.

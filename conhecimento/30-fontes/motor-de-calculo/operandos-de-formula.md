---
titulo: Operandos e prefixos das fórmulas do Configurador de Tributos
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: xFisTpForm (linha ~526)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: FormOperPri (linha ~1232)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: FIndicesCalc (linha ~1343)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: ValOperPri (linha ~4749)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: xFisExecNPI (linha ~3743)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: MapOperPriTid (linha ~4651)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: VldPrefRef (linha ~9708)"
tags: [configurador-tributos, motor-de-calculo, formula, operandos, val-ipi]
---

# Operandos e prefixos das fórmulas do Configurador de Tributos

## Resumo

Toda fórmula do Configurador é uma expressão aritmética sobre **operandos** gravados na tabela `CIN`; o prefixo do operando diz de onde vem o valor: `O:` lê um valor do item (mercadoria, frete, desconto…), `I:` lê um índice (MVA, pauta, redução…), `B:`/`A:` chamam uma regra de base ou de alíquota, e `BAS:`/`ALQ:`/`VAL:` leem a base, a alíquota ou o valor **de outra regra de tributo no mesmo item**. [código]
`VAL:IPI` significa "valor calculado, neste item, pela regra de tributo de código `IPI`"; se essa regra não estiver enquadrada no item, o operando vale zero. [código]
A gramática, a validação e a conversão das fórmulas estão em [[gramatica-de-formulas]]; como os operandos se combinam no cálculo está em [[aplicacao-de-base-aliquota-e-indices]].

## Como funciona

### Prefixos

| Prefixo | Tipo na `CIN` (`CIN_TREGRA`) | O que o operando representa | O que vem depois do prefixo |
|---|---|---|---|
| `O:` | `0` | Valor de origem (operando primário): valor lido do item ou do cabeçalho do documento | nome fixo do sistema (tabela abaixo) |
| `I:` | `9` | Índice de cálculo: percentual ou valor vindo da regra ou das regras por NCM | nome fixo do sistema (tabela abaixo) |
| `B:` | `1` | Resultado da fórmula de uma regra de base de cálculo | código da regra de base (`F27_CODIGO`) |
| `A:` | `2` | Resultado da fórmula de uma regra de alíquota | código da regra de alíquota (`F28_CODIGO`) |
| `U:` | `4` | Valor da URF da regra de alíquota do tributo em cálculo | código da URF |
| `BAS:` | `6` | Base de cálculo de uma regra de tributo | código da regra de tributo (`F2B_REGRA`) |
| `ALQ:` | `7` | Alíquota de uma regra de tributo | código da regra de tributo |
| `VAL:` | `8` | Valor de uma regra de tributo | código da regra de tributo |
| `ISE:` | `11` | Valor escriturado como isento por uma regra de tributo | código da regra de tributo |
| `OUT:` | `12` | Valor escriturado como outros por uma regra de tributo | código da regra de tributo |
| `DIF:` | `13` | Valor diferido de uma regra de tributo | código da regra de tributo |
| `T:<tipo>:<ID>` | — | O mesmo que `BAS:`/`ALQ:`/`VAL:`/`ISE:`/`OUT:`/`DIF:`, mas apontando o tributo pelo ID TOTVS (ex.: `T:VAL:000022` = valor do IPI) | tipo + ID de 6 dígitos |
| `ORI:<tipo>:<regra>` e `T:ORI:<tipo>:<ID>` | — | Base, alíquota ou valor do tributo **na nota de origem** referenciada pelo item | tipo + código da regra ou ID |
| `MAIOR`, `MENOR` | `10`, `14` | Funções: escolhem o maior ou o menor entre dois operandos | dois operandos entre parênteses |
| número | — | Constante digitada (opção "Valor Manual"); decimal com vírgula | — |

Todas as linhas: [código]. O prefixo `V:` (tipo `3`) existe na tabela de prefixos de `xFisTpForm`, mas não localizei tratamento dele na execução das fórmulas. [código]

### Como `BAS:`, `ALQ:` e `VAL:` são resolvidos (inclui `VAL:IPI`)

1. O que vem depois do prefixo é o **código da regra de tributo** (`F2B_REGRA`), não o nome do imposto: `VAL:IPI` só existe porque há uma regra cadastrada com o código `IPI`. [código]
2. Ao executar a fórmula, o motor procura no item um tributo genérico com esse código (`TG_IT_SIGLA`). [código]
3. **Se a regra está enquadrada no item**: o motor executa a fórmula dela (para `VAL:`, isso calcula também a base e a alíquota), aplica limite mínimo/máximo, arredonda, grava o resultado na regra referenciada, executa a escrituração dela e usa o valor arredondado na fórmula que pediu. A ordem de cadastro não importa: a dependência é resolvida na hora, por recursão. [código]
4. **Se a regra não está enquadrada no item** (os perfis dela não casam com o item, está fora de vigência ou em teste): o operando vale **zero**. Não há erro nem aviso, e não há busca do valor legado calculado pela TES. [código]
5. `ALQ:` devolve a alíquota já dividida por 100 quando a alíquota é percentual (tipo diferente de `2` e sem URF), exceto quando o próximo elemento da fórmula é soma ou subtração — caso de soma de alíquotas. [código]
6. O resultado final de qualquer fórmula nunca é negativo: o motor devolve o maior entre zero e o resultado. [código]

Consequência para a dúvida "quando o IPI entra na base do ICMS": o IPI entra se, e somente se, (a) a fórmula de base da regra de ICMS enquadrada contém `VAL:IPI` e (b) a regra de código `IPI` também foi enquadrada no mesmo item e resultou em valor maior que zero. O motor **não** testa sozinho destinação da mercadoria nem tipo de cliente: a condição fiscal (por exemplo, consumidor final ou uso e consumo) tem de ser expressa pelos perfis — uma regra de ICMS com `VAL:IPI` na base para os participantes/operações em que o IPI integra a base, e outra sem o operando para os demais. [inferência: decorre dos itens 3 e 4 e de o enquadramento ser feito só pelos quatro perfis]

Outros pontos:

- Se o IPI do item for calculado pela TES (sem regra `IPI` no Configurador), `VAL:IPI` vale zero. O único operando que lê IPI legado é `O:VAL_IPI_TRIBUTADO` (IPI tributado do livro legado). [código]
- Se a empresa tiver mais de uma regra de IPI com códigos diferentes, `VAL:IPI` enxerga apenas a de código `IPI`. A forma `T:VAL:000022` aponta para o tributo pelo ID TOTVS e é convertida para a regra desse tributo enquadrada no item. [código]
- O cadastro impede dependência circular (por exemplo, ICMS na base do IPI e IPI na base do ICMS). [código]

### Operandos `ORI:` (nota de origem)

- Só funcionam quando o item referencia um item de nota original (`IT_RECORI` preenchido); caso contrário valem zero. [código]
- O motor lê o ID gravado no item original (`D2_IDTRIB` ou `D1_IDTRIB`) e busca em `F2D` + `CJ3` daquele ID: `BAS` = `F2D_BASE`, `ALQ` = `F2D_ALIQ`, `VAL` = `CJ3_VLTRIB` (valor tributado), `ISE` = `CJ3_VLISEN`, `OUT` = `CJ3_VLOUTR`, `DIF` = `CJ3_VLDIFE`. [código]
- Como a busca exige registro em `CJ3`, o tributo de origem precisa ter sido escriturado por regra de escrituração. [código]

### Operandos primários (`O:`) — valores do item

Valores do documento:

| Operando | Valor devolvido |
|---|---|
| `O:VAL_MERCADORIA` | Valor da mercadoria do item (`IT_VALMERC`). Para IBS e CBS, soma de volta o desconto de Zona Franca (`IT_DESCZF`) |
| `O:QUANTIDADE` | Quantidade do item; se a regra de base tem unidade de medida, usa a 1ª unidade ou converte para a 2ª |
| `O:FRETE` | Frete do item (`IT_FRETE`) |
| `O:SEGURO` | Seguro do item (`IT_SEGURO`) |
| `O:DESPESAS` | Despesas acessórias do item (`IT_DESPESA`) |
| `O:DESCONTO` | Desconto do item mais desconto rateado do total (`IT_DESCONTO` + `IT_DESCTOT`) |
| `O:VAL_CONTABIL` | Valor contábil do livro (`LF_VALCONT`) |
| `O:VAL_DUPLICATA` | Base da duplicata (`IT_BASEDUP`) |
| `O:TOTAL_ITEM` | Total do item (`IT_TOTAL`) |
| `O:VLR_PEDAGIO` | Valor do pedágio (`IT_VALPEDG`) |
| `O:VAL_FRETE_PAUTA` | Valor do frete de pauta (`IT_VLR_FRT`) |
| `O:ZERO` | Zero; além disso marca o tributo como "valor zero", o que o mantém gravado e sob posse do Configurador mesmo sem base e valor |

Tributos e valores legados (calculados pela TES, salvo conversão descrita adiante):

| Operando | Valor devolvido |
|---|---|
| `O:BASE_ICMS`, `O:ALQ_ICMS`, `O:VAL_ICMS` | Base, alíquota e valor do ICMS do item (`IT_BASEICM`, `IT_ALIQICM`, `IT_VALICM`); a alíquota só é devolvida se houver base |
| `O:BASE_ORIG_ICMS` | Base original do ICMS, antes da redução (`IT_BICMORI`) |
| `O:VAL_ICM_TRIBUTADO` | ICMS tributado do livro, quando o item não é de serviço |
| `O:VAL_ISS_TRIBUTADO` | ISS tributado do livro, quando o item é de serviço |
| `O:VAL_IPI_TRIBUTADO` | IPI tributado do livro (`LF_VALIPI`) |
| `O:ICMS_RETIDO`, `O:ALQ_ICMSST` | Valor e alíquota do ICMS-ST (`IT_VALSOL`, `IT_ALIQSOL`; alíquota só com base de ST) |
| `O:ICMS_DESONERADO` | ICMS desonerado (`IT_DEDICM`) |
| `O:VAL_DIFAL`, `O:VAL_FECP`, `O:VAL_FCPDIF` | DIFAL, FECP e FCP do diferencial |
| `O:VAL_PS2`, `O:VAL_CF2` | PIS e COFINS de apuração |
| `O:VAL_II`, `O:VAL_ISS`, `O:VAL_CPRB`, `O:ALQ_CPRB` | II, ISS, CPRB (valor) e alíquota de CPRB do produto |
| `O:VAL_CRED_PRESU`, `O:ALQ_CREDPRESU` | Valor do crédito presumido do livro e percentual de crédito presumido da TES |
| `O:DESC_ICMS_ZF`, `O:DESC_PIS_ZF`, `O:DESC_COF_ZF`, `O:DESC_TOTAL_ZF` | Descontos de Zona Franca: parcela do ICMS, do PIS, da COFINS e total |
| `O:DEDUCAO_SUBEMPREITADA`, `O:DEDUCAO_MATERIAIS`, `O:DEDUCAO_INSS_SUB`, `O:DEDUCAO_INSS` | Abatimentos de ISS (subempreitada e materiais) e de INSS |
| `O:BASE_IPI_TRANSFERENCIA` | Preço de custo usado como base de IPI em transferência (`IT_PRCCF`) |
| `O:BASE_IPI_RASTRO_ORIG` | Base de IPI rastreada pelo lote/sublote de origem |
| `O:ALQ_SIMPLES_NACIONAL_ISS`, `O:ALQ_SIMPLES_NACIONAL_ICMS` | Alíquota do Simples Nacional localizada pelo grupo do produto ou código de ISS (ISS) e pelo CFOP (ICMS) |
| `O:VLR_COMISSAO_VENDA_VEICULO`, `O:VLR_PRECO_SUGERIDO_VENDA_VEI` | Valores específicos de veículos |

Última aquisição do produto (lidos do último documento de entrada do produto):

| Operando | Campo de origem |
|---|---|
| `O:CUSTO_ULT_AQUI`, `O:DESCONTO_ULT_AQUI`, `O:QUANTIDADE_ULT_AQUI`, `O:VLR_UNITARIO_ULT_AQUI` | `D1_CUSTO`, `D1_VALDESC`, `D1_QUANT`, `D1_VUNIT` |
| `O:MVA_ULT_AQUI` | 1 + `D1_MARGEM`/100 |
| `O:BASE_ICMS_ULT_AQUI`, `O:ALQ_ICMS_ULT_AQUI`, `O:ICMS_ULT_AQUI` | `D1_BASEICM`, `D1_PICM`, `D1_VALICM` |
| `O:BASE_ICMSST_ULT_AQUI`, `O:ALQ_ICMSST_ULT_AQUI`, `O:VLR_ICMSST_ULT_AQUI` | `D1_BRICMS`, `D1_ALIQSOL`, `D1_ICMSRET` |
| `O:BASE_FECP_ST_ULT_AQUI`, `O:ALQ_FECP_ST_ULT_AQUI`, `O:VLR_FECP_ST_ULT_AQUI` | `D1_BSFCPST`, `D1_ALFCPST`, `D1_VFECPST` |
| `O:BASE_ICMSST_REC_ANT_ULT_AQUI`, `O:ALQ_ICMSST_REC_ANT_ULT_AQUI`, `O:VLR_ICMSST_REC_ANT_ULT_AQUI` | `D1_BASNDES`, `D1_ALQNDES`, `D1_ICMNDES` |
| `O:BASE_FECP_REC_ANT_ULT_AQUI`, `O:ALQ_FECP_REC_ANT_ULT_AQUI`, `O:VLR_FECP_REC_ANT_ULT_AQUI` | `D1_BFCPANT`, `D1_AFCPANT`, `D1_VFCPANT` |
| `O:VLR_ANTECIPACAO_ULT_AQUI`, `O:IND_AUXILIAR_FECP_ULT_AQUI` | `D1_VALANTI`, `D1_FCPAUX` |
| `O:VLR_ICMS_ULT_AQUI_ESTRUTURA` | ICMS da última aquisição dos componentes da estrutura do produto |

Recolhido anteriormente, informado no próprio documento de entrada: `O:BASE_ICMSST_REC_ANT`, `O:ALQ_ICMSST_REC_ANT`, `O:VLR_ICMSST_REC_ANT`, `O:BASE_FECP_REC_ANT`, `O:ALQ_FECP_REC_ANT`, `O:VLR_FECP_REC_ANT`. [código]

Integração e limites:

| Operando | Valor devolvido |
|---|---|
| `O:BASE_INTEGRACAO`, `O:ALIQUOTA_INTEGRACAO`, `O:VALOR_INTEGRACAO` | Base, alíquota e valor recebidos de fora (integração/`ExecAuto`) para o tributo; marcam o item como "não recalcular" |
| `O:VAL_MANUAL` | Usado nos campos de limite da regra de tributo: vira o valor mínimo ou máximo digitado na regra (`F2B_VLRMIN`/`F2B_VLRMAX`) |

Todas as tabelas desta seção: [código] (`ValOperPri`; a lista oferecida no cadastro vem de `FormOperPri`, `FSA161VORI` e `C162CBOX`).

**Conversão automática de `O:` para a regra do Configurador.** Os operandos `O:VAL_ICMS`, `O:BASE_ICMS`, `O:ALQ_ICMS`, `O:VAL_DIFAL`, `O:VAL_FECP`, `O:VAL_FCPDIF`, `O:VAL_PS2`, `O:VAL_CF2`, `O:VAL_II`, `O:ICMS_RETIDO`, `O:ALQ_ICMSST`, `O:VAL_ISS`, `O:ALQ_CPRB` e `O:VAL_CPRB` são trocados, na execução, pelo operando de tributo correspondente (`VAL:`/`BAS:`/`ALQ:` da regra enquadrada com aquele ID TOTVS) **quando esse tributo está enquadrado no item pelo Configurador**; se não estiver, leem o valor legado. A troca também não ocorre quando o operando aponta para o próprio tributo em cálculo (nesse caso lê o valor legado). Não há essa conversão para IPI. [código]

### Índices de cálculo (`I:`)

| Operando | Valor devolvido | Origem do dado |
|---|---|---|
| `I:MVA` | 1 + MVA/100; **zero se não houver MVA para o NCM** | `CIU_MARGEM` (regra por NCM tipo 1) |
| `I:INDICE_AUXILIAR_MVA` | Índice auxiliar de MVA dividido por 100 (sem dividir em fórmula de alíquota) | `CIU_MVAAUX` |
| `I:PAUTA` | Valor de pauta, sem conversão | `CIU_VLPAUT` (tipo 2) |
| `I:MAJORACAO` | Percentual de majoração dividido por 100 (sem dividir em fórmula de alíquota) | `CIU_MAJORA` (tipo 3) |
| `I:INDICE_AUXILIAR_MAJORACAO` | Índice auxiliar de majoração, mesma regra | `CIU_MJAUX` |
| `I:ALIQ_NCM` | Alíquota cadastrada para o NCM, sem conversão | `CIU_ALIQTR` (tipo 4) |
| `I:ALQ_SERVICO` | Alíquota de serviço: a do município (`CIY_ALIQ`) se existir, senão a da lei complementar (`CIT_ALIQ`); dividida por 100 fora de fórmula de alíquota | `CIY`, `CIT` |
| `I:PERC_REDUCAO_BASE` | 1 − redução/100 (parcela tributada). Ex.: redução de 10% devolve 0,9 | `F27_REDBAS` |
| `I:PERC_REDUCAO_ALIQ` | 1 − redução de alíquota/100 | `F28_REDALI` |
| `I:PERC_REDUCAO_ADC` | 1 − redução adicional de alíquota/100 (compra governamental) | `F28_REDADC` |
| `I:PERC_DIFERIMENTO` | 1 se o diferimento é 100%; 1 − percentual/100 se parcial; **zero se a regra de escrituração não tem diferimento** | `CJ2_PERDIF` |
| `I:ALIQ_TAB_PROGRESSIVA`, `I:DED_TAB_PROGRESSIVA` | Alíquota e parcela a deduzir da tabela progressiva ligada à regra | `F2B_DEDPRO` |
| `I:DED_DEPENDENTES` | Saldo de dedução por dependentes do participante no mês, limitado à base | `F2B_DEDDEP` |
| `I:INDICE_AUXILIAR_FCA` | Indicador econômico FCA | função `LoadFCA` |
| `I:REND_TRIB_MEN`, `I:BASE_INSS_TRIB_MEN`, `I:INSS_TRIB_MEN`, `I:IRRF_TRIB_MEN`, `I:INSS_OUTROS_ITENS`, `I:REND_TRIB_OUTROS_ITENS`, `I:DED_SIMPL`, `I:DED_ADIC_TAB_PROG`, `I:FATOR_DED_ADIC_TAB_PROG`, `I:PROP_REND_TRIB` | Acumulados e deduções do IRRF/INSS de pessoa física | títulos e demais itens |

Todas as linhas: [código]. `I:ALIQ_NCM` só é oferecido se o campo `CIU_ALIQTR` existir; `I:PERC_REDUCAO_ALIQ` e `I:PERC_REDUCAO_ADC` só se `F28_REDALI` e `F28_REDADC` existirem (12.1.2510). [código]

## O que pode, o que deve e o que não pode

- **Deve**: o código usado em `BAS:`/`ALQ:`/`VAL:` precisa ser exatamente o código de uma regra de tributo existente e vigente; a validação do cadastro recusa operando inexistente. [código]
- **Deve**: fórmula que multiplica por `I:MVA` exige MVA cadastrada para o NCM (aba "Regras por NCM"); sem ela o fator é zero e a base zera. [código]
- **Deve**: `I:PERC_DIFERIMENTO` só deve entrar em fórmula de regra cuja escrituração tem percentual de diferimento; sem percentual o fator é zero e o valor zera. [código]
- **Pode**: referenciar tributo calculado pela TES por meio dos operandos `O:` de tributo (ICMS, ST, PIS, COFINS, ISS…). [código]
- **Não pode**: usar `VAL:IPI` esperando o IPI calculado pela TES; sem regra `IPI` enquadrada o operando vale zero. [código]
- **Não pode**: contar com resultado negativo (por exemplo, descontos maiores que a base): o resultado é truncado em zero. [código]
- **Não pode**: usar `I:DED_DEPENDENTES` e `I:DED_TAB_PROGRESSIVA` fora de uma subtração; o cadastro bloqueia. [código]

## Relação com a planilha modelo

- A memória de base da planilha, por exemplo `(MERCADORIA + FRETE + SEGURO + DESPESAS + VAL:IPI) - (DESCONTO)`, corresponde à fórmula `( O:VAL_MERCADORIA + O:FRETE + O:SEGURO + O:DESPESAS + VAL:IPI ) - ( O:DESCONTO )`. [inferência: correspondência de nomes entre a planilha e os operandos `O:`; a planilha omite o prefixo]
- `VAL:IPI` na planilha pressupõe uma linha/regra de IPI com o código `IPI`. Se o código da regra de IPI no ambiente for outro, o operando muda junto. [código]
- "Redução de base" → `I:PERC_REDUCAO_BASE` na fórmula de base e percentual em `F27_REDBAS`. "Redução de alíquota" → `I:PERC_REDUCAO_ALIQ` e `F28_REDALI`. "Majoração" → `I:MAJORACAO`. "REGRA NCM" na alíquota → `I:ALIQ_NCM`. "ZERO" → `O:ZERO`. [inferência: correspondência entre os rótulos descritos da planilha e os operandos; a tradução exata feita pelo cadastro está em [[fisa161]] e [[fisa162]]]
- A fórmula `(Base * Alíquota)` da planilha corresponde a `BAS:<regra> * ALQ:<regra>` da própria regra. [inferência: mesma correspondência]

## A validar

- Confirmar na planilha modelo a lista exata de nomes usados na memória de base e a equivalência com os operandos `O:` (não tive acesso à planilha).
- Forma textual exata de `MAIOR`/`MENOR` na fórmula digitada (separação dos dois operandos): a validação aceita dois operandos consecutivos entre parênteses; confirmar na tela.
- `O:VAL_MANUAL` aparece na lista do cadastro, mas na execução só localizei as variantes de limite (`O:VAL_MANUAL_MAX` e `O:VAL_MANUAL_MIN`); confirmar se pode ser usado fora dos campos de limite.
- Unicidade do código `F2B_REGRA` entre regras de tributo (cadastro fora do escopo desta pasta; ver [[fisa160]]).
- Em que tipos de documento os operandos `ORI:` leem a nota de origem (o código testa tipo de nota e cliente/fornecedor; não reproduzi os cenários).

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: xFisTpForm (linha ~526), FormOperPri (linha ~1232), FIndicesCalc (linha ~1343), xForTOpt (linha ~1717), xPrefDef (linha ~2049), xFisFDep (linha ~823).
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: FSA161VORI (linha ~332).
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: C162CBOX (linha ~377).
- Fonte: Livros Fiscais/CONFXFIS.prw :: xFisExecNPI (linha ~3743), NPIxREF (linha ~4361), ResOperPriTrb (linha ~4612), MapOperPriTid (linha ~4651), ValOperPri (linha ~4749), GetQtdItem (linha ~5512), MapOperForm (linha ~5564), BldValTrib (linha ~5882), GetPosTrib (linha ~6055), RetValTrib (linha ~6168), IsOperTrib (linha ~6211), NrmTidOper (linha ~6357), GetTribOper (linha ~6413), VlrLimite (linha ~9103), VldPrefRef (linha ~9708), QryPrefRef (linha ~9791), GetValMerc (linha ~12230).

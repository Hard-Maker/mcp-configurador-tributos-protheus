---
titulo: Aplicação de base, redução, alíquota, MVA, pauta e majoração no cálculo
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisCalcTG (linha ~1633)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisCalcForm (linha ~7013)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisCalcLeg (linha ~6756)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: xFisExecNPI (linha ~3743)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: ValOperPri (linha ~4749)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: AddTrbGen (linha ~1202)"
tags: [configurador-tributos, motor-de-calculo, base-de-calculo, aliquota, mva, pauta, majoracao, reducao]
---

# Aplicação de base, redução, alíquota, MVA, pauta e majoração no cálculo

## Resumo

O valor de um tributo do Configurador é o resultado da **fórmula de valor** da regra de tributo; essa fórmula normalmente referencia a base (`BAS:<regra>`) e a alíquota (`ALQ:<regra>`) da própria regra, que por sua vez executam as fórmulas da regra de base e da regra de alíquota. [código]
Redução de base, redução de alíquota, MVA, pauta, majoração e diferimento **não são etapas fixas do motor**: são operandos (`I:`) que só atuam se estiverem escritos na fórmula, na posição em que estiverem. [código]
O que o motor faz por conta própria é: guardar a base e a alíquota originais quando há redução, aplicar limites mínimo/máximo, arredondar e escriturar. [código]

## Como funciona

### Dois modos de cálculo

- **Regra com fórmula** (existe fórmula de valor na `CIN` para a regra): `FisCalcForm` executa a fórmula de valor; base e alíquota são calculadas no caminho, quando a fórmula as referencia. [código]
- **Regra sem fórmula** (cadastro antigo, sem `CIN`): `FisCalcLeg` calcula pelos campos fixos das regras de base e de alíquota (seção "Regras sem fórmula", abaixo). [código]

### Ordem efetiva com fórmula

1. **Unidade de medida.** Se a regra de base tem unidade (`F27_UM`) e ela não é a 1ª nem a 2ª unidade do produto, o tributo não é calculado (fica com base e valor zero). [código]
2. **Base** (`BAS:<regra>`): executa a fórmula de base. O resultado é gravado como base do tributo e arredondado. [código]
3. **Base original.** Se a regra de base tem percentual de redução (`F27_REDBAS` > 0), o motor executa a fórmula de base uma segunda vez com o fator de redução igual a 1 e guarda o resultado como base original (vai para `CJ3_BASORI`). A diferença entre base original e base é a parcela reduzida. [código]
4. **Alíquota** (`ALQ:<regra>`): executa a fórmula de alíquota e grava a alíquota do tributo. Para uso na fórmula de valor, a alíquota percentual é dividida por 100; alíquota em valor (tipo `2`) ou com URF não é dividida. [código]
5. **Alíquota original.** Se a regra de alíquota tem redução (`F28_REDALI`) ou redução adicional (`F28_REDADC`), o motor apura a alíquota original — por nova execução sem o fator quando a redução é de 100%, ou por conta inversa (alíquota ÷ (1 − redução)) quando é menor — e guarda para o livro (`CJ3_ALIQOR`, `CJ3_PREDAL`). [código]
6. **Valor**: resultado da fórmula de valor, submetido aos limites mínimo e máximo da regra (`F2B_VLRMIN`/`F2B_VLRMAX`, operandos `F2B_OPRMIN`/`F2B_OPRMAX`), gravado e arredondado. [código]
7. **Escrituração**: logo após o valor, o motor aplica a regra de escrituração da regra de tributo (ver [[escrituracao-diferimento-e-parcela-reduzida]]). [código]
8. Resultado negativo de qualquer fórmula vira zero. [código]

A ordem entre base e alíquota é a ordem em que os operandos aparecem na fórmula de valor. Se a fórmula de valor não citar `BAS:` ou `ALQ:` da própria regra, a base ou a alíquota correspondente não é calculada nem gravada. [inferência: base e alíquota só são gravadas dentro do tratamento dos operandos `BAS:`/`ALQ:` em `xFisExecNPI`]

### Onde entra cada índice

| Elemento | Operando | Efeito na fórmula | De onde vem o número |
|---|---|---|---|
| Redução de base | `I:PERC_REDUCAO_BASE` | Fator 1 − %/100, multiplicado onde estiver escrito (antes ou depois de frete, IPI etc.) | `F27_REDBAS` da regra de base |
| MVA | `I:MVA` | Fator 1 + %/100; zero se não houver MVA para o NCM | `CIU_MARGEM` (regra por NCM tipo `1`) |
| Índice auxiliar de MVA | `I:INDICE_AUXILIAR_MVA` | %/100 (percentual puro em fórmula de alíquota) | `CIU_MVAAUX` |
| Pauta | `I:PAUTA` | Valor de pauta por unidade, sem conversão | `CIU_VLPAUT` (tipo `2`, casado também pela unidade de medida) |
| Majoração | `I:MAJORACAO` | %/100 em fórmula de base ou valor; percentual puro em fórmula de alíquota | `CIU_MAJORA` (tipo `3`) |
| Alíquota por NCM | `I:ALIQ_NCM` | Percentual puro, usado na fórmula de alíquota | `CIU_ALIQTR` (tipo `4`) |
| Alíquota fixa | número na fórmula ou `F28_ALIQ` | Constante | regra de alíquota |
| Alíquota de serviço | `I:ALQ_SERVICO` | Alíquota do município; na falta, a da lei complementar | `CIY_ALIQ`, `CIT_ALIQ` |
| Redução de alíquota | `I:PERC_REDUCAO_ALIQ` | Fator 1 − %/100 | `F28_REDALI` |
| Redução adicional de alíquota | `I:PERC_REDUCAO_ADC` | Fator 1 − %/100 | `F28_REDADC` |
| Diferimento | `I:PERC_DIFERIMENTO` | Fator 1 − %/100 (1 se 100%; zero se não houver percentual) | `CJ2_PERDIF` da regra de escrituração |
| URF | `U:<código>` | Valor da URF do ano e mês da operação, sem conversão (o percentual `F28_UFRPER` só é aplicado pelo motor no modo sem fórmula) | `F2A_VALOR` da URF da regra de alíquota (`F28_URF`) |

Todas as linhas: [código].

Regras por NCM (`CIU`): o registro é localizado por NCM do item, tributo da regra, UF de origem e UF de destino (ou `**`), origem do produto (ou `*`), vigência, e opcionalmente CEST e EX da NCM. O número encontrado fica guardado no tributo do item e é gravado em `F2D` (`F2D_MVA`, `F2D_PAUTA`, `F2D_MAJORA`, `F2D_ALIQTR`) e no livro (`CJ3_MVA`, `CJ3_PAUTA`, `CJ3_PEMAJO`, `CJ3_ALIQTR`). [código]

### Majoração por tributo separado

Além do índice `I:MAJORACAO`, a regra de tributo pode apontar um **tributo de majoração** (`F2B_TRBMAJ`). Nesse caso o valor tributado desse outro tributo é escriturado como "valor majorado" do tributo principal (`CJ3_VLMAJO`) e gravado em `F2D_TRBMAJ`, `F2D_VALMAJ` e `F2D_ALQMAJ`. [código]

### Base alternativa: `MAIOR` e `MENOR`

A regra de tributo pode ter uma segunda regra de base (`F2B_RBASES`). Com as funções `MAIOR`/`MENOR` na fórmula de base, o motor calcula os dois operandos, aplica ao segundo o percentual `F2B_RDBASE` (quando entre 0 e 100) e segue com o operando escolhido; se o escolhido for a regra de base auxiliar, os dados dela (redução, unidade) substituem os da regra principal naquele item. [código]

### Limites de valor

Se o valor calculado ultrapassa o máximo ou fica abaixo do mínimo configurado, o motor aplica a ação configurada para o limite (`F2B_ACMAX`/`F2B_ACMIN`, a partir da 12.1.2410); ao final do enquadramento há uma validação que pode remover o tributo do item. [código]

### Regras sem fórmula (modo antigo)

- **Base** pela origem `F27_VALORI`: `01` valor da mercadoria, `02` quantidade, `03` valor contábil, `04` crédito presumido, `05` base do ICMS, `06` base original do ICMS, `07` valor do ICMS, `08` frete, `09` duplicata, `10` total do item. [código]
- **Acréscimos e deduções** por indicador (1 = sem ação, 2 = subtrai, 3 = soma): desconto (`F27_DESCON`), frete (`F27_FRETE`), seguro (`F27_SEGURO`), despesas (`F27_DESPE`), ICMS desonerado (`F27_ICMDES`), ICMS-ST (`F27_ICMRET`). [código]
- **Redução** `F27_REDBAS` aplicada antes (`F27_TPRED` = `1`) ou depois (`2`) dos acréscimos e deduções; não é aplicada quando a origem é quantidade. [código]
- **Alíquota** pela origem `F28_VALORI`: `01` alíquota do ICMS, `02` crédito presumido, `03` alíquota do ICMS-ST, `04` alíquota informada (`F28_ALIQ`), `05` URF × percentual. [código]
- **Valor**: base × alíquota ÷ 100 quando percentual; base × alíquota quando valor por unidade ou URF. [código]

## O que pode, o que deve e o que não pode

- **Deve**: toda redução, MVA, pauta ou majoração prevista para a operação precisa estar **na fórmula**; preencher só o percentual no cadastro, sem o operando na fórmula, não reduz nada. [código]
- **Deve**: a posição de `I:PERC_REDUCAO_BASE` na fórmula define se a redução alcança frete, seguro, despesas e IPI; o motor não decide isso. [código]
- **Deve**: regra de ST ou de antecipação com `I:MVA` exige regra por NCM tipo MVA para todo NCM enquadrado; NCM sem MVA zera o fator. [código]
- **Pode**: somar alíquotas na fórmula de valor (por exemplo, alíquota do tributo mais adicional); nesse caso o motor não divide por 100 o operando seguido de `+` ou `-`. [código]
- **Não pode**: usar unidade de medida na regra de base diferente das duas unidades do produto; o tributo simplesmente não calcula. [código]
- **Não pode**: esperar valor negativo (crédito) como resultado. [código]

## Relação com a planilha modelo

- Coluna "base de cálculo" (memória) → fórmula da regra de base (`CIN` tipo `1`, ligada a `F27`). [inferência: a memória descrita é uma expressão de operandos]
- Coluna "redução de base" → `F27_REDBAS` **e** operando `I:PERC_REDUCAO_BASE` na fórmula de base. [código]
- Coluna "alíquota": valor fixo → constante/`F28_ALIQ`; "REGRA NCM" → `I:ALIQ_NCM` com registro `CIU` tipo `4`; "ZERO" → `O:ZERO`. [inferência: correspondência dos rótulos descritos; ver [[fisa162]]]
- Coluna "redução de alíquota" → `F28_REDALI` e `I:PERC_REDUCAO_ALIQ`. [código]
- Coluna "majoração" → `I:MAJORACAO` (percentual por NCM, `CIU` tipo `3`) ou tributo de majoração (`F2B_TRBMAJ`); a planilha precisa deixar claro qual dos dois. [código]
- Coluna "fórmula `(Base * Alíquota)`" → fórmula de valor da regra de tributo (`CIN` tipo `8`). [inferência: mesma correspondência]
- Aba "Regras por NCM" (alíquota, MVA, pauta, majoração por NCM, UF origem, UF destino, origem do produto) → `CIU` tipos `4`, `1`, `2`, `3` com `CIU_NCM`, `CIU_UFORI`, `CIU_UFDEST`, `CIU_ORIGEM`. [código]

## A validar

- Como o cadastro monta automaticamente a fórmula a partir das opções de origem e dos indicadores de soma/subtração (frete, seguro, despesas, desconto) — está em [[fisa161]] e [[fisa162]], fora do escopo desta pasta.
- Ações de limite (`F2B_ACMAX`/`F2B_ACMIN`): identifiquei a chamada (`VlrLimite`, `ValidaTGLimite`), mas não li o detalhe de cada ação.
- Comportamento quando existem dois registros `CIU` do mesmo tipo aplicáveis ao item (UF específica e `**`): ver "A validar" em [[enquadramento-de-regras]].
- Tabela progressiva e dedução por dependentes (IRRF) não foram detalhadas nesta nota.

## Fontes

- Fonte: Livros Fiscais/CONFXFIS.prw :: AddTrbGen (linha ~1202) — carga de regra de base, alíquota, índices por NCM e limites no tributo do item.
- Fonte: Livros Fiscais/CONFXFIS.prw :: FisCalcTG (linha ~1633), FisCalcForm (linha ~7013), BaseEnq (linha ~7087), ExecMaxMin (linha ~7110), FisCalcLeg (linha ~6756).
- Fonte: Livros Fiscais/CONFXFIS.prw :: xFisExecNPI (linha ~3743; tratamento de `BAS`, `ALQ` e `VAL` em ~3916–4010).
- Fonte: Livros Fiscais/CONFXFIS.prw :: ValOperPri (linha ~4749; índices em ~5171–5403), VlrLimite (linha ~9103), ValidaTGLimite (linha ~10311), DefBaseAux (linha ~11253).
- Fonte: Livros Fiscais/CONFXFIS.prw :: QryTribGen (linha ~454; junções `CIU` em ~721–846).
- Fonte: Livros Fiscais/CONFXFIS.prw :: FisGrvTrbGen (linha ~2012), FisGrvCJ3 (linha ~2115).

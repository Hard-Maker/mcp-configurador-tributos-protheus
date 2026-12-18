---
titulo: Configurador × TES (legado) — quando substitui, como convivem e como diagnosticar
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/matxfis.prx :: MaFisRecal (linha ~3282)"
  - "Fonte: Livros Fiscais/matxfis.prx :: AtuTrbLeg (linha ~13998)"
  - "Fonte: Livros Fiscais/matxfis.prx :: MaFisTG (linha ~13791)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: ChkTribLeg (linha ~3203)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: ListTrbLeg (linha ~3270)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisGrvTrbGen (linha ~2012)"
  - "Fonte: Livros Fiscais/FISXICMS.prw :: ICMSConf (linha ~2217)"
  - "Fonte: Livros Fiscais/IMPXFIS.prw :: RetLFLeg (linha ~12498)"
tags: [configurador-tributos, motor-de-calculo, tes, legado, idtrib, diagnostico]
---

# Configurador × TES (legado) — quando substitui, como convivem e como diagnosticar

## Resumo

A substituição do cálculo legado (TES, parâmetros e exceções fiscais) pelo Configurador é decidida **por tributo e por item**, não por um parâmetro geral: o tributo legado é considerado "do Configurador" quando o item tem uma regra enquadrada cujo tributo está ligado ao ID TOTVS daquele tributo legado (`F2E_IDTRIB`) e essa regra produziu base, valor ou foi marcada como valor zero. [código]
Nesse caso o motor recalcula o tributo legado apenas para **copiar** base, alíquota, valor, CST e coluna do livro da regra do Configurador para os campos legados do item; os demais tributos do mesmo item continuam pela TES. [código]
O sinal de que o item passou pelo Configurador é o campo `D1_IDTRIB` / `D2_IDTRIB` / `FT_IDTRIB` preenchido, e o detalhe por tributo está em `F2D` (cálculo) e `CJ3` (escrituração). [código]

## Como funciona

### O que liga o Configurador

- Não localizei parâmetro `MV_` que ligue ou desligue a substituição; no motor (`CONFXFIS`) só aparecem `MV_SOBRA`, `MV_RNDPREC` e `MV_ESTADO`, nenhum deles de ativação. [código]
- O Configurador roda quando: a rotina chamadora está preparada (`ChkTrbGen` confirma que existem a tabela `F2D`, o campo de ID no item e as funções do motor, e passa esse resultado a `MaFisIni`), existe ao menos uma regra `F2B` na filial e o participante consta em algum perfil de participante. [código]
- Rotinas em que encontrei a chamada preparada: documento de entrada (`MATA103`), faturamento (`MATA461`), nota manual de entrada e de saída dos livros fiscais (`MATA910`, `MATA920`). [código]

### Ordem dentro do recálculo do item

1. `MaFisRecal` executa primeiro o cálculo legado do campo alterado. [código]
2. Guarda a lista dos tributos legados que já estavam cobertos pelo Configurador (`ListTLegTG`). [código]
3. Chama o Configurador (`xFisTrbGen` → `FisTribGen`): enquadra e calcula as regras do item. [código]
4. Arredonda base e valor dos tributos genéricos e refaz totais se a regra de escrituração altera total ou duplicata. [código]
5. Compara a lista de antes e depois (`ChkCalcTLeg`) e, para cada tributo legado que passou a ser (ou deixou de ser) coberto pelo Configurador, chama de novo a função legada daquele tributo (`AtuTrbLeg`). [código]
6. Recalcula IBS/CBS para atualizar dependências (`xRecReforma`). [código]

### Quando um tributo legado é considerado "do Configurador"

`ChkTribLeg(item, ID)` devolve verdadeiro quando existe no item um tributo genérico com aquele `F2E_IDTRIB` **e** ele tem base maior que zero, ou valor maior que zero, ou foi marcado como valor zero (uso do operando `O:ZERO`), ou foi carregado de um documento gravado; para IBS estadual, IBS municipal e CBS vale também quando a incidência da escrituração é tributada, mesmo com valor zero. [código] O teste olha só a **primeira** regra do item com aquele ID (`FisPosTLeg` usa o índice `IT_TG_IDTRIB_IDX`); uma segunda regra do mesmo tributo não é avaliada. [código]

Consequência: uma regra enquadrada que resulta em base e valor zero **sem** `O:ZERO` não assume o tributo — o legado (TES) continua valendo para ele. [código]

### Tributos legados que podem ser substituídos

A lista do motor (`ListTrbLeg`) tem 58 IDs: ICMS (`000021`), IPI (`000022`), ICMS-ST (`000056`), DIFAL (`000037`), ICMS complementar (`000038`), antecipação (`000039`), FECP (`000040`), FCP-ST (`000041`), FCP complementar (`000042`), PIS e COFINS de apuração (`000015`, `000016`), de retenção (`000045`, `000043`), ST (`000046`, `000044`) e majorados (`000048`, `000049`), ISS (`000020`), ISS bitributado (`000047`), II (`000017`), IR (`000018`), INSS (`000019`), INSS patronal (`000036`), CSLL (`000026`), CIDE (`000023`), CPRB (`000024`), FUNRURAL (`000002`), SENAR (`000003`), SEST (`000013`), AFRMM (`000004`), fundos estaduais (FABOV, FACS, FAMAD, FASEMT, FETHAB, FUNDERSUL, FUNDESA, IMAMT, FEEF, PROTEGE, FUMIPEQ, TPDP), créditos presumidos (`000029` a `000032`), SECP (`000033` a `000035`), dedução (`000050`), frete autônomo e embarcador (`000051`, `000057`), ICMS desonerado (`000052`), descontos de Zona Franca de PIS e COFINS (`000053`, `000054`), estorno de crédito de ICMS (`000055`), crédito outorgado (`000058`) e ST monofásico (`000059`). [código]

IBS, CBS e IS (`000060` em diante) **não têm cálculo legado**: só existem pelo Configurador (ver [[ibs-cbs-is-no-calculo]]). [inferência: não constam em `ListTrbLeg`; constam apenas como IDs de tributo em `matxdef.ch`]

Regras cujo tributo **não** tem ID TOTVS legado (tributo criado pelo cliente) são calculadas e gravadas só em `F2D`/`CJ3`; não mexem em nenhum campo legado. [código]

### O que é copiado para os campos legados (exemplos lidos)

| Tributo | Função | Campos legados que recebem os valores da regra |
|---|---|---|
| ICMS | `ICMSConf` | `IT_BASEICM`, `IT_ALIQICM`, `IT_VALICM`; percentual de redução (`IT_PREDIC` = 100 − redução); pauta; CST (`RE_CST` vai para a situação tributária quando a tabela de CST é `000001`, ou para o CSOSN quando é `000002`); percentual e valor diferido; coluna do livro; número do livro; ICMS desonerado e estorno de crédito quando há regras com esses IDs |
| IPI | `FISXIPI.PRW` (trecho ~497) | `IT_BASEIPI`, `IT_ALIQIPI`, `IT_VALIPI`, `IT_PREDIPI`, `IT_PAUTIPI`; CST do IPI; coluna do livro |
| ICMS-ST | `FISXICMSST.PRW` (trecho ~2055) | `IT_BASESOL`, `IT_ALIQSOL`, `IT_VALSOL`, `IT_PREDST`, `IT_PAUTST`, `IT_MARGEM` (MVA) |
| PIS / COFINS | `FISXPIS.prw` (~847), `FISXCOFINS.prw` | apuração: `IT_BASEPS2`/`IT_ALIQPS2`/`IT_VALPS2` e equivalentes `CF2`, com CST; retenção: `IT_BASEPIS`…/`IT_BASECOF`…; ST: `PS3`/`CF3` |
| ISS | `FISXISS.prw` (~584) | `IT_BASEISS`, `IT_ALIQISS`, `IT_VALISS`, `IT_PREDISS`, CST do ISS |

Todas as linhas: [código]. Como esses campos legados são os que as rotinas gravam em `SD1`/`SD2`/`SFT`, os campos tradicionais (`D2_VALICM`, `FT_VALICM` etc.) passam a conter o valor calculado pela regra. [inferência: as referências `IT_*` são a origem da gravação legada; a gravação campo a campo não foi relida]

Detalhes relevantes:

- Com ICMS pelo Configurador, o bloco legado de ICMS roda mesmo que a TES esteja com "calcula ICMS = N", e a TES em memória passa a "S". [código]
- Com IPI pelo Configurador, o IPI legado deixa de ser somado ao total do item pela regra da TES; quem decide se o valor soma no total é a regra de escrituração (`CJ2_STOTNF`). [código]
- A coluna do livro legado (tributado, isento, outros) vem da incidência da regra de escrituração (`RetLFLeg`): incidências `1`, `4`, `5`, `7` → tributado; `2`, `6` → isento; `3` → outros; se houver redução de base e incidência da parcela reduzida informada, esta prevalece; em qualquer outro caso vale a coluna da TES. [código]
- A geração do livro (`SFT`/`SF3`) é forçada quando algum item tem ISS, ICMS, IPI, DIFAL, IBS, CBS ou IS calculado pelo Configurador com regra de escrituração (`lCfgGeraLivro`). [código]

### Convivência

- A convivência é por tributo dentro do mesmo item: um item pode ter ICMS pelo Configurador e PIS/COFINS pela TES. [código]
- A TES continua obrigatória e continua definindo tudo o que não é tributo coberto por regra (estoque, duplicata, CFOP, demais tributos). [inferência: o motor apenas sobrepõe referências de tributos específicos]
- Dados adicionais da regra de escrituração podem sobrepor referências da TES (motivo de desoneração do ICMS, indicador de natureza do frete, regime especial de ST). [código]

### Onde o resultado é gravado

- `F2D`: um registro por regra calculada no item, somente se base > 0, ou valor > 0, ou dedução de dependentes > 0, ou valor zero marcado, ou IBS/CBS tributado. Campos: `F2D_IDREL` (ID do item, o mesmo gravado em `D1_IDTRIB`/`D2_IDTRIB`), `F2D_TABELA` (`SD1` ou `SD2`), `F2D_TRIB` (código da regra), `F2D_IDCAD` (ID da regra `F2B`), `F2D_IDTGEN` (ID TOTVS do tributo), `F2D_BASE` ou `F2D_BASQTD`, `F2D_ALIQ`, `F2D_VALOR`, `F2D_IDBASE`, `F2D_IDALIQ`, IDs das fórmulas (`F2D_IFBAS`, `F2D_IFALQ`, `F2D_IFVAL`), índices usados (`F2D_MVA`, `F2D_AUXMVA`, `F2D_PAUTA`, `F2D_MAJORA`, `F2D_AUXMAJ`, `F2D_ALIQTR`), `F2D_DTEXCL` (data de exclusão). [código]
- `CJ3`: um registro por regra com regra de escrituração; ligado por `CJ3_IDF2D` = `F2D_ID` e `CJ3_IDTGEN` = ID do item. [código]
- `SD1`/`SD2`: `D1_IDTRIB`/`D2_IDTRIB` recebem o retorno de `MaFisTG`, que só vem preenchido se ao menos uma regra foi gravada em `F2D`. [código]
- `SFT`: `FT_IDTRIB` recebe o ID do item quando o item tem ao menos uma regra enquadrada. [código]
- Cancelamento/exclusão não apaga `F2D`/`CJ3`: preenche `F2D_DTEXCL` e `CJ3_DTEXCL`. [código]

## O que pode, o que deve e o que não pode

- **Deve**: para o Configurador assumir um tributo legado, o cadastro do tributo (`F2E`) precisa estar ligado ao ID TOTVS correto (`F2E_IDTRIB`); sem isso a regra calcula um tributo "paralelo" e o legado continua calculando o seu. [código]
- **Deve**: quando a intenção é tributo zerado (isento, não tributado, suspenso) mas escriturado pelo Configurador, usar o operando `O:ZERO` na fórmula; base e valor zero por outro caminho devolvem o tributo ao legado. [código]
- **Pode**: migrar tributo a tributo, mantendo os demais na TES. [código]
- **Não pode**: assumir que "TES com ICMS = N" impede o ICMS: havendo regra enquadrada com valor, o ICMS é calculado e escriturado. [código]
- **Não pode**: usar `FT_IDTRIB` preenchido como prova de que um tributo específico veio do Configurador; ele só indica que houve regra enquadrada no item. O tributo exato se confirma em `F2D`/`CJ3`. [código]

## Relação com a planilha modelo

- Cada linha da "Jornada Unificada" só substitui a TES para o tributo da linha, e só nos itens que a linha enquadra; tributos sem linha continuam exigindo TES correta. [código]
- Coluna de escrituração "incidência no livro" define também a coluna do livro legado (tributado/isento/outros) e a coluna "CST" passa a ser o CST gravado no item para ICMS, IPI, PIS, COFINS e ISS. [código]
- Linhas com alíquota "ZERO" devem resultar em fórmula com `O:ZERO` para o Configurador manter a posse do tributo. [inferência: de `ChkTribLeg` e do tratamento de `O:ZERO`; a forma como o cadastro traduz "ZERO" está em [[fisa162]]]

### Roteiro de diagnóstico (de onde veio o valor)

1. `D1_IDTRIB` / `D2_IDTRIB` em branco → nenhum tributo genérico foi gravado para o item: tudo veio da TES.
2. Preenchido → consultar `F2D` com `F2D_IDREL` igual ao ID e `F2D_DTEXCL` em branco. Cada registro é uma regra calculada (`F2D_TRIB` = código da regra; `F2D_IDCAD` = `F2B_ID`).
3. Para saber se a regra assumiu um tributo legado, ver `F2D_IDTGEN` (ex.: `000021` = ICMS). Sem registro com o ID do tributo, aquele tributo veio da TES.
4. Escrituração: `CJ3` com `CJ3_IDTGEN` igual ao `FT_IDTRIB` (CST, valores tributado/isento/outros/diferido, base original). A rotina [[fisa160k]] mostra e permite ajustar esses registros.
5. Dois registros `F2D` do mesmo tributo no mesmo item indicam regras sobrepostas (ver [[enquadramento-de-regras]]).

## A validar

- Divergência com TDN e FAQ: os textos da TOTVS dizem que o Configurador prevalece sobre a TES sempre que o tributo está configurado nos dois lugares. No fonte a troca depende do resultado: regra enquadrada com base e valor zero, sem `O:ZERO`, não assume o tributo e o legado continua valendo (`CONFXFIS.prw :: ChkTribLeg`/`FisTGVldVal`). Vale o código; confirmar em base de teste um caso de alíquota zero sem `O:ZERO`.
- Confirmar em base de teste que os campos tradicionais de `SD1`/`SD2`/`SFT` recebem os valores da regra (a cópia para as referências `IT_*` foi lida; a gravação campo a campo não).
- Pedido de venda (`MATA410`): não localizei no fonte principal a passagem do indicador de tributos genéricos; confirmar se a planilha financeira do pedido calcula pelo Configurador.
- Demais funções "de-para" (DIFAL, FECP, INSS, IR, CSLL, FUNRURAL etc.) foram identificadas em `AtuTrbLeg` mas não lidas campo a campo.
- O campo `F2D_ORIGEM` (origem do valor: ajuste manual, Configurador ou operando de integração) só existe a partir da 12.1.2610; confirmar disponibilidade no ambiente.

## Fontes

- Fonte: Livros Fiscais/matxfis.prx :: MaFisIni (linha ~423) — `NF_TEMF2B`, `NF_CALCTG`, `NF_PERF_PART`, `NF_CHKTRIBLEG`.
- Fonte: Livros Fiscais/matxfis.prx :: MaFisRecal (linha ~3282; trecho ~5722–5769) — ordem legado → Configurador → sincronização.
- Fonte: Livros Fiscais/matxfis.prx :: AtuTrbLeg (linha ~13998) — reexecução das funções legadas por ID.
- Fonte: Livros Fiscais/matxfis.prx :: MaFisTG (linha ~13791) — gravação e exclusão, retorno do ID.
- Fonte: Livros Fiscais/matxfis.prx :: MaFisVTot (linha ~9577) — IPI do Configurador fora da soma legada do total.
- Fonte: Livros Fiscais/CONFXFIS.prw :: FisTGVldVal (linha ~3105), FisPosTLeg (linha ~3139), ChkTribLeg (linha ~3203), fisTribIVA (linha ~3056), ListTrbLeg (linha ~3270), ChkCalcTLeg (linha ~3409).
- Fonte: Livros Fiscais/CONFXFIS.prw :: FisGrvTrbGen (linha ~2012), FisGrvCJ3 (linha ~2115), FisDelTrbGen (linha ~2200), FisChkTG (linha ~2248).
- Fonte: Livros Fiscais/FISXICMS.prw :: FISXVICMS (linha ~28), ICMSConf (linha ~2217).
- Fonte: Livros Fiscais/FISXIPI.PRW (trecho ~497–530); Livros Fiscais/FISXICMSST.PRW (trecho ~2055); Livros Fiscais/FISXPIS.prw (trecho ~847); Livros Fiscais/FISXISS.prw (trecho ~584).
- Fonte: Livros Fiscais/IMPXFIS.prw :: xFisAtuSF3 (linha ~2375; trecho ~4124, gravação de `FT_IDTRIB`), RetLFLeg (linha ~12498), lCfgGeraLivro (linha ~13670), ChkTrbGen (linha ~8545), xFisGrvCJ3 (linha ~13973).
- Fonte: Livros Fiscais/matxdef.ch (linhas ~3129–3204) — tabela de IDs TOTVS (`TRIB_ID_*`).
- Fonte: Gestão de Suprimentos/Gestão de Compras/mata103.prw :: a103Grava (linha ~16825); Materiais/mata461.prx :: MaPvl2Sd2 (linha ~6026); Livros Fiscais/mata910.prw :: A910Grava (linha ~1818); Livros Fiscais/mata920.prw :: A920Grava (linha ~2275).

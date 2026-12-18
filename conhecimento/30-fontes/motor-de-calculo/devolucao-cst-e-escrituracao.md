---
titulo: Devolução — de onde vêm os tributos, o CST e a escrituração
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisTribGen (linha ~101)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisDevTrbGen (linha ~2277)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisLoadTG (linha ~1686)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: AddTrbGen (linha ~1202)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisDevEnqIBSCBS (linha ~11591)"
  - "Fonte: Livros Fiscais/matxfis.prx :: MaFisEspOri (linha ~15895)"
tags: [configurador-tributos, motor-de-calculo, devolucao, cst, escrituracao, beneficiamento]
---

# Devolução — de onde vêm os tributos, o CST e a escrituração

## Resumo

Em documento que referencia um item de nota de origem (devolução, beneficiamento e nota de crédito de retorno), o motor **não enquadra regras**: ele carrega os tributos genéricos gravados na nota original (`F2D`/`CJ3`), com as mesmas regras, e proporcionaliza base e valor pela quantidade devolvida. [código]
O CST da devolução vem do campo **CST de devolução** (`CJ2_CSTDEV`) da versão da regra de escrituração usada na nota original; incidência, parcela reduzida e total da nota também têm campos próprios de devolução. [código]
Sem referência à nota de origem, a devolução é calculada como qualquer documento, pelo enquadramento normal das regras. [código]

## Como funciona

### Quando o motor "espelha" a origem

- Tipos de documento: devolução (`D`), beneficiamento (`B`) e nota de crédito (`5`) de cliente com tipo de complemento `3`, `4` ou `6` (`MaFisEspOri`). [código]
- Condição adicional: o item precisa ter o registro de origem informado (`IT_RECORI`). [código]
- O espelhamento é refeito quando muda o registro de origem, a quantidade, o total ou o valor da mercadoria do item, ou quando a chamada não informa campo. [código]

### Carga a partir da nota original

1. O motor posiciona o item original: em documento de cliente, o item de saída (`SD2`), lendo `D2_IDTRIB` e `D2_QUANT`; nos demais, o item de entrada (`SD1`), lendo `D1_IDTRIB` e `D1_QUANT`. [código]
2. Zera os tributos genéricos do item da devolução. [código]
3. Se o ID da origem está preenchido e há quantidade (ou, em devolução, valor total) no item, carrega de `F2D` todos os tributos daquele ID, com as regras **que valiam na nota original**: regra de tributo por `F2D_IDCAD`, regra de base por `F2D_IDBASE`, regra de alíquota por `F2D_IDALIQ`, fórmulas por `F2D_IFBAS`/`F2D_IFALQ`/`F2D_IFVAL` e regra de escrituração pela versão gravada em `CJ3_IDRESC`. [código]
4. Em devolução entre filiais, a leitura é feita na filial do item de origem. [código]
5. Devolução parcial (quantidade diferente da original): valor, base e base original são multiplicados por quantidade devolvida ÷ quantidade original. Devolução integral usa os valores originais. [código]
6. Tributo carregado com base e valor zero em devolução ou beneficiamento é mantido como "valor zero". [código]
7. Se a política para documentos com origem estiver disponível (tabelas `CI6`/`CI7`, release 12.1.2610), cada tributo pode ser zerado (modo `1`) ou omitido (modo `2`) conforme o perfil de operação da regra e o tipo de nota. [código]
8. Por fim a escrituração é refeita para cada tributo, em modo devolução. [código]

Consequência: o CFOP, o participante e o produto da nota de devolução **não** selecionam regra para os tributos espelhados; o que manda é o que foi calculado na origem. [código]
Se a nota original não tinha tributos do Configurador (`D1_IDTRIB`/`D2_IDTRIB` em branco), nada é carregado e os tributos da devolução ficam com o cálculo legado, exceto o tratamento de IBS/CBS descrito adiante. [código]

### CST da devolução

- Regra geral: o CST do tributo na devolução é o `CJ2_CSTDEV` da regra de escrituração usada na origem. Não há, na carga, retorno ao `CJ2_CST` quando o `CJ2_CSTDEV` está vazio — o CST fica em branco. [código]
- Exceção: quando a regra de escrituração tem código de classificação tributária (`CJ2_CCT`) e a escrituração original tem CST gravado, a devolução repete o CST gravado na origem (`CJ3_CST`). É o caso das regras de IBS/CBS/IS. [código]
- Para tributos com correspondente legado, esse CST é o que vai para o campo de CST do item (ver [[configurador-x-tes-legado]]). [código]

### Incidência e total da nota na devolução

| Campo de devolução | Substitui | Condição |
|---|---|---|
| `CJ2_INCDEV` (incidência na devolução) | `CJ2_INCIDE` | se preenchido |
| `CJ2_INCRBS` (incidência da parcela reduzida na devolução) | `CJ2_IREDBS` | se preenchido |
| `CJ2_DSTONF` (total da nota na devolução) | `CJ2_STOTNF` | nota tipo `D` ou `B`, campo preenchido e diferente do original |

Todas as linhas: [código]. Os três campos existem a partir da 12.1.2510. [código]
A coluna do livro legado (tributado, isento, outros) também usa a incidência de devolução quando o documento é devolução com item de origem. [código]

### IBS e CBS em devolução de nota sem IBS/CBS

Se, depois da carga, o item da devolução não tiver IBS estadual, IBS municipal nem CBS (caso de nota original anterior à reforma), o motor faz um enquadramento normal das regras e aproveita **apenas** as regras cuja regra de escrituração tenha CST + código de classificação igual a `410031`, calculando e escriturando só IBS e CBS — o objetivo é emitir IBS/CBS zerados com CST 410 e classificação 410031. [código]
O próprio fonte registra que a classificação tributária não é critério de filtro do motor e que este é um tratamento pontual. [código]

## O que pode, o que deve e o que não pode

- **Deve**: preencher o CST de devolução (`CJ2_CSTDEV`) em toda regra de escrituração de tributo sujeito a devolução; em branco, a devolução sai sem CST para o tributo. [código]
- **Deve**: para devolução de compra de nota anterior à reforma, manter uma regra de IBS e uma de CBS enquadráveis na operação de devolução com CST 410 e classificação 410031 e valor zero. [código]
- **Pode**: definir incidência e efeito no total diferentes para a devolução, sem criar outra regra. [código]
- **Não pode**: corrigir tributo de devolução alterando a regra atual: a devolução usa a regra de base, de alíquota e a versão da regra de escrituração gravadas na nota original. [código]
- **Não pode**: contar com regra específica por CFOP de devolução para tributos espelhados; ela só atua em devolução **sem** item de origem. [código]

## Relação com a planilha modelo

- Coluna "CST de devolução" → `CJ2_CSTDEV`. É o único dado de devolução que a planilha descrita traz; incidência de devolução (`CJ2_INCDEV`, `CJ2_INCRBS`) e total da nota de devolução (`CJ2_DSTONF`) não têm coluna e, se necessários, precisam ser levantados à parte. [inferência: comparação entre as colunas descritas da planilha e os campos lidos]
- Linhas da planilha com CFOP de devolução só produzem efeito em devoluções lançadas sem vínculo com a nota de origem. [código]

## A validar

- Formato de gravação de `CJ2_CST` e `CJ2_CCT` para a comparação com `410031` (o motor compara a concatenação dos dois campos); confirmar no cadastro [[fisa160j]].
- Comportamento quando `CJ2_CSTDEV` está vazio: pela leitura o CST fica em branco; confirmar em base de teste e verificar se o cadastro obriga o campo.
- A carga da origem não filtra `F2D_DTEXCL`; confirmar o comportamento ao devolver item de nota original cancelada (cenário improvável).
- Política `CI6`/`CI7` (12.1.2610): fora da release de referência; não detalhada.

## Fontes

- Fonte: Livros Fiscais/matxfis.prx :: MaFisEspOri (linha ~15895).
- Fonte: Livros Fiscais/CONFXFIS.prw :: FisTribGen (linha ~101; ramo de devolução em ~153–168).
- Fonte: Livros Fiscais/CONFXFIS.prw :: FisDevTrbGen (linha ~2277), FisLoadTG (linha ~1686; seleção de CST em ~1801–1812; junção `CJ2`/`CJ3` em ~1906–1910).
- Fonte: Livros Fiscais/CONFXFIS.prw :: AddTrbGen (linha ~1202; tratamento de carga em ~1321–1345), DevTrbOperZero (linha ~12205), FisApplyRelPol (linha ~12153).
- Fonte: Livros Fiscais/CONFXFIS.prw :: FisLivroTG (linha ~7637; incidência de devolução em ~7673–7680), FisDevEnqIBSCBS (linha ~11591).
- Fonte: Livros Fiscais/IMPXFIS.prw :: RetLFLeg (linha ~12498).

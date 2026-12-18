---
titulo: Anatomia da regra tributária
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: ModelDef (linha ~115)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: Fsa160Form (linha ~1589)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: GetFormval (linha ~2205)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: PreGrvCIN (linha ~2297)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FuncObrig (linha ~2391)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: GetChvMd5 (linha ~2672)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: xFisTpForm (linha ~526)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: MontaTree (linha ~362)"
tags: [configurador-tributos, regra-tributaria, f2b, formula, perfil, escrituracao, planilha]
---

# Anatomia da regra tributária

## Resumo

A regra tributária (`F2B`, rotina [[fisa160]]) não guarda valores de cálculo: ela aponta, por código, para um tributo, uma regra de base, uma regra de alíquota, quatro perfis e, opcionalmente, regras de escrituração, financeira, de apuração e de guia. Cada linha da aba "Jornada Unificada" da planilha descreve uma regra tributária junto com o conteúdo das regras para as quais ela aponta. Carregar uma linha significa, portanto, criar ou reaproveitar vários cadastros antes de gravar a `F2B`.

## Como funciona

### Peças e vínculos

| Peça | Campo na `F2B` | Tabela de destino | Rotina | Obrigatória |
|------|----------------|-------------------|--------|-------------|
| Tributo | `F2B_TRIB` | `F2E` | [[fisa168]] | Dicionário (ver "A validar") |
| Regra de base | `F2B_RBASE` | `F27` | [[fisa161]] | Necessária para montar a fórmula padrão `[código]` |
| Regra de alíquota | `F2B_RALIQ` | `F28` | [[fisa162]] | Necessária para montar a fórmula padrão `[código]` |
| Base auxiliar | `F2B_RBASES` + `F2B_MAXMIN` | `F27` | [[fisa161]] | Opcional; os dois campos andam juntos `[código]` |
| Tributo de majoração | `F2B_TRBMAJ` | outra regra da `F2B` | [[fisa160]] | Opcional `[código]` |
| Dedução por dependentes | `F2B_DEDDEP` | `CIV` | [[fisa160c]] | Opcional `[código]` |
| Tabela progressiva | `F2B_DEDPRO` | `CIQ` | [[fisa160a]] | Opcional `[código]` |
| Regra de escrituração | `F2B_CODESC` | `CJ2` | [[fisa160j]] | Opcional no fonte `[código]` |
| Regra de apuração | `F2B_RAPUR` | `F2G` | [[fisa169]] | Opcional no fonte `[código]` |
| Regra financeira | `F2B_RFIN` | `FKK` | [[fina024rfi]] | Opcional no fonte `[código]` |
| Regra de guia | `F2B_RGGUIA` | `CJ4` | [[fisa160l]] | Opcional no fonte `[código]` |
| Perfil de origem e destino | `F2B_PEROD` | `F20` tipo `01` | [[fisa163]] | Dicionário (ver "A validar") |
| Perfil de participante | `F2B_PERFPA` | `F20` tipo `02` | [[fisa164]] | Dicionário (ver "A validar") |
| Perfil de operação | `F2B_PERFOP` | `F20` tipo `03` | [[fisa165]] | Dicionário (ver "A validar") |
| Perfil de produto | `F2B_PERFPR` | `F20` tipo `04` | [[fisa166]] | Dicionário (ver "A validar") |

Os vínculos com base, alíquota, majoração, dependentes, tabela progressiva e escrituração são conferidos ao sair de cada campo: o código precisa existir e, onde há versão, estar ativo. `[código]`

"Opcional no fonte" significa que o fonte da rotina não exige o campo; o dicionário do ambiente pode exigir. `[código]`

### O que fica atrás de cada peça

- **Regra de base (`F27`):** valor de origem, adições e deduções (frete, seguro, despesas, descontos, tributos) e redução de base. `[código]`
- **Regra de alíquota (`F28`):** origem da alíquota (fixa, do cadastro por NCM, pauta, URF, tabela progressiva e outras) e redução de alíquota. `[código]`
- **Regra de escrituração (`CJ2`):** incidência no livro, efeito no total da nota e da duplicata, diferimento, CST ou cClassTrib, dados de devolução e indicador de operação. Ela, por sua vez, aponta para a tabela de CST ([[fisa160i]]), para o cClassTrib ([[taxclassification]]) e para o indicador de operação ([[taxindop]]). `[código]`
- **Regra financeira (`FKK`):** aponta para regras de título, de cálculo financeiro, de retenção, de vencimento e de valores acessórios, mantidas pelo módulo financeiro. `[inferência]` — deduzido dos nomes dos campos de vínculo da `FKK` e dos nós "Regras Financeiras" da árvore do [[fisa170]]; os fontes financeiros estão fora deste escopo.
- **Regras por NCM (`CIS`, `CIT`, `CIU`):** não são apontadas por nenhum campo da regra tributária. `[código]`
- As regras por NCM entram no cálculo quando a regra de alíquota usa a origem por NCM ou por pauta, ou quando a fórmula usa os índices correspondentes (ver [[aliquota-ncm-mva-pauta-majoracao]]). `[inferência]` — a regra de alíquota grava os índices `I:ALIQ_NCM` e `I:PAUTA` na fórmula; a leitura da `CIU` pelo motor está fora deste escopo.

### Fórmulas

Cada regra tributária grava até seis fórmulas na `CIN`, ligadas pelo identificador `F2B_ID`: `[código]`

| Prefixo | Conteúdo |
|---------|----------|
| `BAS:` + código da regra | Base de cálculo da regra |
| `ALQ:` + código da regra | Alíquota da regra |
| `VAL:` + código da regra | Valor do tributo (aba "Tributado") |
| `ISE:` + código da regra | Valor isento |
| `OUT:` + código da regra | Valor de outros |
| `DIF:` + código da regra | Valor diferido |

- A fórmula padrão do valor é montada sozinha quando base e alíquota estão preenchidas: `( B:base * A:alíquota )`. `[código]`
- Variações automáticas: com base auxiliar, `MAIOR( B:base , B:auxiliar )` ou `MENOR( ... )`; com tributo de majoração, `( A:alíquota + ALQ:regra )`; com percentual de diferimento na escrituração, multiplicação por `I:PERC_DIFERIMENTO`; com tabela progressiva, subtração de `I:DED_TAB_PROGRESSIVA`. `[código]`
- O usuário pode editar a fórmula. Outras regras entram como operandos pelos prefixos acima, o que permite calcular um tributo sobre a base ou o valor de outro. `[código]`
- A sintaxe é verificada antes de gravar. `[código]`

### Ordem de criação

Para incluir uma regra tributária do zero, a ordem que respeita as validações é: `[inferência]` — deduzido das validações de vínculo, que exigem que o código de destino já exista.

1. Tributo ([[fisa168]]), se não for de fábrica.
2. Cadastros de apoio usados pelas regras: URF, tabela progressiva, regras por NCM, dependentes, CST, cClassTrib, indicador de operação.
3. Regra de base ([[fisa161]]) e regra de alíquota ([[fisa162]]).
4. Regra de escrituração ([[fisa160j]]) e, se houver, regra financeira, de apuração e de guia.
5. Perfis de origem e destino, participante, operação e produto.
6. Regra tributária ([[fisa160]]), em teste; depois, aprovação (ver [[status-e-aprovacao-de-regras]]).

## O que pode, o que deve e o que não pode

- **Pode:** reaproveitar a mesma regra de base, de alíquota, de escrituração ou o mesmo perfil em várias regras tributárias, já que o vínculo é por código. `[código]`
- **Pode:** usar o resultado de outra regra na fórmula (por exemplo `BAS:` ou `VAL:` de outra regra). `[código]`
- **Deve:** preencher base auxiliar e o critério maior ou menor sempre juntos. `[código]`
- **Não pode:** usar a mesma regra como base principal e auxiliar. `[código]`
- **Não pode:** apontar o tributo de majoração para a própria regra. `[código]`
- **Não pode:** deixar regra aprovada depender, na fórmula, de regra em teste. `[código]`
- **Não pode:** gravar com erro de sintaxe em qualquer das três fórmulas (tributado, isento, outros). `[código]`

## Relação com a planilha modelo

| Bloco da aba "Jornada Unificada" | Onde é gravado | Ligação com a regra tributária |
|----------------------------------|----------------|--------------------------------|
| FILIAL, REGRA, TRIBUTO | `F2B` | Própria regra `[código]` |
| E/S, CFOP, DESC_OP | Perfil de operação ([[fisa165]]) | `F2B_PERFOP` `[inferência]` — o perfil de operação é o único vínculo da regra que pode carregar CFOP; o conteúdo do perfil está fora deste escopo |
| Regra de cálculo: base e redução de base | `F27` | `F2B_RBASE` `[código]` |
| Regra de cálculo: alíquota e redução de alíquota | `F28` | `F2B_RALIQ` `[código]` |
| Regra de cálculo: fórmula da memória de cálculo | `CIN`, prefixo `VAL:` | `CIN_IREGRA` = `F2B_ID` `[código]` |
| Regra financeira, de título e de retenção | `FKK` e tabelas ligadas | `F2B_RFIN` `[código]` |
| Escrituração | `CJ2` | `F2B_CODESC` `[código]` |
| Regra de Apuração | `F2G` | `F2B_RAPUR` `[código]` |
| ORIGEM_DESTINO, PARTICIPANTE, OPERACAO, PRODUTO | `F20` | `F2B_PEROD`, `F2B_PERFPA`, `F2B_PERFOP`, `F2B_PERFPR` `[código]` |

- Linhas da planilha com a mesma base, alíquota ou escrituração podem compartilhar um único cadastro; o que distingue uma regra tributária da outra costuma ser o conjunto de perfis. `[inferência]` — deduzido de o vínculo ser por código e de os perfis serem os únicos campos de seleção da regra.
- A planilha não tem colunas para os códigos das regras de base e de alíquota: quem carrega precisa definir uma convenção de nomes respeitando as restrições de código (ver [[vigencia-historico-e-bloqueios]]). `[inferência]` — deduzido da lista de colunas da planilha.

## A validar

- Quais campos da `F2B` são obrigatórios no dicionário (tributo, perfis, vigência inicial).
- Como o motor escolhe a regra quando mais de uma atende ao documento (combinação dos quatro perfis e vigência).
- Conteúdo das regras financeiras, que estão em fontes fora deste escopo.
- Papel dos dados adicionais de operação (`CK5`) no cálculo.

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: ModelDef (linha ~115)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: Fsa160Form (linha ~1589)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: GetFormval (linha ~2205)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: PreGrvCIN (linha ~2297)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FuncObrig (linha ~2391)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: GetChvMd5 (linha ~2672)
- Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: xFisTpForm (linha ~526)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: MontaTree (linha ~362)

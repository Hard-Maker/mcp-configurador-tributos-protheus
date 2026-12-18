---
titulo: FISA160A — Regra de Tabela Progressiva (CIQ, CIR, CI2)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw :: ModelDef (linha ~50)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw :: ViewDef (linha ~138)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw :: FSAPos (linha ~256)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw :: VldCodigo (linha ~342)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw :: VALIDACAO (linha ~377)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw :: PosProces (linha ~407)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw :: VigIniFIm (linha ~463)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw :: FSA160AGRV (linha ~577)"
tags: [configurador-tributos, fisa160a, tabela-progressiva, ciq, cir]
---

# FISA160A — Regra de Tabela Progressiva (CIQ, CIR, CI2)

## Para que serve

- Cadastra tabelas progressivas por faixa de valor: cada faixa tem valor inicial, valor final, alíquota e valor a deduzir. `[código]`
- Quando o ambiente tem a tabela `CI2` e o campo `CIQ_DEDSIR`, permite também um grid de faixa especial com rendimento mensal inicial e final e redutor máximo. `[código]`
- A tabela é usada pela regra tributária no campo `F2B_DEDPRO` (ver [[fisa160]]) e pela regra de alíquota com origem `07` (ver [[fisa162]]). `[código]`

## Como acessar

- [[fisa170]] → Regras Fiscais → Cadastros → "Regra de Tabela Progressiva" (nó 003), que chama `FISA160A()`. O nó só existe quando o ambiente tem a tabela `CIN` e a função `FisExecNPI`. `[código]`
- Este cadastro é diferente do nó 203 "Regra de Tabelas Progressivas" das Regras Financeiras, mantido por [[fina024tpr]] na tabela `FKS`. `[código]`

## Tabelas e campos

| Tabela | Campo | Significado | Observação |
|--------|-------|-------------|------------|
| `CIQ` | `CIQ_CODIGO` | Código da regra | Só editável na inclusão `[código]` |
| `CIQ` | `CIQ_ID` | Identificador único | Gerado na inclusão `[código]` |
| `CIQ` | `CIQ_DEDSIR` | Dedução simplificada do IRPF | Só se o campo existir `[código]` |
| `CIR` | `CIR_ITEM` | Item da faixa | Obrigatório; numeração automática `[código]` |
| `CIR` | `CIR_VALINI` | Valor Inicial | Não pode repetir entre as linhas `[código]` |
| `CIR` | `CIR_VALFIM` | Valor Final | Obrigatório; não pode repetir `[código]` |
| `CIR` | `CIR_ALIQ` | Alíquota da faixa | Exigida na validação de linha `[código]` |
| `CIR` | `CIR_VALDED` | Valor da Dedução | `[código]` |
| `CIR` | `CIR_ID`, `CIR_IDCAB` | Identificador e vínculo com a `CIQ` | `CIR_IDCAB` = `CIQ_ID` `[código]` |
| `CI2` | `CI2_ITEM` | Item da faixa especial | `[código]` |
| `CI2` | `CI2_RENDIN`, `CI2_RENDFI` | Rendimento Mensal Inicial e Final | Não podem repetir `[código]` |
| `CI2` | `CI2_REDMAX` | Redutor Máximo | `[código]` |
| `CI2` | `CI2_ID`, `CI2_IDCAB` | Identificador e vínculo com a `CIQ` | `[código]` |

Na inclusão, a rotina grava dois registros na `CIN` para que a tabela possa ser usada em fórmulas: um descrito como "(Alíquota Tabela Progressiva)" com `CIN_TREGRA` = `11` e outro como "(Desconto Tabela Progressiva)" com `CIN_TREGRA` = `12`. `[código]`

## Regras e validações

- **Código:** não aceita `*`, `/`, `-`, `+`, `(`, `)` nem espaço no meio. `[código]`
- **Código duplicado:** inclusão ou alteração é bloqueada quando já existe outro registro com o mesmo `CIQ_CODIGO`. A mensagem exibida é "Regra já cadastrada para a vigência informada", embora a rotina não tenha campos de vigência. `[código]`
- **Grid de faixas obrigatório:** a `CIR` precisa ter ao menos uma linha; o limite é de 9.999 linhas. `[código]`
- **Validação de cada faixa (`FSAPos`):** valor final obrigatório; alíquota obrigatória; valor final maior ou igual ao inicial; valor inicial maior que o valor final da linha anterior; valor final menor que o valor inicial da linha seguinte. `[código]`
- **Faixa especial:** o grid da `CI2` é opcional. `[código]`
- **Sem versão:** a alteração grava direto no mesmo registro; a rotina não tem histórico. `[código]`
- **Exclusão:** apaga a regra e os dois registros da `CIN`. Não foi encontrada verificação de uso da tabela por regras tributárias. `[código]`

## Relação com a planilha modelo

- A planilha modelo não tem coluna própria para tabela progressiva. Uma regra que dependa dela precisa indicar o código em `F2B_DEDPRO` ou usar regra de alíquota com `F28_VALORI` = `07`. `[inferência]` — deduzido de não haver coluna correspondente na lista de colunas da planilha.

## Pontos de atenção

- Os tipos `11` e `12` da `CIN` usados aqui são os mesmos números usados pelas fórmulas de isento e de outros da regra tributária. O que diferencia os registros é o `CIN_IREGRA`, que aponta para o `CIQ_ID` ou para o `F2B_ID`. `[código]`
- Alterar a tabela não regrava a `CIN`: os registros de fórmula só são criados na inclusão e apagados na exclusão. `[código]`
- Não há vigência nem versão: alterar faixas muda o cálculo de documentos novos sem deixar registro do valor anterior. `[inferência]` — deduzido da ausência de campos de vigência e de histórico na rotina.

## A validar

- Se a `CIQ` tem campo de descrição e quais campos são obrigatórios no dicionário.
- Como o motor escolhe a faixa (limites inclusivos ou exclusivos) e aplica `CIR_VALDED`.
- Como a faixa especial da `CI2` e o campo `CIQ_DEDSIR` entram no cálculo.
- Qual operando de fórmula o motor resolve para a alíquota e para a dedução da tabela (`ALIQ_TAB_PROGRESSIVA`, `DED_TAB_PROGRESSIVA`). Ver [[fiscompfor]].

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw :: ModelDef (linha ~50)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw :: ViewDef (linha ~138)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw :: FSAPos (linha ~256)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw :: VldCodigo (linha ~342)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw :: VALIDACAO (linha ~377)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw :: PosProces (linha ~407)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw :: VigIniFIm (linha ~463)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160A.prw :: FSA160AGRV (linha ~577)

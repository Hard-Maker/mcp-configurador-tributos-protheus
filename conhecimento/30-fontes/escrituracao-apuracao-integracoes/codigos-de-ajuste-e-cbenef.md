---
titulo: Códigos de ajuste do SPED e cBenef no Configurador de Tributos
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/CALCODLAN.PRW :: BusCodLan (linha ~207)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISA181.PRW :: XTabelaLanc (linha ~483)"
  - "Fonte: Livros Fiscais/IMPXFIS.prw :: xFisCDA (linhas ~2028 e ~2163)"
  - "Fonte: Rdmake Padrao/expedicao/sped nf-e/nfesefaz.prw :: XmlNfeSef (linhas ~3152 e ~5936)"
  - "Fonte: Rdmake Padrao/expedicao/sped nf-e/nfesefaz.prw :: retaBenef (linha ~13453)"
tags: [configurador-tributos, codigo-de-ajuste, cbenef, sped-fiscal, nfe, icms]
---

# Códigos de ajuste do SPED e cBenef no Configurador de Tributos

## Resumo

No Configurador não existe campo "cBenef" nem campo "código de ajuste" na regra de cálculo ou na regra de escrituração. `[código]` — busca por "BENEF" em toda a pasta do Configurador só retorna descrições de tributo. Os dois nascem do mesmo cadastro: a **regra de ajuste de lançamento** ([[fisa181]]), que amarra um código de lançamento a uma regra de cálculo. Na gravação do documento, esse código vira um registro em `CDA` ou `CDV` ([[calcodlan]]); o SPED Fiscal usa esses registros como ajustes, e a transmissão da NF-e lê as **mesmas tabelas** para preencher a tag `cBenef`. `[código]` Portanto: o cBenef de um item é o próprio código de lançamento gravado para ele.

## Como funciona

**1. Cadastro.** Em [[fisa181]], cada linha liga uma regra de cálculo (`CJA_REGCAL`) a um código (`CJA_CODLAN`) de uma das quatro tabelas (`CJA_CODTAB`). `[código]`

**2. Geração no documento.** Se a regra foi calculada no item, a operação e a UF conferem e o valor escolhido é maior que zero, o lançamento é gerado ([[calcodlan]]). `[código]`

| Tabela escolhida | Onde é gravado | Campo do código |
|---|---|---|
| `01` Tabela 5.1.1 (ajuste da apuração) | `CDA` | `CDA_CODLAN` |
| `02` Tabela 5.2 (informações adicionais, valores declaratórios) | `CDV` | `CDV_CODAJU` |
| `03` Tabela 5.3 (ajuste por documento) | `CDA` | `CDA_CODLAN` |
| `04` Tabela IPI 4.5.4 | `CDA` | `CDA_CODLAN` |

**3. cBenef na NF-e de saída** (`nfesefaz.prw :: XmlNfeSef`). Para cada item, a origem depende da UF da filial e do parâmetro `MV_CODCST` (padrão `DF;PR=90;RJ;RS=10,90`): `[código]`

- **UF listada em `MV_CODCST`:** procura os lançamentos do item em `CDV` (tabela 5.2). Achou: o cBenef é o `CDV_CODAJU`, desde que o código esteja marcado para ir à NF-e (`CDV_NFE` diferente de `2`), com regras próprias por UF:
  - regra geral: vale o primeiro código encontrado;
  - SC: só quando o lançamento não é de crédito presumido e o CST do ICMS é 20, 30, 40, 41, 50, 51 ou 70, ou há redução de base;
  - RJ: quando o CST é 20, 40, 51 ou 70 (ou 30 e 90 com código preenchido);
  - lançamentos de **crédito presumido** (`CDV_TPLANC = 1`) vão para o grupo próprio de crédito presumido do item, com código, percentual (`CDV_PCLANC`) e valor.
  - Não achou lançamento: se o par UF = CST do parâmetro coincide com o CST do item, envia o literal "SEM CBENEF".
- **UF não listada e diferente de SP:** procura em `CDA`; o cBenef é o `CDA_CODLAN` **com exatamente 10 caracteres** (se houver mais de um, fica o último lido).
- **SP fora do parâmetro:** não busca cBenef por esse caminho.

Na NF-e de entrada com formulário próprio a lógica é a mesma, e a leitura de `CDA` ainda exige tipo de lançamento `2` (`CDA_TPLANC`), que é o tipo gravado para a tabela 5.3. `[código]`

**4. Ligação entre as duas pontas.** A transmissão não distingue se o registro de `CDA`/`CDV` veio da TES ou do Configurador; lê pela chave do documento e do item. `[código]` Logo, um código gerado pela regra de ajuste do Configurador alimenta o cBenef do mesmo jeito que um código amarrado à TES. `[inferência]` — as duas pontas foram lidas separadamente; o caminho completo não foi executado em ambiente.

**5. Mensagens.** Cada código pode levar até três textos ([[fisa178]]), convertidos e gravados em `CJL` ([[fisxdescr]]). `[código]`

**6. Conferência.** O simulador devolve os lançamentos que seriam gerados (`lancamentos_por_item`, com `codigo` e `cod_regra`) sem gravar nada ([[fisa170a]]). `[código]` Há também um relatório de lançamentos na pasta de relatórios do Configurador (`FISR181`). `[código]` — apenas localizado.

## O que pode, o que deve e o que não pode

- **Deve:** para uma UF listada em `MV_CODCST`, cadastrar o benefício na **tabela 5.2** (`CJA_CODTAB = 02`), porque o cBenef é lido de `CDV`. Para as demais (exceto SP), na **tabela 5.3** (`CJA_CODTAB = 03`), com código de 10 caracteres, porque é lido de `CDA`. `[inferência]` — conclusão do cruzamento entre a gravação e a leitura; validar por UF.
- **Deve:** escolher em "Considera Valor" uma coluna que tenha valor no item (isento, outros, diferido, base, valor). Sem valor, o lançamento não é gerado e o cBenef não sai. `[código]` para a condição de geração.
- **Deve:** garantir que a regra de escrituração do tributo leve o valor para a coluna certa do livro (por exemplo, isento), pois é dela que `ISE`, `OUT` e `DIF` leem. `[código]`
- **Pode:** restringir o código por operação (entrada, saída, devolução) e por UF de origem ou destino. `[código]`
- **Não pode:** esperar que o cBenef venha da regra de cálculo, do CST ou do cClassTrib. São cadastros distintos. `[código]`
- **Não pode:** confundir cBenef (benefício de ICMS, código estadual) com cClassTrib (classificação de IBS/CBS), que vem da regra de escrituração ([[integracao-xml-nfe-ibs-cbs-is]]). `[código]`
- **Atenção:** o controle de UF compara com os dois primeiros caracteres do código; funciona para códigos que começam com a sigla da UF. `[código]`
- **Atenção:** o caminho legado continua existindo (códigos amarrados à TES e códigos de valores declaratórios por CST, CFOP e produto na tabela `F3K`); se a mesma operação tiver os dois, um código já gerado pelo Configurador para o item não é repetido pela TES. `[código]`

## Relação com a planilha modelo

| Coluna da planilha | Relação |
|---|---|
| CST | O CST de ICMS do item participa da decisão de enviar cBenef em algumas UFs (SC, RJ, "SEM CBENEF"). `[código]` |
| Livro/Incidência | Define em que coluna do livro o valor cai; é a fonte do valor do lançamento. `[código]` |
| cClassTrib | Sem relação com cBenef. `[código]` |
| (sem coluna) cBenef / código de ajuste | Ao ler um XML com `cBenef` preenchido, a ferramenta deve registrar, fora das colunas atuais, a necessidade de uma regra de ajuste de lançamento para a regra de ICMS daquele cenário. `[inferência]` — a planilha citada no projeto não tem coluna para isso. |

## A validar

- Em qual tabela (5.2 ou 5.3) cada UF publica os códigos usados como cBenef, e se o conteúdo padrão de `MV_CODCST` reflete isso no ambiente.
- Marcação "vai para a NF-e" do código da tabela 5.2 (`CDV_NFE`, copiada do cadastro `CDY`) para códigos gerados pelo Configurador.
- Leitura de `CDA`/`CDV` pelos registros do SPED Fiscal (ajustes de apuração, por documento e declaratórios) e pela apuração de ICMS quando a origem é o Configurador.
- NFC-e, CT-e e demais documentos: não lidos.
- Teste ponta a ponta em ambiente: regra de ajuste → documento → `CDA`/`CDV` → XML com `cBenef`.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/FISA181.PRW` — `XTabelaLanc` (linha ~483), `VldCodLan` (linha ~689).
- `Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/CALCODLAN.PRW` — `RetCodAp` (linha ~18), `BusCodLan` (linha ~207).
- `Livros Fiscais/IMPXFIS.prw` — `xFisCDA` (linhas ~2028–2124 e ~2163–2220), `xMaFisAjIt` (linhas ~8856–8874), `xMaCodDecl` (linha ~9316).
- `Rdmake Padrao/expedicao/sped nf-e/nfesefaz.prw` — parâmetro `MV_CODCST` (linha ~231), `XmlNfeSef` (linhas ~3152–3181 e ~5936–5960), `NfeItem` (linha ~8175), `getCodLan` (linha ~12629), `retaBenef` (linha ~13453).
- `Livros Fiscais/Configurador de Tributos/Relatorios/FISR181.prw` — apenas localizado.

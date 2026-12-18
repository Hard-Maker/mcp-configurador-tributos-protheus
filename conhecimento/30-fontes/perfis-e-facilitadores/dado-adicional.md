---
titulo: "Dado adicional do Configurador de Tributos"
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Dado adicional/backoffice.fiscal.taxconfigurator.additionaldata.charge.tlpp :: ChargeCk2 (linha ~13)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Dado adicional/backoffice.fiscal.taxconfigurator.additionaldata.charge.tlpp :: GetAddData (linha ~181)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Dado adicional/backoffice.fiscal.taxconfigurator.additionaldata.class.tlpp :: TCAdditionalData (linha ~16)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Dado adicional/backoffice.fiscal.taxconfigurator.additionaldata.getcombodata.tlpp :: getOpcIndNat (linha ~11)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: x170Carga (linha ~943)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: QryCK4 (linha ~10573)"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: SetAddRefs (linha ~10707)"
  - "Fonte: Livros Fiscais/matxfis.prx :: AtRefAdic (linha ~14329)"
tags: [dado-adicional, CK2, CK3, CK4, CK5, perfil-operacao, escrituracao, regra-calculo]
---

# Dado adicional do Configurador de Tributos

## Para que serve

Dado adicional é um par **código + valor** que se pendura em um cadastro do Configurador para carregar uma informação fiscal que não cabe nos campos normais da regra. [código]

Na prática ele substitui campos que, sem o Configurador, ficariam no TES: motivo de desoneração do ICMS, natureza do frete, regime especial e outros. [código]

Os códigos possíveis formam um catálogo fixo, mantido pela TOTVS na tabela `CK2`. Cada código pertence a um de três tipos, conforme o cadastro em que pode ser usado: [código]

| Tipo (`CK2_TIPO`) | Onde é usado | Tabela que guarda o valor |
| --- | --- | --- |
| `1` | Regra de escrituração | `CK3` |
| `2` | Perfil de operação ([[fisa165]]) | `CK4` |
| `3` | Regra de cálculo ([[fisa160]]) | `CK5` |

**O dado adicional não participa do enquadramento da regra.** Ele não é critério de perfil: é uma informação que acompanha a regra ou o perfil já enquadrado e é entregue ao cálculo, à escrituração e à integração. [código]

## Como acessar

- **Catálogo (`CK2`)**: não tem tela nestes fontes. É carregado automaticamente por `ChargeCk2`, chamada na carga inicial do Configurador (`x170Carga` do [[fisa170]]), quando a tabela `CK2` existe. [código]
- **Valores no perfil de operação**: aba "Dados Adicionais de Operação" do [[fisa165]]. [código]
- **Valores na regra de cálculo e na regra de escrituração**: nas rotinas dessas regras (fora desta pasta; ver [[fisa160]]). [código]
- **Leitura por programa**: classe `TCAdditionalData`, usada pela integração do Configurador. [código]

## Tabelas e campos

### `CK2` — catálogo de dados adicionais

| Campo | Significado |
| --- | --- |
| `CK2_TIPO` | Tipo: `1`, `2` ou `3` (tabela acima). [código] |
| `CK2_CODIGO` | Código do dado adicional. [código] |
| `CK2_DESCRI` | Descrição. [código] |
| `CK2_TPORIG` | De onde vêm os valores possíveis: `C` lista fixa, `FT` função, `F3` consulta padrão. [código] |
| `CK2_CBOX` | Lista fixa de opções, quando `CK2_TPORIG` = `C`. [código] |
| `CK2_FUNORI` | Função que devolve as opções, quando `FT`. [código] |
| `CK2_CPDRA` | Consulta padrão, quando `F3`. [código] |
| `CK2_TABGEN` | Tabela genérica de apoio. [código] |
| `CK2_OWNER` | `1` = item padrão da TOTVS. [código] |

### Tabelas de valores

| Tabela | Ligação | Mantida por |
| --- | --- | --- |
| `CK3` | `CK3_IDCJ2` (regra de escrituração) | Rotina da regra de escrituração. [código] |
| `CK4` | `CK4_CODF20` (perfil de operação) | [[fisa165]]. [código] |
| `CK5` | `CK5_IDF2B` (regra de cálculo) | [[fisa160]]. [código] |

## Regras e validações

### Carga do catálogo

- `ChargeCk2` conta os itens de `CK2` com `CK2_OWNER` = `1`. Se houver menos itens do que a lista interna, inclui os que faltam; não altera nem exclui os existentes. [código]
- A carga roda toda vez que a carga inicial do Configurador é executada. [código]

### Registro no perfil de operação

- O código informado precisa existir em `CK2` com tipo `2`. [código]
- Os valores são guardados em `CK4` como texto no formato `CÓDIGO:VALOR|`, regravado a cada alteração do perfil. [código]
- Detalhes da tela e das validações estão em [[fisa165]]. [código]

### Onde participa do cálculo

1. No enquadramento do item, o motor de cálculo lê os dados adicionais do perfil de operação enquadrado (`CK4`) e os guarda junto do tributo. São lidos os códigos `ICMSSTNFSA`, `INDNATFRET`, `REGIMESPEC` e `COMPRA_GOV`. [código]
2. O motor lê também os dados adicionais da regra de escrituração (`CK3`): `MOTDESICMS`, `DESCICMS` e `AJUPISCOF`. [código]
3. Depois, a função de referências adicionais copia os valores para os campos que antes vinham do TES: [código]

| Dado adicional | Para onde vai |
| --- | --- |
| `MOTDESICMS` | Motivo da desoneração do ICMS no livro fiscal. [código] |
| `INDNATFRET` | Indicador da natureza do frete no livro fiscal. [código] |
| `REGIMESPEC` | Indicadores de regime especial e de norma específica do item. [código] |

- O dado adicional `INDDOACAO` existe no catálogo, mas não está entre os códigos lidos pelo motor nesse ponto. [código]
- Os dados adicionais da regra de cálculo (`CK5`) são lidos pela classe `TCAdditionalData`. [código]

### Leitura por programa (`TCAdditionalData`)

- `setDataMode` define o modo: `WRITTEN` (documento já gravado) ou `PROCESSING` (documento em digitação). [código]
- `setId` recebe os identificadores dos itens; cada um deve ser um texto de 36 caracteres. [código]
- `getAdditionalData` devolve um texto JSON organizado por item e por tributo, com três blocos: "regra escrituracao", "perfil de operacao" e "regra calculo", cada um com o identificador e os dados adicionais; há ainda o campo `warning`. [código]
- No modo `WRITTEN`, parte dos tributos gravados do documento (`F2D`), acha a regra (`F2B`) e a escrituração (`CJ3`) e busca os dados em `CK3`, `CK4` e `CK5`. [código]
- No modo `PROCESSING`, lê os tributos do item em memória. [código]

## Valores de domínio

Catálogo carregado por `ChargeCk2` (lista de `GetAddData`); a coluna "Significado" traz a descrição gravada em `CK2_DESCRI`: [código]

| Tipo | Código | Opções | Significado |
| --- | --- | --- | --- |
| `1` escrituração | `MOTDESICMS` | Função `cBoxMotICM()` | Motivo da desoneração do ICMS. |
| `1` escrituração | `DESCICMS` | `1=Sim` | Indica se deve gravar o desonerado como desconto de ICMS. |
| `1` escrituração | `AJUPISCOF` | ajuste de redução PIS; ajuste de redução COFINS; ajuste de acréscimo PIS; ajuste de acréscimo COFINS | Ajustes de PIS e COFINS conforme LC 224/2025. |
| `2` perfil de operação | `INDNATFRET` | Função `getOpcIndNat()` | Indica a natureza do frete contratado. O comentário do fonte liga ao campo `F4_INDNTFR` do TES. |
| `2` perfil de operação | `REGIMESPEC` | `1=Sim` | Indica se a operação deve ser tratada como regime especial. O comentário liga a `F4_RGESPCI`, `F4_RGESPST` e `F4_NORESP`. |
| `2` perfil de operação | `ICMSSTNFSA` | `1=Sim` | Informa se o ICMS-ST da operação anterior será demonstrado na nota de saída (art. 274 do RICMS/SP, art. 271 do RICMS/PR e art. 29, anexo 3, do RICMS/SC). O comentário liga a `F4_ART274`. |
| `2` perfil de operação | `INDDOACAO` | `1=Sim` | Indicador de doação. |
| `2` perfil de operação | `COMPRA_GOV` | `1=Sim` | Compra governamental. |
| `3` regra de cálculo | `CCREDPRES` | Consulta padrão `CJN` | Código do crédito presumido do IBS/CBS (ver [[importacoes-csv-ibs-cbs]]). |
| `3` regra de cálculo | `CONDSUSPRE` | `S=Sim;N=Nao` | Informa se há condição suspensiva do crédito presumido de IBS/CBS. |

Opções de `INDNATFRET`, com os textos abreviados do fonte (`getOpcIndNat`): `0=Op.Vend.estab.vend.`, `1=Op.Vend.adiq.`, `2=Op.Comp.ger.cred.`, `3=Op.Comp.nao.ger.cred.`, `4=Trans.prod.acab.`, `5=Trans.prod.elab`, `9=Outras`. [código]

Leitura por extenso: `0` venda com ônus do estabelecimento vendedor; `1` venda com ônus do adquirente; `2` compra geradora de crédito; `3` compra não geradora de crédito; `4` transferência de produtos acabados; `5` transferência de produtos em elaboração; `9` outras. [inferência] (pelas abreviações e pelo paralelo com o indicador de natureza do frete do campo `F4_INDNTFR`)

## Relação com a planilha modelo

| Coluna da planilha | Relação |
| --- | --- |
| OPERACAO | O dado adicional de tipo `2` é cadastrado no perfil de operação, mas **não restringe** o perfil: dois perfis com os mesmos CFOPs e dados adicionais diferentes enquadram as mesmas operações. [código] |
| Escrituração | Motivo de desoneração e desconto do ICMS desonerado são dados adicionais da regra de escrituração (tipo `1`). [código] |
| Regra de cálculo | Crédito presumido de IBS/CBS é dado adicional da regra de cálculo (tipo `3`). [código] |

A planilha modelo não tem coluna própria para dado adicional. Quando a operação mapeada depende de frete, regime especial, doação ou compra governamental, isso precisa ser anotado à parte para o cadastro do perfil de operação. [inferência] (as colunas descritas da aba "Jornada Unificada" não incluem dado adicional)

## Pontos de atenção

- **Não é filtro.** Usar dado adicional para "separar" operações não funciona; a separação é feita por CFOP, tipo de operação e código de serviço ([[fisa165]]). [código]
- **Vale para o perfil inteiro.** O dado adicional de tipo `2` fica no perfil de operação; toda regra que usar aquele perfil herda o mesmo valor. [código]
- **Catálogo fechado.** A carga só inclui itens padrão; não foi encontrada, nestes fontes, tela para o usuário criar códigos novos. [código]
- **Ambiente desatualizado.** Sem a tabela `CK2`, a carga não roda e a aba de dados adicionais não tem o que validar. [código]

## A validar

- Se existe rotina, fora dos fontes lidos, para incluir dados adicionais próprios do cliente em `CK2` (o campo `CK2_OWNER` sugere que sim).
- Onde `INDDOACAO`, `COMPRA_GOV`, `ICMSSTNFSA`, `DESCICMS` e `AJUPISCOF` são consumidos depois de carregados (documento eletrônico, livro, apuração).
- Opções completas de `MOTDESICMS` (função `cBoxMotICM`, fora desta pasta) e como as quatro opções de `AJUPISCOF` são gravadas (a lista do fonte não tem códigos, só textos).
- Telas de dado adicional da regra de cálculo e da regra de escrituração (fora desta pasta).
- Redação oficial das opções de `INDNATFRET` no dicionário do campo `F4_INDNTFR`.

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Dado adicional/backoffice.fiscal.taxconfigurator.additionaldata.charge.tlpp :: ChargeCk2 (linha ~13)
- Fonte: Livros Fiscais/Configurador de Tributos/Dado adicional/backoffice.fiscal.taxconfigurator.additionaldata.charge.tlpp :: CheckAddDataExist (linha ~82)
- Fonte: Livros Fiscais/Configurador de Tributos/Dado adicional/backoffice.fiscal.taxconfigurator.additionaldata.charge.tlpp :: InsertCK2 (linha ~117)
- Fonte: Livros Fiscais/Configurador de Tributos/Dado adicional/backoffice.fiscal.taxconfigurator.additionaldata.charge.tlpp :: GetAddData (linha ~181)
- Fonte: Livros Fiscais/Configurador de Tributos/Dado adicional/backoffice.fiscal.taxconfigurator.additionaldata.class.tlpp :: TCAdditionalData (linha ~16)
- Fonte: Livros Fiscais/Configurador de Tributos/Dado adicional/backoffice.fiscal.taxconfigurator.additionaldata.class.tlpp :: getQueryAlias (linha ~230)
- Fonte: Livros Fiscais/Configurador de Tributos/Dado adicional/backoffice.fiscal.taxconfigurator.additionaldata.getcombodata.tlpp :: getOpcIndNat (linha ~11)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: x170Carga (linha ~943; chamada de `ChargeCk2` na linha ~1023)
- Fonte: Livros Fiscais/CONFXFIS.prw :: QryCK4 (linha ~10573)
- Fonte: Livros Fiscais/CONFXFIS.prw :: SetAddRefs (linha ~10707)
- Fonte: Livros Fiscais/matxfis.prx :: AtRefAdic (linha ~14329)

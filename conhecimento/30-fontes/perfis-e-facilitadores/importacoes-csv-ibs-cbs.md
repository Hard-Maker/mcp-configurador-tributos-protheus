---
titulo: "Importações por CSV das tabelas de IBS/CBS (cClassTrib, indicador de operação e crédito presumido)"
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.classification.registration.import.tlpp :: ImpClassTribIbsCbs (linha ~19)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.classification.registration.import.tlpp :: AtuCKB (linha ~47)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.indop.registration.import.tlpp :: ImpIndOp (linha ~18)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.indop.registration.import.tlpp :: ValidCI1 (linha ~136)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.presumedcredit.registration.import.tlpp :: ImpCredPresIbsCbs (linha ~17)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.presumedcredit.registration.import.tlpp :: AtuCJN (linha ~45)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: MontaTree (linha ~392)"
tags: [importacao, csv, ibs, cbs, cclasstrib, CKB, CI1, CJN, reforma-tributaria]
---

# Importações por CSV das tabelas de IBS/CBS

## Para que serve

Os três fontes `.registration.import.tlpp` da pasta `Facilitadores` carregam, a partir de um arquivo CSV, três **tabelas de apoio da reforma tributária (IBS/CBS)**: [código]

| Importador | Tabela | Conteúdo |
| --- | --- | --- |
| `ImpClassTribIbsCbs` | `CKB` | CST e classificação tributária (cClassTrib) de IBS/CBS. |
| `ImpIndOp` | `CI1` | Códigos indicadores de operação (indOp). |
| `ImpCredPresIbsCbs` | `CJN` | Códigos de crédito presumido de IBS/CBS. |

**Nenhum dos três importa perfis nem regras tributárias.** Eles não gravam `F20`, `F21`, `F22`, `F23`, `F24`, `F25`, `F26`, `F27`, `F28` nem `F2B`. A resposta completa à pergunta sobre carga em massa está em [[importacao-em-massa]]. [código]

## Como acessar

- Cada importador é a opção "Importa Tabela" do menu do cadastro correspondente, aberto pela árvore do Configurador de Tributos ([[fisa170]]): nó `011` (cClassTrib, `CKB`), nó `012` (crédito presumido, `CJN`) e nó `013` (indicadores de operação, `CI1`). [código]
- O nó `013` só aparece quando a função do cadastro de indicadores existe no ambiente. [código]
- Ao acionar, o ERP abre a janela de seleção de arquivo, filtrada por `*.CSV`, em unidades locais ou de rede. [código]
- As três funções aceitam o caminho do arquivo como parâmetro opcional, usado em execução automatizada (sem a janela). [código]

## Tabelas e campos

### Formato comum do arquivo

- Texto delimitado por ponto e vírgula (`;`). [código]
- A **primeira linha é o cabeçalho**; os dados começam na segunda linha. [código]
- As colunas são localizadas **pelo nome do cabeçalho**, não pela posição; a primeira linha e os nomes esperados são convertidos para maiúsculas antes da comparação. [código]
- Campo entre aspas pode conter ponto e vírgula. [código]
- As linhas precisam terminar com retorno de carro + avanço de linha (padrão Windows); o leitor procura esse par para separar as linhas. [código]
- Se faltar alguma coluna obrigatória, o ERP mostra a mensagem de erro e **não importa nada**. [código]
- Gravação por chave: se o código já existe, o registro é alterado; se não existe, é incluído. Não há exclusão. [código]

### `CKB` — cClassTrib (`ImpClassTribIbsCbs`)

| Cabeçalho no CSV | Campo | Obrigatória |
| --- | --- | --- |
| `CST-IBS/CBS` | `CKB_CST` | sim |
| `Descrição CST-IBS/CBS` | `CKB_DESCST` | sim |
| `cClassTrib` | `CKB_CSTCCT` (chave) | sim |
| `Descrição cClassTrib` | `CKB_DESCRI` | sim |
| `EC` | `CKB_EC` | não |
| `LC Redação` | `CKB_LCTXT` | não |
| `LC 214/25` | `CKB_LCREF` | não |
| `dIniVig` | `CKB_DTINI` | não |
| `dFimVig` | `CKB_DTFIM` | não |
| `Nome cClassTrib` | `CKB_NOMECC` | não |
| `Tipo de Alíquota` | `CKB_TPALIQ` | não |
| `pRedIBS` | `CKB_PREDIB` | não |
| `pRedCBS` | `CKB_PREDCB` | não |
| `ind_RedutorBC` | `CKB_INDREB` | não |
| `ind_gTribRegular` | `CKB_INDGTR` | não |
| `ind_gCredPresOper` | `CKB_INDCRP` | não |
| `ind_gMonoPadrao` | `CKB_INDMON` | não |
| `ind_gMonoReten` | `CKB_INDMRE` | não |
| `ind_gMonoRet` | `CKB_INDMOR` | não |
| `ind_gMonoDif` | `CKB_INDMDI` | não |
| `Crédito para` | `CKB_CREDPA` | não |
| `DataAtualização` | `CKB_DTATUA` | não |

O campo `CKB_CCT` não vem do arquivo: recebe os três últimos caracteres do cClassTrib. [código]

### `CI1` — indicadores de operação (`ImpIndOp`)

Todas as colunas são obrigatórias. [código]

| Cabeçalho no CSV | Campo |
| --- | --- |
| `Código indOp` | `CI1_CODIGO` (chave) |
| `Local do fornecimento a ser identificado no Dfe` | `CI1_LOCPRE` |
| `Art. 11` | `CI1_ART` |
| `Tipo de operação` | `CI1_TPOPER` |
| `Característica do fornecimento` | `CI1_CARAC` |

### `CJN` — crédito presumido (`ImpCredPresIbsCbs`)

| Cabeçalho no CSV | Campo | Obrigatória |
| --- | --- | --- |
| `cCredPres` | `CJN_CODCRE` (chave) | sim |
| `Descrição` | `CJN_DESCRI` | sim |
| `LC 214/2025` | `CJN_LCTXT` | sim |
| `Apropria via NF?` | `CJN_VIANF` | sim |
| `Apropria via evento?` | `CJN_VIAEVE` | não |
| `ind_DeduzCredPres` | `CJN_DEDCRE` | não |
| `ind_gCBSCredPres` | `CJN_PRECBS` | não |
| `ind_gIBSCredPres` | `CJN_PREIBS` | não |
| `Alíquota CBS` | `CJN_ALQCBS` | não |
| `Alíquota IBS` | `CJN_ALQIBS` | não |
| `cClass nota referenciada` | `CJN_CCLASS` | não |
| `dIniVig` | `CJN_DTINI` | não |
| `dFimVig` | `CJN_DTFIM` | não |
| `pAliqCredPresCBS` | `CJN_PALCBS` | não |

## Regras e validações

**cClassTrib (`CKB`)**

- O cClassTrib precisa ter exatamente 6 caracteres. [código]
- O texto `N/A` em uma coluna é gravado como vazio. [código]
- `ind_RedutorBC` com `S` ou `N` é convertido para `1` ou `0`. [código]
- `dIniVig` vazio assume a data-base do sistema; se o registro já existe com data de início mais antiga, a mais antiga é mantida. [código]
- Só são gravados os campos que existem no dicionário do ambiente; campo vazio recebe o inicializador padrão do dicionário, quando há. [código]

**Indicador de operação (`CI1`)**

- O código não pode ser vazio e deve ter de 1 a 6 caracteres; é completado com zeros à esquerda. [código]
- O local do fornecimento vem como descrição e é convertido para o código da opção correspondente do ERP; descrição não reconhecida invalida a linha. [código]
- Células mescladas na planilha de origem são tratadas: coluna vazia repete o último valor lido. [código]
- Na inclusão, a data de início (`CI1_DTINI`) recebe a data-base. [código]

**Crédito presumido (`CJN`)**

- O código `cCredPres` não pode ser vazio. [código]

## Valores de domínio

| Campo | Conteúdo no arquivo | Gravado |
| --- | --- | --- |
| `CKB_INDREB` | `S` / `N` | `1` / `0`. [código] |
| qualquer coluna de `CKB` | `N/A` | vazio. [código] |
| `CI1_LOCPRE` | descrição do local do fornecimento | código da opção do campo no ERP. [código] |

## Relação com a planilha modelo

Sem relação com as colunas de perfil nem com as abas "Jornada Unificada" e "Regras por NCM". [código]

Estas tabelas são pré-requisito das regras de IBS/CBS: o crédito presumido (`CJN`) é a consulta do dado adicional `CCREDPRES` da regra de cálculo (ver [[dado-adicional]]). [código] Os cadastros em si estão descritos em [[taxclassification]], [[taxindop]] e [[presumedcredit]].

## Pontos de atenção

- **Não é carga de regras.** Quem procura "importar regras do Configurador por planilha" encontra estes três importadores; eles só carregam tabelas oficiais de códigos. [código]
- **O nome do cabeçalho precisa bater.** Como a coluna é localizada pelo texto do cabeçalho, renomear uma coluna no CSV faz o importador não achá-la. [código]
- **Importação parcial e silenciosa.** A validação de colunas é feita antes de tudo; a validação de conteúdo é linha a linha. Linha inválida (cClassTrib com tamanho diferente de 6, indicador sem código ou sem local reconhecido) é ignorada sem aviso; as demais são gravadas, registro a registro, e ao final aparece a mensagem de importação concluída. [código]
- **Reimportar sobrescreve.** O registro existente é alterado com o conteúdo do arquivo. [código]

## A validar

- Codificação esperada do arquivo (os cabeçalhos têm acentos) e se a comparação do cabeçalho tolera diferença de acentuação.
- De onde vem o arquivo oficial de cada tabela e qual o leiaute publicado (os cabeçalhos sugerem as planilhas oficiais de IBS/CBS).
- Se um arquivo salvo com fim de linha de outro padrão (só avanço de linha) é lido; pelo fonte, não seria.
- Lista de descrições aceitas para o local do fornecimento (`fisaLocPres`).

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.classification.registration.import.tlpp :: ImpClassTribIbsCbs (linha ~19)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.classification.registration.import.tlpp :: AtuCKB (linha ~47)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.indop.registration.import.tlpp :: ImpIndOp (linha ~18)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.indop.registration.import.tlpp :: AtuCI1 (linha ~43)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.indop.registration.import.tlpp :: ValidCI1 (linha ~136)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.indop.registration.import.tlpp :: GravaCI1 (linha ~150)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.presumedcredit.registration.import.tlpp :: ImpCredPresIbsCbs (linha ~17)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.presumedcredit.registration.import.tlpp :: AtuCJN (linha ~45)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.classification.registration.tlpp :: menu, opção "Importa Tabela" (linha ~51)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.indop.registration.tlpp :: menu, opção "Importa Tabela" (linha ~45)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.presumedcredit.registration.tlpp :: menu, opção "Importa Tabela" (linha ~51)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: MontaTree (linha ~392)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: FSA170FUNC (linha ~684)

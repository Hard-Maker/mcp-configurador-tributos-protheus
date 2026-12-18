---
titulo: "Existe importação em massa de perfis ou de regras tributárias a partir de arquivo?"
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.classification.registration.import.tlpp :: ImpClassTribIbsCbs (linha ~19)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.indop.registration.import.tlpp :: ImpIndOp (linha ~18)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.presumedcredit.registration.import.tlpp :: ImpCredPresIbsCbs (linha ~17)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: FSA171WIZ (linha ~25)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: executeLoads (linha ~184)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/services/backoffice.fiscal.configurador.profiles.participant.service.tlpp :: create (linha ~70)"
tags: [importacao, carga, perfil, regra, csv, planilha, faq]
---

# Existe importação em massa de perfis ou de regras tributárias a partir de arquivo?

## Pergunta

O Protheus tem, no padrão, alguma rotina que leia um arquivo (CSV, TXT, XML ou planilha) e crie perfis tributários ou regras do Configurador de Tributos?

## Resposta curta

**Não encontrado.** Nos fontes das pastas `Perfis`, `Facilitadores`, `Dado adicional` e `Relatorios` do Configurador de Tributos, nenhuma rotina importa perfis (`F20` a `F26`, `CIO`) nem regras tributárias (`F2B`, `F27`, `F28`) a partir de arquivo. [código]

Os únicos importadores de arquivo dessas pastas carregam três tabelas de apoio de IBS/CBS (`CKB`, `CI1` e `CJN`) por CSV. [código]

Fora dessas pastas existe, porém, uma rotina padrão que **cria regras e perfis sem digitação**, a partir de um serviço e não de arquivo: o Classificador Tributário (integração com serviço externo de classificação, sujeita a licença), em `Livros Fiscais/Classificacao_Tributaria/`. [código] Ver "Quando não se aplica".

## Detalhes

### O que foi verificado

Os 27 fontes das quatro pastas foram pesquisados por funções de leitura de arquivo e de seleção de arquivo, e por extensões de arquivo. Só os três `.registration.import.tlpp` têm ocorrências. [código]

| Fonte | Lê arquivo? | O que faz |
| --- | --- | --- |
| Três `.registration.import.tlpp` | Sim, CSV | Carregam cClassTrib (`CKB`), indicadores de operação (`CI1`) e crédito presumido (`CJN`); ver [[importacoes-csv-ibs-cbs]]. [código] |
| [[fisa171]] | Não | Monta perfis em lote por filtro sobre os cadastros ou por marcação em lista. [código] |
| [[fisa172]] | Não | Liga um cadastro a vários perfis. [código] |
| [[fisa160n]] | Não | Carga fixa de CBS e IBS de 2026, com valores escritos no fonte. [código] |
| [[api-rest-perfis]] | Não | Recebe perfis de participante e de produto em JSON, por chamada HTTP. [código] |
| [[fisa163]] a [[fisa166]] | Não | Telas de cadastro e cargas padrão geradas a partir de tabelas do próprio ERP. [código] |
| [[profile-optimizer]], [[dado-adicional]], relatórios | Não | Sem leitura de arquivo. [código] |

### O que existe de "em massa" sem arquivo

- **Cargas padrão**: quatro perfis de origem/destino e 53 perfis de operação, criados na abertura do Configurador. [código]
- **Facilitador [[fisa171]]**: inclui ou remove muitos itens de uma vez em um ou vários perfis. [código]
- **[[api-rest-perfis]]**: cria um perfil de participante ou de produto com a lista inteira em uma chamada; acima de 1.000 participantes usa gravação em lote. [código]
- **Carga [[fisa160n]]**: cria perfis, base, alíquota e regras de CBS/IBS de uma vez. [código]

### Caminho para uma carga própria a partir da planilha

A carga [[fisa160n]] mostra o caminho que o próprio padrão usa: abrir os modelos MVC `FISA164`, `FISA166`, `FISA161`, `FISA162` e `FISA160`, preencher e gravar, com uma chave MD5 do conteúdo da regra para não duplicar. Uma carga a partir da planilha teria de ser desenvolvida nesse molde. [inferência] (não há rotina padrão; o padrão grava assim)

Ver [[da-planilha-ao-cadastro]].

## Quando não se aplica

- **Outras pastas do Configurador.** Esta resposta cobre só as quatro pastas lidas. As pastas `Regras de Calculos`, `Cadastros`, `Formula`, `Apuracao`, `Simulador`, `Regra Ajuste de Lançamento`, `Mensagens` e `Integracoes` não foram analisadas. [código]
- **Integração de classificação tributária.** A função que calcula a chave MD5 da regra trata um prefixo próprio (`CLASSTRIB-`) quando é chamada por `IntegraRegras`. Essa rotina **não** fica na pasta `Integracoes` do Configurador: é método da classe `FISGetRegrasClassificador`, em `Livros Fiscais/Classificacao_Tributaria/Integracoes/backoffice.fiscal.classification.config.regras.tlpp`. [código] Ela recebe as regras de um serviço REST externo (não lê arquivo), exige licença (`ValidClassifierLicense`) e, na aprovação, grava pelos próprios modelos do Configurador: regra de cálculo (`FISA160`) com os quatro perfis e vigência inicial na data-base, regra de base (`FISA161`), regra de alíquota (`FISA162`), regra de escrituração (`FISA160J`), regras por NCM (`FISA160B`) e perfis (`FISA163`, `FISA165`). [código] — classes `FISGravaRegra`, `FISGravaBase`, `FISGravAliquota`, `FISGravaCST`, `RecordTaxesNCM` e `OriginAndDestinationProfile` da mesma pasta. Serve de prova de que os modelos aceitam gravação automática; não é um importador de planilha. A validar: com que `F2B_STATUS` essas regras nascem (não localizei atribuição do campo na classe que grava a regra) e se a rotina pode ser usada sem a contratação do serviço.
- **Ferramentas genéricas do ERP.** Importadores genéricos de cadastro do framework e a publicação REST automática dos modelos (`PUBLISH MODEL REST`) não fazem parte destes fontes. Os modelos `FISA164` e `FISA166` têm essa publicação declarada. [código]
- **Outras releases.** A análise vale para os fontes da release 12.1.2510. [código]

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.classification.registration.import.tlpp :: ImpClassTribIbsCbs (linha ~19)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.indop.registration.import.tlpp :: ImpIndOp (linha ~18)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/backoffice.fiscal.configurador.tax.presumedcredit.registration.import.tlpp :: ImpCredPresIbsCbs (linha ~17)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: FSA171WIZ (linha ~25)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: FSA172FAC (linha ~23)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: executeLoads (linha ~184)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/services/backoffice.fiscal.configurador.profiles.participant.service.tlpp :: create (linha ~70)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: GetChvMd5 (linha ~2672)

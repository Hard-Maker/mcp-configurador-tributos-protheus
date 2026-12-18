---
titulo: FISA168 — Cadastro de Tributos (F2E, F2C)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA168.PRW :: FISA168 (linha ~20)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA168.PRW :: ModelDef (linha ~59)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA168.PRW :: ViewDef (linha ~93)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA168.PRW :: FSA168F2C (linha ~139)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA168.PRW :: FSA168F2E (linha ~264)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA168.PRW :: PesqF2E (linha ~421)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: VldCodigo (linha ~1171)"
tags: [configurador-tributos, fisa168, tributo, f2e, f2c, id-totvs]
---

# FISA168 — Cadastro de Tributos (F2E, F2C)

## Para que serve

- Cadastra os tributos que as regras tributárias podem calcular: sigla, descrição, esfera, espécie e, opcionalmente, o vínculo com um identificador de fábrica (ID TOTVS). `[código]`
- Mantém duas tabelas: `F2E` (tributos, editável pelo usuário) e `F2C` (lista de IDs TOTVS, carregada pelo sistema). `[código]`
- O tributo é escolhido na regra tributária em `F2B_TRIB` (ver [[fisa160]]). `[código]`

## Como acessar

- [[fisa170]] → Regras Fiscais → Cadastros → "Tributo" (nó 001), que chama `FISA168()`. `[código]`
- Usa o menu padrão do MVC (`FWMVCMenu`), sem opções próprias. `[código]`

## Tabelas e campos

| Campo | Significado | Observação |
|-------|-------------|------------|
| `F2E_TRIB` | Sigla do tributo | Só editável na inclusão `[código]` |
| `F2E_DESC` | Descrição | `[código]` |
| `F2E_ESFERA` | Esfera | Ver domínio `[código]` |
| `F2E_ESPECI` | Espécie | Ver domínio `[código]` |
| `F2E_IDTRIB` | ID TOTVS do tributo | Aponta para a `F2C` `[código]` |
| `F2E_DIDTRB` | Descrição do ID TOTVS | `[código]` |
| `F2E_ID` | Identificador único | Oculto; preenchido pela carga quando vazio `[código]` |

Na tela, os campos ficam em dois grupos: "Definição do Tributo" e "Identificador - ID TOTVS". `[código]`

## Regras e validações

- **Sigla fixa:** depois de incluído, o tributo não pode ter a sigla alterada. `[código]`
- **Sem outras validações no fonte:** a rotina não tem validação de sigla duplicada, de caracteres nem de uso antes de excluir. O que existir está no dicionário. `[código]`
- **Sem vigência e sem versão.** `[código]`

### Carga de fábrica

- A cada entrada no [[fisa170]], a carga grava na `F2C` os IDs TOTVS `000001` a `000077` e confere os tributos de fábrica na `F2E`. `[código]`
- Para cada sigla de fábrica: se não existe, inclui; se existe e está sem ID TOTVS ou com a descrição diferente, atualiza ID e descrição; se `F2E_ID` está vazio, preenche. `[código]`
- Consequência: a descrição de um tributo de fábrica alterada pelo usuário volta ao texto padrão na entrada seguinte. `[código]`

### Como criar um tributo genérico

1. Incluir com uma sigla própria, descrição, esfera e espécie. `[código]`
2. Deixar `F2E_IDTRIB` vazio quando o tributo não corresponde a nenhum ID de fábrica, ou escolher o ID correspondente quando deve ser tratado como aquele tributo. `[inferência]` — o fonte não obriga o campo; o papel de "de/para" vem do nome do grupo "Identificador - ID TOTVS" e do uso do ID pelo cadastro de CST.
3. Usar a sigla em `F2B_TRIB` ao criar a regra tributária. `[código]`

### Relação com o legado

- O ID TOTVS é o elo entre o tributo do configurador e o tributo que o sistema já conhece: o cadastro de CST ([[fisa160i]]) e a conversão de CST em incidência usam o ID, não a sigla. `[código]`
- O código da **regra** tributária (`F2B_REGRA`) não pode ser igual às siglas de três letras dos impostos do cálculo legado; a recusa é feita em [[fisa160]]. Isso não impede usar a sigla de fábrica (por exemplo `ICMS`) em `F2B_TRIB`. `[código]`

## Valores de domínio

| Campo | Código | Significado |
|-------|--------|-------------|
| `F2E_ESFERA` | `1` | Federal `[código]` |
| `F2E_ESFERA` | `2` | Estadual `[código]` |
| `F2E_ESFERA` | `3` | Municipal `[código]` |
| `F2E_ESPECI` | `1` | Imposto `[código]` |
| `F2E_ESPECI` | `2` | Contribuição `[código]` |
| `F2E_ESPECI` | `3` | Fundo `[código]` |
| `F2E_ESPECI` | `4` | Taxa `[código]` |

Os significados acima vêm dos comentários da carga; o combo em si está no dicionário. `[código]`

### Tributos de fábrica

Sigla (`F2E_TRIB`), esfera, espécie e ID TOTVS gravados pela carga, com a descrição do ID na `F2C`: `[código]`

| Sigla | Esfera | Espécie | ID TOTVS | Descrição do ID |
|-------|--------|---------|----------|-----------------|
| `FUNRUR` | 1 | 3 | `000002` | GILRAT - FUNRURAL |
| `SENAR` | 1 | 1 | `000003` | SENAR |
| `AFRMM` | 1 | 2 | `000004` | Adicional ao Frete para Renovação da Marinha Mercante |
| `FABOV` | 2 | 3 | `000005` | Fundo de Apoio à Bovinocultura de Corte |
| `FACS` | 2 | 3 | `000006` | Fundo de Apoio à Cultura da Soja |
| `FAMAD` | 2 | 3 | `000007` | Fundo de Apoio à Madeira |
| `FASEMT` | 2 | 3 | `000008` | FASE/MT |
| `FETHAB` | 2 | 3 | `000009` | Fundo Estadual de Transporte e Habitação |
| `FUNDER` | 2 | 3 | `000010` | FUNDERSUL |
| `FUNDES` | 2 | 3 | `000011` | FUNDESA |
| `IMAMT` | 2 | 3 | `000012` | IMA/MT |
| `SEST` | 1 | 2 | `000013` | SEST/SENAT |
| `TPDP` | 2 | 4 | `000014` | Taxa de Processamento de Despesa Pública (PB) |
| `PIS` | 1 | 2 | `000015` | PIS |
| `COF` | 1 | 2 | `000016` | COFINS |
| `II` | 1 | 1 | `000017` | Imposto de Importação |
| `IRF` | 1 | 1 | `000018` | Imposto de Renda Retido na Fonte |
| `INSS` | 1 | 1 | `000019` | INSS |
| `ISS` | 3 | 1 | `000020` | Imposto sobre Serviço |
| `ICMS` | 2 | 1 | `000021` | ICMS |
| `IPI` | 1 | 1 | `000022` | IPI |
| `CIDE` | 1 | 2 | `000023` | CIDE |
| `CPRB` | 1 | 2 | `000024` | Contribuição Previdenciária sobre a Receita Bruta |
| `FEEF` | 2 | 3 | `000025` | Fundo Estadual de Equilíbrio Fiscal |
| `CSL` | 1 | 2 | `000026` | CSLL |
| `PROTEG` | 2 | 3 | `000027` | Fundo de Proteção Social do Estado de Goiás |
| `FUMIPQ` | 3 | 3 | `000028` | Fundo Municipal de Fomento à Micro e Pequena Empresa |
| `CRDPRE` | 2 | 1 | `000029` | Crédito presumido para ICMS |
| `CRPRST` | 2 | 1 | `000030` | Crédito presumido sobre prestação de serviço de transporte com ICMS/ST |
| `CPPROD` | 2 | 1 | `000031` | PRODEPE |
| `CRDPCT` | 2 | 1 | `000032` | Crédito presumido pela carga tributária |
| `SECP15`, `SECP20`, `SECP25` | 1 | 2 | `000033` a `000035` | Aposentadoria especial 15, 20 e 25 anos |
| `INSSPT` | 1 | 2 | `000036` | INSS patronal |
| `DIFAL` | 2 | 1 | `000037` | Diferencial de alíquota |
| `CMP` | 2 | 1 | `000038` | ICMS complementar |
| `ANTEC` | 2 | 1 | `000039` | Antecipação de ICMS |
| `FECPIC` | 2 | 3 | `000040` | FECP ICMS |
| `FCPST` | 2 | 3 | `000041` | FECP ICMS ST |
| `FCPCMP` | 2 | 3 | `000042` | FECP ICMS complementar |
| `COFRET` | 1 | 2 | `000043` | COFINS retenção |
| `COFST` | 1 | 2 | `000044` | COFINS substituição tributária |
| `PISRET` | 1 | 2 | `000045` | PIS retenção |
| `PISST` | 1 | 2 | `000046` | PIS substituição tributária |
| `ISSBI` | 3 | 1 | `000047` | ISS bitributado - CPOM |
| `PISMAJ` | 1 | 2 | `000048` | Majoração das alíquotas do PIS/PASEP-Importação |
| `COFMAJ` | 1 | 2 | `000049` | Majoração das alíquotas do COFINS-Importação |
| `DED` | 2 | 1 | `000050` | Dedução ICMS / ISS |
| `FRTAUT` | 2 | 1 | `000051` | Frete autônomo |
| `ICMDES` | 2 | 1 | `000052` | Desoneração de ICMS |
| `DZFPIS` | 2 | 1 | `000053` | Desoneração de PIS para Zona Franca de Manaus |
| `DZFCOF` | 2 | 1 | `000054` | Desoneração de COFINS para Zona Franca de Manaus |
| `ESTICM` | 2 | 1 | `000055` | Estorno do crédito e débito na apuração de ICMS |
| `ICMSST` | 2 | 1 | `000056` | ICMS substituição tributária |
| `FRTEMB` | 2 | 1 | `000057` | Frete embarcador |
| `CRDOUT` | 2 | 1 | `000058` | Crédito outorgado |
| `STMONO` | 2 | 1 | `000059` | Tributação monofásica de combustíveis cobrada anteriormente |
| `IBSEST` | 2 | 1 | `000060` | IBS estadual |
| `IBSMUN` | 3 | 1 | `000061` | IBS municipal |
| `CBSFED` | 1 | 1 | `000062` | CBS federal |
| `ISFED` | 1 | 1 | `000063` | IS federal |
| `IBSERG` | 2 | 1 | `000064` | IBS estadual regular (antes dos benefícios) |
| `IBSMRG` | 3 | 1 | `000065` | IBS municipal regular (antes dos benefícios) |
| `CBSREG` | 1 | 1 | `000066` | CBS regular (antes dos benefícios) |
| `IBSCRP` | 2 | 1 | `000067` | IBS crédito presumido |
| `CBSCRP` | 1 | 1 | `000068` | CBS crédito presumido |
| `IBSMON` | 2 | 1 | `000069` | IBS operação monofásica padrão |
| `CBSMON` | 1 | 1 | `000070` | CBS operação monofásica padrão |
| `FUST` | 1 | 3 | `000071` | FUST |
| `FUNTTE` | 1 | 3 | `000072` | FUNTTEL |
| `IBSMRT` | 2 | 1 | `000073` | IBS operação monofásica retenção |
| `CBSMRT` | 1 | 1 | `000074` | CBS operação monofásica retenção |
| `IBSMRA` | 2 | 1 | `000075` | IBS operação monofásica retido anteriormente |
| `CBSMRA` | 1 | 1 | `000076` | CBS operação monofásica retido anteriormente |
| `RENDME` | 1 | 1 | `000077` | Rendimento tributável do IRPF |

O ID `000001` (INSS do produtor rural - FUNRURAL) existe na `F2C`, mas a carga não cria tributo na `F2E` para ele. `[código]`

## Relação com a planilha modelo

| Coluna da planilha | Campo | Valores aceitos |
|--------------------|-------|-----------------|
| TRIBUTO (aba "Jornada Unificada") | `F2B_TRIB`, que aponta para `F2E_TRIB` | Sigla existente no cadastro: as de fábrica da tabela acima ou as criadas pelo cliente `[código]` |
| TRIBUTO (aba "Regras por NCM") | `CIT_TRIB` ([[fisa160b]]) | Ver "A validar" daquela nota |

A sigla de fábrica do COFINS é `COF` e a da CSLL é `CSL`: a planilha precisa usar a sigla do cadastro, não o nome usual do tributo. `[código]`

## Pontos de atenção

- Várias siglas de fábrica são gravadas com esfera `2` e espécie `1` mesmo quando o nome indica outra coisa (por exemplo `DZFPIS`, `FRTAUT`, `DED`). `[código]`
- Esfera e espécie de fábrica não servem como classificação confiável do tributo. `[inferência]` — deduzido da divergência entre os valores gravados e a descrição dos IDs.
- O IBS municipal é cadastrado com esfera `3`, mas as siglas de monofásica do IBS (`IBSMON`, `IBSMRT`, `IBSMRA`) e o crédito presumido (`IBSCRP`) entram com esfera `2`. `[código]`
- A carga corrige só ID e descrição; esfera e espécie alteradas pelo usuário em tributo de fábrica não são restauradas. `[código]`

## A validar

- Se o dicionário impede sigla duplicada em `F2E_TRIB` (a chave do modelo inclui `F2E_ID`, que é diferente a cada registro).
- Efeito de `F2E_IDTRIB` no motor de cálculo e na integração com os campos do legado (fora deste escopo).
- Se excluir um tributo usado em regras é bloqueado em outro ponto do sistema.
- Tamanho máximo da sigla (as de fábrica têm até seis caracteres).

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA168.PRW :: FISA168 (linha ~20)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA168.PRW :: ModelDef (linha ~59)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA168.PRW :: ViewDef (linha ~93)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA168.PRW :: FSA168F2C (linha ~139)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA168.PRW :: FSA168F2E (linha ~264)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA168.PRW :: PesqF2E (linha ~421)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: VldCodigo (linha ~1171)

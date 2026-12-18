---
titulo: Quais campos da TES continuam valendo com o Configurador de Tributos
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "FAQ: Campos da TES irá permanecer com a implantação do Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863283568787 (artigo 56863283568787, atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: Como calcular o ICMS próprio em operações de entrada e saída — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892013122835 (artigo 56892013122835, atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: Como usar a Sub Apuração junto com o configurador de tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863441868307 (artigo 56863441868307, atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, tes, mata080, pre-requisitos]
---

# Quais campos da TES continuam valendo com o Configurador de Tributos

## Pergunta

Com o cálculo dos tributos migrando da TES (MATA080) para o Configurador de Tributos (FISA170), o que continua sendo responsabilidade da TES?

## Resposta curta

A TES continua obrigatória no documento, mas só para integração entre módulos: estoque, duplicata, CFOP, poder de terceiros, ativo, CIAP e um conjunto de campos de PIS e COFINS `[FAQ]`. Para o cálculo pelo Configurador, a única validação feita na TES é o CFOP `[FAQ]`. O planejamento da TOTVS prevê a migração completa das operações fiscais até 2027 `[FAQ]`.

## Detalhes

### Posicionamento do artigo

- O cálculo de tributos está sendo transferido do cadastro de Tipos de Entrada e Saída (MATA080) para o Configurador (FISA170) `[FAQ]`.
- Os campos listados permanecem na TES com a função exclusiva de integração entre os módulos `[FAQ]`.
- O artigo se declara "documentação em construção" e vale a partir do release 12.1.2510 `[FAQ]`.

### Campos que permanecem — operação, estoque, financeiro e ativo

| Campo | Título |
|---|---|
| `F4_FILIAL` | Filial |
| `F4_CODIGO` | Cód. do Tipo |
| `F4_TIPO` | Tipo do TES |
| `F4_DUPLIC` | Gera Dupl. |
| `F4_ESTOQUE` | Atu. Estoque |
| `F4_EFUTUR` | Entrega Futura |
| `F4_CF` | Cód. Fiscal |
| `F4_TEXTO` | Txt Padrão |
| `F4_PODER3` | Poder Terc. |
| `F4_UPRC` | Atu. Pr. Compr |
| `F4_CONSUMO` | Mat. Consumo |
| `F4_CIAP` | L. Fisc. CIAP |
| `F4_ATUATF` | Atual. Ativo |
| `F4_TESDV` | TES Devol. |
| `F4_TESP3` | TES Ret. Simb |
| `F4_QTDZERO` | Qtd. Zerada |
| `F4_SLDNPT` | Sld. Poder 3 |
| `F4_DEVZERO` | Custo Dev. |
| `F4_TIPOPER` | Tipo Operac. |
| `F4_MSBLQL` | Bloqueado |
| `F4_TESENV` | TES p/ envios |
| `F4_FINALID` | Finalidade |
| `F4_TRANFIL` | Trans. filial |
| `F4_BENSATF` | Desmembra itens no ativo |
| `F4_TESE3` | TES Rem. Simb |
| `F4_TEMDOCS` | Possui Docs |
| `F4_PAGCOM` | Pg. Comissão |
| `F4_CODPAG` | C. Pagamento |
| `F4_VLRZERO` | Vlr. Zerado |
| `F4_IDHIST` | ID Hist. |
| `F4_TRANSIT` | Trf. trânsito |
| `F4_CONTERC` | Amz. Terc. |
| `F4_COMPONE` | Bem Componente |
| `F4_CIAPTRB` | Tributa CIAP |
| `F4_CFPS` | Código Fiscal de Prestação de Serviço |
| `F4_OPEMOV` | Operação de Movimento |
| `F4_AJUSTE` | Ajuste CIAP |
| `F4_ATUTEC` | Atualiza SigaTec |
| `F4_NATOPNF` | Natureza operação NFS-e |
| `F4_BONIF` | Entrada de bonificação |
| `F4_MOVFIS` | Movimentação Física |
| `F4_MSGLT` | Mensagem do Lote |

Todos os campos acima constam na lista do artigo `[FAQ]`.

### Campos que permanecem — PIS e COFINS

| Campo | Título |
|---|---|
| `F4_CODBCC` | Cód. BC Créd. PIS/COFINS |
| `F4_DESPPIS` | Desp. Acessória PIS |
| `F4_DESPCOF` | Desp. Acessória COFINS |
| `F4_PSCFST` | PIS/COF ST |
| `F4_CSTPIS` | CST PIS |
| `F4_CSTCOF` | CST COFINS |
| `F4_MALQPIS` | Alíquota PIS Majorada |
| `F4_MALQCOF` | Alíquota COFINS Majorada |
| `F4_TNATREC` | Tabela Natureza Receita PIS/COFINS |
| `F4_CNATREC` | Código Natureza Receita PIS/COFINS |
| `F4_GRPNATR` | Grupo Natureza Receita PIS/COFINS |
| `F4_DTFIMNT` | Data Fim Nat. Receita PIS/COFINS |
| `F4_CSTPF1` | CST PIS F100 |
| `F4_CSTCF1` | CST COFINS F100 |
| `F4_EFDF100` | Gera F100 EFD Contribuições |
| `F4_PISCOF` | Calcula PIS/COFINS |
| `F4_PISCRED` | Credita PIS/COFINS |
| `F4_BASEPIS` | Redução Base PIS |
| `F4_BASECOF` | Redução Base COFINS |
| `F4_PISDSZF` | Desconto PIS Zona Franca |
| `F4_COFDSZF` | Desconto COFINS Zona Franca |
| `F4_INTBSIC` | PIS/COFINS Importação |
| `F4_AGRPIS` | Agrega PIS |
| `F4_AGRCOF` | Agrega COFINS |

Todos os campos acima constam na lista do artigo `[FAQ]`.

### Outros campos da TES exigidos por artigos específicos

- `F4_NRLIVRO` (número do livro) é obrigatório para usar sub-apuração com o Configurador `[FAQ]`. Esse campo não está na lista do artigo principal. Ver [[apuracao-sub-apuracao-e-contabilizacao]].
- `F4_AGREGCP` deve ser conferido no exemplo de crédito presumido (valor "não") `[FAQ]`.
- `F4_ICM` igual a "S" é exigido no modo híbrido em que o ICMS segue na TES com a base vinda do Configurador `[FAQ]`. Ver [[ibs-cbs-base-de-calculo-e-aliquotas]].

### Para a planilha

- Não há coluna de TES na aba "Jornada Unificada", mas o CFOP da linha precisa bater com `F4_CF` da TES usada no documento, porque é a única validação que liga os dois cadastros `[inferência]` — deduzido da regra do CFOP em [[por-que-a-regra-de-calculo-nao-calcula]].
- A presença de tantos campos de PIS e COFINS na lista indica que parte do tratamento dessas contribuições (CST, natureza de receita, crédito) ainda depende da TES `[inferência]` — o artigo lista os campos, mas não explica como convivem com uma regra de PIS ou COFINS no Configurador.

## Quando não se aplica

- A lista é a publicada no artigo e pode mudar, já que a documentação está em construção.
- O artigo repete `F4_BENSATF` duas vezes com títulos diferentes; aqui ficou uma linha só.
- Campos da TES que não estão na lista não são necessariamente ignorados em todos os cenários: no modo híbrido eles continuam calculando os tributos que ficaram no legado.

## Fontes

- Central de Atendimento TOTVS, artigo 56863283568787 — "Campos da TES irá permanecer com a implantação do Configurador de Tributos" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863283568787 — atualizado em 2026-12-05, acesso em 2026-12-17. Versão anterior: artigo 56520971826323.
- Central de Atendimento TOTVS, artigo 56892013122835 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892013122835 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56863441868307 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863441868307 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Leituras indicadas e não lidas aqui: TDN "FAQ – Descontinuação das operações fiscais da TES e adoção do Configurador de Tributos" (pageId 923184811) e página de campos que permanecem na TES (pageId 928965724).

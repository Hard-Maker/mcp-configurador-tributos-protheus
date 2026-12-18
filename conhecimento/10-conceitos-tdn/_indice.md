---
titulo: Índice — conceitos do Configurador de Tributos segundo o TDN
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, indice, tdn]
---

# Índice — conceitos do Configurador de Tributos segundo o TDN

## Limitação que vale para a pasta inteira

Em 2026-12-17 o TDN (`tdn.totvs.com`) respondeu HTTP 403 a toda leitura direta: links curtos (`/x/...`), `/display/...`, `/display/public/...`, `/pages/viewpage.action`, `/pages/releaseview.action` e a API REST (`/rest/api/content/...`). O ambiente `tdn-homolog.totvs.com` respondeu HTTP 522. A leitura por cópia arquivada foi bloqueada pela política de permissões e não foi contornada.

Por isso, **nenhuma página foi lida inteira**. Todas as notas foram escritas a partir dos trechos que o buscador devolveu para as páginas citadas, e estão em `estado: rascunho`. A marca `[TDN]` nestas notas significa "trecho de página do TDN devolvido pela busca", não "página conferida". Antes de usar qualquer valor de domínio em cliente, confira na página original ou no fonte da release (notas `[código]` de outras pastas prevalecem sobre estas).

Conteúdo da linha Datasul que apareceu nas buscas (editor de fórmulas, prefixo "T-", cBenef por CD0752 e CD4035) foi descartado por não se aplicar ao Protheus. Material de terceiros e artigos da Central de Atendimento não entraram como fato: aparecem só em "A validar", identificados como tal.

## Notas

| Nota | Tema do briefing | Assunto |
|---|---|---|
| [[visao-geral-configurador-de-tributos]] | 1 | O que é, acesso, estrutura, rotinas, pré-requisitos e linha do tempo de recursos |
| [[convivencia-com-tes-e-calculo-legado]] | 1 | Precedência sobre o TES, modo híbrido, descontinuação da parte fiscal do TES |
| [[cadastro-de-tributos-e-id-totvs]] | 2 | Cadastro de tributo, tributo genérico, ID TOTVS e destino da escrituração |
| [[exemplos-de-calculo-documentados]] | 2 | Índice das páginas de exemplo de cálculo por tributo |
| [[regra-de-base-de-calculo]] | 3 | Valor Origem, adições e deduções, redução, fórmula manual |
| [[regra-de-aliquota]] | 4 | Valor Origem da alíquota, percentual ou unidade de medida, URF, tabela progressiva |
| [[regra-por-ncm]] | 4 | MVA, pauta, majoração e alíquota por NCM e UF |
| [[regra-de-escrituracao]] | 5 | Incidência, CST, total da nota e duplicata, diferimento, parcela reduzida, devolução |
| [[regras-financeiras]] | 6 | Regra financeira, de título, de vencimento, de retenção e cumulatividade |
| [[guia-de-recolhimento]] | 6 | Regra de guia e vencimento da guia |
| [[perfis-tributarios]] | 7 | Perfis de origem/destino, participante, operação e produto |
| [[regra-de-calculo-documentos-fiscais]] | 8 | Regra de cálculo (FISA160): campos, vigência, regras complementares |
| [[aprovacao-de-regras]] | 8 | Status Em teste / Aprovada |
| [[devolucao-e-documento-referenciado]] | 8 | Cálculo com dados do documento de origem; devolução |
| [[formulas-e-operandos]] | 9 | Aba de fórmula, prefixos `O:`, `T:`, `I:` |
| [[operandos-de-integracao]] | 9 | Receber base, alíquota e valor já calculados |
| [[apuracao-de-tributos-genericos]] | 10 | Regra de apuração, apuração (FISA173), título da apuração |
| [[regra-de-ajuste-de-lancamento]] | 11 | Ajustes de documento para a EFD; lacuna de cBenef |
| [[carga-inicial-facilitadores-e-importacoes]] | 12 | Cargas automáticas, carga CBS/IBS, importações, Systax |
| [[simulador-e-diagnostico]] | 13 | Simulador de Operações, Simulador Comparativo, Diagnóstico |
| [[reforma-tributaria-ibs-cbs-is]] | 14 | IBS, CBS e IS; documentos eletrônicos; recursos por release |
| [[cclasstrib-e-cst-ibs-cbs]] | 14 | Tabela cClassTrib e CST de IBS/CBS/IS |
| [[indicador-de-operacao-indop]] | 14 | Indicador de Operação na NFS-e |
| [[rastreabilidade-e-conferencia]] | 15 | IDTRIB, `F2D`, `CJ3`, relatórios e Smart View |
| [[mensagens-vinculadas-a-regras]] | 16 | Cadastro de mensagem e uso na EFD |

## Tabelas citadas

| Tabela | Conteúdo segundo o TDN | Nota |
|---|---|---|
| `F20` | Perfis tributários | [[perfis-tributarios]] |
| `F21` | Perfil de origem/destino | [[perfis-tributarios]] |
| `F22` | Perfil de participante | [[perfis-tributarios]] |
| `F23` | Perfil tributário de operação | [[perfis-tributarios]] |
| `F24` | Perfil tributário de produto | [[perfis-tributarios]] |
| `F25` | Perfil produto x origem | [[perfis-tributarios]] |
| `F26` | Perfil tipo de operação | [[perfis-tributarios]] |
| `F27` | Regra de base de cálculo | [[regra-de-base-de-calculo]] |
| `F28` | Regra de alíquota | [[regra-de-aliquota]] |
| `F29` | Unidade de Referência Fiscal | [[regra-de-aliquota]] |
| `F2A` | Valores da URF | [[regra-de-aliquota]] |
| `F2B` | Regra de cálculo (regra tributária) | [[regra-de-calculo-documentos-fiscais]] |
| `F2C` | Tributos De/Para (ID TOTVS) | [[cadastro-de-tributos-e-id-totvs]] |
| `F2D` | Tributos genéricos calculados | [[rastreabilidade-e-conferencia]] |
| `F2E` | Cadastro de tributo | [[cadastro-de-tributos-e-id-totvs]] |
| `F2F` | Títulos de tributos vinculados a notas | [[regras-financeiras]] |
| `F2G` | Regra de apuração | [[apuracao-de-tributos-genericos]] |
| `F2J` | Resumo da apuração por regra | [[apuracao-de-tributos-genericos]] |
| `CIN` | Cadastro de fórmulas | [[formulas-e-operandos]] |
| `CIO` | Código de serviço municipal do perfil de operações | [[perfis-tributarios]] |
| `CIQ` / `CIR` | Tabela progressiva (cabeçalho e itens) | [[regra-de-aliquota]] |
| `CIV` | Regra por dependentes | [[regra-de-aliquota]] |
| `CI1` | Indicadores de Operação (IndOp) | [[indicador-de-operacao-indop]] |
| `CJ0` / `CJ1` | CST (cabeçalho e item) | [[regra-de-escrituracao]] |
| `CJ2` | Regra de escrituração | [[regra-de-escrituracao]] |
| `CJ3` | Livro fiscal do Configurador | [[rastreabilidade-e-conferencia]] |
| `CJ4` | Regra de guia | [[guia-de-recolhimento]] |
| `CJ8` | Cadastro de mensagem | [[mensagens-vinculadas-a-regras]] |
| `CJ9` / `CJA` | Regra de ajuste de lançamento (cabeçalho e itens) | [[regra-de-ajuste-de-lancamento]] |
| `CJM` | Controle de estorno de ICMS | [[apuracao-de-tributos-genericos]] |
| `CKB` | Tabela cClassTrib/CST de IBS e CBS | [[cclasstrib-e-cst-ibs-cbs]] |
| `FKK` | Regras financeiras de retenção | [[regras-financeiras]] |
| `FKL` | Regras de títulos | [[regras-financeiras]] |
| `FKO` | Regras de retenção | [[regras-financeiras]] |
| `FKP` | Regras de vencimento | [[regras-financeiras]] |
| `FKS` | Cabeçalho das tabelas financeiras | [[regras-financeiras]] |
| `FKT` | Cabeçalho de cumulatividade | [[regras-financeiras]] |

## Correspondência com a planilha (resumo)

| Coluna da planilha | Campo ou cadastro | Situação |
|---|---|---|
| REGRA | `F2B_REGRA` | Documentado |
| STATUS | `F2B_STATUS` (1 - Em teste, 2 - Aprovada) | Campo documentado; ligação inferida |
| TRIBUTO | Cadastro de tributo (`F2E`) | Documentado; nome do campo não obtido |
| BASE DE CALCULO | Valor Origem da `F27` (1 a 11) | Documentado; lista varia por página |
| REDUCAO BC | Percentual e ordem da redução na `F27` | Documentado; nomes de campo não obtidos |
| ALIQUOTA | Valor Origem da `F28` (1 a 7), `F28_TPALIQ`, `F28_ALIQ` | Documentado; "ZERO" sem definição |
| REDUCAO ALQ | Percentual de redução da alíquota | Campo citado, sem nome técnico |
| MAJORACAO, MVA, PAUTA | Regra por NCM; resultado em `F2D` | Documentado em parte |
| Fato Gerador, Carteira, Parcelamento | `FKK` (`FKK_PARCTO`) | Rótulos obtidos; códigos em parte |
| Vlr. Título, Dia Vcto, Base Vcto | `FKK` / `FKP` | Não obtido |
| Tipo Movimento, Participante, Natureza, Tipo, Prefixo | `FKL` | Rótulos obtidos |
| Cumulatividade, Vlr. Mín. Ret., Período | `FKO` / `FKT` | Rótulos obtidos; códigos não |
| Código da Escrituração | `F2B_CODESC` / `CJ2` | Documentado |
| Regra de Apuração | `F2B_RAPUR` / `F2G` | Documentado |
| Livro/Incidência | Incidência da `CJ2` (1 a 3, ou 1 a 7) | Documentado; lista varia por página |
| Total NF/Duplicata | `CJ2_STOTNF` (1 a 8) | Documentado |
| % Diferimento, Incidência da Parcela Reduzida | `CJ2` | Documentado; nomes de campo não obtidos |
| cClassTrib, CST, CST de devolução | `CJ2_CSTCCT`, `CJ2_CST`, "CST Devol." | Documentado |
| Incidência na devolução | Não identificado | Lacuna |
| Indicador de Operação | `CJ2_INDOP` / `CI1` | Documentado |
| Perfis (quatro) | `F21`, `F22`, `F23`/`F26`, `F24`/`F25` | Documentado; campos não obtidos |
| Aba Regras por NCM: TIPO_MOV, SITUAÇÃO | Não identificado | Lacuna |

## Páginas do TDN usadas (por trechos de busca)

Página principal e gerais:

- CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos
- CFGTRIB - Configurador de Tributos (pageId 966223499) — https://tdn.totvs.com/pages/viewpage.action?pageId=966223499
- CFGTRIB - Configurador de Tributos - P12 — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos+-+P12
- CFGTRIB - Perguntas e Respostas - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Perguntas+e+Respostas+-+Configurador+de+Tributos
- CFGTRIB - Cadastro de Perfis - Boas Práticas — https://tdn.totvs.com/pages/viewpage.action?pageId=825324831
- CFGTRIB - Cadastro de Regras de Cálculo - Boas Práticas — https://tdn.totvs.com/pages/releaseview.action?pageId=887731155
- Glossário - Nomenclaturas utilizadas no Configurador de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=893426939
- FAQ - Descontinuação das operações fiscais da TES — https://tdn.totvs.com/pages/releaseview.action?pageId=923184811
- Configurador de Tributos - Regras Financeiras — https://tdn.totvs.com/display/public/PROT/Configurador+de+Tributos+-+Regras+Financeiras
- Suporte Configurador de Tributos- Regras Financeiras — https://tdn.totvs.com/display/public/PROT/Suporte+Configurador+de+Tributos-+Regras+Financeiras
- Guia para adequações à Reforma Tributária - Escritórios de Advocacia — https://tdn.totvs.com/pages/releaseview.action?pageId=928942962
- CFGTRIB - Dados Adicionais — https://tdn.totvs.com/display/PROT/CFGTRIB+-+Dados+Adicionais

Regras, operandos e exemplos:

- CFGTRIB - Regra por NCM - MVA e Alíquota do Tributo — https://tdn.totvs.com/pages/releaseview.action?pageId=942052674
- CFGTRIB - Operandos de Integração — https://tdn.totvs.com/pages/releaseview.action?pageId=932351237
- CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado
- CFGTRIB - Complemento de Imposto — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Complemento+de+Imposto+no+Configurador+de+Tributos
- CFGTRIB - Cálculos no Configurador de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=676039354
- CFGTRIB - Outros Cálculos — https://tdn.totvs.com/pages/releaseview.action?pageId=899211948
- CFGTRIB - Operações de Serviço - Cálculos — https://tdn.totvs.com/pages/releaseview.action?pageId=899211533
- Demais páginas de exemplo: listadas em [[exemplos-de-calculo-documentados]]

Simulador, reforma e conferência:

- CFGTRIB - Simulador de Operação — https://tdn.totvs.com/pages/releaseview.action?pageId=877863294
- DT - Simulador de Operações no Configurador de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=887729495
- CFGTRIB - Simulador Comparativo — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Simulador+Comparativo
- DT Tela de resultado consolidado Simulador — https://tdn.totvs.com/display/public/PROT/DT+Tela+de+resultado+consolidado+Simulador
- CFGTRIB - Adequação aos Códigos de Classificação Tributária do IBS, CBS e IS — https://tdn.totvs.com/pages/releaseview.action?pageId=962623217
- DT - Cadastro MVC para tabela cClassTrib-IBS/CBS — https://tdn.totvs.com/pages/releaseview.action?pageId=953004307
- DT - Criação e Persistência do Campo CJ3_CCT na CJ3 — https://tdn.totvs.com/pages/releaseview.action?pageId=960033383
- CFGTRIB - Indicadores da Operação (IndOp) — https://tdn.totvs.com/pages/releaseview.action?pageId=1016684365
- RTC - Transmissão de documentos eletrônicos — https://tdn.totvs.com/pages/releaseview.action?pageId=995199956
- Como utilizar o MV_CSTGXML — https://tdn.totvs.com/pages/releaseview.action?pageId=1011566715
- Escopo de atendimento - Reforma Tributária — https://tdn.totvs.com/pages/releaseview.action?pageId=876220090
- Trilha de conhecimento - Reforma Tributária — https://tdn.totvs.com/pages/releaseview.action?pageId=922703518
- Objeto de Negócio - Listagem de Conferência de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=821584784
- CLASSTRIB - Classificação Tributária by Systax — https://tdn.totvs.com/pages/releaseview.action?pageId=727362166
- CLASSTRIB - Como enviar um cenário — https://tdn.totvs.com/pages/releaseview.action?pageId=865008299

Releases e pacotes:

- Pacotes de Atualização - Fiscal — https://tdn.totvs.com/pages/releaseview.action?pageId=525823851
- Fiscal - Inovação 12.1.2510 - Outubro/2025 — https://tdn.totvs.com/pages/releaseview.action?pageId=887729364
- Release 12.1.2410 - Expedição em Outubro/2024 — https://tdn.totvs.com/pages/releaseview.action?pageId=836052340
- Protheus 12.1.2610 - Destaques do release - Backoffice — https://tdn.totvs.com/display/public/PROT/Protheus+12.1.2610+-+Destaques+do+release+-+Backoffice

Todas com acesso em 2026-12-17, via trechos de busca.

## Páginas localizadas e não lidas

Existem no TDN, mas nenhum trecho útil foi devolvido:

- CFGTRIB - Crédito Presumido de IBS e CBS da Reforma Tributária (endereço não obtido)
- CFGTRIB - Mecanismo de aprovação de regra (endereço não obtido)
- CFGTRIB - Dados Adicionais (só uma frase)
- Guia Prático - Configurador de Tributos para Importação (citado em página do SIGAEIC)
- Páginas de regras de custo e da aba "Estoque / Custos"
- Página de dicionário: Pacotes de Atualização - Fiscal - Dicionário — https://tdn.totvs.com/pages/releaseview.action?pageId=527848712

## Lacunas

Por ordem de impacto no preenchimento da planilha:

1. **Nomes técnicos de campo.** Só foram obtidos os campos citados nas notas; faltam os de `F27`, `F28`, `FKK`, `FKL`, `FKO`, `FKP`, perfis, Regra por NCM e boa parte de `CJ2` e `F2B`. Resolver pelo dicionário ou pelo fonte.
2. **Listas de domínio divergentes entre páginas.** Valor Origem da base (4 ou 11 opções), Valor Origem da alíquota (5 ou 7), incidência da escrituração (3 ou 7), além da nova opção de `CJ2_STOTNF` de 15/12/2025 sem código. Vale a lista do fonte da 12.1.2510.
3. **Regra financeira.** Códigos gravados de Fato Gerador, Tipo de Movimento, Cumulatividade e Período; campos de "Vlr. Título", "Dia Vcto" e "Base Vcto"; comportamento do prefixo/sigla "TG".
4. **Colunas sem correspondência identificada.** "Incidência na devolução"; TIPO_MOV e SITUAÇÃO da aba "Regras por NCM"; ALIQUOTA = "ZERO".
5. **Ativação e pré-requisitos.** Parâmetro que ativa o Configurador, compatibilizadores e pacote mínimo de cada recurso na 12.1.2510.
6. **Importação em massa.** Nenhuma documentação de carga de regras, perfis ou Regra por NCM por arquivo, API ou rotina automática.
7. **cBenef no Protheus.** Nada obtido; os resultados eram da linha Datasul.
8. **Mensagens na NF-e.** O cadastro de mensagem documentado cobre só registros 0460, C195 e C197 da EFD.
9. **Apuração.** Campos da regra de apuração, débitos, créditos, saldo credor, e convivência com as apurações legadas de ICMS e IPI.
10. **Fórmulas.** Lista completa de operandos, operadores e funções; operandos de pauta e de majoração.
11. **Reforma tributária.** IDs TOTVS de CBS e IBS, IBS municipal, regras de IS, crédito presumido, nome do parâmetro de data das tags.
12. **Rastreabilidade.** Encadeamento de chaves entre `SD1`/`SD2`, `SFT`, `F2D`, `CJ3` e `F2B`.
13. **Critério de desempate entre regras** que enquadram o mesmo item, e regras de sobreposição de vigência na regra de cálculo.
14. **Rotinas.** Códigos de rotina dos perfis de origem/destino e de operação e da regra de escrituração.

## Contradições registradas

- Carga inicial de perfis: uma página descreve carga no primeiro acesso (por `MV_ESTADO`); outra, da 12.1.22.10, diz que não há carga.
- "TG": um trecho fala em sigla no início do número do título quando há regra financeira; outro, em prefixo "TG" quando não há.
- TES: a FAQ fala em descontinuação da configuração fiscal do TES; um guia afirma que o cadastro de TES não será descontinuado.
- Regra por NCM: "cada NCM só pode ter uma regra" contra "uma regra de NCM por tributo e por produto".

## Fontes

- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- As demais páginas estão listadas acima, na seção "Páginas do TDN usadas", e na seção Fontes de cada nota.

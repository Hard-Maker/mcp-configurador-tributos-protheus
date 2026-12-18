---
titulo: Reforma Tributária no Configurador — IBS, CBS e IS
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Configurador de Tributos (pageId 966223499) — https://tdn.totvs.com/pages/viewpage.action?pageId=966223499 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Adequação do Configurador de Tributos aos Códigos de Classificação Tributária do IBS, CBS e IS — https://tdn.totvs.com/pages/releaseview.action?pageId=962623217 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Indicadores da Operação (IndOp) — https://tdn.totvs.com/pages/releaseview.action?pageId=1016684365 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Escopo de atendimento - Reforma Tributária — https://tdn.totvs.com/pages/releaseview.action?pageId=876220090 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Trilha de conhecimento - Reforma Tributária — https://tdn.totvs.com/pages/releaseview.action?pageId=922703518 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: RTC - Transmissão de documentos eletrônicos — https://tdn.totvs.com/pages/releaseview.action?pageId=995199956 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Como utilizar o MV_CSTGXML para geração do grupo de TAGs gIBSCBS no XML de Documentos eletrônicos — https://tdn.totvs.com/pages/releaseview.action?pageId=1011566715 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Fiscal - Inovação 12.1.2510 - Outubro/2025 — https://tdn.totvs.com/pages/releaseview.action?pageId=887729364 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Protheus 12.1.2610 - Destaques do release - Backoffice — https://tdn.totvs.com/display/public/PROT/Protheus+12.1.2610+-+Destaques+do+release+-+Backoffice (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Pacotes de Atualização - Fiscal — https://tdn.totvs.com/pages/releaseview.action?pageId=525823851 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: 3526902 - Limeira - SP (TSS) — https://tdn.totvs.com/display/public/TSS/3526902+-+Limeira+-+SP (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, reforma-tributaria, ibs, cbs, is, credito-presumido]
---

# Reforma Tributária no Configurador — IBS, CBS e IS

## Resumo

No Protheus, os tributos da Reforma Tributária do Consumo (CBS, federal; IBS, estadual e municipal; IS) são calculados pelo Configurador de Tributos: sem regras de IBS/CBS no Configurador, as tags novas dos documentos eletrônicos não são geradas. A regra de escrituração concentra os dados fiscais novos (CST, cClassTrib e Indicador de Operação). Há carga automática das regras de CBS/IBS, com vigência a partir de 01/01/2026 e status Em Teste. O crédito presumido de IBS/CBS consta dos destaques da 12.1.2610.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Tributos

- CBS é de competência federal e IBS de competência estadual e municipal. `[TDN]`
- O ID TOTVS `000063` identifica o IS - Imposto Seletivo; a lista de IDs inclui também "IBS Crédito Presumido", "CBS Crédito Presumido" e "CBS Regular - CBS antes de aplicação dos Benefícios". `[TDN]` Ver [[cadastro-de-tributos-e-id-totvs]].
- A Trilha de conhecimento registra que o Configurador concentra toda implementação de novo tributo a partir de 2025. `[TDN]`

### Regras de cálculo

- A carga automática fica em Regra de Cálculo - Documentos Fiscais → Outras Ações → Carga Regras de Cálculo CBS/IBS; cria regras de CBS federal e IBS estadual com vigência inicial de 01/01/2026, status 1 - Em Teste, apenas na filial logada. `[TDN]` Ver [[carga-inicial-facilitadores-e-importacoes]].
- A página principal mostra regras de alíquota `TA0001` e `TA0002` com alíquotas de 0,90 e 0,10. `[TDN]`

### Escrituração e classificação

- Os códigos de CST e de cClassTrib de IBS, CBS e IS são informados na Regra de Escrituração; ao lançar o documento, `CJ3_CST` e `CJ3_CCT` são preenchidos automaticamente. `[TDN]` Ver [[cclasstrib-e-cst-ibs-cbs]].
- O Indicador de Operação (IndOp) de IBS e CBS é ligado à regra de escrituração pelo campo `CJ2_INDOP`. `[TDN]` Ver [[indicador-de-operacao-indop]].

### Documentos eletrônicos

- A adequação segue a Nota Técnica 2025.002 (RTC). `[TDN]`
- As tags novas (grupos de IBS, CBS e IS) só são geradas se o parâmetro correspondente estiver configurado no Protheus com data válida na emissão do documento. `[TDN]`
- A configuração no Configurador precisa incluir os tributos IBS/CBS; só com ICMS configurado, as tags novas não saem. `[TDN]`
- O parâmetro `MV_CSTGXML` controla a geração do grupo `gIBSCBS` conforme o CST; no exemplo, um documento com CST 222 e a configuração de IBS/CBS gera o grupo ao ser transmitido ao TSS ou ao TOTVS Colaboração. `[TDN]`
- Na NFS-e, a partir de 2026, a transmissão exige o cálculo de IBS e CBS, e as tags `cIndOp` e `cClasTrib` vêm da parametrização do Configurador (`FISA170`). `[TDN]`

### Recursos por release ou pacote

| Recurso | Quando |
|---|---|
| Adequação aos códigos de classificação tributária de IBS, CBS e IS (DSERFIS4-2243) | Pacote de 08/07/2025; consta da inovação fiscal da 12.1.2510 `[TDN]` |
| Tabela cClassTrib - IBS/CBS (cadastro MVC) | Inovação fiscal da 12.1.2510 `[TDN]` |
| Carga inicial de regras de IBS e CBS | Inovação fiscal da 12.1.2510 `[TDN]` |
| Status da regra (Em teste / Aprovada) | A partir da 12.1.2510 `[TDN]` |
| Cadastro de IndOp (DSERFIS4-2969) | Pacote de 24/11/2025; destaque da 12.1.2610 `[TDN]` |
| Crédito presumido de IBS e CBS | Destaque da 12.1.2610 `[TDN]` |
| Códigos de tributação da DeRE, Conciliador com campos do Configurador, facilitadores de perfil | Destaques da 12.1.2610 `[TDN]` |

- Existe na árvore do Configurador a página "CFGTRIB - Crédito Presumido de IBS e CBS da Reforma Tributária"; o conteúdo não foi obtido. `[TDN]`
- Nas notas de débito e crédito, uma correção passou a gerar o grupo de tags `gCredPresOper`, do crédito presumido. `[TDN]`

## O que pode, o que deve e o que não pode

- Deve: configurar IBS e CBS no Configurador para que os documentos eletrônicos levem as tags novas. `[TDN]`
- Deve: validar CST e cClassTrib com a SEFAZ, pois as tabelas têm atualizações periódicas. `[TDN]`
- Deve: implementar o cálculo de tributos genéricos pelo Configurador para usar os recursos da 12.1.2610. `[TDN]`
- Pode: partir da carga automática e ajustar as regras geradas. `[inferência]` — deduzido de a carga criar regras comuns em status de teste.
- Não pode: contar com o TES para calcular ou destacar IBS e CBS. `[TDN]`

## Relação com a planilha modelo

| Coluna (Jornada Unificada) | Campo no ERP |
|---|---|
| TRIBUTO = CBS, IBS ou IS | Tributo do cadastro, com o ID TOTVS correspondente `[TDN]` |
| cClassTrib | `CJ2_CSTCCT` na regra de escrituração `[TDN]` |
| CST | `CJ2_CST` `[TDN]` |
| Indicador de Operação | `CJ2_INDOP` `[TDN]` |
| STATUS | `F2B_STATUS` `[inferência]` — ligação deduzida pelo nome |

- Ao ler XMLs de NF-e, NFC-e, CT-e e NFS-e emitidos a partir de 2026, a ferramenta encontra CST, cClassTrib e, na NFS-e, o indicador de operação nos próprios grupos de IBS/CBS; esses valores preenchem as colunas acima. `[inferência]` — deduzido de as tags serem alimentadas pela parametrização do Configurador.

## A validar

- Passo a passo do crédito presumido de IBS e CBS (página não obtida) e se há algo dele na 12.1.2510 por pacote.
- IDs TOTVS de CBS, IBS estadual e IBS municipal.
- Nome do parâmetro de data que habilita as tags (material de terceiros cita `MV_RTC55`) e lista de CSTs de `MV_CSTGXML`.
- Composição da base de IBS/CBS na carga automática e o trecho que afirma a dedução de PIS, COFINS, ICMS, DIFAL, FECP, FCPDIF e ISS dessas bases (página não identificada).
- Tratamento do IBS municipal (a carga citada cobre CBS federal e IBS estadual).
- Regras de IS no Configurador: só o ID TOTVS foi encontrado.
- Vigência final das regras carregadas e existência de carga para 2027 (as fontes fora do TDN divergem).

## Fontes

- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Configurador de Tributos (pageId 966223499) — https://tdn.totvs.com/pages/viewpage.action?pageId=966223499 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Adequação do Configurador de Tributos aos Códigos de Classificação Tributária do IBS, CBS e IS — https://tdn.totvs.com/pages/releaseview.action?pageId=962623217 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Indicadores da Operação (IndOp) — https://tdn.totvs.com/pages/releaseview.action?pageId=1016684365 (acesso em 2026-12-17, via trechos de busca)
- TDN: Escopo de atendimento - Reforma Tributária — https://tdn.totvs.com/pages/releaseview.action?pageId=876220090 (acesso em 2026-12-17, via trechos de busca)
- TDN: Trilha de conhecimento - Reforma Tributária — https://tdn.totvs.com/pages/releaseview.action?pageId=922703518 (acesso em 2026-12-17, via trechos de busca)
- TDN: RTC - Transmissão de documentos eletrônicos — https://tdn.totvs.com/pages/releaseview.action?pageId=995199956 (acesso em 2026-12-17, via trechos de busca)
- TDN: Como utilizar o MV_CSTGXML para geração do grupo de TAGs gIBSCBS no XML de Documentos eletrônicos — https://tdn.totvs.com/pages/releaseview.action?pageId=1011566715 (acesso em 2026-12-17, via trechos de busca)
- TDN: Fiscal - Inovação 12.1.2510 - Outubro/2025 — https://tdn.totvs.com/pages/releaseview.action?pageId=887729364 (acesso em 2026-12-17, via trechos de busca)
- TDN: Protheus 12.1.2610 - Destaques do release - Backoffice — https://tdn.totvs.com/display/public/PROT/Protheus+12.1.2610+-+Destaques+do+release+-+Backoffice (acesso em 2026-12-17, via trechos de busca)
- TDN: Pacotes de Atualização - Fiscal — https://tdn.totvs.com/pages/releaseview.action?pageId=525823851 (acesso em 2026-12-17, via trechos de busca)
- TDN: 3526902 - Limeira - SP (TSS) — https://tdn.totvs.com/display/public/TSS/3526902+-+Limeira+-+SP (acesso em 2026-12-17, via trechos de busca)

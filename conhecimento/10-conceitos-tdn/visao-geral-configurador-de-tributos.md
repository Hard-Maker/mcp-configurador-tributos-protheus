---
titulo: Visão geral do Configurador de Tributos (FISA170)
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Configurador de Tributos (pageId 966223499) — https://tdn.totvs.com/pages/viewpage.action?pageId=966223499 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Configurador de Tributos - P12 — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos+-+P12 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cadastro de Regras de Cálculo no Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/releaseview.action?pageId=887731155 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Trilha de conhecimento - Reforma Tributária — https://tdn.totvs.com/pages/releaseview.action?pageId=922703518 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Simulador de Operação — https://tdn.totvs.com/pages/releaseview.action?pageId=877863294 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Simulador Comparativo — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Simulador+Comparativo (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Regra por NCM - Margem de Valor Agregado e Alíquota do Tributo — https://tdn.totvs.com/pages/releaseview.action?pageId=942052674 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Pacotes de Atualização - Fiscal — https://tdn.totvs.com/pages/releaseview.action?pageId=525823851 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Fiscal - Inovação 12.1.2510 - Outubro/2025 — https://tdn.totvs.com/pages/releaseview.action?pageId=887729364 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Protheus 12.1.2610 - Destaques do release - Backoffice — https://tdn.totvs.com/display/public/PROT/Protheus+12.1.2610+-+Destaques+do+release+-+Backoffice (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Release 12.1.2410 - Expedição em Outubro/2024 — https://tdn.totvs.com/pages/releaseview.action?pageId=836052340 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Dados Adicionais — https://tdn.totvs.com/display/PROT/CFGTRIB+-+Dados+Adicionais (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - CIDE (Contribuição de Intervenção no Domínio Econômico) — https://tdn.totvs.com/pages/releaseview.action?pageId=862600973 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, visao-geral, pre-requisitos, releases]
---

# Visão geral do Configurador de Tributos (FISA170)

## Resumo

O Configurador de Tributos é a rotina `FISA170` do módulo Livros Fiscais (SIGAFIS) em que o cálculo, a escrituração, a geração de títulos e guias e a apuração de tributos são parametrizados por regras, e não por campos fixos do TES. Ele se divide em dois grupos de cadastros: Regras Fiscais e Regras Financeiras. O pré-requisito declarado é o ambiente no release 12.1.22.10 ou superior, e vários recursos só existem a partir de expedições contínuas ou releases posteriores, listados abaixo.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Acesso

- Menu do SIGAFIS: Atualizações → Facilitadores → Configurador de Tributos, rotina `FISA170`. `[TDN]`
- A página do Simulador de Operação descreve o caminho como SIGAFIS → Facilitadores → "Gestor de Tributos". `[TDN]`

### Estrutura

- As rotinas são divididas em dois grupos: regras fiscais e regras financeiras. `[TDN]`
- As regras fiscais determinam, para documentos fiscais, quais tributos são calculados e como são demonstrados: base de cálculo, alíquota, escrituração e valor calculado. `[TDN]`
- A Regra de Cálculo - Documentos Fiscais é o cadastro que amarra a regra de base, a regra de alíquota e, opcionalmente, uma regra financeira; regras complementares tratam da influência de outros tributos no cálculo (por exemplo majoração) e da geração de guia. `[TDN]` Ver [[regra-de-calculo-documentos-fiscais]].
- A regra de cálculo define também os perfis (origem/destino, participante, operação e produto), que são o fator determinante para o enquadramento do cálculo no documento fiscal. `[TDN]` Ver [[perfis-tributarios]].
- Os Dados Adicionais do Configurador não afetam os cálculos feitos por ele. `[TDN]`

### Rotinas citadas na documentação

| Fonte | Função | Nota do cofre |
|---|---|---|
| `FISA170` | Configurador de Tributos (árvore de cadastros) `[TDN]` | [[fisa170]] |
| `FISA160` | Regra de Cálculo - Documentos Fiscais `[TDN]` | [[regra-de-calculo-documentos-fiscais]] |
| `FISA161` | Regra de Base de Cálculo `[TDN]` | [[regra-de-base-de-calculo]] |
| `FISA162` | Regra de Alíquota `[TDN]` | [[regra-de-aliquota]] |
| `FISA160A` | Regra de tabela progressiva `[TDN]` | [[regra-de-aliquota]] |
| `FISA160C` | Cadastro de dependentes / regra por dependentes `[TDN]` | [[regra-de-aliquota]] |
| `FISA160L` | Guia de Escrituração (regra de guia) `[TDN]` | [[guia-de-recolhimento]] |
| `FISA164` | Perfil de participante `[TDN]` | [[perfis-tributarios]] |
| `FISA166` | Perfil de produto `[TDN]` | [[perfis-tributarios]] |
| `FISA169` | Regra de apuração `[TDN]` | [[apuracao-de-tributos-genericos]] |
| `FISA173` | Apuração dos tributos genéricos `[TDN]` | [[apuracao-de-tributos-genericos]] |
| `FISA176` | Regra de Título da Apuração `[TDN]` | [[apuracao-de-tributos-genericos]] |
| `FISA178` | Cadastro de mensagem `[TDN]` | [[mensagens-vinculadas-a-regras]] |
| `FISA170A` | Simulador de operações `[TDN]` | [[simulador-e-diagnostico]] |
| `FISR160` | Relatório de tributos genéricos por documento fiscal `[TDN]` | [[rastreabilidade-e-conferencia]] |
| `FISR160A` | Conferência de escrituração `[TDN]` | [[rastreabilidade-e-conferencia]] |

### Pré-requisitos declarados

- Ambiente atualizado no release 12.1.22.10 ou superior. `[TDN]`
- O sistema não traz carga inicial das regras de cálculo: cada regra precisa ser cadastrada para o processo funcionar. `[TDN]` As cargas que existem estão em [[carga-inicial-facilitadores-e-importacoes]].

### Linha do tempo dos recursos citados

| Quando | Recurso |
|---|---|
| Expedição contínua de fevereiro/2023 | Campo CEST nas abas de MVA, Pauta e Majoração da Regra por NCM `[TDN]` |
| Expedição contínua de agosto/2024 | Aba "Alíquota do Tributo" na Regra por NCM `[TDN]` |
| Release 12.1.2410 (outubro/2024) | Objeto Smart View "Listagem de Conferência de Tributos" nas notas do release `[TDN]` |
| Expedição contínua de fevereiro/2025 | Simulador de Operações `[TDN]` |
| Expedição contínua de junho/2025 | Simulador Comparativo `[TDN]` |
| Pacote de 08/07/2025 (DSERFIS4-2243) | Adequação aos códigos de classificação tributária (cClassTrib/CST) de IBS, CBS e IS `[TDN]` |
| Release 12.1.2510 (outubro/2025) | Campo de status da regra (1 - Em teste, 2 - Aprovada); itens de inovação: códigos de classificação IBS/CBS/IS, tabela cClassTrib, dados adicionais, simulador de operações e tela de resultado, carga inicial de regras de IBS e CBS `[TDN]` |
| Pacote de 24/11/2025 (DSERFIS4-2969) | Cadastro do Indicador de Operação (IndOp) `[TDN]` |
| Pacote de 15/12/2025 | Nova opção no campo `CJ2_STOTNF`: soma no total sem somar em despesas acessórias `[TDN]` |
| Release 12.1.2610 (outubro/2026) | Crédito presumido de IBS e CBS, códigos de tributação da DeRE, facilitadores de perfil de produto e de participante, IndOp, Conciliador com os campos do Configurador `[TDN]` |

## O que pode, o que deve e o que não pode

- Deve: usar o Configurador quando um tributo precisa ser calculado, recolhido ou apurado por regra, como ICMS, IPI, ISS ou fundos estaduais. `[TDN]`
- Deve: considerar que, segundo a Trilha de conhecimento da Reforma Tributária, o Configurador concentra a gestão dos tributos e qualquer implementação de novo tributo a partir de 2025. `[TDN]`
- Pode: conviver com o cálculo legado do TES, com as restrições descritas em [[convivencia-com-tes-e-calculo-legado]]. `[TDN]`
- Não pode: esperar que as regras de cálculo venham prontas; não há carga inicial delas, salvo a carga específica de CBS/IBS. `[TDN]`

## Relação com a planilha modelo

- Cada linha da aba "Jornada Unificada" descreve um conjunto que o Protheus guarda como uma Regra de Cálculo - Documentos Fiscais mais os cadastros que ela amarra: tributo, regra de base, regra de alíquota, regra de escrituração, regra financeira e os quatro perfis. `[inferência]` — deduzido da descrição da regra de cálculo no TDN e dos nomes das colunas da planilha.
- A coluna STATUS tem correspondência provável com o campo de status da regra (`F2B_STATUS`: 1 - Em teste, 2 - Aprovada), existente a partir da 12.1.2510. `[inferência]` — o TDN documenta o campo, mas não a planilha. Ver [[aprovacao-de-regras]].

## A validar

- Parâmetro (SX6) ou procedimento que ativa o Configurador no ambiente: nenhum trecho do TDN o citou.
- Compatibilizador ou pacote de dicionário exigido para cada recurso da linha do tempo.
- Códigos de rotina dos perfis de origem/destino (`FISA163`) e de operação (`FISA165`) e da regra de escrituração (`FISA160J`): aparecem só em material de terceiros; não confirmados no TDN.
- "Regras de custo": um trecho do TDN diz que servem para definir como um tributo compõe o custo de entrada da nota, e a FAQ de descontinuação do TES cita uma aba "Estoque / Custos" no Configurador; a página que detalha o cadastro não foi localizada.
- Conteúdo da página "CFGTRIB - Dados Adicionais" além da frase de que não afetam o cálculo.

## Fontes

- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Configurador de Tributos (pageId 966223499) — https://tdn.totvs.com/pages/viewpage.action?pageId=966223499 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Configurador de Tributos - P12 — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos+-+P12 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cadastro de Regras de Cálculo no Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/releaseview.action?pageId=887731155 (acesso em 2026-12-17, via trechos de busca)
- TDN: Trilha de conhecimento - Reforma Tributária — https://tdn.totvs.com/pages/releaseview.action?pageId=922703518 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Simulador de Operação — https://tdn.totvs.com/pages/releaseview.action?pageId=877863294 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Simulador Comparativo — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Simulador+Comparativo (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Regra por NCM - Margem de Valor Agregado e Alíquota do Tributo — https://tdn.totvs.com/pages/releaseview.action?pageId=942052674 (acesso em 2026-12-17, via trechos de busca)
- TDN: Pacotes de Atualização - Fiscal — https://tdn.totvs.com/pages/releaseview.action?pageId=525823851 (acesso em 2026-12-17, via trechos de busca)
- TDN: Fiscal - Inovação 12.1.2510 - Outubro/2025 — https://tdn.totvs.com/pages/releaseview.action?pageId=887729364 (acesso em 2026-12-17, via trechos de busca)
- TDN: Protheus 12.1.2610 - Destaques do release - Backoffice — https://tdn.totvs.com/display/public/PROT/Protheus+12.1.2610+-+Destaques+do+release+-+Backoffice (acesso em 2026-12-17, via trechos de busca)
- TDN: Release 12.1.2410 - Expedição em Outubro/2024 — https://tdn.totvs.com/pages/releaseview.action?pageId=836052340 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Dados Adicionais — https://tdn.totvs.com/display/PROT/CFGTRIB+-+Dados+Adicionais (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - CIDE (Contribuição de Intervenção no Domínio Econômico) — https://tdn.totvs.com/pages/releaseview.action?pageId=862600973 (acesso em 2026-12-17, via trechos de busca)

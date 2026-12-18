---
titulo: Carga inicial, facilitadores e importações em massa
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cadastro de Perfis do Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/viewpage.action?pageId=825324831 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Guia para adequações à Reforma Tributária - Escritórios de Advocacia — https://tdn.totvs.com/pages/releaseview.action?pageId=928942962 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo de Pis e Cofins Importação com exclusão do ISS na Base de Cálculo — https://tdn.totvs.com/pages/releaseview.action?pageId=759927819 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Adequação do Configurador de Tributos aos Códigos de Classificação Tributária do IBS, CBS e IS — https://tdn.totvs.com/pages/releaseview.action?pageId=962623217 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Indicadores da Operação (IndOp) — https://tdn.totvs.com/pages/releaseview.action?pageId=1016684365 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Fiscal - Inovação 12.1.2510 - Outubro/2025 — https://tdn.totvs.com/pages/releaseview.action?pageId=887729364 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Protheus 12.1.2610 - Destaques do release - Backoffice — https://tdn.totvs.com/display/public/PROT/Protheus+12.1.2610+-+Destaques+do+release+-+Backoffice (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CLASSTRIB - Classificação Tributária by Systax — https://tdn.totvs.com/pages/releaseview.action?pageId=727362166 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CLASSTRIB - Como enviar um cenário na Classificação Tributária by Systax? — https://tdn.totvs.com/pages/releaseview.action?pageId=865008299 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: MATA920 - Documentos Fiscais de Saída — https://tdn.totvs.com/pages/releaseview.action?pageId=702352726 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, carga-inicial, facilitadores, importacao, systax]
---

# Carga inicial, facilitadores e importações em massa

## Resumo

O Configurador não vem com regras de cálculo prontas, mas tem algumas cargas e facilitadores: carga de tributos legados no cadastro de tributo, perfis padrão no primeiro acesso, carga das regras de CBS/IBS, importação das tabelas de cClassTrib e de IndOp, facilitador de produtos no perfil de produto e, pela Classificação Tributária by Systax, recebimento de regras prontas por cenário. Não foi encontrada documentação de importação em massa de regras por planilha ou arquivo.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Cargas automáticas

| Carga | O que faz | Observação |
|---|---|---|
| Cadastro de tributo | Vem com carga inicial dos tributos calculados pelo legado `[TDN]` | |
| Perfis de origem/destino | No primeiro acesso ao `FISA170`, cria perfis de operações internas, de todas as UFs e de entradas e saídas interestaduais, conforme o `MV_ESTADO` da filial `[TDN]` | Outra página (12.1.22.10) diz que não há carga inicial de perfis `[TDN]` |
| Perfis de operação | No primeiro acesso, carrega os CFOPs conhecidos pelo Protheus `[TDN]` | |
| Regras de cálculo | Não há carga inicial; cada regra é cadastrada `[TDN]` | Exceção: CBS/IBS |

### Carga das regras de CBS/IBS

- Caminho: Regra de Cálculo - Documentos Fiscais → Outras Ações → Carga Regras de Cálculo CBS/IBS. `[TDN]`
- A carga é executada exclusivamente para a filial logada. `[TDN]`
- Os cadastros gerados têm vigência inicial (`F2B_VIGINI`) de 01/01/2026. `[TDN]`
- As regras são criadas com Status (`F2B_STATUS`) 1 - Em Teste. `[TDN]`
- Reexecutar a carga apenas inclui novo registro de regra de cálculo com outro código (`F2B_REGRA`), no próximo sequencial. `[TDN]`
- A carga cobre CBS federal e IBS estadual, com base de cálculo descrita como "CBS FED/IBS EST". `[TDN]`
- O item "Criação de Carga Inicial de Regras de IBS e CBS" consta das inovações fiscais da 12.1.2510. `[TDN]`

### Importação de tabelas da Reforma

- Tabela cClassTrib/CST de IBS e CBS: há rotina de importação, e a tabela precisa estar carregada pelo menu Cadastros antes do uso nas regras. `[TDN]` Ver [[cclasstrib-e-cst-ibs-cbs]].
- Tabela de Indicadores de Operação (IndOp): há rotina de importação, com gravação na tabela `CI1`. `[TDN]` Ver [[indicador-de-operacao-indop]].
- A 12.1.2510 lista uma carga de dados adicionais do Configurador ligada a perfis de operação. `[TDN]`

### Facilitadores

- Perfil de produto: facilitador para incluir ou retirar códigos de produto (`SB1`), em "Outras Ações" na tela inicial do perfil. `[TDN]`
- A 12.1.2610 traz dois facilitadores novos, um de perfil de produto e outro de perfil de participante. `[TDN]`

### Classificação Tributária by Systax

- Fluxo: com os perfis de produto e de participante cadastrados no Configurador, cria-se o cenário na Classificação Tributária by Systax; as regras retornadas aparecem no Monitor de Regras. `[TDN]`
- No Monitor de Regras é possível consultar as regras recebidas, aprová-las ou rejeitá-las manualmente, importá-las e visualizá-las. `[TDN]`
- A aprovação pode ser manual, regra a regra, ou automática, com as regras integradas assim que aparecem no monitor. `[TDN]`
- Depois de aprovada, a regra é integrada ao Configurador e aparece no cadastro Regra de Cálculo - Documento Fiscal. `[TDN]`
- Regra aprovada indevidamente e ainda não usada em documento fiscal pode ser estornada: o cadastro no Configurador é excluído e a regra volta a pendente. `[TDN]`
- A ferramenta não atende operações de serviço, importação e exportação. `[TDN]`

### Integração por rotina automática

- Documentos de saída integrados por `MATA920` (`MSExecAuto`) gravam os novos tributos em `F2D` e `CJ3` quando os operandos de integração estão configurados. `[TDN]` Ver [[operandos-de-integracao]].

## O que pode, o que deve e o que não pode

- Deve: executar a carga de CBS/IBS em cada filial que precisa das regras. `[TDN]`
- Deve: aprovar as regras carregadas, pois nascem com status Em Teste. `[TDN]` Ver [[aprovacao-de-regras]].
- Deve: importar a tabela cClassTrib antes de classificar regras de escrituração de IBS/CBS. `[TDN]`
- Pode: ajustar os perfis de origem/destino criados no primeiro acesso. `[TDN]`
- Não pode: reexecutar a carga de CBS/IBS esperando atualização das regras existentes; ela cria novas. `[TDN]`
- Não pode: usar a Classificação Tributária by Systax para serviço, importação ou exportação. `[TDN]`

## Relação com a planilha modelo

- Não há, nos trechos lidos, importador oficial que leia uma planilha no formato "Jornada Unificada" ou "Regras por NCM". A carga do que a ferramenta preencher terá de ser feita por digitação, por rotina própria ou por outro caminho a confirmar. `[inferência]` — ausência de documentação localizada, não negação do TDN.
- Ao gerar a planilha para um ambiente que já rodou a carga de CBS/IBS, a ferramenta deve considerar que podem existir regras em teste com vigência a partir de 01/01/2026. `[inferência]` — deduzido do comportamento da carga.

## A validar

- Existência de importação em massa (CSV, planilha, API REST, MVC por rotina automática) para regras de cálculo, perfis e Regra por NCM. Há apenas uma pergunta em fórum sobre importar regra por NCM.
- Se as rotinas do Configurador (`FISA160`, `FISA161`, `FISA162`, perfis) aceitam `FWMVCRotAuto`, o que viabilizaria carga automatizada.
- Conteúdo exato da carga de perfis no primeiro acesso e se ocorre na 12.1.2510.
- Quais tributos e alíquotas a carga de CBS/IBS cria e se há versão da carga voltada a 2027.
- Layout e origem dos arquivos de importação de cClassTrib e IndOp.
- Requisitos de licenciamento e de ambiente da Classificação Tributária by Systax.

## Fontes

- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cadastro de Perfis do Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/viewpage.action?pageId=825324831 (acesso em 2026-12-17, via trechos de busca)
- TDN: Guia para adequações à Reforma Tributária - Escritórios de Advocacia — https://tdn.totvs.com/pages/releaseview.action?pageId=928942962 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo de Pis e Cofins Importação com exclusão do ISS na Base de Cálculo — https://tdn.totvs.com/pages/releaseview.action?pageId=759927819 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Adequação do Configurador de Tributos aos Códigos de Classificação Tributária do IBS, CBS e IS — https://tdn.totvs.com/pages/releaseview.action?pageId=962623217 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Indicadores da Operação (IndOp) — https://tdn.totvs.com/pages/releaseview.action?pageId=1016684365 (acesso em 2026-12-17, via trechos de busca)
- TDN: Fiscal - Inovação 12.1.2510 - Outubro/2025 — https://tdn.totvs.com/pages/releaseview.action?pageId=887729364 (acesso em 2026-12-17, via trechos de busca)
- TDN: Protheus 12.1.2610 - Destaques do release - Backoffice — https://tdn.totvs.com/display/public/PROT/Protheus+12.1.2610+-+Destaques+do+release+-+Backoffice (acesso em 2026-12-17, via trechos de busca)
- TDN: CLASSTRIB - Classificação Tributária by Systax — https://tdn.totvs.com/pages/releaseview.action?pageId=727362166 (acesso em 2026-12-17, via trechos de busca)
- TDN: CLASSTRIB - Como enviar um cenário na Classificação Tributária by Systax? — https://tdn.totvs.com/pages/releaseview.action?pageId=865008299 (acesso em 2026-12-17, via trechos de busca)
- TDN: MATA920 - Documentos Fiscais de Saída — https://tdn.totvs.com/pages/releaseview.action?pageId=702352726 (acesso em 2026-12-17, via trechos de busca)

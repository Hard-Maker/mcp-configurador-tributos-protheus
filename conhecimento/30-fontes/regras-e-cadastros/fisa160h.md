---
titulo: FISA160H — Histórico de alterações das regras
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160H.prw :: MenuDef (linha ~24)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160H.prw :: FSA160HHist (linha ~42)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160H.prw :: FSA16XHist (linha ~113)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FSA160Hist (linha ~2151)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: FSA160JHist (linha ~1268)"
tags: [configurador-tributos, fisa160h, historico, versao]
---

# FISA160H — Histórico de alterações das regras

## Para que serve

- Monta a tela comum de histórico de alterações das regras que têm controle de versão. É só de consulta. `[código]`
- Atende cinco tabelas: `F2B` (regra tributária), `F27` (base), `F28` (alíquota), `CIV` (dependentes) e `CJ2` (escrituração). `[código]`

## Como acessar

- Não aparece na árvore do [[fisa170]]. É aberta pela opção "Histórico de Alterações" do menu de [[fisa160]], [[fisa161]], [[fisa162]], [[fisa160c]] e [[fisa160j]]. `[código]`
- Cada rotina chama `FSA16XHist` informando a tabela, um filtro pelo código da regra posicionada, um título e as colunas extras. `[código]`

## Tabelas e campos

- Não grava nada. Lê os campos de controle de versão `*_ALTERA`, `*_DTALT` e `*_HRALT` da tabela informada. `[código]`
- As rotinas chamadoras acrescentam três colunas ao browse: status (alterado ou não alterado), data da alteração e horário da alteração. `[código]`

## Regras e validações

- O browse lista todas as versões do código posicionado, ativas e históricas, porque o filtro é só por filial e código. `[código]`
- O menu tem apenas "Visualizar". Ao visualizar, a tela da rotina de origem é aberta em modo de consulta, com o título "Regra Ativa" para a versão ativa ou "Regra Não Ativa", com a data e a hora da alteração, para versão histórica. `[código]`
- A tabela consultada é escolhida pela variável `c170AlsHist`, preenchida pela rotina chamadora antes de abrir o histórico e limpa ao sair. `[código]`

## Pontos de atenção

- Só existe histórico para o que a rotina de origem versiona. Regra tributária alterada antes de ser usada em documento é sobrescrita e não aparece aqui (ver [[vigencia-historico-e-bloqueios]]). `[código]`
- Excluir uma regra tributária ou uma regra de escrituração apaga também o histórico exibido por esta tela. `[código]`
- O histórico não permite restaurar uma versão antiga. `[código]`

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160H.prw :: MenuDef (linha ~24)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160H.prw :: FSA160HHist (linha ~42)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160H.prw :: FSA16XHist (linha ~113)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FSA160Hist (linha ~2151)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: FSA160JHist (linha ~1268)

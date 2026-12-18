---
titulo: Regra por NCM — MVA, pauta, majoração e alíquota do tributo
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "TDN: CFGTRIB - Regra por NCM - Margem de Valor Agregado e Alíquota do Tributo — https://tdn.totvs.com/pages/releaseview.action?pageId=942052674 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cadastro de Regras de Cálculo no Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/releaseview.action?pageId=887731155 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Perguntas e Respostas - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Perguntas+e+Respostas+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: MATA920 - Documentos Fiscais de Saída — https://tdn.totvs.com/pages/releaseview.action?pageId=702352726 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Pacotes de Atualização - Fiscal — https://tdn.totvs.com/pages/releaseview.action?pageId=525823851 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo de ICMS ST — https://tdn.totvs.com.br/pages/releaseview.action?pageId=754953443 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, ncm, mva, pauta, majoracao, aliquota]
---

# Regra por NCM — MVA, pauta, majoração e alíquota do tributo

## Resumo

A Regra por NCM é o cadastro do Configurador que guarda, por NCM e tributo, os índices que variam por produto e por UF: MVA, pauta, majoração e, desde agosto de 2024, a alíquota do tributo. Esses valores não entram sozinhos no cálculo: são lidos pelas fórmulas das regras de base e de alíquota por meio de índices como `I:MVA` e `I:ALIQ_NCM`. É a contraparte, no ERP, da aba "Regras por NCM" da planilha.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Acesso e finalidade

- Caminho: Configurador de Tributos (`FISA170`) → Regras Fiscais → Cadastros → Regras por NCM. `[TDN]`
- Serve para tributos que exigem MVA, pauta, majoração ou alíquota diferenciada por UF de origem ou de destino. `[TDN]`
- No cadastro é possível especificar MVA, pautas e alíquotas para majoração, indicando cada combinação de NCM, Tributo e CEST. `[TDN]`

### Enquadramento

- Ao calcular, o sistema busca a regra considerando NCM, Tributo, UF de origem/destino, período de vigência e unidade de medida. `[TDN]`

### Abas e campos citados

| Aba | Campos citados |
|---|---|
| MVA | Data de início e de fim da vigência do MVA, CEST, índice auxiliar do MVA `[TDN]` |
| Pauta | Unidade de medida do produto usada no cálculo da pauta, valor da pauta, CEST `[TDN]` |
| Majoração | Percentual de majoração, índice auxiliar da majoração, CEST `[TDN]` |
| Alíquota do Tributo | Alíquota por regra de NCM `[TDN]` |

- UF origem e UF destino também estão entre os campos do cadastro; os trechos não dizem se ficam no cabeçalho ou em cada aba. `[TDN]`
- O campo CEST nas abas de MVA, Pauta e Majoração existe desde a expedição contínua de fevereiro/2023 e permite dois MVAs diferentes para o mesmo NCM, um por CEST. `[TDN]`
- A aba "Alíquota do Tributo" existe desde a expedição contínua de agosto/2024. `[TDN]`
- Os nomes "índice auxiliar do MVA" e "índice auxiliar da majoração" vêm da documentação de integração (`MATA920`), não da tela. `[TDN]`

### Uso nas fórmulas

- `I:MVA`: usado na regra de base para compor a base do ICMS-ST (valor da mercadoria multiplicado pelo percentual de MVA). `[TDN]`
- `I:ALIQ_NCM`: usado na fórmula manual da regra de alíquota quando a alíquota vem da Regra por NCM. `[TDN]`
- O percentual de majoração e o MVA do cadastro podem ser usados como índices de cálculo na base. `[TDN]`
- Ver [[regra-de-base-de-calculo]], [[regra-de-aliquota]] e [[formulas-e-operandos]].

### Exemplos da documentação

- Um único NCM com MVA de 35% para origem 0 e MVA de 45% para origem 1: a origem do produto distingue MVAs do mesmo NCM. `[TDN]`
- Regra por NCM com alíquota vinculada à URF, usando a regra de alíquota e o índice do NCM. `[TDN]`

### Pacotes relacionados

- O parâmetro `MV_MVAF` foi criado em 2024. `[TDN]`
- Um pacote de 2026 corrige a Regra por NCM com MVA original em vez de ajustado. `[TDN]`

## O que pode, o que deve e o que não pode

- Deve: cadastrar a Regra por NCM antes de usar `I:MVA` ou `I:ALIQ_NCM` em uma fórmula; o índice precisa de uma regra de NCM atrelada. `[TDN]`
- Deve: para NCM com várias pautas ou MVAs, criar uma regra de NCM por tributo e por produto, conforme a página de Perguntas e Respostas. `[TDN]`
- Pode: diferenciar MVA por CEST dentro do mesmo NCM. `[TDN]`
- Não pode: ter mais de uma regra para o mesmo NCM; o trecho lido diz que cada NCM só pode ter uma regra. `[TDN]` A variação por UF, vigência, CEST e origem se faria então dentro da regra. `[inferência]` — deduzido da restrição somada aos campos de UF, vigência e CEST do cadastro.

## Relação com a planilha modelo

| Coluna (aba "Regras por NCM") | Campo ou conceito no ERP |
|---|---|
| NCM | NCM da regra `[TDN]` |
| TRIBUTO | Tributo da regra (código do Cadastro de Tributo) `[TDN]` |
| ALIQUOTA | Aba "Alíquota do Tributo", lida por `I:ALIQ_NCM` `[TDN]` |
| MVA | Aba MVA, lida por `I:MVA` `[TDN]` |
| PAUTA | Aba Pauta: valor da pauta e unidade de medida `[TDN]` |
| MAJORACAO | Aba Majoração: percentual de majoração `[TDN]` |
| UF_ORIGEM, UF_DESTINO | UF origem e UF destino do cadastro `[TDN]` |
| ORIG_PROD | Origem do produto (exemplo com origem 0 e 1) `[TDN]` |
| TIPO_MOV, SITUAÇÃO, DESCRIÇÃO | Sem correspondência identificada nos trechos lidos; ver A validar |

- A coluna ALIQUOTA = "REGRA NCM" da "Jornada Unificada" aponta para este cadastro. `[inferência]` — deduzido do uso de `I:ALIQ_NCM` descrito no TDN.

## A validar

- Tabelas e nomes técnicos dos campos da Regra por NCM (cabeçalho e cada aba).
- Se a restrição "uma regra por NCM" é por NCM ou por NCM + tributo: o trecho diz "cada NCM só pode ter uma regra", mas a página de Perguntas e Respostas orienta "uma regra de NCM por tributo e por produto".
- Campo de origem do produto: nome, valores aceitos e uso de asterisco como curinga (o curinga aparece só em material de terceiros).
- Correspondência das colunas TIPO_MOV e SITUAÇÃO da planilha.
- Operandos para pauta e majoração (os nomes `I:PAUTA` e `I:MAJORACAO` não apareceram em nenhum trecho).
- Função do parâmetro `MV_MVAF`.
- Existência de importação em massa da Regra por NCM: há apenas uma pergunta em fórum, sem documentação oficial localizada.

## Fontes

- TDN: CFGTRIB - Regra por NCM - Margem de Valor Agregado e Alíquota do Tributo — https://tdn.totvs.com/pages/releaseview.action?pageId=942052674 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cadastro de Regras de Cálculo no Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/releaseview.action?pageId=887731155 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Perguntas e Respostas - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Perguntas+e+Respostas+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: MATA920 - Documentos Fiscais de Saída — https://tdn.totvs.com/pages/releaseview.action?pageId=702352726 (acesso em 2026-12-17, via trechos de busca)
- TDN: Pacotes de Atualização - Fiscal — https://tdn.totvs.com/pages/releaseview.action?pageId=525823851 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo de ICMS ST — https://tdn.totvs.com.br/pages/releaseview.action?pageId=754953443 (acesso em 2026-12-17, via trechos de busca)

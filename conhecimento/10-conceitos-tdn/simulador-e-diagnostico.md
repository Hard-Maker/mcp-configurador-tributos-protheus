---
titulo: Simulador de tributos e diagnóstico de enquadramento
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "TDN: CFGTRIB - Simulador de Operação — https://tdn.totvs.com/pages/releaseview.action?pageId=877863294 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: DT - Simulador de Operações no Configurador de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=887729495 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Simulador Comparativo — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Simulador+Comparativo (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: DT Tela de resultado consolidado Simulador — https://tdn.totvs.com/display/public/PROT/DT+Tela+de+resultado+consolidado+Simulador (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Fiscal - Inovação 12.1.2510 - Outubro/2025 — https://tdn.totvs.com/pages/releaseview.action?pageId=887729364 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Pacotes de Atualização - Fiscal — https://tdn.totvs.com/pages/releaseview.action?pageId=525823851 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, simulador, diagnostico, homologacao]
---

# Simulador de tributos e diagnóstico de enquadramento

## Resumo

O Configurador tem dois simuladores. O Simulador de Operações calcula os tributos de uma operação hipotética de entrada ou saída, digitada pelo usuário, usando os perfis e as regras cadastrados. O Simulador Comparativo parte de uma operação já registrada no sistema e mostra, lado a lado, os tributos da nota de origem e os que o Configurador calcularia. Ambos oferecem o Diagnóstico, que explica por que uma regra não enquadrou. São a ferramenta natural para homologar o que foi parametrizado a partir da planilha.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Simulador de Operações

- Simula o cálculo de tributos em operações de entrada e de saída, para prever o impacto dos impostos em cada operação e apontar inconsistências tributárias. `[TDN]`
- Disponível a partir da expedição contínua de fevereiro/2025; a documentação técnica cita as versões 12.1.2410 e 12.1.2510, o módulo SIGAFIS e o fonte `FISA170A.prw`. `[TDN]`
- Acesso descrito como SIGAFIS → Facilitadores → Gestor de Tributos. `[TDN]`
- Passo a passo:
  1. Na tela inicial, selecionar Filial, tipo de movimento e data da operação. `[TDN]`
  2. Simular um pedido de venda ou documento de entrada usando perfil de cliente e produto já cadastrados no Configurador. `[TDN]`
  3. Na tela da operação, conferir a origem, preenchida automaticamente e editável; o frete não aceita valor negativo. `[TDN]`
  4. Em "Itens da Operação", escolher o item a verificar. `[TDN]`
- Com o parâmetro `MV_INITES` em Falso, o simulador cria um TES fictício para simular ICMS e IPI, sem considerar os impostos do legado. `[TDN]`
- O simulador não calcula com os tributos do legado, de modo que os resultados podem divergir onde houver tributo legado envolvido. `[TDN]`

### Simulador Comparativo

- Em vez de digitação, o usuário seleciona uma operação já registrada no sistema e a simulação parte dos dados dela. `[TDN]`
- Disponível a partir da expedição contínua de junho/2025. `[TDN]`
- Acesso: menu Simulador → opção "Comparativo". `[TDN]`
- Se o ambiente tem o mecanismo de aprovação de regras, aparece a opção "Regras em teste", para o usuário decidir se as regras em fase de teste entram na simulação. `[TDN]`
- Ao clicar em "Calcular", abre-se a tela "Resultado Consolidado", com seções para os tributos da nota de origem e para os tributos do Configurador que se enquadram na simulação; há também a tela "Resultado Detalhado". `[TDN]`

### Diagnóstico

- A ferramenta valida as regras de cálculo cadastradas e faz o diagnóstico do enquadramento dos perfis. `[TDN]`
- Uso: clicar em Diagnóstico, selecionar o tributo a avaliar e clicar em Diagnosticar; o sistema mostra os motivos de não enquadramento. `[TDN]`
- O simulador avisa quando não há ajuste configurado na regra de ajuste de lançamento. `[TDN]`
- Pacotes posteriores registram correções na carga de IBS/CBS e em tributos duplicados na central de diagnóstico do simulador. `[TDN]`

## O que pode, o que deve e o que não pode

- Deve: ter perfis e regras de cálculo já cadastrados antes de simular. `[TDN]`
- Pode: incluir ou não as regras em teste na simulação comparativa. `[TDN]`
- Pode: editar a origem preenchida automaticamente. `[TDN]`
- Não pode: informar frete negativo. `[TDN]`
- Não pode: tomar o resultado do Simulador de Operações como espelho do documento real quando parte dos tributos está no legado. `[TDN]`

## Relação com a planilha modelo

- O Simulador Comparativo reproduz no ERP o mesmo raciocínio da ferramenta: partir de um documento real (no caso dela, o XML) e comparar com o que as regras calculam. Serve de critério de aceite para cada linha da "Jornada Unificada". `[inferência]` — deduzido da descrição do comparativo.
- Linhas com STATUS de teste podem ser validadas com a opção "Regras em teste" antes da aprovação. `[inferência]` — deduzido da opção do comparativo e do campo de status.

## A validar

- Pré-requisitos e limitações formais dos simuladores (os trechos não os trouxeram).
- Se o Simulador Comparativo também ignora tributos do legado, como o de Operações.
- Lista de motivos que o Diagnóstico apresenta e se ele cobre os quatro perfis, a vigência e o status da regra.
- Se o resultado pode ser exportado.
- Conteúdo da página "DT Tela de resultado consolidado Simulador".

## Fontes

- TDN: CFGTRIB - Simulador de Operação — https://tdn.totvs.com/pages/releaseview.action?pageId=877863294 (acesso em 2026-12-17, via trechos de busca)
- TDN: DT - Simulador de Operações no Configurador de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=887729495 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Simulador Comparativo — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Simulador+Comparativo (acesso em 2026-12-17, via trechos de busca)
- TDN: DT Tela de resultado consolidado Simulador — https://tdn.totvs.com/display/public/PROT/DT+Tela+de+resultado+consolidado+Simulador (acesso em 2026-12-17, via trechos de busca)
- TDN: Fiscal - Inovação 12.1.2510 - Outubro/2025 — https://tdn.totvs.com/pages/releaseview.action?pageId=887729364 (acesso em 2026-12-17, via trechos de busca)
- TDN: Pacotes de Atualização - Fiscal — https://tdn.totvs.com/pages/releaseview.action?pageId=525823851 (acesso em 2026-12-17, via trechos de busca)

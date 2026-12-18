---
titulo: Status e aprovação de regras tributárias
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: VALIDACAO (linha ~1004)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: F2BEditStatus (linha ~3064)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: ValidateStatus (linha ~3090)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: AtuF2BStatus (linha ~3124)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: approvalProcessing (linha ~3183)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: chainedRules (linha ~3220)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: makeApproval (linha ~3363)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: approvRule (linha ~3443)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FSA160Apro (linha ~3499)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: apprPreview (linha ~3564)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FSA160DFil (linha ~3598)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FSA160Filt (linha ~3626)"
tags: [configurador-tributos, status, aprovacao, regra-em-teste, f2b]
---

# Status e aprovação de regras tributárias

## Resumo

A regra tributária tem um status em `F2B_STATUS`: `1` para regra em teste e `2` para regra aprovada. O status só existe em ambientes que têm esse campo; regra com o campo vazio é tratada como aprovada. A passagem de teste para aprovada é de mão única na tela e arrasta junto as regras em teste das quais a fórmula depende. Regra aprovada não pode depender de regra em teste. No cálculo, a consulta de enquadramento descarta regras com `F2B_STATUS = '1'`, salvo quando a chamada pede regras em teste (`NF_F2B_TESTE`, parâmetro 37 de `MaFisIni`), o que, nos fontes de `Livros Fiscais`, só o simulador faz: rota de cálculo com `regrateste = T` e reprocessamento `MATA930` disparado pela comparação com nota. `[código]` — `Livros Fiscais/CONFXFIS.prw :: QryTribGen`; ver [[enquadramento-de-regras]].

## Como funciona

### Valores do status

| `F2B_STATUS` | Significado | Legenda no [[fisa170]] |
|--------------|-------------|------------------------|
| `1` | Regra em teste | Regra em teste `[código]` |
| `2` | Regra aprovada (em produção) | Regra aprovada `[código]` |
| vazio | Tratada como aprovada | Regra aprovada `[código]` |

A cada entrada no [[fisa170]], regras com o status vazio são gravadas como `2`. `[código]`

### Edição do campo

- Na inclusão, o status pode ser escolhido livremente. `[código]`
- Na alteração, o campo fica bloqueado quando a regra já está gravada como `2`: uma regra aprovada não volta para teste pela tela. `[código]`

### Aprovação

Há dois caminhos para aprovar: `[código]`

1. Alterar a regra e mudar o status para `2`.
2. Usar a opção "Aprovação de regras" do menu de [[fisa160]], com a regra posicionada. Se a regra já está aprovada, a rotina apenas avisa: "A regra selecionada já está aprovada.".

Nos dois casos a validação final faz o mesmo tratamento: `[código]`

- Percorre as fórmulas da regra (tributado, isento e outros) e, de forma encadeada, as fórmulas das regras que elas citam, procurando regras em teste.
- Se encontra, pergunta se todas devem ser aprovadas em conjunto. Aceitando, todas passam a `2`. Recusando, o status da regra volta para `1` e a aprovação não ocorre.
- Em execução sem tela, as regras dependentes são aprovadas automaticamente, sem pergunta.
- A aprovação das dependentes é gravada por filial e código da regra: todos os registros daquele código que estejam em teste passam a `2`, em qualquer vigência ou versão.

### Regra aprovada e operandos em teste

- Ao alterar uma regra que já está aprovada, se a fórmula passa a citar regra em teste, a gravação é bloqueada: "Regras de cálculo em produção não podem receber operandos que contenha em sua composição outras regras em fase de teste.". `[código]`
- Operandos que começam por `T:` ou `ORI:T:` (referência por ID de tributo) ficam fora dessa verificação. `[código]`

### Efeito no construtor de fórmulas

- O filtro de operandos tem a opção `05` (Regras de Tributo), que lista só regras aprovadas, e a opção `Z1` (Regras em teste), que lista só regras em teste. `[código]`
- Quando a regra em edição está aprovada, a opção `Z1` é retirada da lista. `[código]`
- Ver [[fisa160f3]] para a consulta de operandos.

## O que pode, o que deve e o que não pode

- **Pode:** incluir a regra já como aprovada, desde que a fórmula não dependa de regra em teste ou que se aceite aprovar as dependentes. `[código]`
- **Pode:** montar um conjunto de regras em teste que dependem umas das outras e aprovar todas de uma vez pela regra final. `[código]`
- **Deve:** aprovar as regras de que a fórmula depende junto com a regra principal. `[código]`
- **Não pode:** devolver para teste, pela tela, uma regra já aprovada. `[código]`
- **Não pode:** incluir operando de regra em teste na fórmula de regra aprovada. `[código]`

## Relação com a planilha modelo

| Coluna da planilha | Campo | Valores aceitos |
|--------------------|-------|-----------------|
| STATUS | `F2B_STATUS` | `1` (em teste) ou `2` (aprovada) `[inferência]` — pelo nome da coluna; pode ser o status do mapeamento na planilha e não o do ERP |

Para carga em lote, a ordem importa: regras citadas em fórmulas de outras precisam existir e estar aprovadas antes, ou todo o conjunto entra em teste e é aprovado no fim. `[inferência]` — deduzido do bloqueio de operando em teste e da aprovação encadeada.

## A validar

- O filtro de status foi conferido só na consulta de enquadramento (`QryTribGen`). A lista de regras com retenção financeira montada em `CONFXFIS.prw :: FisRetTG` não filtra `F2B_STATUS`; confirmar em base de teste se regra em teste com regra financeira aparece em algum caminho de retenção.
- A FAQ da TOTVS diz que a aprovação não tem volta; no fonte o bloqueio é da tela (campo travado na alteração). Não foi verificado se rotina automática ou gravação direta consegue devolver a regra para teste.
- Divergência com a FAQ: um dos artigos da Central (56892136462483) traz os códigos invertidos ("1 - Aprovado; 2 - Em Teste"). No fonte, `1` é teste e `2` é aprovada (legenda de `FISA170.PRW` e validações de `FISA160.PRW`); vale o código.
- Divergência de release: o TDN cita o campo a partir da 12.1.2510 e a FAQ a partir da 12.1.2310; o motor testa a existência de `F2B_STATUS` a partir da 12.1.2410 (`CONFXFIS.prw`, variável `lF2BStatus`). Confirmar no dicionário do ambiente.
- Se existe controle de permissão por usuário para aprovar regras.
- Se a aprovação gera nova versão da regra (a mudança de status passa pela gravação normal da regra).
- Conteúdo exato da coluna STATUS da planilha.

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: VALIDACAO (linha ~1004)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: F2BEditStatus (linha ~3064)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: ValidateStatus (linha ~3090)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: AtuF2BStatus (linha ~3124)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: approvalProcessing (linha ~3183)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: chainedRules (linha ~3220)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: extractRules (linha ~3250)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: makeApproval (linha ~3363)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: approvRule (linha ~3443)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FSA160Apro (linha ~3499)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: getTestTax (linha ~3534)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: apprPreview (linha ~3564)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FSA160DFil (linha ~3598)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FSA160Filt (linha ~3626)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: ValidIdtrib (linha ~4156)

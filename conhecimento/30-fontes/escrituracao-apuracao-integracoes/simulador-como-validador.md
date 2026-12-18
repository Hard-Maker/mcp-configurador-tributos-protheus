---
titulo: Simulador como validador de regras (inclusive de fora do ERP)
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.calculation.simulator.controller.tlpp :: SimulatorCalculate:calculate (linha ~61)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.calculation.service.tlpp :: TaxCalculationService:checkDependencies (linha ~77)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.simulator.diagnose.service.tlpp :: DiagnoseService:runDiagnosisEngine (linha ~93)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.operation.simulator.controller.tlpp :: dataToCompare (linha ~93)"
tags: [configurador-tributos, simulador, validacao, rest, mcp]
---

# Simulador como validador de regras

## Resumo

O simulador serve para validar uma regra do Configurador antes de liberá-la, e as suas rotas REST podem ser chamadas por qualquer cliente HTTP, não só pela tela. `[código]` — as rotas são declaradas por anotação e respondem JSON. Mas ele valida apenas regras **já gravadas no ambiente**: a requisição não carrega definição de regra, só códigos de cadastro. `[código]` E devolve só parte do que a planilha registra (regra, base, alíquota, valor, CST, colunas do livro e códigos de ajuste); cClassTrib, indicador de operação, regra de apuração e código da escrituração ficam de fora. `[código]`

## Como funciona

**O ciclo de validação que o ERP oferece.**

1. Cadastrar a regra de cálculo com status "Em teste" (`F2B_STATUS = 1`). `[código]` Nesse estado ela não entra no enquadramento dos documentos reais: a consulta de regras descarta `F2B_STATUS = '1'` quando a chamada não pede regras em teste. `[código]` — `Livros Fiscais/CONFXFIS.prw :: QryTribGen`; ver [[enquadramento-de-regras]].
2. Chamar o cálculo com `regrateste = T`: o simulador pede ao motor que considere também as regras em teste. `[código]`
3. Comparar `tributos_por_item` com o esperado. A resposta marca cada regra com `status` "Em teste" ou "Aprovada". `[código]`
4. Se a regra esperada não aparece, chamar o diagnóstico com o código dela para saber qual perfil ou condição barrou ([[simulador-diagnostico]]). `[código]`
5. Para conferir contra uma nota já escriturada, usar a comparação com nota, que recalcula em memória e põe lado a lado o simulado e o livro. `[código]`

**O que cada rota valida.**

| Rota | Valida | Não valida |
|---|---|---|
| `calculate` | Enquadramento real (o motor roda), base, alíquota, valor, CST, distribuição no livro (tributado, isento, outros, não tributado, diferido, majorado), lançamentos de ajuste `[código]` | cClassTrib, indicador de operação, regra de apuração, título e guia `[código]` |
| `diagnose` | Sete condições de enquadramento de uma regra `[código]` | Cálculo; outras condições do motor `[inferência]` — ver [[simulador-diagnostico]] |
| `operation/data-compare` | Diferença entre o Configurador e o que foi escriturado numa nota real `[código]` | IBS, CBS e IS do lado da nota (não há leitura do livro para eles) `[código]` |

**Do que a chamada externa depende.**

| Dependência | Situação |
|---|---|
| Regra gravada no ambiente | Obrigatória. Não há rota do simulador para criar ou alterar regra. `[código]` |
| Cadastros da operação | Participante, produto e, se usada, TES precisam existir na filial informada; a requisição envia códigos. `[código]` |
| CFOP | Informado na requisição e imposto ao item, mesmo com TES. `[código]` |
| Classe `TCIProcessing` no repositório | Verificada antes do cálculo; sem ela, erro 500. `[código]` |
| Filial | `cabecalho.filial` vira a filial corrente durante o cálculo e é restaurada depois. `[código]` |
| Servidor REST do Protheus ativo e credenciais | Necessário, mas fora dos fontes do simulador. `[inferência]` — as rotas usam o objeto de requisição do servidor REST e não tratam autenticação; quem autentica é a infraestrutura. |
| Formato de data | Depende do formato de data do ambiente (`CToD`). `[código]` |

**Uso por uma ferramenta externa (servidor MCP, por exemplo).** `[inferência]` — desenho proposto a partir do contrato das rotas; nada disso está nos fontes.

1. Para cada cenário da planilha, montar um item representativo: participante e produto reais do ambiente, CFOP da linha, valores do XML.
2. Chamar `calculate` com `regrateste = T`.
3. Comparar por tributo: a regra devolvida é a esperada? Base, alíquota, valor e CST batem com o XML?
4. Regra ausente: chamar `diagnose` para a regra esperada e devolver ao analista `naoconformidade` e `sugestaodevalidacao`.
5. Registrar à parte o que o simulador não cobre (cClassTrib, indicador de operação, regra de apuração, código da escrituração), conferindo no cadastro da regra de escrituração e da regra de cálculo.

## O que pode, o que deve e o que não pode

- **Pode:** rodar em qualquer ambiente, inclusive produção, sem gravar nada; os fontes do simulador só consultam. `[código]` Ressalva: a comparação com nota executa o `MATA930`, que mantém ativos os pontos de entrada `MTA930F1` e `MTA930F2`; customização do ambiente nesses pontos roda também na simulação. `[código]` — `Livros Fiscais/mata930.prx`.
- **Pode:** simular entrada ou saída: participante `F` ou `C` e tipo da nota definem a operação. `[inferência]` — a requisição de cálculo não tem campo de tipo de movimento; a direção é resolvida pelo motor a partir desses dois dados ([[matxfis]]).
- **Deve:** informar o CFOP correto do ponto de vista da empresa. Em entrada, é o CFOP de entrada, não o do XML do fornecedor ([[cfop-de-entrada-na-importacao-de-xml]]). `[inferência]` — o simulador usa o CFOP como recebe; o perfil de operação compara com ele.
- **Deve:** usar o código de produto interno; o código do XML do fornecedor precisa ser convertido antes ([[conversao-de-produto-do-fornecedor]]). `[código]` — `itens[].codigo` vai direto ao motor.
- **Não pode:** validar uma regra que só existe na planilha. É preciso cadastrá-la antes (em teste). `[código]`
- **Não pode:** confirmar cClassTrib nem indicador de operação pela resposta do simulador, embora o motor os calcule internamente. `[código]`
- **Não pode:** validar tributos do cálculo legado (TES): a resposta só traz tributos do Configurador. `[código]`

## Relação com a planilha modelo

| Coluna da planilha | Validável pelo simulador? |
|---|---|
| CFOP | Sim, como dado de entrada e pelo diagnóstico do perfil de operação. `[código]` |
| CST | Sim (`tributos_por_item…cst`). `[código]` |
| Livro/Incidência | Indiretamente, pelas colunas de valor do livro. `[inferência]` — a regra de escrituração não é devolvida; só o efeito. |
| Total NF/Duplicata | Não diretamente; os totais do documento não fazem parte da resposta. `[código]` |
| cClassTrib | Não. Conferir em `CJ2_CSTCCT` / `CJ2_CCT` da regra de escrituração ([[integracao-xml-nfe-ibs-cbs-is]]). `[código]` |
| Indicador de Operação | Não. Conferir em `CJ2_INDOP`. `[código]` |
| Código da Escrituração | Não. Conferir o vínculo da regra de cálculo com a regra de escrituração ([[fisa160]], [[fisa160j]]). `[código]` |
| Regra de Apuração | Não. Conferir `F2B_RAPUR` ([[regra-de-apuracao]]). `[código]` |

## A validar

- Autenticação e configuração do servidor REST para chamadas externas; usuário e permissões exigidos.
- Regras "Em teste": o filtro foi conferido na consulta de enquadramento (`QryTribGen`); falta confirmar em base de teste os caminhos que não passam por ela (retenções listadas por `FisRetTG`).
- Como o motor decide entrada ou saída a partir de `tipoParticipante` e `tipoOperacao`.
- Existência de rota padrão para **gravar** regras de fora do ERP (os cadastros de regra de cálculo, escrituração e perfis são de outros recortes).
- Custo de desempenho da comparação com nota (executa o reprocessamento fiscal em memória).

## Fontes

- `Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.calculation.simulator.controller.tlpp` — `calculate` (linha ~61), `runCalcProcess` (linha ~114), `setDataItems` (linha ~225), `setDataAdjustments` (linha ~299).
- `Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.calculation.service.tlpp` — `checkDependencies` (linha ~77), `startCalculationEngine` (linha ~122), `runCalculationEngine` (linha ~156).
- `Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.simulator.diagnose.service.tlpp` — `runDiagnosisEngine` (linha ~93).
- `Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.operation.simulator.controller.tlpp` — `dataToCompare` (linha ~93).
- Notas de apoio: [[fisa170a]], [[simulador-rotas-rest]], [[simulador-diagnostico]].

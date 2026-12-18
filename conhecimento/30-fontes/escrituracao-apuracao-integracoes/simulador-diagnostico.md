---
titulo: Simulador — serviço de diagnóstico de enquadramento
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.simulator.diagnose.controller.tlpp :: SimulatorDiagnose:diagnose (linha ~53)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.simulator.diagnose.service.tlpp :: DiagnoseService:runDiagnosisEngine (linha ~93)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.simulator.diagnose.service.tlpp :: DiagnoseService:consultaDadosF2b (linha ~374)"
tags: [configurador-tributos, simulador, diagnostico, perfis]
---

# Simulador — serviço de diagnóstico de enquadramento

## Resumo

O diagnóstico responde à pergunta "por que esta regra de cálculo **não** entrou nesta operação?". Recebe o código de uma regra e os dados de uma operação e confere, um a um, sete pontos: status da regra, vigência, perfil de origem/destino, perfil de participante, produto, origem do produto e CFOP. Para cada ponto que falha devolve uma linha com o motivo, o dado da operação, o código do perfil e uma sugestão. `[código]` Ele **não** executa o motor de cálculo: faz consultas diretas às tabelas da regra e dos perfis. `[código]`

## Como funciona

**Entrada** (`POST /api/fiscal/v1/simulator/diagnose`, corpo JSON; ver [[simulador-rotas-rest]]): `cabecalho` com `codRegra`, `filial`, `data`, `codParticipante`, `lojaParticipante`, `tipoParticipante`, `tipoMovimento`, `regrateste`; e `itens[]` com `item`, `codigo`, `cfop`, `origemProduto`. `[código]`

**Passo 1 — lê a regra.** Busca em `F2B`, pela filial e pelo código informados, os quatro perfis (`F2B_PEROD` origem/destino, `F2B_PERFPA` participante, `F2B_PERFOP` operação, `F2B_PERFPR` produto), a vigência (`F2B_VIGINI`, `F2B_VIGFIM`) e, se o campo existir e a requisição trouxer `regrateste`, o status (`F2B_STATUS`). `[código]`

**Passo 2 — confere, nesta ordem:** `[código]`

| # | Verificação | Falha quando | Texto de `naoconformidade` |
|---|---|---|---|
| 1 | Status | A regra está "Em teste" (`F2B_STATUS = 1`) e `regrateste` é diferente de `T` | "Regra de cálculo em fase de teste e opção 'Regras em teste?' da Simulação definido como 'NÃO'" |
| 2 | Vigência | A data da operação está fora de `F2B_VIGINI`–`F2B_VIGFIM` (datas vazias não limitam) | "Regra de Cálculo fora da Data de Vigência" |
| 3 | Origem/destino | Não há linha em `F21` do perfil com a UF de origem e a UF de destino da operação | "Origem/Destino da Operação não consta no Perfil da Regra de Cálculo" |
| 4 | Participante | Não há linha em `F22` do perfil com o tipo, código e loja do participante, nem a linha genérica "TODOS" | "Participante não está vinculado ao perfil configurado na regra de cálculo" |
| 5 | Produto (por item) | Não há linha em `F24` do perfil com o produto, nem a linha genérica "TODOS" | "Produto não está vinculado ao perfil configurado na regra de cálculo" |
| 6 | Origem do produto (por item) | Não há linha em `F25` do perfil com a origem informada | "Origem do produto não está configurada no perfil da regra de cálculo" |
| 7 | CFOP (por item) | Não há linha em `F23` do perfil com o CFOP informado | "CFOP não está configurado no perfil da regra de cálculo" |

**Detalhes das consultas.** `[código]`

- Origem/destino: em entrada (`tipoMovimento = E`), origem é a UF do participante e destino é a UF da filial; em saída, o inverso.
- UF do participante: em entrada lê `A2_EST` (fornecedor); em saída, `A1_EST` (cliente). A escolha é pelo **tipo de movimento**, não pelo tipo de participante.
- Participante: `tipoParticipante = F` vira tipo `1` em `F22_TPPART`; qualquer outro valor vira `2`.
- Origem do produto e CFOP: comparação exata, sem linha genérica.

**Saída:** `items[]`; cada elemento tem `item` (em branco nas verificações de cabeçalho), `naoconformidade`, `regrasdocadastro`, `dadosdaoperacao`, `sugestaodevalidacao` e `codigodoperfil` (o perfil a corrigir; na vigência, o código da regra). Se nada falhou, devolve um elemento único: "Cenário válido" / "Todos os elementos estão corretamente enquadrados nos perfis" / perfil "OK". `[código]`

## O que pode, o que deve e o que não pode

- **Pode:** ser chamado para qualquer regra gravada, aprovada ou em teste, sem efeito no banco. `[código]`
- **Deve:** receber o código de **uma** regra por chamada; para saber por que nenhuma regra de um tributo entrou, é preciso chamar uma vez por regra candidata. `[código]`
- **Não pode** ser lido como prova de que a regra calcula. "Cenário válido" significa apenas que os sete pontos passaram. `[código]` O diagnóstico não avalia tributo, regra de base, regra de alíquota, fórmulas, dados adicionais nem outras dimensões dos perfis que o motor considere. `[inferência]` — o serviço só consulta `F2B`, `F21`, `F22`, `F23`, `F24`, `F25`, `SA1`, `SA2` e `SM0`; a confirmação é rodar o cálculo ([[fisa170a]]).
- **Atenção — filial das consultas:** as consultas a `F2B` e aos perfis filtram o campo de filial pelo valor **literal** de `cabecalho.filial`, sem a conversão usual para tabelas compartilhadas. `[código]` Em ambiente onde essas tabelas são compartilhadas (filial em branco), o diagnóstico tende a não achar a regra e a acusar tudo. `[inferência]` — decorre do filtro; não testado.
- **Atenção — UF da filial:** vem do registro de empresa posicionado na sessão (`M0_ESTENT`), e o controlador do diagnóstico não troca a filial corrente como o do cálculo faz. `[código]` A UF usada pode ser a da filial da sessão REST e não a de `cabecalho.filial`. `[inferência]` — não há posicionamento por filial no serviço.
- **Atenção — versões da regra:** a leitura de `F2B` não filtra `F2B_ALTERA`; se houver histórico com o mesmo código, vale o último registro lido, sem ordenação definida. `[código]`
- **Atenção — devoluções:** numa devolução de venda (entrada com cliente), a UF do participante é procurada no cadastro de fornecedores. `[código]` O diagnóstico de origem/destino pode ficar incorreto nesses casos. `[inferência]` — consequência da regra acima.

## Relação com a planilha modelo

| Coluna da planilha | Como o diagnóstico ajuda |
|---|---|
| CFOP | Confirma se o CFOP da linha está no perfil de operação da regra (`F23_CFOP`). `[código]` |
| Regra (código) | É a chave de entrada (`codRegra`). `[código]` |
| Perfis (participante, produto, origem/destino, operação) | O campo `codigodoperfil` devolve qual perfil precisa ser ajustado. `[código]` |
| cClassTrib, CST, Indicador de Operação, Regra de Apuração, Código da Escrituração, Livro/Incidência, Total NF/Duplicata | Não são avaliados nem devolvidos. `[código]` |

## A validar

- Textos exatos das mensagens (`STR0001` a `STR0047`): estão em arquivo de inclusão não lido; os textos acima são os dos comentários do fonte.
- Comportamento com tabelas de perfil compartilhadas e com `cabecalho.filial` diferente da filial da sessão (testar em ambiente).
- Valor genérico de loja no perfil de participante (sequência de `Z` do tamanho do campo) e de produto ("TODOS"): confirmar com as notas de perfis.
- Se o motor usa, para o enquadramento, outras tabelas de perfil além das cinco consultadas aqui; ver [[matxfis]] e as notas de perfis.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.simulator.diagnose.controller.tlpp` — `diagnose` (linha ~53), `makeRequestJson` (linha ~78), `runDiagnosis` (linha ~102).
- `Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.simulator.diagnose.service.tlpp` — `runDiagnosisEngine` (linha ~93), `setCodPerfis` (linha ~309), `setUfFil` (linha ~362), `consultaDadosF2b` (linha ~374), `getParticipantDiagnosis` (linha ~412), `getProdDiagnosis` (linha ~454), `getOriProdDiagnosis` (linha ~487), `getCfopDiagnosis` (linha ~519), `getOrigDestDiagnosis` (linha ~551), `setUfPart` (linha ~587), `hasStatus` (linha ~649).

---
titulo: Status (em teste ou aprovada) e vigência da regra de cálculo
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "FAQ: Mecanismo de aprovação de Regras de Cálculo (campo Status) — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520983388307 (artigo 56520983388307, atualizado em 2026-10-17, acesso em 2026-12-17)"
  - "FAQ: Como garantir o cálculo correto do tributo na nota fiscal utilizando a Regra de Cálculo — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892136462483 (artigo 56892136462483, atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: Onde informar a data de vigência da regra criada no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891133760019 (artigo 56891133760019, atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: Como calcular IBS/CBS cClasstrib 000001 na venda híbrida — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892076822675 (artigo 56892076822675, atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: IBS e CBS na base de cálculo do ICMS - Híbrido — https://centraldeatendimento.totvs.com/hc/pt-br/articles/58395892061971 (artigo 58395892061971, atualizado em 2026-12-14, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, diagnostico, status, vigencia, regra-tributaria]
---

# Status (em teste ou aprovada) e vigência da regra de cálculo

## Pergunta

Para que servem o campo Status e as datas de vigência da Regra de Cálculo - Documentos Fiscais, e como eles afetam o cálculo na nota?

## Resposta curta

A regra tem dois estados: em teste e aprovada. Em teste, só calcula no simulador; aprovada, passa a valer nas operações reais, e a aprovação não tem volta `[FAQ]`. A vigência é informada no próprio cadastro da regra (`F2B_VIGINI` e `F2B_VIGFIM`) `[FAQ]`. Regra em teste ou fora da vigência é causa direta de tributo não calculado.

## Detalhes

### Campo Status (`F2B_STATUS`)

- O campo foi criado na tabela de regra tributária (F2B), é caractere de tamanho 1, é obrigatório e participa do índice da tabela `[FAQ]`.
- Antes dele, toda regra criada ou alterada já era considerada ativa `[FAQ]`.
- Enquanto está em teste, a regra não deve impactar operações fiscais reais `[FAQ]`.
- A consulta padrão de regras deixa de fora as regras em teste, exceto no ambiente de simulação `[FAQ]`.
- Só existe a transição de "em teste" para "aprovada"; não há retorno para "em teste" `[FAQ]`.
- O artigo cita a funcionalidade a partir da versão 12.1.2310 `[FAQ]`.

### Como aprovar

- No cadastro: editar a regra, trocar o status para aprovada e confirmar `[FAQ]`.
- Na listagem: selecionar a regra, abrir Outras Ações e escolher a aprovação de regras (o artigo usa dois nomes, "Aprovação de Regras" e "Aprovar Regra") `[FAQ]`.
- Se houver regras dependentes, o sistema exige aprovação em cadeia `[FAQ]`.
- O roteiro sugerido é: criar em teste (padrão), testar no Simulador de Operações e só então aprovar `[FAQ]`.

### Divergência entre artigos sobre o código gravado

| Artigo | O que diz |
|---|---|
| 56520983388307 | "1" = Em Teste; "2" = Aprovada `[FAQ]` |
| 58395892061971 | Status "2 - Aprovado" `[FAQ]` |
| 56892136462483 | "1 - Aprovado"; "2 - Em Teste" `[FAQ]` |

Dois dos três artigos gravam "2" como aprovado. O valor correto precisa ser confirmado no fonte e no dicionário da 12.1.2510 antes de a ferramenta gravar esse campo; ver [[fisa160]].

### Vigência

- O caminho indicado é FISA170 > Cadastros > Regra de Cálculo - Documentos Fiscais; ali se informa a data de vigência e, se necessário, a data de encerramento `[FAQ]`.
- Os campos são Vigência Inicial (`F2B_VIGINI`) e Vigência Final (`F2B_VIGFIM`) `[FAQ]`.
- O artigo de vigência afirma que a regra só é aplicada quando a data é igual ou posterior ao início, "desde que não haja uma data final informada" `[FAQ]`. A frase não explica o comportamento quando a data final está preenchida e ainda não venceu.

### Caso prático: carga de IBS e CBS

- A carga automática cria as regras com `F2B_VIGINI` em 01/01/2026, `F2B_VIGFIM` em 31/12/2026 e status em teste `[FAQ]`.
- Para testar antes de 2026, os artigos mandam antecipar a vigência inicial (exemplos: 01/10/2025 e 01/11/2025) e aprovar a regra `[FAQ]`. Ver [[ibs-cbs-carga-automatica]].

### Para a planilha

- A coluna "status" da aba "Jornada Unificada" deve refletir esse campo; uma linha entregue como aprovada passa a valer em produção e não pode voltar a teste `[inferência]` — deduzido da regra de transição única.

## Quando não se aplica

- Regras financeiras têm controle próprio de versão e vigência (ajustar vigência, ativar e desativar); ver [[erros-e-mensagens-conhecidas]] e [[regra-financeira-vinculo-com-a-regra-fiscal]].
- O nome do campo de vigência na tela aparece só em imagem no artigo 56891133760019; os nomes `F2B_VIGINI` e `F2B_VIGFIM` vêm dos artigos de carga de IBS e CBS.

## Fontes

- Central de Atendimento TOTVS, artigo 56520983388307 — "Mecanismo de aprovação de Regras de Cálculo (campo Status) no Configurador de Tributos" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520983388307 — atualizado em 2026-10-17, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892136462483 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892136462483 — atualizado em 2026-12-05, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56891133760019 — "Onde informar a data de vigência da regra criada no Configurador de Tributos?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891133760019 — atualizado em 2026-12-09, acesso em 2026-12-17. Versão anterior: artigo 56520954641043.
- Central de Atendimento TOTVS, artigo 56892076822675 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892076822675 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 58395892061971 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/58395892061971 — atualizado em 2026-12-14, acesso em 2026-12-17.
- Leitura indicada e não lida aqui: TDN "CFGTRIB - Mecanismo de aprovação de regra" (pageId 942068847).

---
titulo: IBS e CBS — carga automática das regras de cálculo
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56892015642387 — Carga automática das regras de CBS e IBS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892015642387 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56892076822675 — Venda com CBS e IBS de forma híbrida, cClassTrib 000001 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892076822675 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56894078743059 — IBS/CBS de forma híbrida na NF de importação — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56894078743059 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56892214855059 — Erro ARQVAZIO na carga automática de CBS e IBS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892214855059 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, reforma-tributaria, ibs, cbs, carga-automatica, hibrido]
---

# IBS e CBS — carga automática das regras de cálculo

## Pergunta

O que a carga automática de CBS e IBS cria, o que ela não cria e o que precisa ser ajustado depois?

## Resposta curta

A carga cria, na filial logada, uma regra de base (TB0001), duas regras de alíquota (TA0001 para CBS e TA0002 para IBS) e duas regras de cálculo (TR0001 CBSFED e TR0002 IBSEST), com perfis genéricos, vigência de 2026 e status "Em Teste" `[FAQ]`. Ela não cria a regra de escrituração: o campo Escrituração deve ser preenchido manualmente, com o cClassTrib `[FAQ]`. Para valer em notas reais é preciso aprovar a regra e, se for o caso, antecipar a vigência `[FAQ]`.

## Detalhes

### Como executar

- Regra de Cálculo - Documentos Fiscais > Outras Ações > Carga Regras de Cálculo CBS/IBS `[FAQ]`.
- A carga vale para a filial em que o usuário está logado `[FAQ]`. Ver [[compartilhamento-de-tabelas-entre-filiais]].

### O que é criado

| Cadastro | Código | Conteúdo |
|---|---|---|
| Regra de base | TB0001 | Fórmula abaixo `[FAQ]` |
| Regra de alíquota | TA0001 | CBSFED; `F28_VALORI` = 04 (informada manualmente); `F28_TPALIQ` = 1 (percentual); `F28_ALIQ` = 0,90 `[FAQ]` |
| Regra de alíquota | TA0002 | IBSEST; mesma estrutura; `F28_ALIQ` = 0,10 `[FAQ]` |
| Regra de cálculo | TR0001 | CBSFED `[FAQ]` |
| Regra de cálculo | TR0002 | IBSEST `[FAQ]` |
| Perfis | — | Produto: todos; participante: todos; origem/destino 000002; operação 000051 `[FAQ]` |
| Vigência e status | — | `F2B_VIGINI` = 01/01/2026; `F2B_VIGFIM` = 31/12/2026; `F2B_STATUS` = Em Teste `[FAQ]` |

Fórmula da base TB0001:

`( O:VAL_MERCADORIA + O:FRETE + O:SEGURO + O:DESPESAS + O:VAL_II ) - ( O:DESCONTO + O:VAL_PS2 + O:VAL_CF2 + O:VAL_ICMS + O:VAL_DIFAL + O:VAL_FECP + O:VAL_FCPDIF + O:VAL_ISS )` `[FAQ]`

### O que falta fazer depois da carga

1. Criar a regra de escrituração (por exemplo, com cClassTrib 000001) e informá-la no campo Escrituração das regras de cálculo `[FAQ]`.
2. Ajustar a vigência se for testar antes de 2026 (nos exemplos, antecipada para 01/10/2025 ou 01/11/2025) `[FAQ]`.
3. Aprovar a regra, que nasce "Em Teste" `[FAQ]`. Ver [[status-e-vigencia-da-regra-de-calculo]].
4. Revisar a base com as áreas fiscal e contábil `[FAQ]`.

### Exemplos de conferência

| Cenário | Conta |
|---|---|
| Legado (híbrido), com valores do exemplo do artigo | 11.038,45 − (1.986,92 + 165,00 + 760,00) = 8.126,53 `[FAQ]` |
| Mesma operação com tributos no Configurador | 10.000,00 − (1.800,00 + 165,00 + 760,00) = 7.275,00 `[FAQ]` |
| Venda híbrida, ICMS 18% | ICMS 180,00; PIS e COFINS sobre 820,00 (13,53 e 62,32); base de IBS e CBS 744,15; CBS 6,70; IBS 0,74 `[FAQ]` |
| Importação híbrida | 15.246,23 − 5.380,09 = 9.866,14; CBS 88,80; IBS 9,87 `[FAQ]` |

- A venda híbrida usa TES com CFOP 5102, calcula ICMS = sim, CST 00, PIS e COFINS = ambos, CST 01 `[FAQ]`.
- Na importação híbrida, `MV_EIC0064` = `.F.` e a TES calcula ICMS, IPI, PIS e COFINS `[FAQ]`. O XML saiu com `vItem` 21411.10, um centavo acima do total calculado de 21.411,09 `[FAQ]`.
- Gravação: CJ3 e F2D `[FAQ]`.

### Para a planilha

- Em ambiente híbrido, as linhas de CBSFED e IBSEST da aba "Jornada Unificada" podem partir dos valores da carga: base TB0001, alíquota fixa 0,90 e 0,10, perfis genéricos, e o que varia por operação é a regra de escrituração (CST e cClassTrib) `[inferência]` — deduzido de a carga não criar escrituração.
- Operações com tratamento diferente (isenção, redução, diferimento) pedem regra de cálculo adicional com perfil de operação específico por CFOP, como nos exemplos em [[ibs-cbs-exemplos-por-cclasstrib]] `[inferência]`.

## Quando não se aplica

- O artigo da carga lista apenas regras de CBSFED e IBSEST; IBSMUN não aparece entre as regras criadas, e o IBS municipal tem artigo próprio. Ver [[ibs-cbs-em-servicos-indop-e-ibs-municipal]].
- Outras versões da fórmula trocam `O:VAL_ICMS` por `O:VAL_ICM_TRIBUTADO` e acrescentam `O:VAL_IPI_TRIBUTADO`; a fórmula criada depende do pacote aplicado. Ver [[ibs-cbs-base-de-calculo-e-aliquotas]].
- Se a opção de carga devolver ARQVAZIO, o ambiente está desatualizado. Ver [[erros-e-mensagens-conhecidas]].

## Fontes

- Central de Atendimento TOTVS, artigo 56892015642387 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892015642387 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892076822675 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892076822675 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56894078743059 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56894078743059 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892214855059 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892214855059 — atualizado em 2026-12-09, acesso em 2026-12-17. Duplicado: artigo 56891839027987.

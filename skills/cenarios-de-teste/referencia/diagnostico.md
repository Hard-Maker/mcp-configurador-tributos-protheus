# Diagnóstico: do resultado errado à conferência

`<plugin>` é a pasta do plugin indicada no SKILL.md. Troque o marcador por ela ao abrir as notas do cofre.

Use quando o testador trouxer um resultado diferente do esperado. Você aponta o que conferir e onde; quem muda o cadastro é o analista. Marcas de confiança: `[confirmado]`, resolvido e confirmado por teste no primeiro projeto; `[informado]`, dito pela equipe, sem teste registrado; `[observado]`, visto no teste, sem causa registrada; `[FAQ]` e `[código]`, do cofre. Diga a marca ao responder.

## 1. De onde veio o cálculo

Antes do sintoma, descubra quem calculou: abra a Planilha Financeira do pedido e olhe o código e a descrição do imposto. Código padrão do legado (como `ICM`) é da TES; código do cadastro do Configurador é do Configurador. Em nota já gravada, `D2_IDTRIB` preenchido é do Configurador. `[FAQ]`

## 2. Do sintoma à conferência

| Sintoma | Conferir, nesta ordem | Confiança |
| --- | --- | --- |
| Tributo com código do legado | Status e vigência da regra; os quatro perfis (UF, participante, operação, produto); CFOP da TES | `[FAQ]` |
| Alíquota diferente, vinda da regra por NCM | A linha da regra por NCM (NCM, UFs, origem). Corrigir nela, sem fixar o percentual na regra de alíquota | `[confirmado]` |
| Alíquota zerada onde se espera a da NCM | Se existe linha na regra por NCM (`CIU`) para a NCM, as UFs, a origem e a data | `[código]` `[observado]` |
| DIFAL ou FCP ausente ou zerado | `A1_CONTRIB` do cliente | `[informado]` |
| DIFAL ou FCP ausente, com o cadastro certo | Regra própria de cada tributo; FCP criado antes do DIFAL | `[FAQ]` |
| Duas linhas do mesmo tributo | Regras aprovadas e vigentes do mesmo tributo cujos perfis se cruzam; perfil de operação que junta dois CFOPs. O motor do ERP calcula todas as que enquadram, sem prioridade | `[código]` `[observado]` |
| CST diferente do esperado | Regra de escrituração do tributo. Sem CST nela, vale o da TES | `[observado]` |
| IBS e CBS ausentes, demais certos | Status e vigência das regras de IBS e CBS: a carga nasce em teste e com vigência de 2026 | `[FAQ]` |
| CFOP ou redução diferente numa regra restrita por tipo de operação | O tipo de operação foi informado no pedido? | `[confirmado]` |
| CFOP 5xxx na TES de uma venda interestadual | Está certo: o ERP troca para 6xxx pela UF do cliente | `[confirmado]` |
| Preço em branco | Digitar um valor unitário: basta para conferir os percentuais | `[observado]` |

**Não pare no primeiro achado.** No primeiro projeto, cinco cenários caíram em mais de um motivo ao mesmo tempo, como regra em teste e linha repetida. Confira a lista até o fim antes de pedir o reteste. `[observado]`

## 3. Com que apoio

- `registros` com a Q17 e a Q18 já aponta regra em teste, fora da vigência, que falta, ou repetida (`registros-do-erp.md`, seção 4).
- `conferir-ncm` compara a regra por NCM cadastrada com a planilha (`registros-do-erp.md`, seção 6).
- No cofre: `"<plugin>/conhecimento/20-faq-totvs/por-que-a-regra-de-calculo-nao-calcula.md"`, `"<plugin>/conhecimento/20-faq-totvs/imposto-veio-do-configurador-ou-da-tes.md"`, `"<plugin>/conhecimento/20-faq-totvs/difal-e-fcp.md"` e `"<plugin>/conhecimento/30-fontes/motor-de-calculo/enquadramento-de-regras.md"`.

## 4. O que registrar

Reprovado e Aguardando Fiscal levam sempre o motivo em Observações. Na linha repetida, os códigos das duas regras. O pedido reprovado fica guardado para o reteste. `[informado]`

Sintoma fora da tabela, ou causa sem fonte: diga que não há registro e proponha o que conferir como hipótese. Os temas ainda sem resposta estão em `"<plugin>/conhecimento/60-projeto/perguntas-em-aberto.md"` e não valem como regra.

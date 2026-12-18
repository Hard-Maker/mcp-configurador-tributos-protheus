---
titulo: Índice — FAQ da Central de Atendimento TOTVS sobre o Configurador de Tributos
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: Central de Atendimento TOTVS — https://centraldeatendimento.totvs.com/hc/pt-br (acesso em 2026-12-17)"
tags: [configurador-tributos, faq, indice]
---

# Índice — FAQ da Central de Atendimento TOTVS sobre o Configurador de Tributos

Esta pasta reúne 44 notas do tipo `faq`, escritas a partir de cerca de 105 artigos da Central de Atendimento TOTVS lidos em 2026-12-17. Todo fato vem de artigo citado na seção Fontes de cada nota; o que é dedução está marcado com `[inferência]`.

## Como ler estas notas

- **Método de leitura.** Os artigos foram lidos pela interface de dados da Central, com resumo automático do texto. As imagens não foram lidas, e a maior parte dos valores de campo dos passo a passo está só em imagem.
- **Datas.** Quase todo artigo existe em duas versões: uma criada em 2026-10-17 (números iniciados em 5652) e outra recriada em 2026-10-27 ou 2026-10-28 (números iniciados em 5683 a 5689). A data de atualização informada reflete a republicação, não a redação. Há artigos que citam "a partir da 11.80", "release 12.1.27" e `MV_PPDIFAL` só até 2024 ou 2025. Tratar como indício, não como garantia de validade para a 12.1.2510.
- **Títulos.** Na tabela de artigos, o título é o registrado no frontmatter das notas; em parte delas foi abreviado. Onde estiver "título resumido", o título original não foi guardado.
- **Cobertura da busca.** A busca por "FISA170" devolveu 663 resultados; foram listados os equivalentes aos primeiros 330. As buscas temáticas complementaram.

## Notas

### Diagnóstico

- [[imposto-veio-do-configurador-ou-da-tes]] — como saber se o valor da nota veio do Configurador ou do legado.
- [[por-que-a-regra-de-calculo-nao-calcula]] — lista de conferência quando o tributo não aparece.
- [[status-e-vigencia-da-regra-de-calculo]] — status "Em Teste" e "Aprovado", vigência e versões da regra.
- [[configurador-e-legado-prioridade-e-conflito]] — quem prevalece e por que tributos dependentes precisam estar do mesmo lado.
- [[onde-o-calculo-do-configurador-e-gravado]] — F2D, CJ3, CD2, livros, contabilização e TAF.
- [[cst-de-devolucao-nao-considerado]] — o que a Central diz sobre o CST de devolução.
- [[simulador-e-log-para-investigar-calculo]] — recursos citados para simular e investigar o cálculo.
- [[erros-e-mensagens-conhecidas]] — oito mensagens com causa e solução, e remissões para sintomas sem mensagem.

### Visão geral e pré-requisitos

- [[versoes-e-releases-suportadas]] — releases e pacotes citados.
- [[onde-o-configurador-atua-menu-e-rotinas]] — menu e rotinas em que o cálculo é aplicado.
- [[campos-da-tes-que-permanecem]] — campos da TES que continuam valendo.
- [[tes-inteligente-e-mesmo-cfop-para-fins-diferentes]] — tipo de operação para separar regras do mesmo CFOP.
- [[tabelas-do-configurador-de-tributos]] — lista de tabelas publicada pela Central.
- [[compartilhamento-de-tabelas-entre-filiais]] — regras por filial e compartilhamento.
- [[casas-decimais-e-arredondamento]] — `F2B_RND`, `MV_RNDSOBR` e casas decimais.
- [[id-totvs-e-cadastro-de-tributos]] — vínculo do tributo com obrigações acessórias.
- [[parametros-mv-citados-nos-artigos]] — parâmetros `MV_` citados, com o artigo de origem.

### Perfis

- [[perfis-de-participante-e-de-produto-manutencao]] — TODOS, facilitador, `MV_FACAUTO`, FISA164 e FISA166.
- [[perfis-de-operacao-e-de-origem-destino]] — CFOP, tipo de operação, código de serviço e perfis prontos (000002, 000050, 000051).

### Passo a passo por tributo

- [[icms-proprio]] — sequência de cadastros, fórmulas de base e crédito.
- [[icms-reducao-de-base-de-calculo]] — redução, parcela reduzida no livro (`CJ2_IREDBS`) e cBenef.
- [[reducao-de-aliquota]] — campo `F28_REDALI`, inclusive para IBS e CBS.
- [[icms-diferimento]] — diferimento parcial (CST 51) e total (CST 53).
- [[icms-isencao-e-cbenef]] — base e alíquota `O:ZERO`, incidência isento e cBenef.
- [[icms-st]] — MVA, pauta, FCP-ST, base dupla e GNRE.
- [[difal-e-fcp]] — DIFAL de saída, diferencial de entrada, base simples e dupla, FCP.
- [[icms-monofasico-desonerado-e-efetivo]] — STMONO, desoneração e ICMS efetivo.
- [[ipi]] — cadastros, coluna "Outros" e IPI na base de outros tributos.
- [[pis-cofins-apuracao-e-base-de-calculo]] — apuração, alíquota zero, somar e deduzir tributos da base.
- [[iss-e-aliquota-por-municipio]] — código de serviço e `I:ALQ_SERVICO`.
- [[retencoes-na-nota-pcc-inss-irrf]] — PIS, COFINS e CSLL retidos, INSS; IRRF e FUNRURAL apenas localizados.
- [[regra-financeira-vinculo-com-a-regra-fiscal]] — por que o tributo não vira título e como manter a regra.
- [[simples-nacional-o-que-a-central-diz]] — ausência de artigo e o pouco que foi encontrado.

### Reforma tributária (IBS e CBS)

- [[ibs-cbs-cenarios-e-atualizacao-do-ambiente]] — 100% Configurador ou híbrido; atualização do ambiente.
- [[ibs-cbs-carga-automatica]] — o que a carga cria (TB0001, TA0001, TA0002, TR0001, TR0002) e o que falta.
- [[ibs-cbs-base-de-calculo-e-aliquotas]] — fórmulas de base, alíquotas de teste e IBS e CBS na base do ICMS.
- [[cclasstrib-importacao-e-uso]] — importação da tabela e uso na regra de escrituração.
- [[ibs-cbs-em-servicos-indop-e-ibs-municipal]] — `CJ2_INDOP`, tabela CI1 e IBSMUN.
- [[ibs-cbs-exemplos-por-cclasstrib]] — 000001, 200022, 410004, 410999, 410031 e 515001.
- [[nfe-nota-tecnica-2025-002-pre-requisitos]] — pacotes, TSS, cronograma e parâmetros.

### Entrada, integração, escrituração e apuração

- [[importador-xml-e-documento-de-entrada]] — quando os impostos são carregados e o papel do CFOP de entrada.
- [[importacao-sigaeic-operandos-de-integracao]] — operandos de integração e incidência 8.
- [[codigos-de-ajuste-c195-c197-reflexo-e-credito-presumido]] — mensagem, regra de ajuste de lançamento e crédito presumido.
- [[apuracao-sub-apuracao-e-contabilizacao]] — caminho até a apuração, sub-apuração e lançamentos padrão.

## Artigos usados

Endereço de cada artigo: `https://centraldeatendimento.totvs.com/hc/pt-br/articles/` seguido do número. Acesso a todos em 2026-12-17. "Ant." indica o número da versão anterior do mesmo artigo, quando identificada.

| Número | Título | Endereço | Atualizado em | Nota em que entrou |
|---|---|---|---|---|
| 56892171078163 | Como confirmar se os impostos estão sendo gerados pelo Configurador de Tributos ou TES | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892171078163 | 2026-12-09 | [[imposto-veio-do-configurador-ou-da-tes]], [[por-que-a-regra-de-calculo-nao-calcula]], [[configurador-e-legado-prioridade-e-conflito]] |
| 56891924980243 | Como saber se o cálculo do imposto é legado ou configurador de tributos | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891924980243 | 2026-12-09 | [[imposto-veio-do-configurador-ou-da-tes]] |
| 56892136462483 | Como garantir o cálculo correto do tributo na nota fiscal utilizando a Regra de Cálculo | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892136462483 | 2026-12-05 | [[por-que-a-regra-de-calculo-nao-calcula]], [[status-e-vigencia-da-regra-de-calculo]], [[simulador-e-log-para-investigar-calculo]], [[perfis-de-operacao-e-de-origem-destino]] |
| 56520983388307 | Mecanismo de aprovação de Regras de Cálculo (campo Status) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520983388307 | 2026-10-17 | [[status-e-vigencia-da-regra-de-calculo]], [[simulador-e-log-para-investigar-calculo]] |
| 56891133760019 | Onde informar a data de vigência da regra criada no Configurador de Tributos | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891133760019 | 2026-12-09 | [[status-e-vigencia-da-regra-de-calculo]] |
| 56520999427603 | Como configurar as regras dos impostos quando um imposto influencia o cálculo de outro | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520999427603 | 2026-10-17 | [[configurador-e-legado-prioridade-e-conflito]] |
| 56891794411411 | O código das regras de cálculo do documento fiscal (F2B_REGRA) grava em quais tabelas | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891794411411 | 2026-12-10 | [[onde-o-calculo-do-configurador-e-gravado]] |
| 56867662963091 | Como contabilizar os tributos genéricos | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867662963091 | 2026-12-09 | [[onde-o-calculo-do-configurador-e-gravado]], [[apuracao-sub-apuracao-e-contabilizacao]] |
| 56891639858835 | Campos que armazenam as informações dos impostos IBS e CBS | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891639858835 | 2026-12-04 | [[onde-o-calculo-do-configurador-e-gravado]] |
| 56863206728467 | Como gerar CJ3 para o IBS e CBS | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863206728467 | 2026-12-05 | [[onde-o-calculo-do-configurador-e-gravado]], [[cclasstrib-importacao-e-uso]] |
| 56867698620179 | Impostos configurados no Configurador de Tributos não estão sendo integrados no TAF | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867698620179 | 2026-11-23 | [[onde-o-calculo-do-configurador-e-gravado]], [[compartilhamento-de-tabelas-entre-filiais]], [[id-totvs-e-cadastro-de-tributos]] |
| 56520995206163 | Não consta o CST de devolução dos impostos do Configurador | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520995206163 | 2026-10-17 | [[cst-de-devolucao-nao-considerado]] |
| 56856666018835 | GFE - Como simular os impostos de IBS e CBS no Configurador de Tributos | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56856666018835 | 2026-12-04 | [[simulador-e-log-para-investigar-calculo]], [[parametros-mv-citados-nos-artigos]] |
| 56891805980307 | Os recursos do Configurador de Tributos estão disponíveis em quais versões do Protheus | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891805980307 | 2026-12-04 | [[versoes-e-releases-suportadas]] |
| 56863283568787 | Campos da TES irá permanecer com a implantação do Configurador de Tributos | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863283568787 | 2026-12-05 | [[campos-da-tes-que-permanecem]], [[versoes-e-releases-suportadas]] |
| 56891839302419 | A TES Inteligente irá permanecer com a implantação do Configurador de Tributos | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891839302419 | 2026-12-04 | [[tes-inteligente-e-mesmo-cfop-para-fins-diferentes]] |
| 56865052996243 | Como fazer uma Venda com o mesmo CFOP para fins diferentes no Configurador de Tributos | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56865052996243 | 2026-12-09 | [[tes-inteligente-e-mesmo-cfop-para-fins-diferentes]], [[ipi]] |
| 56892097833491 | Como incluir o Configurador de Tributos no menu | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892097833491 | 2026-12-04 | [[onde-o-configurador-atua-menu-e-rotinas]] |
| 56862814384915 | Configurador de Tributos (FISA170) no Orçamento de Vendas (MATA415) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56862814384915 | 2026-12-05 | [[onde-o-configurador-atua-menu-e-rotinas]] |
| 56894168960275 | Como desativar mensagens de alerta da Reforma Tributária no Protheus | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56894168960275 | 2026-12-09 | [[onde-o-configurador-atua-menu-e-rotinas]] |
| 56892052734355 | Quais tabelas fazem parte do Configurador de Tributos | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892052734355 | 2026-12-05 | [[tabelas-do-configurador-de-tributos]], [[apuracao-sub-apuracao-e-contabilizacao]] |
| 56891783939091 | Compartilhamento das tabelas do Configurador de Tributos | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891783939091 | 2026-12-09 | [[compartilhamento-de-tabelas-entre-filiais]], [[tabelas-do-configurador-de-tributos]] |
| 56891998895635 | Como compartilhar as regras dos perfis entre filiais no FISA170 | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891998895635 | 2026-12-06 | [[compartilhamento-de-tabelas-entre-filiais]] |
| 56891833509523 | Campo Config Arred (F2B_RND) arredondamento de imposto | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891833509523 | 2026-12-05 | [[casas-decimais-e-arredondamento]], [[parametros-mv-citados-nos-artigos]] |
| 56892145115283 | Como aumentar casas decimais das tabelas do configurador | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892145115283 | 2026-12-06 | [[casas-decimais-e-arredondamento]] |
| 56867239800339 | Como cadastrar ID Tributos | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867239800339 | 2026-12-05 | [[id-totvs-e-cadastro-de-tributos]] |
| 56521002658451 | Como excluir um cadastro de tributo padrão | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56521002658451 | 2026-10-17 | [[id-totvs-e-cadastro-de-tributos]] |
| 56892559419795 | PISRET e COFRET é o mesmo que PIS e COFINS na regra financeira (ant. 56521404435347) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892559419795 | 2026-12-05 | [[id-totvs-e-cadastro-de-tributos]], [[retencoes-na-nota-pcc-inss-irrf]] |
| 56867212020115 | Como cadastrar o perfil de participante ou dar manutenção (ant. 56520989728019) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867212020115 | 2026-12-05 | [[perfis-de-participante-e-de-produto-manutencao]], [[parametros-mv-citados-nos-artigos]] |
| 56892074922515 | Como utilizar o Facilitador de cadastro no perfil de produtos e participante (ant. 56520991502611) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892074922515 | 2026-12-09 | [[perfis-de-participante-e-de-produto-manutencao]] |
| 56865038700819 | Como dar manutenção no cadastro de Perfil de produtos de forma automática (ant. 56520967534483) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56865038700819 | 2026-12-05 | [[perfis-de-participante-e-de-produto-manutencao]] |
| 56892013122835 | Como calcular o ICMS próprio em operações de entrada e saída (ant. 56520981901587) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892013122835 | 2026-12-09 | [[icms-proprio]], [[por-que-a-regra-de-calculo-nao-calcula]], [[campos-da-tes-que-permanecem]], [[importador-xml-e-documento-de-entrada]] |
| 56867227541395 | Como calcular ICMS e não creditar (ant. 56520989887763) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867227541395 | 2026-12-05 | [[icms-proprio]] |
| 56892031392915 | Como lançar documento de entradas com redução de base para consumo no FISA170 | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892031392915 | 2026-12-09 | [[icms-proprio]], [[icms-reducao-de-base-de-calculo]], [[importador-xml-e-documento-de-entrada]] |
| 56891913405971 | Como configurar a redução de base do ICMS no FISA170 (ant. 56520938335635) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891913405971 | 2026-12-04 | [[icms-reducao-de-base-de-calculo]], [[onde-o-calculo-do-configurador-e-gravado]], [[pis-cofins-apuracao-e-base-de-calculo]] |
| 56891828628499 | Tratativa do Campo Incidência da Regra de Escrituração sobre operação de redução (ant. 56520991816339) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891828628499 | 2026-12-09 | [[icms-reducao-de-base-de-calculo]] |
| 56864938406291 | Como configurar o cBenef de redução de base no FISA170 (ant. 56520947220499) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56864938406291 | 2026-12-09 | [[icms-reducao-de-base-de-calculo]] |
| 56521002910867 | Campo Redução de Alíquota (F28_REDALI) no Configurador de Tributos | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56521002910867 | 2026-10-17 | [[reducao-de-aliquota]] |
| 56891908151315 | Como calcular IBS e CBS com redução de alíquota | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891908151315 | 2026-12-09 | [[reducao-de-aliquota]], [[nfe-nota-tecnica-2025-002-pre-requisitos]] |
| 57811137807635 | Como configurar o Diferimento parcial do ICMS no FISA170 | https://centraldeatendimento.totvs.com/hc/pt-br/articles/57811137807635 | 2026-11-22 | [[icms-diferimento]], [[casas-decimais-e-arredondamento]], [[ibs-cbs-exemplos-por-cclasstrib]], [[icms-proprio]] |
| 56867276552467 | Como calcular ICMS diferido 100% com CST 53 (ant. 56520989806611) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867276552467 | 2026-12-09 | [[icms-diferimento]] |
| 56892099092115 | Como configurar uma operação Isenta de ICMS no FISA170 (ant. 56520946512019) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892099092115 | 2026-12-04 | [[icms-isencao-e-cbenef]] |
| 56863099996435 | Como gerar cBenef para operações Isentas no FISA170 (ant. 56520971112083) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863099996435 | 2026-12-04 | [[icms-isencao-e-cbenef]], [[ibs-cbs-exemplos-por-cclasstrib]] |
| 56892805100051 | Como configurar o cClasstrib 410 para operações Isentas no FISA170 forma híbrida | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892805100051 | 2026-12-09 | [[icms-isencao-e-cbenef]], [[ibs-cbs-exemplos-por-cclasstrib]] |
| 56892853818131 | Como calcular o ICMS ST (ant. 56520981946899) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892853818131 | 2026-12-04 | [[icms-st]], [[icms-proprio]], [[pis-cofins-apuracao-e-base-de-calculo]], [[ibs-cbs-base-de-calculo-e-aliquotas]], [[cclasstrib-importacao-e-uso]], [[ibs-cbs-exemplos-por-cclasstrib]] |
| 56892022622995 | Como configurar o ICMS ST com FECP ST no Configurador de Tributos (ant. 56521018573203) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892022622995 | 2026-12-06 | [[icms-st]] |
| 56892072803091 | Como configurar o ICMS ST pauta e FECP ST separados para vendas internas no DF (ant. 56520982587539) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892072803091 | 2026-12-04 | [[icms-st]] |
| 56892144995859 | Como calcular ICMS ST com IPI base dupla Consumidor Final no FISA170 (ant. 56520951166739) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892144995859 | 2026-12-09 | [[icms-st]] |
| 56857291983763 | Como gerar GNRE pelo FISA170 (ant. 56520980337811) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56857291983763 | 2026-12-09 | [[icms-st]], [[regra-financeira-vinculo-com-a-regra-fiscal]], [[parametros-mv-citados-nos-artigos]] |
| 56520947326355 | DIFAL EC/87 com FECP no FISA170 base simples | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520947326355 | 2026-10-17 | [[difal-e-fcp]], [[parametros-mv-citados-nos-artigos]] |
| 56520938233875 | Difal EC/87 base dupla no FISA170 com IBS/CBS | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520938233875 | 2026-10-17 | [[difal-e-fcp]], [[icms-proprio]], [[pis-cofins-apuracao-e-base-de-calculo]], [[ibs-cbs-base-de-calculo-e-aliquotas]], [[ibs-cbs-exemplos-por-cclasstrib]] |
| 56520999067795 | Como calcular o Difal EC/87 com base dupla (leitura parcial) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520999067795 | 2026-10-17 | [[difal-e-fcp]] |
| 56892029312659 | Diferencial de alíquotas base dupla no Configurador de Tributos (ant. 56521003060115) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892029312659 | 2026-12-04 | [[difal-e-fcp]], [[importador-xml-e-documento-de-entrada]] |
| 56863648448659 | Diferencial de alíquotas base dupla sem deduzir o ICMS próprio (leitura parcial; ant. 56520979653779) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863648448659 | 2026-12-04 | [[difal-e-fcp]], [[ipi]], [[icms-proprio]], [[importador-xml-e-documento-de-entrada]] |
| 56893547750419 | Como calcular FECP nas operações com ICMS no FISA170 (ant. 56520992493331) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893547750419 | 2026-12-04 | [[difal-e-fcp]], [[ipi]], [[icms-proprio]], [[pis-cofins-apuracao-e-base-de-calculo]], [[ibs-cbs-base-de-calculo-e-aliquotas]] |
| 56892048023699 | ICMS monofásico no Configurador de Tributos (título resumido; ant. 56521015826067) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892048023699 | 2026-12-06 | [[icms-monofasico-desonerado-e-efetivo]] |
| 56892587962899 | ICMS desonerado com base dupla (título resumido; ant. 56520963544723) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892587962899 | 2026-12-10 | [[icms-monofasico-desonerado-e-efetivo]] |
| 56890587771667 | ICMS efetivo no Configurador de Tributos (título resumido; ant. 56520998853011) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56890587771667 | 2026-12-09 | [[icms-monofasico-desonerado-e-efetivo]] |
| 56892065677331 | SUFRAMA no Configurador de Tributos (título resumido; o artigo é só índice de links) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892065677331 | 2026-12-04 | [[icms-monofasico-desonerado-e-efetivo]] |
| 56892036843411 | Como calcular IPI no Configurador de Tributos (ant. 56520952802707) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892036843411 | 2026-12-09 | [[ipi]], [[por-que-a-regra-de-calculo-nao-calcula]], [[configurador-e-legado-prioridade-e-conflito]], [[perfis-de-operacao-e-de-origem-destino]] |
| 56864781171219 | Como calcular PIS e COFINS apuração no Configurador de Tributos (ant. 56521023435667) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56864781171219 | 2026-12-04 | [[pis-cofins-apuracao-e-base-de-calculo]] |
| 56892016161171 | PIS e COFINS com alíquota zero (título resumido; ant. 56521006633491) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892016161171 | 2026-12-04 | [[pis-cofins-apuracao-e-base-de-calculo]] |
| 56867297813523 | Deduzir o valor do ICMS na base do PIS/COFINS Apuração (ant. 56520994928659) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867297813523 | 2026-12-04 | [[pis-cofins-apuracao-e-base-de-calculo]], [[configurador-e-legado-prioridade-e-conflito]] |
| 56867297967379 | IPI na base de PIS e COFINS (título resumido; ant. 56521023880083) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867297967379 | 2026-12-09 | [[pis-cofins-apuracao-e-base-de-calculo]] |
| 56867285371667 | ICMS ST na base de PIS e COFINS (título resumido; ant. 56521023832851) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867285371667 | 2026-12-09 | [[pis-cofins-apuracao-e-base-de-calculo]] |
| 56892129961363 | Como calcular o ISS utilizando o Configurador de Tributos (ant. 56521003976467) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892129961363 | 2026-12-04 | [[iss-e-aliquota-por-municipio]], [[perfis-de-operacao-e-de-origem-destino]] |
| 56865038860307 | Como utilizar uma alíquota de ISS por Município (ant. 56521023787539) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56865038860307 | 2026-12-04 | [[iss-e-aliquota-por-municipio]], [[por-que-a-regra-de-calculo-nao-calcula]], [[parametros-mv-citados-nos-artigos]] |
| 56521004189843 | Como calcular PIS, COFINS e CSLL retenção no Configurador de Tributos (título resumido) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56521004189843 | 2026-10-17 | [[retencoes-na-nota-pcc-inss-irrf]] |
| 56892029293203 | Como calcular INSS no Configurador de Tributos (título resumido; ant. 56520986518675) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892029293203 | 2026-12-04 | [[retencoes-na-nota-pcc-inss-irrf]] |
| 56892071950611 | Impostos do Configurador não gerados no Financeiro (título resumido) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892071950611 | 2026-12-09 | [[regra-financeira-vinculo-com-a-regra-fiscal]], [[retencoes-na-nota-pcc-inss-irrf]] |
| 56892074201107 | Como não gerar o imposto no Financeiro (título resumido) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892074201107 | 2026-12-04 | [[regra-financeira-vinculo-com-a-regra-fiscal]] |
| 56891609428371 | Título com sigla TG não é gerado (título resumido; ant. 56521407339923) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891609428371 | 2026-12-09 | [[regra-financeira-vinculo-com-a-regra-fiscal]] |
| 56892691513875 | Alterar tributo em regra financeira existente (título resumido) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892691513875 | 2026-12-10 | [[regra-financeira-vinculo-com-a-regra-fiscal]] |
| 56862755059475 | Reforma Tributária - Nota Técnica 2025.002 - IBS - CBS | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56862755059475 | 2026-12-09 | [[nfe-nota-tecnica-2025-002-pre-requisitos]], [[versoes-e-releases-suportadas]], [[parametros-mv-citados-nos-artigos]], [[simples-nacional-o-que-a-central-diz]] |
| 56892129878675 | Como configurar o cálculo do IBS e CBS | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892129878675 | 2026-11-23 | [[ibs-cbs-cenarios-e-atualizacao-do-ambiente]], [[configurador-e-legado-prioridade-e-conflito]] |
| 56892858061203 | Reforma Tributária: atualização do ambiente para IBS e CBS (título resumido) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892858061203 | 2026-11-23 | [[ibs-cbs-cenarios-e-atualizacao-do-ambiente]] |
| 56892036879251 | Reforma Tributária: por onde começar no Protheus (título resumido) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892036879251 | 2026-11-23 | [[ibs-cbs-cenarios-e-atualizacao-do-ambiente]] |
| 56892015642387 | Como realizar carga automática dos Tributos CBS e IBS | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892015642387 | 2026-12-09 | [[ibs-cbs-carga-automatica]], [[ibs-cbs-cenarios-e-atualizacao-do-ambiente]], [[configurador-e-legado-prioridade-e-conflito]], [[compartilhamento-de-tabelas-entre-filiais]], [[ibs-cbs-base-de-calculo-e-aliquotas]] |
| 56892076822675 | Como calcular IBS/CBS cClasstrib 000001 na venda híbrida | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892076822675 | 2026-12-09 | [[ibs-cbs-carga-automatica]], [[status-e-vigencia-da-regra-de-calculo]], [[ibs-cbs-exemplos-por-cclasstrib]] |
| 56894078743059 | IBS/CBS de forma híbrida na NF de importação (título resumido) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56894078743059 | 2026-12-09 | [[ibs-cbs-carga-automatica]], [[importacao-sigaeic-operandos-de-integracao]], [[perfis-de-participante-e-de-produto-manutencao]], [[ibs-cbs-exemplos-por-cclasstrib]], [[parametros-mv-citados-nos-artigos]] |
| 56892214855059 | Erro ARQVAZIO na carga automática de CBS e IBS (título resumido; duplicado 56891839027987) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892214855059 | 2026-12-09 | [[ibs-cbs-carga-automatica]], [[erros-e-mensagens-conhecidas]] |
| 56857315409299 | Como configurar o cálculo do CBS/IBS no Configurador de Tributos | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56857315409299 | 2026-12-09 | [[ibs-cbs-base-de-calculo-e-aliquotas]], [[perfis-de-operacao-e-de-origem-destino]] |
| 58580537245971 | Operandos de alíquota de IBS e CBS na regra de base (título resumido) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/58580537245971 | 2026-12-14 | [[ibs-cbs-base-de-calculo-e-aliquotas]] |
| 58395892061971 | IBS e CBS na base de cálculo do ICMS - Híbrido | https://centraldeatendimento.totvs.com/hc/pt-br/articles/58395892061971 | 2026-12-14 | [[ibs-cbs-base-de-calculo-e-aliquotas]], [[status-e-vigencia-da-regra-de-calculo]] |
| 56863390239891 | Como importar a tabela cClassTrib-IBS/CBS no Configurador de Tributos | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863390239891 | 2026-12-04 | [[cclasstrib-importacao-e-uso]], [[versoes-e-releases-suportadas]] |
| 56893767667219 | Importação da Tabela de Indicador de Operação (IndOp) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893767667219 | 2026-12-09 | [[ibs-cbs-em-servicos-indop-e-ibs-municipal]], [[tabelas-do-configurador-de-tributos]] |
| 56893894198675 | CBS/IBS em serviços no Configurador de Tributos (título resumido) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893894198675 | 2026-12-04 | [[ibs-cbs-em-servicos-indop-e-ibs-municipal]], [[iss-e-aliquota-por-municipio]], [[ibs-cbs-base-de-calculo-e-aliquotas]] |
| 56892177261331 | IBS Municipal no Configurador de Tributos (título resumido) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892177261331 | 2026-12-04 | [[ibs-cbs-em-servicos-indop-e-ibs-municipal]], [[cclasstrib-importacao-e-uso]] |
| 56893277038355 | CBS/IBS Regular cClasstrib 200022 (título resumido) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893277038355 | 2026-12-04 | [[ibs-cbs-exemplos-por-cclasstrib]], [[reducao-de-aliquota]], [[icms-monofasico-desonerado-e-efetivo]], [[cclasstrib-importacao-e-uso]], [[parametros-mv-citados-nos-artigos]] |
| 56863198470163 | Devolução em 2026 de nota de 2025 sem IBS e CBS (título resumido) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863198470163 | 2026-12-09 | [[ibs-cbs-exemplos-por-cclasstrib]], [[cclasstrib-importacao-e-uso]] |
| 56893953126163 | Integração do Importador XML com o Configurador de Tributos | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893953126163 | 2026-12-04 | [[importador-xml-e-documento-de-entrada]], [[onde-o-configurador-atua-menu-e-rotinas]] |
| 56863071981971 | Configurador de Tributos (CFGTRIB) na Importação | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863071981971 | 2026-12-09 | [[importacao-sigaeic-operandos-de-integracao]], [[onde-o-configurador-atua-menu-e-rotinas]], [[id-totvs-e-cadastro-de-tributos]], [[perfis-de-operacao-e-de-origem-destino]], [[ibs-cbs-em-servicos-indop-e-ibs-municipal]] |
| 56864400264083 | SIGAEIC - Regra de alíquota no Configurador de Tributos (título resumido) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56864400264083 | 2026-12-04 | [[importacao-sigaeic-operandos-de-integracao]] |
| 56864533412243 | SIGAEIC - Regra de escrituração do ICMS no Configurador de Tributos (título resumido) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56864533412243 | 2026-12-05 | [[importacao-sigaeic-operandos-de-integracao]] |
| 56892479548563 | SIGAEIC - Cadastro de Perfis no Configurador de Tributos (título resumido) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892479548563 | 2026-11-23 | [[importacao-sigaeic-operandos-de-integracao]], [[perfis-de-participante-e-de-produto-manutencao]] |
| 56889490250259 | SPED FISCAL - Registros C195 e C197 via Configurador de Tributos (FISA170) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56889490250259 | 2026-12-09 | [[codigos-de-ajuste-c195-c197-reflexo-e-credito-presumido]], [[apuracao-sub-apuracao-e-contabilizacao]] |
| 56891545929235 | Como configurar o reflexo sobre o Diferencial de alíquotas calculado pelo Configurador de Tributos (ant. 56520972149395) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891545929235 | 2026-12-04 | [[codigos-de-ajuste-c195-c197-reflexo-e-credito-presumido]], [[apuracao-sub-apuracao-e-contabilizacao]] |
| 56867215265427 | Como configurar o código de reflexo | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867215265427 | 2026-12-04 | [[codigos-de-ajuste-c195-c197-reflexo-e-credito-presumido]], [[apuracao-sub-apuracao-e-contabilizacao]] |
| 56892027871635 | Como configurar o crédito presumido (ant. 56521015273363) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892027871635 | 2026-12-04 | [[codigos-de-ajuste-c195-c197-reflexo-e-credito-presumido]] |
| 56863441868307 | Como usar a Sub Apuração junto com o configurador de tributos (ant. 56520983189395) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863441868307 | 2026-12-09 | [[apuracao-sub-apuracao-e-contabilizacao]], [[campos-da-tes-que-permanecem]], [[parametros-mv-citados-nos-artigos]] |
| 56867249772179 | ERROR.LOG ao abrir o Configurador de Tributos, chave única na F21 (título resumido; ant. 56520989482771) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56867249772179 | 2026-11-23 | [[erros-e-mensagens-conhecidas]], [[perfis-de-operacao-e-de-origem-destino]] |
| 56520985316627 | ERROR.LOG cannot find function CHARGECK2 | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520985316627 | 2026-10-17 | [[erros-e-mensagens-conhecidas]], [[versoes-e-releases-suportadas]] |
| 56892870811795 | Help: Intervalo de Vigência ao alterar regra financeira (título resumido; ant. 56521381206419) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892870811795 | 2026-12-04 | [[erros-e-mensagens-conhecidas]] |
| 56891782219667 | Help: ABFATGER na regra de título (título resumido; ant. 56521381141267) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891782219667 | 2026-12-04 | [[erros-e-mensagens-conhecidas]] |
| 56892052137491 | Help: FOO_NOPRINC (título resumido; ant. 56521427553555) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892052137491 | 2026-12-04 | [[erros-e-mensagens-conhecidas]] |
| 56863288763155 | Alert F24TITTIP ao informar o tipo em FKL_TIPO (título resumido) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863288763155 | 2026-12-09 | [[erros-e-mensagens-conhecidas]], [[parametros-mv-citados-nos-artigos]] |
| 56892559366547 | Tipos FE-, FC- e CID não aparecem em FKL_TIPO (título resumido) | https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892559366547 | 2026-12-06 | [[erros-e-mensagens-conhecidas]] |

### Artigos localizados e não lidos em detalhe

Não há fato extraído destes artigos; ficam como fila de leitura.

| Assunto | Números |
|---|---|
| ICMS diferido | 56863160397715, 57811851161619, 57810984728723, 56892605433363, 56893817923347 |
| Isenção e cBenef | 56891932369427, 56894176816659, 56893241453203 |
| ICMS-ST e GNRE | 56857102166547 |
| DIFAL | 56865043510163, 56892255733139, 56891592752531, 58204078254739, 56892389334547, 56891586876435 |
| PIS e COFINS | 56892015988627, 56891856209043 |
| ISS | 56520972644499 |
| Retenções | 56867404004499 (IRRF), 56890987930899 (FUNRURAL), 56521428349459 |
| Monofásico | 56867238092819, 56867239792659, 56846175848979, 56521015864211, 56867291540371 |
| Regra financeira | 56892777025683 e demais artigos de SIGAFIN sobre regra de título, dedução, tabela progressiva, cumulatividade, vencimento e fato gerador |
| Simples Nacional (outra rotina) | 56864999304467 |
| SIGAEIC por tributo | artigos de PIS, COFINS, CBS e IBS vistos só no resumo da busca |

## Tabelas citadas

| Grupo | Tabelas |
|---|---|
| Perfis | F20, F21, F22, F23, F24, F25, F26, CIO |
| Regras de cálculo | F27 (base), F28 (alíquota), F2B (regra tributária), CIN (fórmulas), F2C (de/para de ID TOTVS), F2E (tributo) |
| Regras por NCM e por serviço | CIS, CIT, CIU, CIX, CIY |
| Escrituração | CJ0, CJ1, CJ2, CJ3, CI1 (IndOp) |
| Ajustes, mensagens e guias | CJ4, CJ5, CJ6, CJ7, CJ8, CJ9, CJA, CJL, CDV |
| Resultado do cálculo | F2D, F2F, CD2, SF3, SFT, SD1, SD2, SF1, SF2 |
| Apuração | F2G, F2H, F2I, F2J, F2K, F2L, F2M, F2N |
| Financeiro | FKK, FKL, FK0, FOI, FOJ, FOK, FOO, SE2 |
| Cadastros de apoio | SA1, SA2, SB1, SYD, SF4, SX5, SX6 |

A descrição de cada tabela está em [[tabelas-do-configurador-de-tributos]]. Não há nota por tabela.

## Lacunas

### Assuntos sem artigo localizado

1. **Simples Nacional no Configurador** (CSOSN, crédito de ICMS, compras de fornecedor do Simples). Só há a menção de que CRT 1, 2 e 4 virão em nota técnica futura.
2. **Imposto Seletivo (IS).** Nenhum artigo.
3. **Tributo calculado em dobro** (TES e Configurador ao mesmo tempo) tratado como erro.
4. **Rotina de apuração de tributos genéricos** e a coluna "regra de apuração" da planilha: só se conhece a lista de tabelas (F2G a F2N).
5. **Majoração de alíquota**: nenhuma menção ao campo nem exemplo.
6. **Pauta**: um único exemplo (ICMS-ST no DF); nada sobre pauta de IPI, PIS ou COFINS.
7. **CST de devolução**: como preencher e quando é usado; o artigo existente só registra a queixa.
8. **Crédito presumido de IBS e CBS**, alíquota zero, exportação e regimes específicos da reforma.
9. **Apuração e SPED de IBS e CBS**; EFD-Contribuições com PIS e COFINS do Configurador.
10. **Conversão do CFOP do fornecedor para o CFOP de entrada** no Importador XML; CT-e e NFS-e de entrada.
11. **Regra de desempate** quando dois perfis ou duas regras cobrem a mesma operação.
12. **Tabela completa de IDs TOTVS** e de operandos (`O:`, `I:`, `VAL:`, `A:`, `T:ALQ:`).
13. **Modo de compartilhamento padrão** de cada tabela na instalação.
14. **Caminho do simulador** dentro do FISA170.

### Incertezas a confirmar no fonte ou no TDN

1. **Código do status da regra** (`F2B_STATUS`): dois artigos dizem que 2 é "Aprovado"; um terceiro diz "1 - Aprovado; 2 - Em Teste".
2. **Grafia do operando de alíquota**: `T:ALQ:` em um artigo, `T:ALIQ:` misturado em outro.
3. **Opções do campo de total da nota e duplicata** na escrituração: aparecem "Sem Ação", "soma no total da nota e duplicata" e o valor "6", sem a lista completa.
4. **Forma de digitar a redução de base** (percentual reduzido ou percentual que permanece).
5. **Nome técnico** dos campos de diferimento e de cClassTrib na CJ2 e dos campos da regra de ajuste (CJ9, CJA).
6. **Relação entre `F2B_REGRA` e `CJ2_CODIGO`**.
7. **Perfis 000002, 000050 e 000051**: se existem em toda instalação.
8. **Erros dos próprios artigos** registrados nas notas: diferimento (127,06), monofásico (47,28), parcela reduzida (350 + 350), ICMS-ST "soma" com sinal de menos, CST 40 contra 41 no XML de isenção, cClassTrib "2000024", FECPIP contra FECPIC, TA0002 repetido para IBSMUN.

### Limites do levantamento

- Imagens dos artigos não lidas.
- Dois artigos lidos parcialmente (56520999067795 e 56863648448659).
- Metade final da listagem da busca por "FISA170" não percorrida.
- Leituras do TDN indicadas pelos artigos não feitas; os identificadores de página estão na seção Fontes de cada nota.
- As notas `[[fisa160]]` e `[[fisa170]]`, citadas em duas notas, pertencem a outra pasta do cofre.

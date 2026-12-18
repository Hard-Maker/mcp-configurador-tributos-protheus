---
titulo: Revisão independente das notas de 30-fontes (2026-12-18)
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: FisTribGen, QryTribGen, AddTrbGen, FisGrvTrbGen, ChkTribLeg, FisPosTLeg, FisTGVldVal, ValOperPri, xFisExecNPI, FisLivroTG, FisDevTrbGen, FisLoadTG, FisTgArred, FisRetTG"
  - "Fonte: Livros Fiscais/matxfis.prx :: MaFisIni, MaFisRecal, MaFisEspOri"
  - "Fonte: Livros Fiscais/mata930.prx :: laços de reprocessamento de entrada e de saída"
  - "Fonte: Livros Fiscais/FISXICMS.prw :: ICMSConf"
  - "Fonte: Livros Fiscais/IMPXFIS.prw :: xFisCDA e chamada de BusCodLan"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FSA160Grava, RetPercDif, ValidateStatus, approvRule"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW, FISA161.PRW, FISA162.PRW"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160B.PRW :: PosVldCIU, ChkOriDest, ChkOriPrd"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Formula/FisCompFor.prw :: xFisTpForm"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regra Ajuste de Lançamento/CALCODLAN.PRW :: BusCodLan"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Simulador/backoffice.fiscal.calculation.service.tlpp"
  - "Fonte: Livros Fiscais/Classificacao_Tributaria/Integracoes/backoffice.fiscal.classification.config.regras.tlpp :: IntegraRegras"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/MATA140I.PRW :: ImpXML_NFe"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: MontaSD1, ColAtuImp, ColConDHJ, COMCOLIMP"
  - "Fonte: Rdmake Padrao/expedicao/sped nf-e/nfesefaz.prw :: XmlNfeSef, retaBenef"
tags: [configurador-tributos, revisao, auditoria, qualidade-das-notas]
---

# Revisão independente das notas de 30-fontes (2026-12-18)

## Resumo

Auditoria por amostragem dirigida das notas de `conhecimento/30-fontes/` contra os fontes da release 12.1.2510. Foram conferidos 17 itens de maior impacto, mais a coerência entre as quatro subpastas e com `10-conceitos-tdn/` e `20-faq-totvs/`, e a higiene (blocos de código e dado de cliente). Tudo aqui vem de leitura de fonte; nada foi executado em ambiente.

Resultado dos 17 itens: 11 confirmados, 2 corrigidos, 4 parcialmente sustentados (corrigidos na parte que faltava). Nenhum item inteiro ficou não verificável; uma subafirmação do item 8 depende do dicionário e não pôde ser decidida.

Notas alteradas (todas mantidas em `estado: rascunho`, `revisao: 2026-12-18`):

- `motor-de-calculo/enquadramento-de-regras.md`
- `motor-de-calculo/configurador-x-tes-legado.md`
- `motor-de-calculo/escrituracao-diferimento-e-parcela-reduzida.md`
- `regras-e-cadastros/status-e-aprovacao-de-regras.md`
- `regras-e-cadastros/vigencia-historico-e-bloqueios.md`
- `regras-e-cadastros/aliquota-ncm-mva-pauta-majoracao.md`
- `perfis-e-facilitadores/importacao-em-massa.md`
- `escrituracao-apuracao-integracoes/fisa170a.md`
- `escrituracao-apuracao-integracoes/simulador-como-validador.md`
- `escrituracao-apuracao-integracoes/simulador-rotas-rest.md`
- `escrituracao-apuracao-integracoes/cfop-de-entrada-na-importacao-de-xml.md`
- `escrituracao-apuracao-integracoes/conversao-de-produto-do-fornecedor.md`

## Itens conferidos

| # | Afirmação (resumida) | Nota | Veredito | Fonte conferido | O que foi alterado |
|---|---|---|---|---|---|
| 1 | Pré-condições do enquadramento: `NF_CALCTG`, `NF_TEMF2B`, participante em algum perfil (`NF_PERF_PART`), campos-chave do item; lista de campos que refazem a consulta; sem regra o legado vale e não há aviso | `motor-de-calculo/enquadramento-de-regras.md` | Parcialmente sustentada | `CONFXFIS.prw :: FisTribGen`; `matxfis.prx :: MaFisIni`, `MaFisRecal` | Núcleo confirmado. Acrescentada a exceção: devolução ou beneficiamento com item de origem carrega os tributos por `FisDevTrbGen` sem testar `NF_PERF_PART`; o "desliga para o documento inteiro" passou a falar do enquadramento de regras |
| 2 | Duas regras do mesmo tributo no item são ambas calculadas e gravadas; a primeira alimenta o legado, a última resolve operandos; lista de tributos legados substituíveis; `ICMSConf` copia base, alíquota, valor, CST e diferimento | `motor-de-calculo/enquadramento-de-regras.md`, `configurador-x-tes-legado.md` | Parcialmente sustentada | `CONFXFIS.prw :: AddTrbGen`, `FisGrvTrbGen`, `ChkTribLeg`, `FisPosTLeg`, `FisTGVldVal`, `BldValTrib`, `ListTrbLeg`; `FISXICMS.prw :: ICMSConf` | "Ambas gravadas" passou a ser condicionado: `F2D` só recebe a regra com base ou valor maior que zero, dedução por dependente, marca de valor zero ou IBS/CBS com incidência tributada. Acrescentado que `ChkTribLeg` avalia só a primeira regra do ID |
| 3 | Prefixos de operando (`O:`, `B:`, `A:`, `V:`, `U:`, `BAS:`, `ALQ:`, `VAL:`, `I:`, `ISE:`, `OUT:`, `DIF:`, `MAIOR`, `MENOR`); `I:MVA` = 1 + MVA/100 só com MVA maior que zero; `I:PERC_DIFERIMENTO`; resultado nunca negativo | `motor-de-calculo/operandos-de-formula.md` | Confirmada | `FisCompFor.prw :: xFisTpForm`; `CONFXFIS.prw :: ValOperPri`, `xFisExecNPI` | Nada |
| 4 | O livro recebe o valor do tributo sem subtrair o diferido; diferido integral ou proporcional; parcela reduzida vai para isento ou outros conforme a escrituração | `motor-de-calculo/escrituracao-diferimento-e-parcela-reduzida.md` | Confirmada | `CONFXFIS.prw :: FisLivroTG`, `FisCalcDifer`, `FisSumTG` | Acrescentada a precisão de que a tela da regra insere `I:PERC_DIFERIMENTO` sozinha quando a escrituração tem percentual (`FISA160.PRW`, `RetPercDif`); as notas de `regras-e-cadastros` já diziam isso |
| 5 | Devolução carrega `F2D` da nota de origem, proporcionaliza por quantidade e usa `CJ2_CSTDEV` da versão de escrituração gravada na origem | `motor-de-calculo/devolucao-cst-e-escrituracao.md` | Confirmada | `CONFXFIS.prw :: FisDevTrbGen`, `FisLoadTG`, `AddTrbGen`; `matxfis.prx :: MaFisEspOri` | Nada |
| 6 | `F2B_RND`: 1 arredonda, 2 trunca, 3 norma ABNT; vazio vale 1 | `motor-de-calculo/arredondamento-dos-tributos.md` | Confirmada | `CONFXFIS.prw :: AddTrbGen`, `FisTgArred` | Nada |
| 7 | Regra em teste (`F2B_STATUS = 1`) fica fora do cálculo real; aprovação é de mão única na tela e arrasta dependentes | `motor-de-calculo/enquadramento-de-regras.md`, `regras-e-cadastros/status-e-aprovacao-de-regras.md` | Confirmada | `CONFXFIS.prw :: QryTribGen` (filtro `F2B_STATUS <> '1'` quando a chamada não pede teste); `FISA160.PRW :: ValidateStatus`, `approvRule`; `calculation.service.tlpp`; `mata930.prx` | Três notas tratavam o efeito no cálculo como incerto; passaram a citar o código (ver "Contradições"). Em "A validar" entrou `FisRetTG`, que lista regras com retenção sem filtrar status |
| 8 | Vigência obrigatória; versão da regra só quando já usada em documento e a mudança não é só descrição; exclusão bloqueada só em base e alíquota | `regras-e-cadastros/vigencia-historico-e-bloqueios.md` | Parcialmente sustentada | `FISA160.PRW :: FSA160Grava`, `FuncObrig`; `FISA161.PRW`; `FISA162.PRW`; `FISA178.PRW` | Versão e exclusão confirmadas. Obrigatoriedade de `F2B_VIGINI` não é decidível no fonte (dicionário); já estava em "A validar". Acrescentado que fora das rotinas de regra há outros bloqueios por uso (`FISA178`, API de perfis) |
| 9 | Regra de escrituração: opções de total da nota e de incidência; CST e classificação tributária mutuamente exclusivos; CCT derivado | `regras-e-cadastros/fisa160j.md` | Confirmada | `FISA160J.PRW :: x160JTotDp`, `FSA160JINC` e estrutura da view | Nada |
| 10 | Regras por NCM: curingas `**` de UF e `*` de origem; conflito de vigência entre linhas; opções de alíquota e pauta do NCM | `regras-e-cadastros/fisa160b.md` | Confirmada | `FISA160B.PRW :: PosVldCIU`, `ChkOriDest`, `ChkOriPrd`; `CONFXFIS.prw :: QryTribGen` | Nada nesta nota. A nota do motor dizia "origem do produto (ou `*`)" para os quatro tipos; corrigida: MVA exige origem igual ou `*`, os demais aceitam também vazio |
| 11 | Perfis: CFOP e UF por igualdade; `TODOS` em participante, produto, tipo de operação e código de ISS; `F24_CODNCM` não participa do cálculo | `perfis-e-facilitadores/excecoes-em-perfis.md`, `fisa163.md` a `fisa166.md` | Confirmada | `CONFXFIS.prw :: QryTribGen`; `FISA166.PRW` (campo removido da tela) | Nada |
| 12 | API REST de perfis cobre só participante e produto; limiar de 1000 para gravação em lote | `perfis-e-facilitadores/api-rest-perfis.md` | Confirmada | controllers e `participant.service.tlpp` da pasta `Perfis` | Nada. A URL base de participante não foi aberta (a de produto sim) |
| 13 | Não há rotina padrão que crie regras ou perfis em massa; `IntegraRegras` ficaria na pasta `Integracoes` do Configurador, com origem dos dados não verificada | `perfis-e-facilitadores/importacao-em-massa.md` | Corrigida | `Classificacao_Tributaria/Integracoes/backoffice.fiscal.classification.config.regras.tlpp :: IntegraRegras` e classes de gravação da mesma pasta | Ver "Correções principais" |
| 14 | Carga de IBS/CBS cria regras `CBSFED` e `IBSEST` com vigência de 2026 e status em teste, sem regravar o que já existe | `perfis-e-facilitadores/fisa160n.md` | Confirmada | `FISA160N.PRW :: buildRules`, `saveRule` | Nada |
| 15 | Simulador: três rotas POST e 21 GET; `regrateste = T`; não grava nada | `escrituracao-apuracao-integracoes/simulador-rotas-rest.md`, `fisa170a.md`, `simulador-como-validador.md` | Parcialmente sustentada | pasta `Simulador`; `mata930.prx` | Rotas e ausência de gravação confirmadas. Acrescentada a ressalva: na comparação com nota os pontos de entrada `MTA930F1` e `MTA930F2` continuam sendo executados |
| 16 | CFOP do XML vai para `DT_CODCFOP` sem conversão; o CFOP de entrada (`DT_CODCFEN`) vem da TES; `D1_CF` só é enviado se começar com dígito menor que 5 | `escrituracao-apuracao-integracoes/cfop-de-entrada-na-importacao-de-xml.md` | Corrigida (citação) | `MATA140I.PRW :: ImpXML_NFe`; `Genéricos/COMXCOL.PRW :: MontaSD1`, `ColAtuImp`, `ColConDHJ`, `COMCOLIMP` | Conteúdo confirmado. O caminho do fonte estava errado (`Totvs Colaboração/`, pasta que não existe); trocado para `Genéricos/` nesta nota e em `conversao-de-produto-do-fornecedor.md` |
| 17 | Não há campo de cBenef no Configurador; ele sai do código de lançamento gravado em `CDA`/`CDV` pela regra de ajuste, e a NF-e lê essas tabelas conforme a UF e `MV_CODCST` | `escrituracao-apuracao-integracoes/codigos-de-ajuste-e-cbenef.md` | Confirmada | `CALCODLAN.PRW :: BusCodLan`; `IMPXFIS.prw`; `nfesefaz.prw :: XmlNfeSef`, `retaBenef` | Nada. Detalhe não editado: o lançamento é gerado quando o valor **ou** o "outro valor" (`CJA_VLOUTR`) é maior que zero |

Itens (a), (b) e (c) do enunciado já tinham sido conferidos por outra pessoa. De passagem, os três foram vistos de novo e conferem: (a) não há `ORDER BY` em `QryTribGen`; (b) `F24_CDPROD` é comparado com o produto ou `TODOS`; (c) `xFisExecNPI` nunca devolve resultado negativo.

## Correções principais

- **Importação em massa (item 13).** Antes: `IntegraRegras` seria da pasta `Integracoes` do Configurador e não se sabia a origem dos dados. O código: é método da classe `FISGetRegrasClassificador`, do Classificador Tributário (`Livros Fiscais/Classificacao_Tributaria/`), que recebe regras de um serviço externo licenciado e grava pelos modelos `FISA160`, `FISA161`, `FISA162`, `FISA160J`, `FISA160B`, `FISA163` e `FISA165`. Continua verdadeiro que nenhuma rotina padrão lê planilha ou arquivo para criar regras; mas existe gravação automática pelos modelos, o que interessa ao projeto.
- **Duas regras do mesmo tributo (item 2).** Antes: "ambas calculadas e ambas gravadas". O código: ambas calculadas; cada uma só vai para `F2D` se tiver base ou valor (ou marca de valor zero, dedução por dependente, IBS/CBS tributado). E a decisão de assumir o tributo legado olha só a primeira regra do ID.
- **Participante fora de qualquer perfil (item 1).** Antes: desliga o Configurador para o documento inteiro. O código: desliga a consulta de regras; a devolução com item de origem carrega os tributos da nota original sem esse teste.
- **Origem do produto nas regras por NCM (item 10).** Antes: origem igual ou `*` para todos os tipos. O código: a MVA exige origem igual ou `*`; pauta, majoração e alíquota aceitam também origem vazia.
- **Regra em teste (item 7).** Antes: três notas diziam não saber se o motor ignora regra em teste. O código: `QryTribGen` filtra `F2B_STATUS <> '1'` quando o campo existe e a chamada não pede teste.
- **Simulador não grava (item 15).** Antes: pode rodar em produção sem gravar nada. O código: as gravações do `MATA930` são suprimidas, mas `MTA930F1` e `MTA930F2` continuam rodando; customização nesses pontos executa na simulação.
- **Caminho do `COMXCOL.PRW` (item 16).** Antes: `Gestão de Compras/Totvs Colaboração/`. Real: `Gestão de Compras/Genéricos/`.

## Contradições entre notas

1. **Efeito do status no cálculo.** `regras-e-cadastros/status-e-aprovacao-de-regras.md`, `escrituracao-apuracao-integracoes/fisa170a.md` e `simulador-como-validador.md` tratavam como dúvida ou inferência o que `motor-de-calculo/enquadramento-de-regras.md` e `perfis-e-facilitadores/fisa160n.md` afirmavam por código. Resolvido nas três notas. O `_indice.md` de `regras-e-cadastros` ainda lista o ponto como lacuna (índices não foram editados).
2. **Índices `I:` das regras por NCM.** `regras-e-cadastros/aliquota-ncm-mva-pauta-majoracao.md` marcava como inferência o prefixo e a leitura dos índices e deixava em "A validar" a escolha da linha `CIU`, a unidade de `CIU_MARGEM` e `I:ALQ_SERVICO`; `motor-de-calculo/operandos-de-formula.md` já respondia por código. Resolvido na nota de regras.
3. **Duplicidade de linhas `CIU`.** `motor-de-calculo/enquadramento-de-regras.md` pedia verificar se o cadastro impede; `regras-e-cadastros/fisa160b.md` já descrevia `PosVldCIU`. Resolvido na nota do motor, com a ressalva de registros gravados fora da tela.
4. **Origem do produto vazia na `CIU`.** Nota do motor incompleta frente a `fisa160b.md` e ao código. Resolvido.
5. **Local de `IntegraRegras`.** `perfis-e-facilitadores/importacao-em-massa.md` contra o fonte. Resolvido.
6. **Caminho do `COMXCOL.PRW`.** `comxcol.md` cita `Genéricos/` (correto); `cfop-de-entrada-na-importacao-de-xml.md` e `conversao-de-produto-do-fornecedor.md` citavam `Totvs Colaboração/`. Resolvido nas duas notas. O `_indice.md` de `escrituracao-apuracao-integracoes` ainda traz o caminho antigo (linhas ~16 e ~225).
7. **Diferimento.** Sem contradição, mas com ênfase diferente: a nota do motor dizia que a fórmula "precisa conter" o operando; as de `regras-e-cadastros` dizem que a tela o insere. Harmonizado na nota do motor.

## Comparação com TDN e FAQ

Feita por amostragem nos cinco temas pedidos. Divergências registradas em "A validar" das notas de código:

| Tema | TDN/FAQ | Código | Onde ficou registrado |
|---|---|---|---|
| Convivência com a TES | O Configurador prevalece sempre que o tributo está nos dois lugares | Só assume o tributo se a regra resultar em base ou valor, `O:ZERO`, carga de documento, ou IBS/CBS tributado; senão o legado continua | `motor-de-calculo/configurador-x-tes-legado.md` |
| Códigos do status | Um artigo da FAQ inverte ("1 - Aprovado; 2 - Em Teste") | `1` teste, `2` aprovada | `regras-e-cadastros/status-e-aprovacao-de-regras.md` |
| Release do status | TDN: 12.1.2510; FAQ: 12.1.2310 | O motor testa o campo a partir da 12.1.2410 | idem |
| Aprovação sem volta | FAQ: não há retorno para teste | O bloqueio lido é da tela; gravação automática não foi verificada | idem |

Sem divergência encontrada: prioridade entre regras (TDN e FAQ não descrevem desempate; o código não tem nenhum), CST de devolução (FAQ e código concordam que vale a versão da escrituração gravada no documento de origem), perfis não aplicados na devolução, tipo de operação `TODOS` exigindo o CFOP, uma regra por NCM, tabelas de gravação (`F2D` com o código da regra, mais de um registro por item), diferimento parcial (o exemplo da FAQ bate com o fator `1 − percentual/100`), carga de IBS/CBS em teste com vigência de 2026.

Nuance não registrada em nota: a FAQ sugere que todo tributo calculado vai para `F2D`; pelo código, regra com base e valor zero sem marca não gera registro (já descrito no item 2).

## Higiene

- Blocos de código: varredura das 84 notas de `30-fontes/` não encontrou bloco cercado com mais de 8 linhas.
- Dado de cliente: busca por CNPJ, CPF, sequências de 14 e de 44 dígitos, sufixos de razão social, e-mail e caminhos locais não encontrou ocorrência. A busca é por padrão de texto; não substitui leitura.
- Frontmatter: todas as 84 notas estão em `estado: rascunho`; 29 ainda têm `revisao: 2026-12-17` (não foram tocadas).

## O que não foi coberto

- Cerca de 60 das 84 notas não foram lidas por inteiro; a revisão foi dirigida aos 17 itens e às notas vizinhas.
- Nada foi executado em ambiente. Tudo que depende de dicionário (`SX3`), como a obrigatoriedade de `F2B_VIGINI`, segue em aberto.
- Quem pede regras em teste ao motor: a busca cobriu só `Livros Fiscais` (ali, apenas o simulador liga o indicador); a varredura das demais pastas do ERP não terminou no tempo disponível.
- API de perfis: URL base de participante e a recusa de exclusão de perfil citado em regra foram lidas só na nota.
- Classificador Tributário: não foi verificado com que status as regras nascem nem os requisitos de uso; a pasta não tem nota própria em `30-fontes/`.
- FAQ "a `CJ3` só é gravada se houver regra de escrituração vinculada": não conferido no fonte.
- cBenef: gravação campo a campo de `CDA`/`CDV` em `xFisCDA`, e NFC-e e CT-e, não conferidos.
- Comparação com TDN e FAQ limitada aos cinco temas; os demais temas dessas pastas não foram cruzados.
- Arquivos `_indice.md` não foram editados; dois deles carregam pontos já resolvidos (lacuna do status em `regras-e-cadastros`; caminho do `COMXCOL.PRW` em `escrituracao-apuracao-integracoes`).

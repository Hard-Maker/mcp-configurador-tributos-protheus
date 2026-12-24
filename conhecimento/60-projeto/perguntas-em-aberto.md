---
titulo: Perguntas em aberto
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-24
fontes: []
tags: [projeto, perguntas]
---


# Perguntas em aberto

Dúvidas que travam alguma decisão. Cada uma tem dono; sai da lista quando vira decisão ou nota. Perguntas sobre um cliente ficam na pasta do cliente, não aqui.

## Para o responsável pelo projeto

| # | Pergunta | Por que importa |
| --- | --- | --- |
| P1 | O modelo em branco da planilha traz nome de cliente no nome da primeira aba e nos metadados do arquivo. Pode ser versionado assim, ou entra uma cópia limpa? | O repositório não deve ter dado de cliente. Ver [[estrutura-da-planilha-modelo]]. |
| P2 | A skill para o Claude Code está construída. A equipe usa outros assistentes que justifiquem o servidor MCP? O conector de ERP que a equipe já usa pode publicar estas ferramentas? | Define a segunda porta da etapa 8 do [[roteiro]]. Ver [[2026-12-17-arquitetura-da-ferramenta]] e [[2026-12-19-skill-como-plugin-do-claude-code]]. |
| P3 | O TDN recusou leitura automática. Há exportação das páginas, ou acesso autenticado, para conferir as notas de `10-conceitos-tdn`? | Essas notas vêm de trechos de busca, não de páginas lidas inteiras. Ver [[10-conceitos-tdn/_indice\|índice dos conceitos]]. |
| P4 | Há ambiente de homologação com o Configurador ativo para testar no simulador? | Várias afirmações sobre o motor vêm só de leitura de código. |
| P5 | A planilha gerada deve trazer a lista de produtos de cada perfil, ou só a regra (por NCM) para montá-la no facilitador? | O ERP casa perfil de produto por código de produto. Ver [[fisa166]] e [[fisa171]]. |
| P6 | A planilha modelo não tem coluna de vigência inicial, que o cadastro exige. Acrescentar ao modelo? | Ver [[vigencia-historico-e-bloqueios]]. |
| P7 | Os textos das perguntas ao Fiscal em `motor/dados/perguntas.json` e o `pendencias-para-o-fiscal.md` de um lote estão bons para levar ao cliente? | Travam a primeira versão da skill. Ver [[roteiro]], etapa 8. |
| P8 | O FCP do ICMS próprio (FECPIC) e o FCP-ST (FCPST) só saem na aba Regras por NCM. A Jornada Unificada deve ganhar linhas desses tributos? | Sem a regra na Jornada, a alíquota por NCM não é usada no cálculo. Hoje o resumo só avisa (`NCM_SEM_REGRA_NA_JORNADA`). Ver [[2026-12-21-regra-de-levantamento-por-ncm]]. |
| P9 | Planilhas já entregues usam FECPIC na linha do FCP do diferencial. Elas serão corrigidas para FCPCMP, ou a revisão deve aceitar os dois códigos? | A revisão passou a ler FECPIC pelo `pFCP` e mostra essa linha sem item. Ver [[triagem-da-jornada]]. |

## Sobre o ERP, a confirmar em base ou com a TOTVS

| # | Pergunta | Onde está a leitura atual |
| --- | --- | --- |
| E1 | Duas regras do mesmo tributo enquadradas no mesmo item: as duas são calculadas e, com base ou valor, gravadas; a checagem contra o legado olha só a primeira. Confirmar o efeito no livro e no título em base. | [[enquadramento-de-regras]], [[configurador-x-tes-legado]] |
| E2 | `VAL:IPI` vale zero quando o IPI vem da TES e não de regra do Configurador? | [[operandos-de-formula]] |
| E3 | Qual o parâmetro ou condição que ativa o Configurador por rotina? Não foi localizado parâmetro de ativação. | [[configurador-x-tes-legado]] |
| E4 | Como o CFOP de entrada é atribuído na importação do XML de terceiros? | [[cfop-de-entrada-na-importacao-de-xml]] |
| E5 | Os códigos CBSREG, IBSERG e IBSMRG correspondem à tributação regular informada no XML? | [[triagem-da-jornada]] |
| E6 | O Classificador Tributário grava regras pelos modelos das telas a partir de um serviço externo licenciado. Com que status as regras nascem, e o cliente tem esse serviço? | [[importacao-em-massa]] |
| E8 | Na rota de comparação do simulador, pontos de entrada do reprocessamento continuam executando. Há customização nesses pontos no ambiente do cliente? | [[simulador-rotas-rest]] |
| E7 | Diferimento de 100% e parcela reduzida: o que vai para cada coluna do livro? | [[escrituracao-diferimento-e-parcela-reduzida]] |

## Vindas dos testes do primeiro projeto

Sem resposta registrada. Não usar como regra.

| # | Pergunta | Situação em 24/12/2026 |
| --- | --- | --- |
| T1 | O cadastro é recusado com "já existe a regra", e a regra não é achada. Onde ela está? | Sem resposta. |
| T2 | O mesmo CST com operação diferente pede outro cadastro? | Respondido por ligação, não registrado. |
| T3 | Parte dos tributos veio da TES e IBS e CBS vieram do Configurador, no mesmo pedido. Por quê? | Causa não registrada. Muitas regras estavam em teste na véspera; a relação não foi confirmada `[hipótese]`. |
| T4 | IBS e CBS ausentes, com os demais certos. | Causa não registrada. |
| T5 | Escrituração de IPI na entrada e COFINS de entrada. | Sem desfecho. |
| T6 | Excluir o IPI da base de IBS e CBS. | Pedido de cliente, com chamado na TOTVS. |
| T7 | Incluir IBS e CBS na base do ICMS e zerar o IPI a partir de 2027. | Pedidos de cliente, em validação. Não é regra legal afirmada aqui. |
| T8 | DIFAL: ponto a confirmar com a contabilidade do cliente. | Em aberto. |
| T9 | Existe parâmetro que corrige vários cadastros de uma vez? | Sem resposta. |
| T10 | O cliente consegue testar e ajustar sozinho? | Pediu capacitação; prever material de apoio. |
| T11 | Qual é a fórmula de base "valor aduaneiro (DUIMP)" para os tributos da importação? | Não localizada entre as fórmulas. |

## Sobre o método

| # | Pergunta | Onde |
| --- | --- | --- |
| M1 | O recorte que reproduz a aba Regras por NCM (só modelo 55, sem NCM zerada, sem devolução de emissão própria) vale para outros clientes? | [[reconstrucao-de-aliquotas-por-ncm]] |
| M2 | A chave de cenário deve levar o par de UFs por padrão? | [[criterios-de-cenario]] |
| M3 | "Gera duplicata" pode ser sugerido pela forma de pagamento? | [[mapa-tributario-por-cenario]] |
| M4 | ICMS-ST sem `pMVAST` no XML (modalidade de base 6, por exemplo): a linha fica com a MVA em branco. O Fiscal informa a margem, ou esses casos são pauta e pedem outra coluna? | [[levantamento-de-regras-por-ncm]] |

## Fontes

- Pendências levantadas nas sessões de 17, 18, 19 e 21/12/2026.
- `docs/especificacoes/2026-12-24-regras-aprendidas-nos-testes.md`, seções 1 e 5 (T1 a T11).

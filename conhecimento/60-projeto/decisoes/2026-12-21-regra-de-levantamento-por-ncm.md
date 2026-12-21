---
titulo: A aba Regras por NCM segue a regra de levantamento por NCM da equipe
tipo: decisao
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-21
situacao: vigente
aprovado_por: Sergio Artero (21/12/2026)
fontes:
  - "Regra da equipe, complemento do prompt do analista fiscal, passada pelo Sergio em 21/12/2026"
  - "Especificação: motor/ESPECIFICACAO-GERAR.md, versão 3"
  - "CONFAZ, Convênio s/nº de 15 de dezembro de 1970, Anexo II (CFOP), redação do Ajuste SINIEF 03/24 — https://www.confaz.fazenda.gov.br/legislacao/ajustes/sinief/cfop_cvsn_1-6.24 — acesso em 2026-12-21"
tags: [decisao, gerador, regras-por-ncm, cfop]
---

# A aba Regras por NCM segue a regra de levantamento por NCM da equipe

## Contexto

A equipe identificou um complemento de prompt que melhora o levantamento das regras por NCM e pediu para acrescentá-lo ao projeto. O texto está em [[levantamento-de-regras-por-ncm]]. Ele pede oito tributos (ICMS próprio, IPI, ICMS-ST com MVA, FCP, FCP-ST, DIFAL e Imposto de Importação), a descrição do XML, o status "Regra Criada, Pendente Validação" e a marca VALIDAR na descrição.

O gerador de 18/12/2026 cobria cinco tributos, deixava a descrição pendente em todas as linhas (598 no piloto), gravava o FCP do diferencial como FECPIC e proibia a palavra VALIDAR em qualquer célula. A descrição do CFOP na Jornada também saía pendente em todas as linhas, por falta de uma tabela.

## Decisão

Desenho apresentado ao Sergio e aprovado por ele em 21/12/2026, incluído o uso de FCPCMP:

1. **A aba Regras por NCM segue a regra da equipe.** Tributos ICMS, ICMSST, FECPIC (`pFCP`), FCPST (`pFCPST`), IPI, II, DIFAL e FCPCMP (`pFCPUFDest`). Uma linha por variação de tributo, alíquota, MVA, pauta, UF de origem, UF de destino e origem.
2. **O FCP do diferencial passa a FCPCMP**, na aba NCM e na Jornada. FECPIC fica para o FCP do ICMS próprio.
3. **Status inicial da aba NCM: "Regra Criada, Pendente Validação".** A Jornada mantém o padrão provisório D3.
4. **A descrição é o `xProd` mais frequente da linha**, com as marcas VALIDAR no fim: uma para informação que o XML não confirma, outra para cenário igual com alíquota, MVA ou pauta diferente.
5. **O que o XML não traz fica em branco:** alíquota do II (com `vII ÷ vBC` como sugestão na pendência), MVA sem `pMVAST`, pauta de ICMS-ST e majoração.
6. **A descrição do CFOP vem da tabela do CONFAZ**, convertida por `motor/cfop.py` para `motor/dados/cfop.json`, que entra no git.
7. **A regra não altera o mapeamento geral.** FECPIC e FCPST não geram linha na Jornada.

## Motivo

- A equipe já validou a regra no uso com assistentes; o motor passa a entregar o mesmo, de forma determinística.
- No cadastro do ERP os três FCP são tributos distintos `[código]` ([[fisa168]]), e a saída com diferencial usa ICMS, DIFAL e FCPCMP `[FAQ]` ([[difal-e-fcp]]).
- A tabela de CFOP é pública e oficial. Com ela, 215 pendências do piloto deixam de existir.
- A marca na descrição deixa o alerta à vista de quem abre a planilha, sem depender dos arquivos ao lado.

## Alternativas consideradas

- **Manter a descrição oficial da NCM e deixar o `xProd` de fora**, como o dicionário pedia. Recusada: a regra pede a descrição do XML, e não há tabela de NCM no repositório. A descrição oficial continua possível pelo parâmetro `descricoes_ncm`.
- **Gravar `vII ÷ vBC` como alíquota do II.** Recusada: é alíquota efetiva do item, não a da NCM.
- **Escolher a alíquota ou a MVA mais frequente no conflito.** Recusada: a regra manda manter as linhas e sinalizar.
- **Gerar linhas de FECPIC e FCPST na Jornada.** Fica para decisão posterior: a regra diz que não altera o mapeamento geral.

## Consequência

- A proibição de "VALIDAR" em célula ganha uma exceção: as colunas de descrição (D da aba NCM e G da Jornada).
- No piloto: aba NCM de 598 para 601 linhas (3 de II); 12 linhas com marca; pendências de 1.704 para 895; um conflito novo entre entrada e saída, por MVA diferente.
- A revisão de planilha pronta passa a ler FECPIC pelo `pFCP`. Planilha da equipe que use FECPIC na linha do diferencial aparece com essa linha sem item.
- `versao_gerador` passa a "gerar/2".
- A tabela de CFOP precisa ser refeita quando um Ajuste SINIEF mudar o anexo: salvar a página vigente e rodar `motor/cfop.py`.

## A validar

- Se a Jornada deve ganhar linhas de FECPIC e FCPST.
- Se as planilhas antigas com FECPIC no diferencial serão corrigidas, ou se a revisão deve aceitar os dois códigos.
- A abertura da planilha gerada no Excel, que segue pendente desde 18/12/2026.

## Fontes

- Conversa com o Sergio em 21/12/2026.
- `motor/ESPECIFICACAO-GERAR.md`, versão 3.
- CONFAZ, Anexo II do Convênio s/nº de 1970, acesso em 2026-12-21.

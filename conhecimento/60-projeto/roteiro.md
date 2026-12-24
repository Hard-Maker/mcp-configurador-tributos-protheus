---
titulo: Roteiro do projeto
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-24
fontes: []
tags: [projeto, roteiro]
---


# Roteiro do projeto

Etapas e situação. Atualizar ao fim de cada etapa. O detalhe de cada dia está em `60-projeto/diario/`.

| # | Etapa | Entrega | Situação em 19/12/2026 |
| --- | --- | --- | --- |
| 1 | Base de conhecimento | Notas de TDN, FAQs, leitura dos fontes, planilha modelo e método | Escrita, toda em `rascunho`. As notas do TDN vêm de trechos de busca. |
| 2 | Motor de leitura | `extrair.py`, `localizar.py`, `planilha.py`, com testes | Pronto. |
| 3 | Motor de conferência | `conferir.py` (Regras por NCM, triagem de todos os tributos, piloto, memória de cálculo) e `retrospectiva.py` | Pronto. |
| 4 | Mapa tributário | `mapa.py`: cenários e TSV de 28 colunas | Pronto. Ver [[mapa-tributario-por-cenario]]. |
| 5 | Reanálise do piloto | Relatório restrito comparando com o levantamento original | Feito. O relatório fica na pasta do cliente, fora do cofre. |
| 6 | Revisão independente das notas | Afirmações de maior impacto conferidas contra o fonte; notas passam a `revisado` por decisão de uma pessoa | Primeira rodada feita: 17 afirmações, 11 confirmadas, 2 corrigidas, 4 ajustadas. Cerca de 60 das 84 notas de `30-fontes` não foram lidas por inteiro. Ver [[revisao-independente-2026-12-18]]. |
| 7 | Gerador da planilha | Planilha modelo preenchida a partir dos cenários, com o estado de cada campo | Construído e aceito no piloto em 18/12/2026: `gerar.py` e `xlsx.py`, 78 testes novos, revisão adversarial com 11 achados corrigidos. Especificação em `motor/ESPECIFICACAO-GERAR.md`. Falta abrir a planilha gerada no Excel e as decisões do Sergio sobre os padrões provisórios. |
| 8 | Portas | Skill portátil; servidor MCP; n8n opcional | Skill portátil construída em 19/12/2026, como plugin do Claude Code: [[2026-12-19-skill-como-plugin-do-claude-code]]; especificação em `docs/especificacoes/2026-12-19-skill-portatil.md`. Provada com um lote fictício, fora do repositório; faltam a instalação a partir do GitHub, a rodada com o lote do piloto e a revisão do Sergio nos textos ao Fiscal. Servidor MCP e n8n: a fazer. Arquitetura aprovada em 18/12/2026: [[2026-12-17-arquitetura-da-ferramenta]]. |
| 9 | Validação independente | Rodar em outro período ou outro cliente, sem ajustar o método | A fazer. Ver [[validacao-independente]]. |
| 10 | Teste no ERP | Regras cadastradas em teste, conferidas pelo simulador | Depende de ambiente de homologação. Ver [[simulador-como-validador]]. |

## Como a etapa 7 resolveu cada ponto

O detalhe está em `motor/ESPECIFICACAO-GERAR.md`. Em resumo: uma linha por tributo, sentido e CFOP; com mais de um tratamento na operação, cada linha leva a lista dos produtos exclusivos daquele tratamento; produto com dois tratamentos (ou que aparece com e sem o tributo) não entra em linha e vira pendência `PERFIL_INSEPARAVEL`; o gerador confere que nenhum item cai em duas linhas antes de gravar; o `.xlsx` sai de uma cópia do modelo, com fórmulas, validações e tabelas ajustadas, e é relido antes de ser entregue.

Os pontos de partida eram:

- De cenário para linha da Jornada: uma linha por tributo e por combinação de perfis. Ver [[da-planilha-ao-cadastro]] e [[dicionario-jornada-unificada]].
- Perfil de produto: o ERP casa por código de produto, não por NCM. A planilha gerada precisa levar a lista de produtos de cada perfil, ou a regra para montá-la. Ver [[fisa166]].
- Exceção: não existe "exceto" em perfil. O gerador deve escrever o complemento explícito. Ver [[excecoes-em-perfis]].
- Sobreposição: o motor do ERP calcula todas as regras que enquadram. O gerador deve garantir perfis que não se sobrepõem. Ver [[enquadramento-de-regras]].
- Campos que o XML não informa (financeiro, escrituração, livro) saem como pendentes do Fiscal.
- Gravar `.xlsx` preservando fórmulas, validações e tabelas. Ver [[cuidados-para-gerar-a-planilha]].

## O que mudou no gerador em 21/12/2026

Versão 3 da especificação, decidida em [[2026-12-21-regra-de-levantamento-por-ncm]]: a aba Regras por NCM segue a regra de [[levantamento-de-regras-por-ncm]] (oito tributos, uma linha por variação de alíquota, MVA e pauta, descrição do XML com a marca VALIDAR, status "Regra Criada, Pendente Validação"); o FCP do diferencial passa a FCPCMP; a descrição do CFOP vem da tabela do CONFAZ (`motor/cfop.py` e `motor/dados/cfop.json`). Falta o Sergio conferir a planilha do piloto gerada com essa versão.

## Como a etapa 8 ficou

A skill é o plugin `configurador-tributos`, com a skill `mapeamento` e o script novo `motor/consultar.py`. O que falta para a primeira versão chegar aos analistas:

- O Sergio revisar os textos de `motor/dados/perguntas.json` e o `pendencias-para-o-fiscal.md` de um lote.
- Rodar a skill com o lote do piloto, na pasta do cliente.
- Instalar a partir de um catálogo local, com um lote fictício, usando um `git clone` novo numa pasta temporária como catálogo. Nunca `/plugin marketplace add` na cópia de trabalho: com `"source": "./"`, o `clientes/` (não versionado) iria para o cache do plugin.
- Instalar pelo catálogo do GitHub numa segunda máquina ou conta, de preferência em Windows nativo, com um ciclo de atualização: subir a `version`, atualizar e conferir a versão.

Limites do motor achados ao construir a skill. A etapa 8 não mexe nos scripts existentes, então ficam aqui, a fazer:

| # | Limite | Hoje |
| --- | --- | --- |
| 1 | Lote com notas próprias de outra filial (outro CNPJ): o `gerar.py` sai com código 4, porque a linha REVISAR da aba NCM cai fora de `tbListaEntradaSaida`. | Resolvido em 19/12/2026: o `filtrar.py` roda antes do `extrair.py` e só deixa no lote as notas em que o CNPJ é emitente ou destinatário. Sobra o caso de nota própria sem `tpNF` 0 ou 1, que ainda cai em REVISAR. |
| 2 | Nome de cliente com mais de 11 caracteres: o `gerar.py` sai com código 2, porque com " - Jornada Unificada" o nome da aba passa de 31 caracteres. | A skill pede um nome curto. |
| 3 | A revisão de uma planilha gerada pelo motor marca `LINHA_SEM_ITEM` nas linhas de NFC-e, porque o `conferir.py` deixa a NFC-e de fora. | O `revisao.md` lista a NFC-e entre o que não foi conferido, mas a linha de NFC-e aparece também como ajuste a verificar. |
| 4 | O TSV do `mapa.py` grava valores copiados do XML (descrição, CST, CSOSN, cClassTrib, cEnq, cBenef, CFOP) sem proteção contra fórmula: um valor que comece com `=`, `+`, `-` ou `@` vira fórmula quando o TSV é colado ou aberto no Excel. Um XML de fornecedor preparado poderia usar isso. Achado pela revisão automática de segurança em 19/12/2026. Correção sugerida: prefixar com `'` a célula que comece com esses caracteres e validar os campos de código por padrão, trocando o que não casar por VALIDAR. | Resolvido em parte em 21/12/2026: a célula que começa com esses caracteres ganha o apóstrofo (número com sinal e o traço sozinho ficam como estão). A validação dos campos de código por padrão não foi feita. |

## Cenários de testes e consultas do ERP (24/12/2026)

Plugin 0.4.0, especificação em `docs/especificacoes/2026-12-24-cenarios-de-teste.md`, e 0.5.0, com as regras aprendidas nos testes ([[licoes-da-parametrizacao-e-dos-testes]]). A skill `cenarios-de-teste`, opcional, confere as premissas, pergunta o destino e gera a planilha ou acrescenta numa que o time já usa; a skill `consultas-erp` escreve o SQL e lê os CSVs. Falta:

- Usar as duas skills numa sessão de verdade, com o plugin instalado. Em 24/12/2026 o Claude Code registrou o plugin 0.4.0 com as três skills (`claude --plugin-dir`), mas a invocação não foi provada: a sessão sem interface parou no pedido de permissão.
- Rodar as consultas geradas num ambiente do Protheus: a Q15 nunca foi executada, e a Q03 passou a filtrar pela UF do cenário.
- Conferir na Q10, na Q13 e na Q14 o tipo do documento: em nota de devolução ou beneficiamento, o código gravado em `D1_FORNECE` pode ser de cliente, e em `D2_CLIENTE`, de fornecedor `[inferência]`; a junção com `SA2` ou `SA1` traria o cadastro errado.
- Executar a Q16, a Q17 e a Q18 num ambiente: os nomes vêm dos fontes `[código]`. A Q18 (perfil de operação e CFOP) não estava na especificação; sem ela a regra não se liga ao CFOP do cenário.
- O pré-voo confere só o CFOP e, para linha repetida, perfis de mesmo código. Abrir os perfis de UF, participante e produto (`F21`, `F22`, `F24`) acharia sobreposição entre perfis diferentes.
- Testar o envio ao Google Drive e a escrita numa planilha do Google com a saída do motor.

## Notas citadas e ainda não escritas

Links que hoje não levam a nota nenhuma. São rotinas fora das quatro trilhas lidas; escrever quando a etapa precisar.

| Assunto | Notas |
| --- | --- |
| Motor fiscal geral | `matxfis` |
| Regras financeiras, título e retenção | `fina024rfi`, `fina024tpr`, `fina024tit`, `fina024ded`, `fina024cal`, `fina024vct`, `fina024ret`, `fina024cum`, `fina024va` |
| Documento de entrada e pré-nota | `mata103`, `mata140`, `mata140i`, `mata116i` |
| Outros | `fisa121` |

O bloco financeiro da Jornada (colunas de regra financeira, vencimento, título e retenção) depende das notas `fina024*`: hoje ele está mapeado só por nome de campo.

## Fontes

- Plano aprovado em 17/12/2026 e andamento registrado nos diários.

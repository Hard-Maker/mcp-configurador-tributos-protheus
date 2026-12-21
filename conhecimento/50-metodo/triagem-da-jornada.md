---
titulo: Triagem da Jornada Unificada
tipo: metodo
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-21
fontes:
  - "Método da equipe — levantamento do piloto de ICMS (dezembro de 2026)"
  - "Implementação: motor/conferir.py"
tags: [metodo, jornada, perfis]
---

# Triagem da Jornada Unificada

## Resumo

Para cada linha da Jornada, a triagem procura nos XMLs os itens que poderiam cair naquela regra, usando só os critérios que os dados permitem conferir. O resultado é uma lista de candidatos por linha e uma lista de itens que não encontraram linha. A triagem não prova que a regra está certa.

## O que a triagem confere

| Critério | Coluna da Jornada | Dado do XML |
| --- | --- | --- |
| Emissão própria | — | Modelo 55 emitido pela filial. Nota de terceiros traz o CFOP do fornecedor e não pode ser comparada à coluna CFOP. |
| Sentido | E/S | `tpNF` visto pela filial. |
| Operação | CFOP | `prod/CFOP`. |
| Situação tributária | CST | CST do tributo da linha no item. |
| Classificação tributária | Class trib (cClassTrib) | `cClassTrib`, nas linhas de IBS e CBS. |
| Origem e destino | ORIGEM_DESTINO(UF) | UFs do percurso. |
| Produto | PRODUTO | NCM, origem da mercadoria e código do produto, quando o texto do perfil os cita. |
| Participante | PARTICIPANTE | CNPJ do destinatário, quando o texto do perfil cita um CNPJ ("somente" ou "exceto"). |
| Redução | REDUCAO BC | `pRedBC`, com duas casas. |

A Jornada tem duas colunas com o nome "Participante": a da regra de título e a do perfil. A triagem usa a do grupo de perfis.

## Tributos cobertos

| Tributo da Jornada | Grupo do XML | Situação tributária | Alíquota comparada |
| --- | --- | --- | --- |
| ICMS | `ICMS` | CST | `pICMS` |
| ICMS SIMP.NAC | `ICMS` | CSOSN | `pCredSN` |
| ICMSST | `ICMS`, quando há tags de ST | CST ou CSOSN | `pICMSST` |
| IPI | `IPI` | CST | `pIPI` |
| PIS, COF | `PIS`, `COFINS` | CST | `pPIS`, `pCOFINS` |
| CBSFED, IBSEST, IBSMUN | `IBSCBS` | CST e `cClassTrib` | `pCBS`, `pIBSUF`, `pIBSMun` |
| CBSREG, IBSERG, IBSMRG | `IBSCBS`, grupo de tributação regular | CST e classificação regulares | alíquotas efetivas regulares |
| II | `II` | — | — |
| DIFAL, FCPCMP | `ICMSUFDest` | — | `pICMSUFDest`, `pFCPUFDest` |
| FECPIC, FCPST | `ICMS` | — | `pFCP`, `pFCPST` |

Os três FCP são tributos distintos no cadastro `[código]` ([[fisa168]]): FCPCMP é o FCP do diferencial de alíquotas, FECPIC o do ICMS próprio e FCPST o da substituição. Até 21/12/2026 o motor lia FECPIC pelo `pFCPUFDest`; planilha que use FECPIC na linha do diferencial aparece agora como linha sem item.

Tributo sem leitura no XML do lote (ISS e retenções de serviço tomado, por exemplo) é listado à parte, sem triagem.

Para cada linha com candidatos, a triagem também compara a alíquota: linha com percentual exige o mesmo percentual no item; linha "ZERO" exige item sem alíquota ou com zero; linha que remete à Regra por NCM não é comparada aqui (ver [[reconstrucao-de-aliquotas-por-ncm]]).

## O que a triagem não confere

- **Participante por regime**: o regime tributário do destinatário não vem na nota de emissão própria. "Todos exceto Simples Nacional" e "fornecedores do exterior" ficam por confirmar.
- **Benefício**: `cBenef` informado não comprova enquadramento.
- **Vigência e precedência** entre regras no ERP. Ver [[enquadramento-de-regras]].

## Como o texto do perfil de produto é lido

| Padrão no texto | Leitura ampla | Leitura estrita |
| --- | --- | --- |
| "TODOS" | Qualquer produto. | Igual. |
| "exceto" seguido de NCMs | Exclui os NCMs citados. | Igual. |
| "exceto" sem lista | Não exclui nada. | Exclui os NCMs que aparecem como "somente" nas outras linhas do mesmo CFOP, tributo e sentido. |
| "Somente NCM" seguido de lista | Só os NCMs citados. | Igual. |
| "ORIGEM n" (uma ou mais) | Só itens com aquelas origens da mercadoria. | Igual. |
| "produtos" seguido de códigos | Observação; não restringe. | Só os códigos de produto citados. |
| Redução zero na linha | Não exige nada do item. | Exige item sem redução. |
| "VALIDAR" | Perfil ainda não definido: a linha não pode ser dada como conferida. | Igual. |

Texto livre que não casa com nenhum padrão é reportado, e a linha fica como perfil a confirmar.

## Duas leituras, dois resultados

A triagem roda as duas leituras e entrega as duas contagens de itens sem linha.

- A **ampla** responde "há alguma linha que poderia receber este item?". É a mais tolerante com texto livre.
- A **estrita** responde "se os perfis forem cadastrados como estão escritos, este item cai em alguma regra?". É a que se aproxima do ERP, que compara o perfil cadastrado com o item e não tem prioridade entre regras. Ver [[enquadramento-de-regras]].

A diferença entre as duas é a lista de itens em que o texto do perfil promete uma separação que os dados não confirmam: por exemplo, um NCM listado numa linha de redução que aparece em notas sem redução. Essa lista vai para o Fiscal.

## O que o ERP faz, e por que a triagem é só uma aproximação

- O perfil de produto do ERP é uma lista de **códigos de produto** (ou "TODOS"). O NCM não participa do enquadramento. Texto como "Somente NCM …" precisa virar lista de produtos antes do cadastro. Ver [[fisa166]] e [[da-planilha-ao-cadastro]].
- Não existe "exceto" em perfil: a exceção vira a lista explícita do complemento. Ver [[excecoes-em-perfis]].
- CFOP e UF são comparados por igualdade, sem curinga.
- Mesmo produto, mesmo participante, mesmo CFOP e mesmas UFs caem sempre nas mesmas regras. Se as notas mostram dois tratamentos para essa combinação, a separação tem de vir de outro dado (tipo de operação do item, vigência) ou a nota tem erro. A triagem aponta esses casos; não os resolve.

A triagem compara NCM porque é o que o texto dos perfis cita. Ela mostra se as linhas da planilha cobrem os cenários observados. Quem mostra se as regras cadastradas enquadram é o simulador. Ver [[simulador-como-validador]].

## Classificação das linhas

| Classe | Critério |
| --- | --- |
| Evidência parcial | Há itens que passam por todos os critérios conferíveis e o perfil não tem pendência declarada. |
| Candidato com perfil a confirmar | Há itens compatíveis, mas o perfil de produto ou de participante está marcado para validar. |
| CFOP interno a confirmar | Linha de entrada sem nota de emissão própria naquele CFOP: depende do CFOP de entrada atribuído às notas de terceiros. |
| CST e perfis pendentes | A própria linha não tem CST definido. |
| Sem item compatível no filtro | Linha de saída, ou de entrada com nota própria no CFOP, em que nenhum item passa pelos critérios. O campo `itens_proprios_no_cfop` separa os dois casos: zero significa que o CFOP não ocorreu no lote. |

"Parcial" é literal: o que foi conferido bate; o que não pôde ser conferido continua em aberto.

## Itens sem linha e itens com mais de uma linha

- **Item sem linha**: nota própria cujo item traz o tributo e não cabe em nenhuma regra dele. É o achado mais útil da triagem, porque aponta cenário não mapeado. Só conta o item que tem o tributo: item sem tags de ST não é "sem linha de ST".
- **Item com mais de uma linha**: sobreposição entre regras. No ERP as duas seriam calculadas. Reportar as linhas.

## Limite do resultado

O filtro lê o CST que já está na nota. Encontrar itens para uma linha não demonstra que seria possível prever aquele CST, nem identifica sozinho a origem do cálculo. Uma cobertura global alta pode esconder a falha concentrada numa classe pequena: olhe os itens sem linha por CST.

## A validar

- A leitura de CBSREG, IBSERG e IBSMRG pelo grupo de tributação regular do XML é inferência.
- No ICMSST, a redução da linha é comparada com `pRedBC` (redução da base própria), não com `pRedBCST`.

## Fontes

- Método consolidado pela equipe, sem dados de cliente. Ver [[dicionario-jornada-unificada]] e [[estados-da-evidencia]].
- Implementação: `motor/conferir.py` (funções `montar_linhas_jornada`, `motivo_de_nao_casar` e `triar_jornada`).

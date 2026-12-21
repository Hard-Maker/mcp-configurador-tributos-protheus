---
titulo: Dicionário da aba Regras por NCM
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-21
fontes:
  - "Planilha: docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx, lida com motor/planilha.py (layout.json e listas.json)"
tags: [planilha-modelo, dicionario, regras-por-ncm]
---

# Dicionário da aba Regras por NCM

As 12 colunas (A a L) da aba que guarda a alíquota por NCM, tributo, movimento e percurso de UF. O cabeçalho fica na linha 4 e não há linhas de grupo. A aba Jornada Unificada remete a esta quando a coluna K indica regra por NCM: nesse caso é preciso localizar aqui as combinações compatíveis e resolver sobreposições antes de escolher o valor da coluna F.

Letras, cabeçalhos, formatos e listas foram lidos no arquivo do modelo. A interpretação de cada coluna é critério de trabalho do projeto `[inferência]`, ainda não conferida com o fonte do ERP.

## Como ler a tabela

- **Tipo**: `texto`, `numero`, `lista` (validação de dados ligada a uma tabela da aba Listas) ou `formula` (coluna calculada). Entre parênteses, o formato numérico da primeira linha de dados do modelo, quando não é Geral.
- **Lista de domínio**: tabela da aba Listas. Os valores estão em [[listas-de-dominio]].
- **De onde vem o valor**: `XML` (lido do documento fiscal), `Cadastro` (depende de cadastro do Protheus), `Fiscal` (decisão ou aceite da área fiscal), `Fórmula` (calculado pela planilha) ou `Fora do piloto` (não é preenchido automaticamente).
- O preenchimento segue a regra de [[levantamento-de-regras-por-ncm]], de 21/12/2026.
- O mesmo conteúdo, legível por máquina, está em `motor/dados/campos.json`.

## Colunas (A a L)

| Col. | Cabeçalho | Grupo | Tipo | Lista de domínio | De onde vem o valor | Cuidado ao preencher |
| --- | --- | --- | --- | --- | --- | --- |
| A | `TIPO_MOV` | — | lista (`@`) | `tbListaEntradaSaida` | **XML.** ENTRADA ou SAÍDA do ponto de vista da filial. | Mesmo critério da coluna E da Jornada: o tipo da nota sozinho não basta. |
| B | `SITUAÇÃO` | — | lista (`@`) | `tbListaStatus` | **Fiscal.** Situação da combinação no fluxo de validação; o aceite formal e a vigência vêm do Fiscal. Linha gerada sai como `Regra Criada, Pendente Validação`. | Gravar o item exato da lista. Um gerador nunca marca aprovação por conta própria. |
| C | `N.C.M` | — | texto (`00000000`) | — | **XML.** NCM do item (prod/NCM), com oito dígitos. | A célula do modelo tem formato numérico `00000000`: um número exibiria oito dígitos sem guardar os zeros. Gravar como texto de oito caracteres e tratar à parte o NCM genérico `00000000`. |
| D | `DESCRIÇÃO` | — | texto (`@`) | — | **XML.** Descrição do produto na nota (xProd), a mais frequente entre os itens da linha. Com `descricoes_ncm` nos parâmetros, vale a descrição informada para a NCM. | O xProd descreve o item da nota, não a NCM. A célula leva no fim a marca `VALIDAR REGRA POR NCM E CONDIÇÕES DA OPERAÇÃO.` quando o XML não informa algum campo da linha, e `VALIDAR: MESMO CENÁRIO COM ALÍQUOTA, MVA OU PAUTA DIFERENTE.` quando a mesma chave tem mais de uma linha. |
| E | `TRIBUTO` | — | lista (`@`) | `tbListaTributo` | **XML.** Tributo da linha, pelo código da lista: ICMS, ICMSST, FECPIC (FCP do ICMS próprio), FCPST, IPI, II, DIFAL e FCPCMP (FCP do diferencial de alíquotas). | Usar o código exato da lista (por exemplo `ICMSST`, sem espaço). |
| F | `ALIQUOTA` | — | numero (`0.00`) | — | **XML.** Alíquota em pontos percentuais (pICMS, no caso do ICMS): 18 representa 18%. Em branco no II, que não traz alíquota no XML, e na linha de pauta. | Convenção diferente da coluna K da Jornada, que usa fração. Se a mesma chave tiver mais de uma alíquota, manter uma linha para cada, para decisão fiscal. |
| G | `MVA` | — | numero (`0.00`) | — | **XML.** Margem de valor agregado da substituição tributária (pMVAST), em pontos percentuais. Só em linha de ICMSST. | Não copiar pMVAST para linha de ICMS próprio. ICMS-ST sem pMVAST no XML fica em branco, com a marca VALIDAR na descrição. MVA diferente na mesma chave gera uma linha para cada. |
| H | `PAUTA` | — | texto (`@`) | — | **XML.** Valor de pauta por unidade tributável. O gerador só preenche com o vUnid do IPI; pauta de ICMS-ST não vem no XML e fica para o Fiscal. | Preservar a parametrização aprovada e sua vigência. A célula do modelo é formatada como texto; o valor do XML é gravado como número. |
| I | `MAJORACAO` | — | texto (`@`) | — | **Fiscal.** Majoração vigente para a combinação. | Não derivar da alíquota do item. Coluna formatada como texto. |
| J | `UF_ORIGEM` | — | texto (`@`) | — | **XML.** UF de origem do percurso, ajustada pelo tipo da nota (tpNF). | Sinalizar divergência entre a UF do emitente e o local de retirada. |
| K | `UF_DESTINO` | — | texto (`@`) | — | **XML.** UF de destino, o outro extremo do percurso. | Manter a ausência explícita em vez de assumir a UF da filial. |
| L | `ORIG_PROD` | — | texto (`@`) | — | **XML.** Origem da mercadoria (ICMS/*/orig), código de um dígito. | Gravar como texto; `0` é valor válido e não pode virar vazio. |

## Chave de uma linha

Uma linha é identificada por movimento (A), NCM (C), tributo (E), UF de origem (J), UF de destino (K) e origem do produto (L) `[inferência]`. Duas linhas com a mesma chave e alíquota, MVA ou pauta diferentes são um conflito a levar ao Fiscal, não a resolver por escolha automática: as linhas ficam, com a marca VALIDAR na descrição.

## A validar

- Qual rotina e quais campos do Configurador de Tributos recebem cada coluna (regra de alíquota por NCM, MVA, pauta e majoração).
- Se a chave descrita acima é a mesma que o ERP usa para escolher a alíquota.
- Tipo esperado das colunas H (pauta) e I (majoração): o modelo as formata como texto, embora o assunto seja numérico.
- Se a coluna C deve seguir o formato `00000000` do modelo (número) ou texto de oito caracteres; a recomendação de gravar texto vem do cuidado com zeros à esquerda.

## Fontes

- Planilha: docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx, lida com motor/planilha.py (layout.json e listas.json).
- `motor/dados/campos.json`: mesma tabela em formato legível por máquina.

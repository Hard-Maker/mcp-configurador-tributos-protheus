---
titulo: Estrutura da planilha modelo de mapeamento
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Planilha: docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx, lida com motor/planilha.py (layout.json, listas.json e csts.json)"
tags: [planilha-modelo, estrutura, configurador-tributos]
---

# Estrutura da planilha modelo de mapeamento

A planilha "Mapeamento Configurador de Tributos" é o documento em que o projeto desenha as regras antes de cadastrá-las no Configurador de Tributos ([[fisa170]]). Esta nota descreve o modelo em branco: abas, grupos de colunas, cabeçalhos, validações, fórmulas e nomes definidos. Tudo aqui foi lido no arquivo com `motor/planilha.py`; o que é dedução está marcado `[inferência]`.

O significado de cada coluna está em [[dicionario-jornada-unificada]] e [[dicionario-regras-por-ncm]]; os valores das listas, em [[listas-de-dominio]]; o que um gerador precisa preservar, em [[cuidados-para-gerar-a-planilha]].

## Abas

| Ordem | Aba | Papel | Cabeçalho | Colunas | Área de dados no modelo | Tabela do Excel |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `<Cliente> - Jornada Unificada` | Regras: uma linha por filial, operação e tributo | linha 5 (grupos nas linhas 3 e 4) | 46, de B a AU | linha 6, vazia | `Tabela146711`, B5:AU6 |
| 2 | `Regras por NCM` | Alíquota por NCM, tributo, movimento e UF | linha 4 | 12, de A a L | linha 5, vazia | `Tabela412`, A4:L5 |
| 3 | `ISS - Alíquota por Município` | Alíquota de ISS por código de serviço e município | linha 3 (título na linha 1) | 5, de A a E | linha 4, vazia | `Tabela2313`, A3:E4 |
| 4 | `Listas` | 24 listas de domínio | linha 1 de cada lista | A a AW | linhas 2 a 78 | 24 tabelas `tbLista…` |
| 5 | `csts` | CST por tributo, com descrição | linha 1 | A a D | linhas 2 a 117 (116 registros) | nenhuma |

- O nome da primeira aba começa com o nome do cliente. Quem lê deve localizar a aba pelo conteúdo do cabeçalho, não pelo nome.
- Todas as abas estão visíveis. Nenhuma aba está protegida, a pasta não tem proteção de estrutura e nenhuma célula tem o atributo de desbloqueio.
- As três primeiras abas guardam os dados em tabela do Excel com uma única linha de dados. A tabela cresce quando se digita logo abaixo dela; as validações e as colunas calculadas acompanham.
- A coluna A da Jornada é só margem. A aba Regras por NCM declara dimensão até a coluna M e a de ISS até a coluna F, mas M e F não têm cabeçalho nem valor.

## Jornada Unificada: grupos e cabeçalhos

Os grupos são células mescladas nas linhas 3 e 4, acima do cabeçalho da linha 5.

| Linha 3 | Linha 4 | Colunas | Cabeçalhos (linha 5) |
| --- | --- | --- | --- |
| `DEFINIÇÃO DA REGRA` (B3:H3) | — | B a H | `FILIAL`, `REGRA`, `STATUS`, `E/S`, `CFOP`, `DESC_OP`, `TRIBUTO` |
| `REGRAS DE CÁLCULO` (I3:AD3) | `BASE DE CÁLCULO` (I4:J4) | I, J | `BASE DE CALCULO (MEMORIA)`, `REDUCAO BC` |
| | `ALÍQUOTA` (K4:N4) | K a N | `ALIQUOTA`, `REDUCAO ALQ`, `MAJORACAO`, `Memória Cálculo (Fórmula)` |
| | `REGRA FINANCEIRA` (O4:R4) | O a R | `* Fato Gerador`, `* Carteira`, `* Vlr.Título`, `* Parcelamento` |
| | `REGRA DE VENCIMENTO` (S4:T4) | S, T | `* Dia Vcto`, `* Base Vcto` |
| | `Regra de título (Informações levadas para o Ctas a Pagar/Receber)` (U4:AA4) | U a AA | `* Tipo Movimento`, `* Participante`, `* For/Cli + LOJA`, `* Carteira2`, `* Natureza`, `* TIPO`, `* Prefixo` |
| | `Regra de Retenção (SERVIÇOS)` (AB4:AD4) | AB a AD | `* Cumulatividade`, `* Vlr.Min.Ret`, `* Periodo Cumulatividade` |
| `REGRAS DE ESCRITURAÇÃO` (AF3:AQ3) | `Escrituração (SERVIÇOS/PRODUTOS)` (AE4:AQ4) | AE a AQ | `Código da Escrituração`, `* Regra de Apuração`, `* Livro (Incidência)`, `* Total NF/Dupl (Informar umas das opções de 1 a 8)`, `%Diferimento`, `Incidência Parc. Red.`, `* Class trib (cClassTrib)`, `* CST`, `CST (Devolução)`, `Descr CST (Devolução)`, `Incidência Dev (Livro Devolução)`, `Incidência Parc. Red. (DEVOLUÇÃO)`, `Indicador Operação` |
| (AR3:AU3, mescla sem texto) | `PERFIS (SERVIÇOS/PRODUTOS)` (AR4:AU4) | AR a AU | `ORIGEM_DESTINO(UF)`, `PARTICIPANTE`, `OPERACAO`, `PRODUTO` |

- A mescla da linha 3 para escrituração começa em AF, mas a da linha 4 começa em AE. Por isso a coluna AE só tem o grupo da linha 4.
- Os cabeçalhos são também os nomes das colunas da tabela `Tabela146711`. As fórmulas e a coluna calculada AO dependem desses nomes.
- O cabeçalho N5 tem um hiperlink externo, com o texto de exibição "Memória de Cálculo (Detalhamento da Fórmula de Cálculo)".
- Há um valor solto (`.`) em AU14, fora da tabela. Não é dado.

### Formato da primeira linha de dados (linha 6)

| Formato | Colunas |
| --- | --- |
| Texto (`@`) | B, C, D, AL, AM, AT |
| Percentual (`0.00%`) | J, K, L, M, N, Q, R, U, V, X, AB, AD, AE, AI |
| Número com duas casas (`0.00`) | AC |
| Geral | as demais |

O formato percentual em colunas de lista ou de texto (N, Q, R, U, V, X, AB, AD, AE) não tem efeito sobre textos; parece herdado de cópia de formatação `[inferência]`.

## Regras por NCM: cabeçalhos

Linha 4, sem grupos: `TIPO_MOV` (A), `SITUAÇÃO` (B), `N.C.M` (C), `DESCRIÇÃO` (D), `TRIBUTO` (E), `ALIQUOTA` (F), `MVA` (G), `PAUTA` (H), `MAJORACAO` (I), `UF_ORIGEM` (J), `UF_DESTINO` (K), `ORIG_PROD` (L).

Formato da linha 5: C é numérico com oito dígitos (`00000000`); F e G são `0.00`; as demais são texto (`@`).

## ISS - Alíquota por Município

Título em A1 (mescla A1:E1): "Cadastro de Alíquotas por Código de Serviços". Cabeçalho na linha 3: `Código de Serviço` (A), `Estado` (B), `Código Município` (C), `Alíquota Específica` (D), `Observação` (E). Todas as colunas estão formatadas como texto. A aba não tem validação nem fórmula.

## Listas

Vinte e quatro tabelas do Excel, uma por lista, separadas por colunas em branco, todas com cabeçalho na linha 1. Vinte e três têm uma coluna; `tbListaRegraEscrituracao` tem duas. Nomes, intervalos e valores estão em [[listas-de-dominio]].

## csts

Quatro colunas, 116 linhas de dados, sem tabela do Excel.

| Coluna | Cabeçalho | Conteúdo |
| --- | --- | --- |
| A | `CJ1_CST` | Código do CST, texto com zeros à esquerda |
| B | `CJ1_CODCAB` | Tributo ou grupo a que o CST pertence |
| C | (sem cabeçalho) | Fórmula `CONCATENATE(A2,B2)`: chave de busca CST + tributo |
| D | `CJ1_DESCR` | Descrição do CST |

- Os cabeçalhos são nomes de campo do ERP (`CJ1_CST`, `CJ1_CODCAB`, `CJ1_DESCR`), o que indica que a aba é uma extração da tabela `CJ1` `[inferência]`.
- A coluna C é gravada como fórmula compartilhada, em quatro blocos. É a coluna em que a fórmula da Jornada procura.
- A coluna B só traz seis rótulos: `PIS` (33 linhas), `COF` (33), `ICMS` (15), `IPI` (14), `ISS` (11) e `ICMS SIMP.NAC` (10). Para qualquer outro tributo a busca da coluna AN da Jornada devolve vazio.
- Nenhuma chave da coluna C termina em ` SIMPLES`. A segunda tentativa da fórmula de AN (CST + tributo + ` SIMPLES`) não encontra nada com o conteúdo atual da aba; os CSOSN estão sob o rótulo `ICMS SIMP.NAC`.
- Os CST têm dois dígitos em 106 linhas e três em 10 (os do Simples Nacional).

## Validações de dados

Todas as validações de lista usam a forma `INDIRECT("tabela[cabeçalho]")`, apontando para uma tabela da aba Listas. No modelo elas estão aplicadas só à primeira linha de dados.

| Aba | Coluna | Lista |
| --- | --- | --- |
| Jornada | D | `tbListaStatus` |
| Jornada | E | `tbListaEntradaSaida` |
| Jornada | H | `tbListaTributo` |
| Jornada | O | `tbListaFatoGerador` |
| Jornada | P | `tbListaAplicaCarteira` |
| Jornada | Q | `tbListaValorTitulo` |
| Jornada | R | `tbListaParcelamento` |
| Jornada | U | `tbListaTipoMovimento` |
| Jornada | V | `tbListaParticipanteTitulo` |
| Jornada | X | `tbListaCarteiraTitulo` |
| Jornada | AB | `tbListaCumulatividade` |
| Jornada | AD | `tbListaPeriodoCum` |
| Jornada | AE | `tbListaRegraEscrituracao` |
| Jornada | AF | `tbListaRegraApuracao` |
| Jornada | AG e AO | `tbListaIncidencia` |
| Jornada | AH | `tbListaTotalNota` |
| Jornada | AJ e AP | `tbListaIncParcRed` |
| Jornada | AQ | `tbListaIndicador` |
| Jornada | AR | `tbListaOrigemDestino` |
| Jornada | AS | `tbListaPerfilParticipante` |
| Regras por NCM | A | `tbListaEntradaSaida` |
| Regras por NCM | B | `tbListaStatus` |
| Regras por NCM | E | `tbListaTributo` |

- São 23 validações na Jornada: 22 de lista, cada uma numa célula da linha 6, e uma sem restrição (tipo "qualquer valor") sobre `AE1:AE5 AE7:AE1048576`.
- Quase todas mostram a mensagem de erro "Valor inválido / Selecione um item válido da lista." As de E e AE na Jornada e as três de Regras por NCM não têm texto de erro próprio.
- Colunas da Jornada sem validação, embora exista lista de mesmo assunto: I (`tbListaBaseCalculo`), K (`tbListaRegraAliquota`), AT (`tbListaPerfilOperacao`) e AU (`tbListaPerfilProduto`).
- A aba Listas tem duas validações sobre células das próprias listas (AN9, AN11:AN14 e AV11:AV12).

## Fórmulas

| Aba | Coluna | Fórmula no modelo | O que faz |
| --- | --- | --- | --- |
| Jornada | AN | `_xlfn.IFNA(VLOOKUP(CONCATENATE(AM6,H6),csts!C:D,2,0),_xlfn.IFNA(VLOOKUP(CONCATENATE(AM6,H6," SIMPLES"),csts!C:D,2,0),""))` | Busca na aba csts a descrição do CST de devolução (AM) para o tributo (H); se não achar, tenta com o sufixo ` SIMPLES`; se ainda não achar, devolve vazio |
| Jornada | AO | `Tabela146711[[#This Row],[* Livro (Incidência)]]` | Repete o valor da coluna AG da mesma linha |
| csts | C | `CONCATENATE(A2,B2)` | Monta a chave CST + tributo |

- AN e AO são colunas calculadas da tabela: a fórmula está na definição da tabela e o Excel a replica em cada linha nova.
- `_xlfn.IFNA` é como o arquivo grava a função `IFNA` (`SENÃODISP` no Excel em português).
- O modelo tem 2 fórmulas na Jornada (AN6 e AO6) e 116 em csts. As demais abas não têm fórmula.

## Nomes definidos

Um único nome, de escopo da pasta: `lstBcCalculo`, que aponta para `#REF!`. Está quebrado e nenhuma validação ou fórmula do modelo o usa. Pelo nome, servia à lista de bases de cálculo, hoje a tabela `tbListaBaseCalculo` `[inferência]`.

## A validar

- Se existe um modelo de origem TOTVS anterior a este arquivo. O exemplar analisado guarda sinais de ter sido derivado de uma planilha já preenchida (dimensão declarada até a linha 425 com uma única linha de dados, nome de cliente na primeira aba e nas propriedades do arquivo, valor solto em AU14).
- Se o destino do hiperlink de N5 continua publicado e qual é o seu conteúdo; ele não foi aberto nesta análise.
- Se a aba csts corresponde à tabela `CJ1` da release 12.1.2510 e como é atualizada.
- Como as rotinas do Configurador de Tributos recebem esta planilha (digitação manual ou importação) e quais colunas cada rotina lê.

## Fontes

- Planilha: `docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx`, lida com `motor/planilha.py`; inventário em `layout.json`, `listas.json` e `csts.json`.
- Hiperlink do cabeçalho N5 (não aberto nesta análise): https://docs.google.com/document/d/e/2PACX-1vTdGDJMYD3igJs_QbqClFXlBmkd5FEcQlRWjdJaiX7Wf4e239bKW2CvESin9vkqR0zFiReJSc9y4Rci/pub

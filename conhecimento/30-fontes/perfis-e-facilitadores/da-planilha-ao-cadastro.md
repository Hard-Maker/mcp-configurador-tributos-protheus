---
titulo: "Da planilha ao cadastro: como as colunas de perfil viram registros no ERP"
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: QryTribGen (linha ~454)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: x170Carga (linha ~943)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: executeLoads (linha ~184)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: FSA171WIZ (linha ~25)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/controllers/backoffice.fiscal.configurador.profiles.participant.controller.tlpp :: ParticipantProfileController (linha ~24)"
tags: [planilha, perfil, cadastro, carga, jornada-unificada, regras-por-ncm]
---

# Da planilha ao cadastro

## Resumo

Cada linha da aba "Jornada Unificada" vira **uma regra** (`F2B`) que aponta para **quatro perfis** (`F20`), um de cada tipo. As quatro colunas de perfil da planilha não são campos da regra: são descrições de conjuntos, que precisam ser traduzidas em códigos de perfil existentes ou em perfis novos. [código]

Não há importação padrão de arquivo para perfis nem para regras ([[importacao-em-massa]]). O cadastro é feito pelas telas, pelo facilitador [[fisa171]], pela [[api-rest-perfis]] (participante e produto) ou por programa próprio sobre os modelos MVC, como faz a carga [[fisa160n]]. [código]

A ordem obrigatória é: perfis, depois base e alíquota, depois a regra. [inferência] (a regra guarda os códigos dos perfis, da base e da alíquota; a carga padrão grava nessa ordem)

## Como funciona

### O que cada coluna de perfil representa

| Coluna da planilha | Tipo de perfil | Campo da regra | Itens do perfil |
| --- | --- | --- | --- |
| ORIGEM_DESTINO(UF) | `01` | `F2B_PEROD` | Pares UF origem + UF destino (`F21`). [código] |
| PARTICIPANTE | `02` | `F2B_PERFPA` | Clientes e fornecedores, por código e loja, ou `TODOS` por tipo (`F22`). [código] |
| OPERACAO | `03` | `F2B_PERFOP` | CFOPs (`F23`), tipos de operação (`F26`) e códigos de serviço (`CIO`). [código] |
| PRODUTO | `04` | `F2B_PERFPR` | Produtos por código ou `TODOS` (`F24`), e origens (`F25`). [código] |

O texto antes do hífen na planilha ("000001 - ORIGEM SP | DESTINO SP") corresponde ao código do perfil (`F20_CODIGO`). [inferência] (o formato de seis dígitos coincide com os códigos das cargas padrão)

### Passo a passo

1. **Garantir as cargas padrão.** Ao abrir o [[fisa170]], o ERP cria, se ainda não existirem, quatro perfis de origem/destino (`000001` a `000004`) e 53 perfis de operação (`000001` a `000053`), além do catálogo de dados adicionais. [código]
2. **Resolver ORIGEM_DESTINO.** Conferir se o conjunto de pares é um dos quatro padrões (interna, todas, saídas interestaduais, entradas interestaduais); senão, criar perfil com os pares, um por linha. [código] Ver [[fisa163]].
3. **Resolver OPERACAO.** Conferir se algum dos 53 perfis padrão tem exatamente os CFOPs da linha; senão, criar perfil com um CFOP por linha, mantendo `TODOS` em tipo de operação e incluindo `TODOS` em código de serviço quando houver serviço. [código] Ver [[fisa165]].
4. **Resolver PARTICIPANTE.** "TODOS" vira perfil com duas linhas `TODOS` (fornecedor e cliente). Qualquer recorte vira lista explícita. [código] Ver [[fisa164]] e [[excecoes-em-perfis]].
5. **Resolver PRODUTO.** "TODOS" vira perfil com a linha `TODOS` e as origens desejadas. Recorte por NCM vira lista de códigos de produto. [código] Ver [[fisa166]] e [[excecoes-em-perfis]].
6. **Cadastrar base e alíquota.** Fora desta pasta; ver [[fisa161]] e [[fisa162]].
7. **Cadastrar a regra.** Informar tributo, os quatro códigos de perfil, base, alíquota, vigência e demais campos; ver [[fisa160]].
8. **Colocar a regra em produção.** Regra com `F2B_STATUS` = `1` não é calculada fora do modo de teste. [código] Ver [[status-e-aprovacao-de-regras]].

### Caminhos de gravação disponíveis

| Caminho | Cobre | Observação |
| --- | --- | --- |
| Telas [[fisa163]], [[fisa164]], [[fisa165]], [[fisa166]] | Os quatro perfis | Digitação item a item. [código] |
| Facilitador [[fisa171]] | Os quatro perfis, em lote, por filtro ou marcação | Não cria `TODOS`; participantes e produtos são gravados por SQL direto. [código] |
| [[api-rest-perfis]] | Perfis de participante e de produto | Recebe a lista em JSON; grava também filtro automático. [código] |
| Funções públicas `FSA163GF21`, `FSA164GF22`, `FSA165GF23`, `FSA165GF26`, `FSA165GCIO`, `FSA166GF24` | Um item de perfil por chamada (ou lista, nas de operação) | Usadas pelos facilitadores; só para perfis já existentes (exceto `FSA163GF21`, que não confere nada). [código] |
| Modelos MVC `FISA163` a `FISA166`, `FISA161`, `FISA162`, `FISA160` | Tudo, inclusive a regra | É o caminho da carga padrão [[fisa160n]]; passa pelas validações de tela. [código] |
| Carga [[fisa160n]] | Só CBS e IBS de 2026, com valores fixos | Não lê arquivo; serve de modelo de implementação. [código] |

### Reaproveitar ou criar perfil

- O ERP não impede dois perfis com o mesmo conteúdo; a unicidade é só do código dentro do tipo e da filial. [código]
- Vale reaproveitar um perfil quando o conjunto é idêntico; perfis são compartilhados entre regras, e alterar o perfil muda todas as regras que o usam. [inferência] (a regra guarda só o código do perfil)
- A exclusão de perfil de participante ou de produto usado em regra é bloqueada. [código]

## O que pode, o que deve e o que não pode

### Pode

- Usar o mesmo perfil em várias regras e o mesmo item em vários perfis. [código]
- Misturar, no perfil de participante, `TODOS` de um tipo com lista do outro tipo. [código]
- Gerar os perfis por programa, pelos modelos MVC ou pela API. [código]

### Deve

- Criar os perfis antes da regra. [inferência] (a regra referencia os códigos)
- Conferir o conteúdo dos perfis padrão antes de reutilizar um código: eles dependem da UF da filial e podem ter sido alterados. [inferência] (a carga usa `MV_ESTADO` e os perfis são editáveis)
- Tratar a planilha por filial: perfis e regras são gravados com a filial corrente. [código]
- Preencher origem do produto no perfil de produto de acordo com a aba "Regras por NCM"; sem revisão, o perfil nasce com todas as origens. [código]

### Não pode

- Informar na regra uma UF, um CFOP, um NCM ou um participante diretamente: a regra só aceita códigos de perfil. [código]
- Deixar o perfil de operação sem CFOP. [código]
- Representar "exceto" em qualquer perfil. [código]
- Contar com importação de planilha pelo padrão. [código]

## Relação com a planilha modelo

### Aba "Jornada Unificada"

| Coluna | Destino no ERP | Nota |
| --- | --- | --- |
| Filial | Filial dos cadastros (`F20_FILIAL`, `F2B_FILIAL`) | [código] |
| Regra, status, tributo, regra de cálculo, regra financeira, escrituração | Campos da regra (`F2B`) e cadastros ligados | Fora desta pasta: [[fisa160]] |
| Entrada/saída e CFOP | Conteúdo do perfil de operação (`F23`) | [[fisa165]] |
| ORIGEM_DESTINO(UF) | `F2B_PEROD` → `F21` | [[fisa163]] |
| PARTICIPANTE | `F2B_PERFPA` → `F22` | [[fisa164]] |
| OPERACAO | `F2B_PERFOP` → `F23`, `F26`, `CIO` | [[fisa165]] |
| PRODUTO | `F2B_PERFPR` → `F24`, `F25` | [[fisa166]] |

### Aba "Regras por NCM"

| Coluna | Destino no ERP | Nota |
| --- | --- | --- |
| Movimento | Perfil de operação (CFOPs de entrada ou de saída) | [inferência] (o perfil de operação é o único que distingue entrada de saída, pelo CFOP) |
| NCM | Perfil de produto com os produtos daquele NCM | O NCM não é gravado no perfil; ver [[excecoes-em-perfis]]. [código] |
| UF origem, UF destino | Perfil de origem/destino | [[fisa163]] |
| Origem do produto | `F25_ORIGEM` do perfil de produto | [[fisa166]] |
| Tributo, alíquota, MVA, pauta, majoração | Regra, alíquota e base | Fora desta pasta: [[fisa160]], [[fisa161]], [[fisa162]] e [[aliquota-ncm-mva-pauta-majoracao]] |

Cada combinação distinta de NCM + UF + origem com valores próprios pede uma regra própria, com seu perfil de produto. [inferência] (a alíquota e a base ficam na regra, e o recorte fica nos perfis)

## A validar

- Campos obrigatórios e validações da regra (`F2B`), da base (`F27`) e da alíquota (`F28`): fora desta pasta.
- Efeito, no ambiente do cliente, de duas regras do mesmo tributo que enquadram a mesma operação (ver [[excecoes-em-perfis]] e [[enquadramento-de-regras]]).
- Compartilhamento das tabelas `F20` a `F26` entre filiais no ambiente do cliente.
- Se o formulário da regra bloqueia perfil inexistente ou de tipo errado nos quatro campos de perfil.
- Volume: tempo de gravação de perfis de produto grandes pelo modelo MVC, em comparação com o facilitador.

## Fontes

- Fonte: Livros Fiscais/CONFXFIS.prw :: QryTribGen (linha ~454; filtro de status nas linhas ~883–887)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA170.PRW :: x170Carga (linha ~943)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA163.PRW :: FSA163CARG (linha ~229)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: FSA165CARG (linha ~1184)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: FSA164GF22 (linha ~637)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: FSA166GF24 (linha ~381)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: executeLoads (linha ~184)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA160N.tlpp :: saveRule (linha ~658)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: FSA171WIZ (linha ~25)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/controllers/backoffice.fiscal.configurador.profiles.participant.controller.tlpp :: ParticipantProfileController (linha ~24)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/controllers/backoffice.fiscal.configurador.profiles.product.controller.tlpp :: ProductProfileController (linha ~24)

---
titulo: "Como expressar exceções em perfis (\"todos exceto…\")"
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: QryTribGen (linha ~454)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: ModelDef (linha ~102)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: ModelDef (linha ~93)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: FSA171QRY (linha ~1182)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: getQueryParticipant (linha ~503)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: getQueryProduct (linha ~717)"
tags: [perfil, excecao, todos, exceto, ncm, simples-nacional, planilha]
---

# Como expressar exceções em perfis ("todos exceto…")

## Resumo

O perfil do Configurador de Tributos é sempre uma **lista positiva**: diz quem entra, nunca quem fica de fora. Não existe "exceto" em nenhum dos quatro perfis, nem nos filtros automáticos, nem nos facilitadores. [código]

O marcador `TODOS` existe só para participante (por tipo), tipo de operação, código de serviço e produto. Não existe para UF, CFOP nem origem do produto. [código]

Toda exceção da planilha ("todos exceto Simples Nacional", "todos exceto NCM X", "todas as UFs exceto SP") vira, no ERP, um perfil com a **lista explícita do complemento**: todos os itens que sobram depois de tirar a exceção. [inferência] (única forma compatível com as regras de enquadramento lidas)

## Como funciona

### O que o motor confere

Para uma regra (`F2B`) valer em um item de documento, a operação precisa estar **nos quatro perfis da regra ao mesmo tempo**: origem/destino, participante, operação e produto. [código]

| Perfil | Tabela | Como o motor compara | Coringa |
| --- | --- | --- | --- |
| Origem/destino | `F21` | UF de origem e UF de destino iguais às da operação. | Não há. [código] |
| Participante | `F22` | Tipo igual e código + loja iguais, ou linha `TODOS` do tipo. | `TODOS` por tipo (cliente ou fornecedor). [código] |
| Operação — CFOP | `F23` | CFOP igual. | Não há. [código] |
| Operação — tipo de operação | `F26` | Igual ou `TODOS`; só conferido se a operação tem tipo. | `TODOS`. [código] |
| Operação — código de serviço | `CIO` | Igual ou `TODOS`; só conferido se a operação tem código de serviço. | `TODOS`. [código] |
| Produto | `F24` | Código do produto igual, ou linha `TODOS`. | `TODOS`. [código] |
| Produto — origem | `F25` | Origem igual; só conferida se a operação informa a origem. | Não há. [código] |

- A comparação de produto é pelo **código do produto**. O NCM não entra no enquadramento. [código]
- A comparação de participante é pelo **código e loja**. Regime, UF ou tipo do participante não entram. [código]
- A consulta do motor não tem operador de negação, nem ordem de prioridade entre regras: toda regra vigente cujos quatro perfis cobrem a operação é devolvida. [código] O que o motor faz com duas regras do mesmo tributo no mesmo item está em [[enquadramento-de-regras]].

### Por que `TODOS` não combina com exceção

- `TODOS` e itens específicos do mesmo tipo não convivem no mesmo perfil: a rotina pede para apagar os específicos ou bloqueia a gravação. [código]
- Mesmo que convivessem, a linha específica só acrescentaria; não há como marcar uma linha como "fora". [código]

### Um item pode estar em vários perfis?

Sim. A unicidade é só dentro do perfil; o mesmo cliente, produto, CFOP ou par de UF pode constar em quantos perfis for preciso. [código]

### As três formas de montar a lista do complemento

| Forma | Como | Limite |
| --- | --- | --- |
| Facilitador [[fisa171]] | Adicionar por filtro e, se preciso, remover por filtro. | A lista é um retrato do dia; cadastro novo não entra sozinho. [código] |
| Filtro automático (`CKJ`/`CKK`) + [[profile-optimizer]] | Gravar no perfil um critério positivo; a cada inclusão ou alteração de cadastro o ERP inclui ou retira o registro. | Só igualdade, lista e faixa de código; só pela [[api-rest-perfis]]; não varre o cadastro existente. [código] |
| Vínculo manual ([[fisa172]]) | Na inclusão do cadastro, o usuário escolhe os perfis. | Depende de `MV_FACAUTO` e da decisão do usuário. [código] |

## O que pode, o que deve e o que não pode

### Pode

- Criar um perfil com a lista de todos os itens que não são a exceção. [código]
- Usar faixas no [[fisa171]] para contornar a exceção: por exemplo, adicionar produtos com NCM abaixo e acima do NCM excluído, ou adicionar tudo e depois remover com NCM De e NCM Até iguais ao NCM excluído. [inferência] (o facilitador tem faixa de NCM e ação de remover por filtro)
- Escrever o critério na forma positiva quando o cadastro tem um campo que separa os dois grupos: "optante do Simples = não" em vez de "exceto Simples". [código]
- Para UF, desmarcar a UF excluída na lista do [[fisa171]] ou usar os perfis padrão de entradas e saídas interestaduais ([[fisa163]]). [código]

### Deve

- Registrar, na descrição do perfil, o critério que gerou a lista (por exemplo "Todos exceto NCM 11111111"), porque a tabela guarda só os códigos. [inferência] (nem `F22` nem `F24` guardam o critério; só o filtro `CKJ`/`CKK` guarda)
- Prever a manutenção: lista explícita envelhece a cada cliente, fornecedor ou produto novo. [inferência] (as listas são estáticas)
- Conferir se há cadastros com o campo do critério em branco: nos filtros por igualdade eles não entram em nenhum dos dois lados. [inferência] (a comparação é por igualdade com o código da opção)
- Tratar a exceção e a regra geral como **dois perfis disjuntos** quando houver regras diferentes para cada grupo: um perfil com os itens da exceção e outro com todos os demais. [inferência] (a consulta de enquadramento não prioriza uma regra sobre outra; ver [[enquadramento-de-regras]])

### Não pode

- Usar `TODOS` junto com itens específicos no mesmo perfil e esperar que os específicos sejam exceção. [código]
- Modelar a exceção como "regra geral com `TODOS` + regra específica por cima": a consulta de enquadramento devolve as duas regras, sem prioridade da mais específica. [código] O efeito sobre o cálculo está em [[enquadramento-de-regras]].
- Informar NCM, capítulo de NCM ou prefixo diretamente no perfil de produto: o campo `F24_CODNCM` existe, mas não é usado. [código]
- Esperar que o filtro automático exclua: `CKK` não tem operador, só chave e valor. [código]
- Usar "começa com" ou "contém" em qualquer filtro. [código]
- Usar `TODOS` para UF, CFOP ou origem do produto. [código]

## Relação com a planilha modelo

| Valor na planilha | Como cadastrar | Ferramenta |
| --- | --- | --- |
| ORIGEM_DESTINO "ORIGEM SP \| DESTINO SP" | Um par em `F21`. | [[fisa163]] |
| ORIGEM_DESTINO "ORIGEM TODAS UFS (EXCETO SP) \| DESTINO SP" | Um par por UF de origem diferente de SP, todas com destino SP. Em filial de SP é o perfil padrão `000004`. | [[fisa163]] ou [[fisa171]] |
| PARTICIPANTE "TODOS" | Duas linhas `TODOS`: uma para fornecedores e uma para clientes. | [[fisa164]] |
| PARTICIPANTE "TODOS (exceto simples nacional)" | Lista de todos os clientes e fornecedores com o campo de optante do Simples igual a "não". | [[fisa171]] (filtro "Optante Pelo SIMPLES Nacional"), ou filtro automático `A1_SIMPNAC`/`A2_SIMPNAC` |
| PARTICIPANTE "Fornecedores exterior" | Lista de fornecedores estrangeiros. | [[fisa171]] pelo filtro de estado ou de tipo, ou filtro automático por `A2_EST`, `A2_TIPO` ou `A2_PAIS`; o valor depende de como o exterior é cadastrado |
| OPERACAO com CFOPs | Uma linha por CFOP. | [[fisa165]] |
| PRODUTO "TODOS - Todos os produtos" | Uma linha `TODOS`, com as origens desejadas. | [[fisa166]] |
| PRODUTO "TODOS exceto NCM 11111111, 22222222" | Lista de todos os produtos cujo NCM não é nenhum dos dois. | [[fisa171]]: adicionar sem filtro de NCM e remover uma vez para cada NCM excluído |
| "Regras por NCM" (uma regra por NCM) | Um perfil de produto por NCM, com os produtos daquele NCM. | [[fisa171]] (NCM De = NCM Até) ou filtro automático `B1_POSIPI` |

As linhas com "exceto", com "exterior" e com NCM descrevem um procedimento, não um campo. [inferência] (montado a partir dos filtros do [[fisa171]] e dos campos filtráveis do [[profile-optimizer]]; as demais linhas são [código])

Para a ferramenta que lê a planilha: sempre que o texto do perfil contiver "exceto", a saída não é um valor de campo, e sim uma **instrução de montagem de lista** (critério de inclusão, critério de remoção e alerta de manutenção). [inferência] (decorre das regras acima)

## A validar

- Conferir, em ambiente de teste, o efeito de duas regras do mesmo tributo sobre a mesma operação antes de qualquer desenho que dependa de sobreposição; o comportamento do motor está descrito em [[enquadramento-de-regras]], fora desta pasta.
- Código que significa "não optante" em `A1_SIMPNAC` e `A2_SIMPNAC`, e existência de cadastros com o campo em branco.
- Como o cliente identifica fornecedor do exterior (`A2_EST` = `EX`, `A2_TIPO` ou `A2_PAIS`).
- Se há, fora dos fontes lidos, rotina que reprocesse todo o cadastro contra um filtro automático recém-criado.
- Desempenho de perfis de produto com dezenas de milhares de linhas (o grid aceita até 9.999.999).

## Fontes

- Fonte: Livros Fiscais/CONFXFIS.prw :: QryTribGen (linha ~454; junções com os perfis nas linhas ~596–656; cláusula de seleção nas linhas ~870–891)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA163.PRW :: ModelDef (linha ~76)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA164.PRW :: ModelDef (linha ~102)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA165.PRW :: ModelDef (linha ~82)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/FISA166.PRW :: ModelDef (linha ~93)
- As regras de `TODOS` e de unicidade desses quatro fontes estão detalhadas em [[fisa163]], [[fisa164]], [[fisa165]] e [[fisa166]].
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: FSA171QRY (linha ~1182)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: MontaWSB1 (linha ~4485)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA171.PRW :: DelF24SQL (linha ~4588)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: getQueryParticipant (linha ~503)
- Fonte: Livros Fiscais/Configurador de Tributos/Perfis/backoffice.fiscal.configurador.profiles.profile-optimizer.tlpp :: getQueryProduct (linha ~717)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: FSA172VLD (linha ~58)

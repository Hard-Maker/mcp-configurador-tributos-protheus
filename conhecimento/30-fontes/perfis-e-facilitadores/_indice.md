---
titulo: "Índice — Perfis, facilitadores, dado adicional e relatórios do Configurador de Tributos"
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Perfis/"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Dado adicional/"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Relatorios/"
  - "Fonte: Livros Fiscais/CONFXFIS.prw :: QryTribGen (linha ~454)"
tags: [configurador-tributos, perfil, facilitador, dado-adicional, relatorio, indice]
---

# Índice — Perfis, facilitadores, dado adicional e relatórios

Esta pasta descreve **os quatro perfis** que dizem a que operações uma regra tributária se aplica, as ferramentas que os preenchem em lote, o dado adicional e os relatórios de conferência. Os cadastros da regra, da base e da alíquota, o motor de cálculo, a apuração e as integrações ficam em outras pastas.

Fontes lidos: as pastas `Perfis`, `Facilitadores`, `Dado adicional` e `Relatorios` de `Livros Fiscais/Configurador de Tributos/` (27 fontes). Fontes de fora foram consultados só para entender chamadas: `CONFXFIS.prw` (enquadramento), `matxfis.prx`, `FISA170.PRW`, `FISA160.PRW` e `CRM980EventBRAFIS.prw`.

## Notas

### Conceitos e perguntas

| Nota | Assunto |
| --- | --- |
| [[da-planilha-ao-cadastro]] | Como cada coluna da planilha vira perfil e regra; ordem de cadastro; caminhos de gravação |
| [[excecoes-em-perfis]] | Por que não existe "todos exceto" e como montar a lista do complemento |
| [[importacao-em-massa]] | Resposta à pergunta central: não há importação de perfis nem de regras por arquivo |

### Perfis

| Nota | Assunto |
| --- | --- |
| [[fisa163]] | Perfil de origem e destino (pares de UF); quatro perfis padrão |
| [[fisa164]] | Perfil de participante (clientes e fornecedores); `TODOS` por tipo; bloqueio de exclusão |
| [[fisa165]] | Perfil de operação (CFOP, tipo de operação, código de serviço); 53 perfis padrão; mensagens e dados adicionais |
| [[fisa166]] | Perfil de produto (produtos e origens); `TODOS`; o NCM não participa |
| [[profile-optimizer]] | Filtros automáticos (`CKJ`/`CKK`) e inclusão ou retirada automática de cadastros nos perfis |
| [[api-rest-perfis]] | API REST de perfis de participante e de produto: rotas, corpo, respostas, caminho em lote |

### Facilitadores e cargas

| Nota | Assunto |
| --- | --- |
| [[fisa171]] | Assistente que inclui ou remove itens em lote nos perfis, por filtro ou marcação |
| [[fisa172]] | Assistente que liga um cliente, fornecedor ou produto a vários perfis |
| [[fisa160n]] | Carga fixa das regras de CBS e IBS de 2026; chave MD5 da regra |
| [[importacoes-csv-ibs-cbs]] | Importação por CSV das tabelas cClassTrib, indicador de operação e crédito presumido |

### Dado adicional

| Nota | Assunto |
| --- | --- |
| [[dado-adicional]] | Catálogo `CK2`, valores em `CK3`/`CK4`/`CK5`, onde entra no cálculo |

### Relatórios

| Nota | Assunto |
| --- | --- |
| [[fisr160]] | Tributos do Configurador por documento fiscal: regra, base, alíquota e valor por item |
| [[fisr160a]] | Conferência da escrituração: tributado, isento, outros, diferido e majorado por regra |
| [[fisr161]] | Conferência de uma apuração: débitos, créditos, ajustes, saldos e resumo |
| [[fisr181]] | Conferência do estorno de crédito de ICMS pela última entrada |

## Coluna de perfil da planilha → rotina → tabela.campo → o que o ERP aceita

| Coluna da planilha | Rotina | Tabela.campo | O que o ERP aceita |
| --- | --- | --- | --- |
| ORIGEM_DESTINO(UF) | [[fisa163]] (nó `024` do [[fisa170]]); perfil tipo `01` | `F21.F21_UFORI` + `F21.F21_UFDEST`; na regra, `F2B.F2B_PEROD` | Um par de UF por linha. Par não se repete no perfil. **Não aceita** `TODOS` nem "exceto": "todas as UFs" são todas as combinações gravadas. O motor exige o par exato. [código] |
| PARTICIPANTE | [[fisa164]] (nó `023`); perfil tipo `02` | `F22.F22_TPPART` + `F22.F22_CLIFOR` + `F22.F22_LOJA`; na regra, `F2B.F2B_PERFPA` | Tipo `1` (fornecedor, deve existir em `SA2`) ou `2` (cliente, deve existir em `SA1`), com código e loja; ou `TODOS` + loja `ZZ…`, por tipo. `TODOS` e específicos do mesmo tipo não convivem. **Não aceita** "exceto", regime, UF ou país. [código] |
| OPERACAO (CFOP) | [[fisa165]] (nó `022`); perfil tipo `03` | `F23.F23_CFOP`; na regra, `F2B.F2B_PERFOP` | Um CFOP por linha; ao menos um CFOP obrigatório; CFOP não se repete. **Não há** `TODOS` para CFOP: "todos os CFOPs" é a lista inteira (perfil padrão `000051`). [código] |
| OPERACAO (tipo de operação) | [[fisa165]] | `F26.F26_TPOPER` | Código da tabela `DJ` do `SX5` ou `TODOS` (sugerido na inclusão). `TODOS` e específicos não convivem. Lista opcional na tela. [código] |
| OPERACAO (serviço) | [[fisa165]] | `CIO.CIO_CODISS` | Código de serviço ou `TODOS`. Lista opcional na tela, mas necessária para enquadrar operação com código de serviço. [código] |
| PRODUTO | [[fisa166]] (nó `021`); perfil tipo `04` | `F24.F24_CDPROD`; na regra, `F2B.F2B_PERFPR` | Código de produto existente em `SB1` ou `TODOS`. `TODOS` e específicos não convivem. **Não aceita** NCM, faixa nem "exceto" (o campo `F24_CODNCM` existe e não é usado). [código] |
| PRODUTO (origem) — aba "Regras por NCM" | [[fisa166]] | `F25.F25_ORIGEM` | Códigos da tabela `S0` do `SX5`; todas as origens são sugeridas na inclusão; ao menos uma. **Não há** `TODOS` para origem. [código] |

Regras comuns: o código do perfil (`F20_CODIGO`) é único por tipo e filial; o mesmo item pode estar em vários perfis; o mesmo perfil pode ser usado por várias regras. [código]

## Tabelas citadas

| Alias | Descrição | Rotina que mantém |
| --- | --- | --- |
| `F20` | Cabeçalho do perfil (código, descrição, tipo `01` a `04`, status) | [[fisa163]], [[fisa164]], [[fisa165]], [[fisa166]] |
| `F21` | UF de origem e destino do perfil tipo `01` | [[fisa163]] |
| `F22` | Participantes do perfil tipo `02` | [[fisa164]] |
| `F23` | CFOPs do perfil tipo `03` | [[fisa165]] |
| `F26` | Tipos de operação do perfil tipo `03` | [[fisa165]] |
| `CIO` | Códigos de serviço do perfil tipo `03` | [[fisa165]] |
| `CKC` | Mensagens do perfil de operação | [[fisa165]] |
| `CI6`, `CI7` | Política de tributo por tipo de nota, no perfil de operação | [[fisa165]] |
| `F24` | Produtos do perfil tipo `04` | [[fisa166]] |
| `F25` | Origens de produto do perfil tipo `04` | [[fisa166]] |
| `CKJ` | Cabeçalho do filtro automático de perfil (participante e produto) | [[api-rest-perfis]] (lido por [[profile-optimizer]]) |
| `CKK` | Itens (chave e valor) do filtro automático | [[api-rest-perfis]] (lido por [[profile-optimizer]]) |
| `CK2` | Catálogo de dados adicionais | Carga `ChargeCk2` ([[dado-adicional]]) |
| `CK3` | Dados adicionais da regra de escrituração | Rotina da regra de escrituração (ver [[fisa160j]]) |
| `CK4` | Dados adicionais do perfil de operação | [[fisa165]] |
| `CK5` | Dados adicionais da regra de cálculo | [[fisa160]] |
| `CKB` | CST e cClassTrib de IBS/CBS | [[taxclassification]]; carga em [[importacoes-csv-ibs-cbs]] |
| `CI1` | Indicadores de operação (indOp) | [[taxindop]]; carga em [[importacoes-csv-ibs-cbs]] |
| `CJN` | Códigos de crédito presumido de IBS/CBS | [[presumedcredit]]; carga em [[importacoes-csv-ibs-cbs]] |
| `F2B` | Regra tributária; guarda os códigos dos quatro perfis | [[fisa160]] (gravada também por [[fisa160n]]) |
| `F27` | Regra de base de cálculo | [[fisa161]] (gravada também por [[fisa160n]]) |
| `F28` | Regra de alíquota | [[fisa162]] (gravada também por [[fisa160n]]) |
| `F2E` | Cadastro de tributos | Fora desta pasta |
| `CIN` | Fórmulas das regras | Fora desta pasta (ver [[fisa160]]) |
| `F2D` | Tributo calculado por item de documento | Motor de cálculo; lida por [[fisr160]], [[fisr160a]] e [[dado-adicional]] |
| `CJ3` | Valores de escrituração do tributo | Motor de cálculo; lida por [[fisr160a]] |
| `F2H`, `F2I`, `F2J`, `F2K`, `F2M` | Apuração: cabeçalho, saldos, valores por regra, resumo e ajustes | [[fisa173]]; lidas por [[fisr161]] |
| `CJM` | Estorno de crédito de ICMS pela última entrada | Fora desta pasta; lida por [[fisr181]] |
| `CDA` | Lançamentos do documento fiscal | Fora desta pasta; lida por [[fisr181]] |
| `SFT` | Itens do livro fiscal | Fora desta pasta; lida por [[fisr160]] e [[fisr160a]] |
| `SA1`, `SA2`, `SB1` | Clientes, fornecedores e produtos | Cadastros do ERP; fonte dos itens de perfil e dos filtros |
| `SB5`, `SBZ` | Complemento e indicadores do produto | Cadastros do ERP; lidas pelos filtros de produto |
| `SYD`, `SBM`, `F0G`, `CC2`, `ACY`, `CCQ`, `SYA` | NCM, grupo de produto, CEST, municípios, grupo de vendas, códigos de serviço, países | Cadastros do ERP; consultas de apoio de [[fisa171]] e [[api-rest-perfis]] |
| `SX5` | Tabelas genéricas: `12` UF, `13` CFOP, `DJ` tipo de operação, `60` código de serviço, `S0` origem do produto, `02` tipo de produto, `21` grupo de tributação | Configurador do ERP |

## Lacunas

### Não encontrado no código lido

- Importação de perfis ou de regras tributárias a partir de arquivo ([[importacao-em-massa]]).
- Qualquer operador de exceção ("exceto", "diferente de") em perfis, filtros automáticos, facilitador ou API ([[excecoes-em-perfis]]).
- Rota de API para perfil de origem/destino e para perfil de operação ([[api-rest-perfis]]).
- Rotina que reprocesse todo o cadastro quando um filtro automático é criado ou alterado ([[profile-optimizer]]).
- Verificação, nos fontes [[fisa163]] e [[fisa165]], de uso do perfil em regra antes da exclusão (existe em [[fisa164]] e [[fisa166]]).
- Tela para o usuário criar dado adicional próprio ([[dado-adicional]]).
- Uso do campo `F24_CODNCM` em qualquer fonte de `Livros Fiscais`.

### Depende do dicionário de dados ou do ambiente

- Validações de dicionário dos campos de item (`F21_UFORI`, `F21_UFDEST`, `F23_CFOP`, `F24_CDPROD`), obrigatoriedade e tamanhos.
- Compartilhamento das tabelas de perfil entre filiais.
- Opções dos campos usados como critério (`A1_SIMPNAC`, `A2_SIMPNAC`, `A1_CONTRIB`, `A2_TIPO` e outros) e como o exterior é cadastrado (`EX` na tabela `12`, `A2_EST`, `A2_PAIS`).
- Textos das perguntas dos relatórios e das constantes de tela (arquivos `.CH` não disponíveis).
- Tela (PO-UI) que consome a API de perfis, autenticação e permissões.
- Disponibilidade de `CI6`/`CI7` na 12.1.2510 (a habilitação cita a 12.1.2610).

### A confirmar em teste

- Envio de `TODOS` pela API e comportamento do caminho em lote (1.000 participantes ou mais), que grava sem o modelo MVC.
- Busca da linha `TODOS` de participante com loja `ZZ` quando `F22_LOJA` tem mais de dois caracteres ([[fisa171]], [[profile-optimizer]]).
- Geração de código em [[fisa160n]] (parâmetros da consulta de maior código em ordem trocada).
- Momento em que `F20_STATUS` é recalculado, já que a chamada no modelo está comentada.
- Chamadas do [[fisa172]] e do otimizador a partir dos cadastros de fornecedor e de produto (só a do cadastro de clientes foi lida).
- Leitura de CSV com fim de linha diferente do padrão Windows e com acentuação nos cabeçalhos ([[importacoes-csv-ibs-cbs]]).

### Fora do escopo desta pasta

- Campos e validações da regra, da base e da alíquota: [[fisa160]], [[fisa161]], [[fisa162]].
- Efeito de duas regras do mesmo tributo sobre a mesma operação: [[enquadramento-de-regras]].
- Status e aprovação de regras: [[status-e-aprovacao-de-regras]].
- Integração de classificação tributária que grava regras (prefixo `CLASSTRIB-` na chave MD5): pasta `Integracoes`.
- Rotina que grava `CJM` (estorno de crédito de ICMS).

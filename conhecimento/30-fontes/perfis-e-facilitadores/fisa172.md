---
titulo: "FISA172 — Facilitador de amarração de perfis tributários"
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: FSA172FAC (linha ~23)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: FSA172VLD (linha ~58)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: FSA172VIEW (linha ~78)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: x172Wizard (linha ~191)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: x172GrvPer (linha ~281)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: x172AtuPer (linha ~373)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: x172Query (linha ~693)"
  - "Fonte: Livros Fiscais/CRM980EventBRAFIS.prw :: AfterTTS (linha ~144)"
tags: [perfil, facilitador, participante, produto, F20, F22, F24, MV_FACAUTO]
---

# FISA172 — Facilitador de amarração de perfis tributários

## Para que serve

O FISA172 liga **um** cadastro (um cliente, um fornecedor ou um produto) a **vários** perfis tributários de uma vez. [código]

É o caminho inverso do [[fisa171]], que parte do perfil e alcança muitos cadastros. [código]

Serve para o dia a dia depois da implantação: quando um cliente, fornecedor ou produto novo é incluído, o ERP pergunta se ele deve entrar em algum perfil já existente. [código]

Ele atua só em dois tipos de perfil: participante (`F20_TIPO` = `02`, itens em `F22`) e produto (`F20_TIPO` = `04`, itens em `F24`). Perfis de origem/destino e de operação ficam fora. [código]

**Importação por arquivo: não encontrado.** O fonte não lê arquivo algum; toda a entrada é o cadastro que acionou o facilitador e a marcação de perfis na tela. [código]

## Como acessar

Não há item de menu próprio. O fonte expõe três funções públicas, chamadas por outras rotinas. [código]

| Função | Parâmetro | O que faz |
| --- | --- | --- |
| `FSA172VLD()` | nenhum | Diz se o facilitador pode ser acionado. [código] |
| `FSA172FAC(aDadosFac)` | `{tipo, código, loja}` | Pergunta ao usuário se quer vincular o cadastro a perfis e abre o assistente. [código] |
| `FSA172VIEW(aDadosView)` | `{tipo, código, loja}` | Abre uma janela com os perfis em que o cadastro já está, com botões para vincular a outros e para desvincular. [código] |

O primeiro elemento do vetor é o texto `"CLIENTE"`, `"FORNECEDOR"` ou `"PRODUTO"`; o segundo é o código; o terceiro é a loja (não usado para produto). [código]

### Condições para o facilitador aparecer

`FSA172VLD` só devolve verdadeiro quando as quatro condições valem: [código]

- país `BRA`;
- execução com tela (não é rotina automática, `IsBlind` falso);
- parâmetro `MV_FACAUTO` ligado (o padrão, quando o parâmetro não existe, é desligado);
- tabela `F20` existente no dicionário.

`FSA172FAC` ainda exige que exista ao menos um perfil do tipo correspondente (`02` ou `04`) na filial, e que o usuário responda "sim" à pergunta "Existem perfis tributários cadastrados nesta filial. Deseja vincular este … a um ou mais perfis?". [código]

### Quem chama

- Cadastro de clientes: `CRM980EventBRAFIS :: AfterTTS` chama `FSA172FAC({"CLIENTE", código, loja})` depois da gravação, só na **inclusão**, só se `FSA172VLD` devolveu verdadeiro e só se a rotina em execução não for o `FISA170`. [código]
- O comentário do fonte explica a última condição: quando o cliente é cadastrado de dentro do Configurador (pela consulta padrão), ele já é vinculado ao perfil. [código]
- Chamadas para fornecedor e produto: o FISA172 trata os três tipos, mas na pasta `Livros Fiscais` só foi encontrada a chamada do cadastro de clientes; ver "A validar". [código]

## Tabelas e campos

| Tabela | Campo | Significado | Uso no FISA172 |
| --- | --- | --- | --- |
| `F20` | `F20_FILIAL`, `F20_TIPO`, `F20_CODIGO`, `F20_DESC` | Cabeçalho do perfil. | Lista de perfis oferecidos e de perfis em que o cadastro já está. [código] |
| `F22` | `F22_FILIAL`, `F22_CODIGO`, `F22_TPPART`, `F22_CLIFOR`, `F22_LOJA` | Participantes do perfil. | Leitura para saber onde o participante já está; gravação por `FSA164GF22`. [código] |
| `F24` | `F24_FILIAL`, `F24_CODIGO`, `F24_CDPROD` | Produtos do perfil. | Leitura para saber onde o produto já está; gravação por `FSA166GF24`. [código] |

O FISA172 não grava direto nas tabelas: toda inclusão e exclusão passa por `FSA164GF22` ([[fisa164]]) ou `FSA166GF24` ([[fisa166]]). [código]

## Regras e validações

### Assistente de vínculo

1. **Seleção dos Perfis**: lista os perfis do tipo (`02` ou `04`) da filial corrente em que o cadastro **ainda não está**. A lista vem desmarcada; o usuário marca um ou vários. [código]
2. **Resumo**: mostra os perfis marcados; ao concluir, grava. [código]

- Se o cadastro já está em todos os perfis do tipo, o assistente não abre e aparece a mensagem de que não há perfis disponíveis. [código]
- É obrigatório marcar ao menos um perfil ("Deverá ser selecionado ao menos um perfil para prosseguir!"). [código]
- A lista de perfis disponíveis considera o participante pelo trio tipo + código + loja; para produto, pelo código. [código]

### Gravação

- A inclusão roda dentro de uma transação: ou grava em todos os perfis marcados, ou em nenhum. Se uma gravação falhar, a transação é desfeita e o laço para. [código]
- Antes de gravar em cada perfil, o fonte confere de novo se o vínculo já existe; se existir, pula. [código]
- Cliente vira linha de `F22` com `F22_TPPART` = `2`; fornecedor, com `F22_TPPART` = `1`. [código]
- **Perfil com "TODOS"**: as funções de gravação devolvem a lista de perfis não atualizados; o FISA172 então mostra o aviso de que o perfil já tem "TODOS" configurado, que o cadastro já está implicitamente contemplado e que não pode ser vinculado individualmente, com a contagem de perfis atualizados e não atualizados. [código]
- A regra que impede item específico em perfil com "TODOS" está em [[fisa164]] e [[fisa166]]. [código]

### Consulta e desvínculo (`FSA172VIEW`)

- Mostra os perfis em que o cadastro está, com código e descrição. [código]
- Botão "Vincular a Outro(s) Perfil(is)": abre o mesmo assistente. [código]
- Botão "Desvincular do Perfil Selecionado": pede confirmação e exclui o vínculo do perfil posicionado, um perfil por vez, dentro de transação. [código]
- Sem perfil na lista, o desvínculo é recusado ("Nenhum perfil selecionado para desvincular."). [código]

## Valores de domínio

| Item | Valor | Significado |
| --- | --- | --- |
| tipo do facilitador (1º elemento do vetor) | `CLIENTE` | Perfil de participante, `F22_TPPART` = `2`. [código] |
| tipo do facilitador | `FORNECEDOR` | Perfil de participante, `F22_TPPART` = `1`. [código] |
| tipo do facilitador | `PRODUTO` | Perfil de produto. [código] |
| operação passada às funções de gravação | `INCLUI` / `EXCLUI` | Vincular / desvincular. [código] |
| `MV_FACAUTO` | verdadeiro / falso | Liga ou desliga a pergunta de vínculo na inclusão do cadastro; padrão falso. [código] |

## Relação com a planilha modelo

| Coluna da planilha | Efeito do FISA172 |
| --- | --- |
| PARTICIPANTE | Mantém a lista de `F22` em dia para perfis que listam clientes ou fornecedores um a um. Não serve para perfis "TODOS". [código] |
| PRODUTO | Mantém a lista de `F24` em dia para perfis que listam produtos um a um (por exemplo, os montados a partir de uma lista de NCM). [código] |
| ORIGEM_DESTINO(UF), OPERACAO | Sem relação: o FISA172 não trata esses perfis. [código] |

O FISA172 não é ferramenta de carga da planilha: ele trata um cadastro por vez. Para montar o perfil em lote, ver [[fisa171]] e [[da-planilha-ao-cadastro]]. [código]

Ele importa para a planilha por outro motivo: perfis com exceção ("todos exceto…") viram listas explícitas, e listas explícitas envelhecem. Com `MV_FACAUTO` ligado, o usuário é lembrado de vincular cada cadastro novo. [inferência] (a lista em `F22`/`F24` guarda códigos, não o critério; ver [[excecoes-em-perfis]])

## Pontos de atenção

- **Só na inclusão e só com tela.** Cadastro alterado, cadastro incluído por rotina automática ou por integração não aciona o facilitador. [código]
- **Depende de `MV_FACAUTO`.** Com o parâmetro desligado (padrão), nada é perguntado. [código]
- **Não avalia critério.** O usuário escolhe os perfis à mão; o FISA172 não sabe se o cadastro "deveria" estar no perfil. A inclusão automática por critério é papel do [[profile-optimizer]]. [código]
- **Só a filial corrente.** Perfis de outras filiais não aparecem. [código]
- O texto do aviso de "TODOS" fala em "produto" mesmo quando o cadastro é cliente ou fornecedor; o texto é fixo no fonte. [código]
- O cadastro de clientes aciona, na mesma gravação, o otimizador (`f164ProfOp`) e depois o facilitador; um cliente já incluído pelo otimizador em um perfil não aparece mais na lista desse perfil. [inferência] (a ordem das chamadas em `AfterTTS` e o filtro "ainda não está" de `x172Query`)

## A validar

- Onde `FSA172FAC` é chamado para fornecedor e para produto, e onde `FSA172VIEW` é chamado (os cadastros de fornecedor e de produto estão fora dos fontes lidos).
- Descrição e valor padrão de `MV_FACAUTO` no dicionário de parâmetros.
- Comportamento da cópia de perfil para "endereço complementar" de cliente (`CRM980PfEnd`), citada no cadastro de clientes e não analisada aqui.

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: FSA172FAC (linha ~23)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: FSA172VLD (linha ~58)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: FSA172VIEW (linha ~78)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: x172Wizard (linha ~191)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: x172GrvPer (linha ~281)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: x172AtuPer (linha ~373)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: x172VlMark (linha ~544)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: x172Query (linha ~693)
- Fonte: Livros Fiscais/Configurador de Tributos/Facilitadores/FISA172.PRW :: x172VldDesv (linha ~834)
- Fonte: Livros Fiscais/CRM980EventBRAFIS.prw :: AfterTTS (linha ~144)

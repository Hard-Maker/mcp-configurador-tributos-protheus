---
titulo: Mensagens vinculadas a regras do Configurador
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Trilha de conhecimento - Reforma Tributária — https://tdn.totvs.com/pages/releaseview.action?pageId=922703518 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, mensagens, efd, c197, c195]
---

# Mensagens vinculadas a regras do Configurador

## Resumo

O Configurador tem um Cadastro de Mensagem (rotina `FISA178`, tabela `CJ8`), acessado pelo menu da Regra de Ajuste de Lançamento. Na primeira fase documentada, ele atende às mensagens dos registros 0460, C195 e C197 da EFD ICMS/IPI, e a mensagem é ligada ao ajuste pelo campo `CJA_CODMSG`. Não foi encontrado, nos trechos lidos, cadastro de mensagem para os dados adicionais da nota fiscal eletrônica vinculada a regra de cálculo.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Cadastro

- Caminho: menu Regra de Ajuste de Lançamento → Cadastro de Mensagem. `[TDN]`
- Rotina `FISA178`; a tabela `CJ8` é listada como cadastro de mensagem. `[TDN]`
- Cada mensagem recebe um Identificador e um Grupo de Mensagens, preenchidos na aba Mensagem. `[TDN]`
- Há um campo de tipo, do tipo combo, com as opções 2 - Regra de Escrituração e 3 - Regra de Cálculo. `[TDN]`
- O campo `CJ8_TRIFIL` ("Regra a ser consultada") abrange as três esferas: estadual, federal e municipal. `[TDN]`
- Quando o tributo da regra é um tributo genérico, o campo `CJ8_TBCONF` é habilitado e consulta a tabela `F2B`. `[TDN]`

### Uso

- Depois de criada, a mensagem é amarrada a uma regra de ajuste de lançamento. `[TDN]`
- No item da regra de ajuste, o campo `CJA_CODMSG` recebe a mensagem pré-cadastrada em `FISA178`, que vai para o campo 3 do registro C197 da EFD ICMS/IPI. `[TDN]`
- O campo `CJA_GERMSG` define o tipo de geração da mensagem conforme a regra do estado (informações adicionais E115/1925). `[TDN]` Ver [[regra-de-ajuste-de-lancamento]].

### Alcance declarado

- Na primeira fase, o cadastro contempla as mensagens usadas nos registros 0460, C195 e C197 da EFD ICMS/IPI. `[TDN]`
- A Trilha de conhecimento da Reforma Tributária tem uma aula sobre regra de ajustes de lançamento com cadastro de mensagem. `[TDN]`

## O que pode, o que deve e o que não pode

- Deve: cadastrar a mensagem antes de usá-la na regra de ajuste. `[TDN]`
- Deve: informar Identificador e Grupo de Mensagens. `[TDN]`
- Pode: montar mensagem que consulta valores de regra de escrituração ou de regra de cálculo, conforme o tipo escolhido. `[TDN]`
- Não pode: assumir que este cadastro gera texto em dados adicionais da NF-e; a documentação lida só o liga aos registros 0460, C195 e C197. `[inferência]` — deduzido do alcance declarado "primeira fase".

## Relação com a planilha modelo

- A planilha não tem coluna de mensagem. Mensagens legais por operação (fundamento de isenção, diferimento, ST) não são cobertas pelas colunas atuais nem, pelo que foi lido, por este cadastro. `[inferência]` — comparação entre a lista de colunas e o alcance documentado.

## A validar

- Opção 1 do campo de tipo (o trecho mostra apenas 2 e 3).
- Estrutura completa da `CJ8` e sintaxe para inserir valores calculados no texto da mensagem.
- Se existe, na 12.1.2510, mecanismo do Configurador para mensagens em dados adicionais da NF-e (`infCpl`, `infAdProd`) ligadas a regra de cálculo ou de escrituração, ou se isso continua na fórmula de mensagem do TES.
- Conteúdo da página "CFGTRIB - Dados Adicionais" e sua relação com mensagens.

## Fontes

- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)
- TDN: Trilha de conhecimento - Reforma Tributária — https://tdn.totvs.com/pages/releaseview.action?pageId=922703518 (acesso em 2026-12-17, via trechos de busca)

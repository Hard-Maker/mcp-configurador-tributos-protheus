---
titulo: Dados de cliente ficam fora do cofre e fora do git
tipo: decisao
escopo: geral
release: "12.1.2510"
estado: revisado
revisao: 2026-12-17
situacao: vigente
aprovado_por: responsável pelo projeto
fontes: []
tags: [decisao, privacidade]
---

# Dados de cliente ficam fora do cofre e fora do git

## Contexto

O projeto usa XMLs, planilhas e relatórios de clientes reais para desenvolver e testar o método. O repositório é privado, mas a base de conhecimento precisa poder ser compartilhada com toda a equipe e com assistentes de IA, e um mesmo assistente pode atender mais de um cliente.

## Decisão

1. Todo material de cliente fica em `clientes/<cliente>/`, pasta ignorada pelo git.
2. O cofre `conhecimento/` e o código em `motor/` não contêm razão social, CNPJ, chave de nota, código de produto nem valores de documentos reais. Testes usam dados fictícios.
3. O CNPJ da filial e os caminhos dos insumos entram nos scripts por argumento.
4. Um relatório sobre um cliente reutiliza o método geral; os exemplos identificáveis não saem da pasta do cliente.

## Motivo

Separar na origem é mais seguro do que filtrar na saída. Com a regra de pasta, qualquer pessoa ou ferramenta sabe o que pode ser compartilhado sem ler o conteúdo.

## Consequência

- A pasta `clientes/` não tem cópia no repositório remoto: o backup dela é responsabilidade de quem conduz o projeto do cliente.
- Antes de unificar clientes numa mesma ferramenta, é preciso autorização por identidade e por projeto.

## Fontes

- Decisão tomada na abertura do projeto, em 17/12/2026.

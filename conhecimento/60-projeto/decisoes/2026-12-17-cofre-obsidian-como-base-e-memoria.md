---
titulo: O cofre Obsidian é a base de conhecimento e a memória do projeto
tipo: decisao
escopo: geral
release: "12.1.2510"
estado: revisado
revisao: 2026-12-17
situacao: vigente
aprovado_por: responsável pelo projeto
fontes: []
tags: [decisao, cofre]
---

# O cofre Obsidian é a base de conhecimento e a memória do projeto

## Contexto

A equipe quer uma fonte única de conhecimento sobre o Configurador de Tributos, editável por pessoas e utilizável por assistentes de IA diferentes, sem depender de um produto específico.

## Decisão

1. A pasta `conhecimento/` do repositório é um cofre Obsidian: Markdown com metadados no topo e links entre notas.
2. A mesma pasta é a fonte lida pelas ferramentas (busca textual por arquivo; sem banco vetorial nesta fase).
3. A memória do projeto — decisões, diário, perguntas em aberto e roteiro — fica em `60-projeto`, no padrão descrito em [[memoria-do-projeto]].
4. Toda nota segue a [[convencao-de-notas]].

## Motivo

Markdown versionado é legível por qualquer assistente e por qualquer pessoa, permite revisão por diferença de texto e não prende o conteúdo a uma ferramenta. O Obsidian acrescenta navegação por links e busca sem exigir servidor.

## Consequência

- Alterar uma nota não atualiza sozinha uma ferramenta já publicada: a publicação é um passo próprio.
- A qualidade da base depende da disciplina de fonte e de estado (`rascunho` ou `revisado`) em cada nota.

## Fontes

- Decisão tomada na abertura do projeto, em 17/12/2026.

---
titulo: Fontes da TOTVS são descritos, não copiados
tipo: decisao
escopo: geral
release: "12.1.2510"
estado: revisado
revisao: 2026-12-17
situacao: vigente
aprovado_por: responsável pelo projeto
fontes: []
tags: [decisao, fontes]
---

# Fontes da TOTVS são descritos, não copiados

## Contexto

Os fontes AdvPL/TLPP da release são a referência mais precisa do que o ERP aceita e bloqueia. Eles são material da TOTVS e a base de conhecimento será compartilhada.

## Decisão

1. As notas descrevem o comportamento observado no código e citam o arquivo e a função, com a linha aproximada.
2. Trecho literal só quando indispensável para o entendimento, com no máximo 8 linhas.
3. Os fontes não são copiados para o repositório.
4. Toda afirmação lida no código é marcada com `[código]` e vale para a release indicada na nota.

## Motivo

A descrição com referência dá ao analista o que ele precisa e permite conferir a origem, sem redistribuir o código.

## Consequência

- A cada nova release, as notas de `30-fontes` precisam ser revistas contra os fontes novos.
- Quem não tem acesso aos fontes confere pela documentação oficial citada nas notas de `10-conceitos-tdn` e `20-faq-totvs`.

## Fontes

- Decisão tomada na abertura do projeto, em 17/12/2026.

---
titulo: Como usar o cofre
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes: []
tags: [cofre, instrucoes, assistente]
---

# Como usar o cofre

Instruções para quem consulta, para quem escreve e para assistentes de IA que usam esta base como contexto.

## Para quem consulta

- Abra a pasta `conhecimento/` como cofre no Obsidian. Os links entre notas e a busca funcionam sem plugin adicional.
- Comece por [[inicio]]. Cada pasta tem um `_indice.md` com as notas, as tabelas citadas e as lacunas conhecidas.
- Confira sempre o `estado` e a `release` no topo da nota. `rascunho` ainda não passou por revisão.

## Ordem de confiança

Quando duas notas discordarem, vale esta ordem:

1. `[código]` da release indicada — é o que o ERP executa.
2. `[TDN]` e `[FAQ]` — documentação oficial, que pode estar à frente ou atrás da release.
3. `[inferência]` — dedução, a confirmar.

Divergência entre código e documentação não se resolve em silêncio: registre nas duas notas, na seção "A validar", e em [[perguntas-em-aberto]].

## Para quem escreve

- Siga a [[convencao-de-notas]] e parta de um dos modelos em `90-modelos`.
- Nota nova nasce como `rascunho`. Passa a `revisado` quando outra pessoa conferiu as fontes.
- Ao mudar de release, não sobrescreva: revise a nota, atualize `release` e `revisao` e registre o que mudou em "Pontos de atenção".
- Decisão de projeto vai para `60-projeto/decisoes`, uma por arquivo. Veja [[memoria-do-projeto]].

## Para assistentes de IA

1. **Delimite antes de responder**: cliente, filial, período, sentido da operação, tributo, modelo de documento e release. Dado ausente fica dito, não presumido.
2. **Consulte a base antes de afirmar.** Cite a nota e a fonte dela. Se a base não sustenta a resposta, diga que falta sustentação e pergunte.
3. **Separe três coisas** em toda resposta: o que foi observado no documento, o que é interpretação fiscal e o que precisa de validação. Veja [[estados-da-evidencia]].
4. **Não invente** imposto, alíquota, crédito, NCM, CFOP, código de regra ou base legal.
5. **Não aprove.** Proposta de valor é sugestão; o aceite é do Fiscal do projeto, com responsável e vigência.
6. **Não grave no ERP.** As ferramentas deste projeto leem documentos e geram planilhas de proposta.
7. **Não misture clientes.** Evidência de um cliente não vale para outro, e nada de cliente é gravado no cofre.

## O que este cofre não é

- Não substitui a legislação nem o parecer fiscal.
- Não é cópia da documentação da TOTVS: resume, aponta a origem e acrescenta o que o código mostra.
- Não contém código-fonte do ERP.

## Fontes

- [[convencao-de-notas]]
- [[metodo-de-analise]]

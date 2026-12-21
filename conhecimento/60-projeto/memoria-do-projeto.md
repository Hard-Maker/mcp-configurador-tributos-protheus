---
titulo: Memória do projeto
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-21
fontes: []
tags: [projeto, memoria]
---

# Memória do projeto

Esta pasta é a memória compartilhada do projeto: o que foi decidido, o que foi feito e o que ainda está em aberto. Pessoas e assistentes de IA leem e escrevem aqui seguindo o mesmo padrão, para que uma sessão de trabalho continue de onde a anterior parou.

## O que vai em cada lugar

| Lugar | O que guarda | Regra |
| --- | --- | --- |
| `60-projeto/decisoes/` | Uma decisão por arquivo, `AAAA-MM-DD-assunto.md` | Contexto, decisão, motivo, consequência e quem aprovou. Decisão não se edita: uma nova substitui a antiga e aponta para ela. |
| `60-projeto/diario/` | Um arquivo por dia de trabalho, `AAAA-MM-DD.md` | O que foi feito, o que se aprendeu, o que ficou pendente. Curto. |
| [[perguntas-em-aberto]] | Dúvidas que travam alguma decisão | Cada pergunta tem dono e some da lista quando vira decisão. |
| [[roteiro]] | Etapas do projeto e situação de cada uma | Atualizado ao fim de cada etapa. |
| `clientes/<cliente>/` (fora do cofre) | Escopo, insumos, execuções e relatórios de um cliente | Nunca versionado. Nada daqui é copiado para o cofre. |

## Rotina de uma sessão de trabalho

**Ao começar**

1. Ler [[inicio]], esta nota, o diário mais recente e [[perguntas-em-aberto]].
2. Se o trabalho for de um cliente, ler o `LEIA-ME.md` da pasta dele em `clientes/`.

**Ao terminar**

1. Escrever o diário do dia, partindo de [[modelo-diario]].
2. Registrar como decisão o que foi decidido com a equipe, partindo de [[modelo-decisao]].
3. Atualizar [[perguntas-em-aberto]] e [[roteiro]].
4. Conhecimento novo sobre o ERP vira nota na pasta certa do cofre, com fonte. Diário não é base de conhecimento.

## O que um assistente de IA pode registrar sozinho

- Diário da sessão e atualização do roteiro.
- Notas de conhecimento em estado `rascunho`, com fonte.
- Perguntas em aberto.

O que depende de uma pessoa: aprovar decisão, passar nota a `revisado`, e qualquer registro de aceite fiscal.

## Decisões vigentes

- [[2026-12-17-dados-de-cliente-fora-do-git]]
- [[2026-12-17-cofre-obsidian-como-base-e-memoria]]
- [[2026-12-17-fontes-totvs-descrever-sem-copiar]]
- [[2026-12-17-motor-em-python-com-biblioteca-padrao]]
- [[2026-12-17-arquitetura-da-ferramenta]]
- [[2026-12-19-skill-como-plugin-do-claude-code]]
- [[2026-12-21-regra-de-levantamento-por-ncm]]

## Fontes

- Padrão definido na abertura do projeto, em 17/12/2026.

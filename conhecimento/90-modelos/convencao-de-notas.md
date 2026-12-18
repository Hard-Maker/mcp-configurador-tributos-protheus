---
titulo: Convenção de notas do cofre
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: revisado
revisao: 2026-12-17
fontes: []
tags: [cofre, convencao]
---

# Convenção de notas do cofre

Este cofre é a base de conhecimento do Configurador de Tributos (FISA170) do TOTVS Protheus. Ele é lido por pessoas no Obsidian e por assistentes de IA como arquivos Markdown. Toda nota segue as regras abaixo.

## Regras de conteúdo

1. **Sem dado de cliente.** Nada de razão social, CNPJ, chave de nota, código de produto de cliente ou valores de documentos reais. Exemplos usam dados fictícios. Material de cliente fica em `clientes/`, fora do cofre e fora do git.
2. **Sem cópia de código TOTVS.** Descreva o comportamento e cite arquivo e função. Trecho literal só quando indispensável, com no máximo 8 linhas.
3. **Toda afirmação sobre o ERP tem origem marcada** no fim da frase ou do item:
   - `[código]` — lido no fonte da release indicada; a referência completa vai na seção Fontes.
   - `[TDN]` ou `[FAQ]` — lido em documentação oficial da TOTVS.
   - `[inferência]` — deduzido; explique de quê.
4. **O que não foi confirmado vai para "A validar"**, nunca no corpo como fato. Não preencha lacuna com suposição.
5. **Português do Brasil com acentuação.** Nomes de campo, tabela, função e parâmetro ficam como no ERP (`F2B_REGRA`, `MV_ESTADO`), entre crases.
6. **Uma nota, um assunto.** Nota longa demais vira duas, ligadas por link.

## Nome de arquivo

- Minúsculas, sem acento, palavras separadas por hífen, extensão `.md`.
- Nota de rotina: o código da rotina, por exemplo `fisa160.md`. Assim qualquer nota pode apontar para `[[fisa160]]`.
- Nota de conceito, FAQ ou método: nome descritivo curto, por exemplo `enquadramento-de-perfis.md`.
- Não crie nota por tabela. A tabela é documentada na nota da rotina que a mantém e listada no `_indice.md` da pasta.
- Cada pasta tem um `_indice.md` com a lista das notas, as tabelas citadas e as lacunas encontradas.

## Frontmatter

```yaml
---
titulo: FISA160 — Regras de tributos
tipo: rotina            # rotina | conceito | faq | metodo | decisao | referencia
escopo: geral           # geral = sem dado de cliente
release: "12.1.2510"
estado: rascunho        # rascunho | revisado
revisao: 2026-12-17     # data da última revisão
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FSA160Grava (linha ~1226)"
  - "TDN: Título da página — https://tdn.totvs.com/... (acesso em 2026-12-17)"
tags: [configurador-tributos, regra-tributaria]
---
```

Caminhos de fonte são relativos à pasta `Fontes/` da release. Endereços da web levam a data de acesso.

## Seções por tipo

**rotina**

1. `## Para que serve`
2. `## Como acessar` — menu, nó da árvore do FISA170, função chamada.
3. `## Tabelas e campos` — alias, campo, significado, obrigatório ou não.
4. `## Regras e validações` — o que a rotina exige, permite e bloqueia.
5. `## Valores de domínio` — listas de opções aceitas, com o código gravado.
6. `## Relação com a planilha modelo` — qual coluna da planilha alimenta qual campo.
7. `## Pontos de atenção`
8. `## A validar`
9. `## Fontes`

**conceito**

1. `## Resumo` — três a cinco linhas.
2. `## Como funciona`
3. `## O que pode, o que deve e o que não pode`
4. `## Relação com a planilha modelo`
5. `## A validar`
6. `## Fontes`

**faq**

1. `## Pergunta`
2. `## Resposta curta`
3. `## Detalhes`
4. `## Quando não se aplica`
5. `## Fontes`

Seção sem conteúdo é omitida, exceto `## Fontes`, que é obrigatória.

## Links

- Use `[[nome-do-arquivo]]` para ligar notas; para rotinas, `[[fisa160]]`.
- Pode apontar para nota que ainda não existe: o link marca o que falta escrever.
- Endereços externos vão na seção Fontes, não soltos no texto.

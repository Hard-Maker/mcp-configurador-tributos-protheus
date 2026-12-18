# mcp-configurador-tributos-protheus

Base de conhecimento e motor de análise para apoiar a parametrização do **Configurador de Tributos (FISA170) do TOTVS Protheus** a partir de documentos fiscais. O objetivo é uma ferramenta que qualquer assistente de IA possa usar: o analista envia os XMLs e recebe o mapa tributário e a planilha de mapeamento preenchida segundo o método da equipe.

Release de referência: 12.1.2510.

## O que há no repositório

| Pasta | Conteúdo |
| --- | --- |
| `conhecimento/` | Cofre do Obsidian: conceitos do TDN, FAQs da Central TOTVS, leitura dos fontes da release, dicionário da planilha modelo, método de análise e memória do projeto. Comece por `conhecimento/00-inicio/inicio.md`. |
| `motor/` | Scripts em Python, só biblioteca padrão, com testes. Ver `motor/LEIA-ME.md`. |
| `docs/` | Planilha modelo de mapeamento. |
| `clientes/` | **Fora do git.** Insumos, execuções e relatórios de cada cliente. |

## Como usar

Abrir `conhecimento/` como cofre no Obsidian, ou ler as notas como Markdown.

Gerar o mapa tributário de um lote de XMLs:

```text
python3 -I motor/extrair.py <zip-ou-pasta-de-xml> <cnpj-da-filial> clientes/<cliente>/execucao
python3 -I motor/mapa.py clientes/<cliente>/execucao
```

Comparar o lote com uma planilha já preenchida: ver `motor/LEIA-ME.md`.

## Regras do projeto

1. **Dado de cliente não entra no git.** Razão social, CNPJ, chaves, códigos de produto e valores reais ficam só em `clientes/`. Os testes usam dados fictícios.
2. **Fontes da TOTVS são descritos, não copiados.** As notas citam arquivo e função e explicam o comportamento.
3. **Toda afirmação sobre o ERP diz de onde veio**: `[código]`, `[TDN]`, `[FAQ]` ou `[inferência]`.
4. **A ferramenta não grava no Protheus.** Ela observa, sugere e pergunta. O Fiscal decide o enquadramento.

## Situação

Em 18/12/2026: base de conhecimento escrita e em rascunho, motor de leitura, conferência e mapa prontos, reanálise do piloto feita. Próxima etapa: gerador da planilha preenchida. Ver `conhecimento/60-projeto/roteiro.md`.

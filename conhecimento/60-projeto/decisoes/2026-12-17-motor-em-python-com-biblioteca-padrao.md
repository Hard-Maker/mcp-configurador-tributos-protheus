---
titulo: O motor é escrito em Python só com a biblioteca padrão
tipo: decisao
escopo: geral
release: "12.1.2510"
estado: revisado
revisao: 2026-12-17
situacao: vigente
aprovado_por: responsável pelo projeto
fontes: []
tags: [decisao, motor]
---

# O motor é escrito em Python só com a biblioteca padrão

## Contexto

Os scripts do levantamento original não foram preservados. A leitura dos XMLs e da planilha precisa ser refeita e passará a ser o núcleo da ferramenta.

## Decisão

1. O motor fica em `motor/`, em Python 3.10 ou superior, sem dependência externa: `zipfile` e `xml.etree` leem tanto os XMLs quanto o `.xlsx`.
2. Cada script recebe os caminhos e o CNPJ da filial por argumento e grava arquivos JSON e JSONL determinísticos: a mesma entrada gera os mesmos bytes.
3. Cada script tem testes com dados fictícios em `motor/testes/`.
4. Os scripts rodam em modo isolado (`python3 -I`), porque leem arquivos recebidos de terceiros.

## Motivo

Sem dependência externa, o motor roda em qualquer máquina, dentro de um servidor MCP, de uma skill ou de uma linha de comando, sem instalação. Saída determinística permite comparar execuções byte a byte e detectar regressão.

## Consequência

- A gravação de `.xlsx` preservando fórmulas e validações terá de ser feita com cuidado próprio, ou adotar uma biblioteca nessa etapa — decisão a tomar quando o gerador for construído.

## Fontes

- Decisão tomada na abertura do projeto, em 17/12/2026.

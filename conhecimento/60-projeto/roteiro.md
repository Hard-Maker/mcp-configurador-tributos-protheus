---
titulo: Roteiro do projeto
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes: []
tags: [projeto, roteiro]
---


# Roteiro do projeto

Etapas e situação. Atualizar ao fim de cada etapa. O detalhe de cada dia está em `60-projeto/diario/`.

| # | Etapa | Entrega | Situação em 18/12/2026 |
| --- | --- | --- | --- |
| 1 | Base de conhecimento | Notas de TDN, FAQs, leitura dos fontes, planilha modelo e método | Escrita, toda em `rascunho`. As notas do TDN vêm de trechos de busca. |
| 2 | Motor de leitura | `extrair.py`, `localizar.py`, `planilha.py`, com testes | Pronto. |
| 3 | Motor de conferência | `conferir.py` (Regras por NCM, triagem de todos os tributos, piloto, memória de cálculo) e `retrospectiva.py` | Pronto. |
| 4 | Mapa tributário | `mapa.py`: cenários e TSV de 28 colunas | Pronto. Ver [[mapa-tributario-por-cenario]]. |
| 5 | Reanálise do piloto | Relatório restrito comparando com o levantamento original | Feito. O relatório fica na pasta do cliente, fora do cofre. |
| 6 | Revisão independente das notas | Afirmações de maior impacto conferidas contra o fonte; notas passam a `revisado` por decisão de uma pessoa | Primeira rodada feita: 17 afirmações, 11 confirmadas, 2 corrigidas, 4 ajustadas. Cerca de 60 das 84 notas de `30-fontes` não foram lidas por inteiro. Ver [[revisao-independente-2026-12-18]]. |
| 7 | Gerador da planilha | Planilha modelo preenchida a partir dos cenários, com o estado de cada campo | A fazer. É a próxima etapa de construção. |
| 8 | Portas | Skill portátil; servidor MCP; n8n opcional | A fazer. Proposta em [[2026-12-17-arquitetura-da-ferramenta]]. |
| 9 | Validação independente | Rodar em outro período ou outro cliente, sem ajustar o método | A fazer. Ver [[validacao-independente]]. |
| 10 | Teste no ERP | Regras cadastradas em teste, conferidas pelo simulador | Depende de ambiente de homologação. Ver [[simulador-como-validador]]. |

## O que a etapa 7 precisa resolver

- De cenário para linha da Jornada: uma linha por tributo e por combinação de perfis. Ver [[da-planilha-ao-cadastro]] e [[dicionario-jornada-unificada]].
- Perfil de produto: o ERP casa por código de produto, não por NCM. A planilha gerada precisa levar a lista de produtos de cada perfil, ou a regra para montá-la. Ver [[fisa166]].
- Exceção: não existe "exceto" em perfil. O gerador deve escrever o complemento explícito. Ver [[excecoes-em-perfis]].
- Sobreposição: o motor do ERP calcula todas as regras que enquadram. O gerador deve garantir perfis que não se sobrepõem. Ver [[enquadramento-de-regras]].
- Campos que o XML não informa (financeiro, escrituração, livro) saem como pendentes do Fiscal.
- Gravar `.xlsx` preservando fórmulas, validações e tabelas. Ver [[cuidados-para-gerar-a-planilha]].

## Notas citadas e ainda não escritas

Links que hoje não levam a nota nenhuma. São rotinas fora das quatro trilhas lidas; escrever quando a etapa precisar.

| Assunto | Notas |
| --- | --- |
| Motor fiscal geral | `matxfis` |
| Regras financeiras, título e retenção | `fina024rfi`, `fina024tpr`, `fina024tit`, `fina024ded`, `fina024cal`, `fina024vct`, `fina024ret`, `fina024cum`, `fina024va` |
| Documento de entrada e pré-nota | `mata103`, `mata140`, `mata140i`, `mata116i` |
| Outros | `fisa121` |

O bloco financeiro da Jornada (colunas de regra financeira, vencimento, título e retenção) depende das notas `fina024*`: hoje ele está mapeado só por nome de campo.

## Fontes

- Plano aprovado em 17/12/2026 e andamento registrado nos diários.

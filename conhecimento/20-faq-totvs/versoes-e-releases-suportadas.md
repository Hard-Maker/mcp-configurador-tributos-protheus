---
titulo: Em quais releases o Configurador de Tributos e seus recursos estão disponíveis
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "FAQ: Os recursos do Configurador de Tributos estão disponíveis em quais versões do Protheus — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891805980307 (artigo 56891805980307, atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: Campos da TES irá permanecer com a implantação do Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863283568787 (artigo 56863283568787, atualizado em 2026-12-05, acesso em 2026-12-17)"
  - "FAQ: Reforma Tributária - Nota Técnica 2025.002 - IBS - CBS — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56862755059475 (artigo 56862755059475, atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: Como importar a tabela cClassTrib-IBS/CBS no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863390239891 (artigo 56863390239891, atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: ERROR.LOG cannot find function CHARGECK2 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520985316627 (artigo 56520985316627, atualizado em 2026-10-17, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, pre-requisitos, release, expedicao-continua]
---

# Em quais releases o Configurador de Tributos e seus recursos estão disponíveis

## Pergunta

A partir de qual release o Configurador de Tributos existe, e o que cada recurso citado nos artigos exige de release, pacote e dicionário?

## Resposta curta

A rotina FISA170 e seus recursos existem desde a release 12.1.2210 `[FAQ]`. A release 12.1.2310 foi encerrada em junho de 2025 e só recebe evoluções com Garantia Estendida `[FAQ]`. Recursos da reforma tributária (cClassTrib, IndOp, carga de IBS e CBS) dependem de ambiente atualizado pela expedição contínua e do compatibilizador `UPDDISTR` `[FAQ]`.

## Detalhes

### Disponibilidade geral

- FISA170 disponível desde a 12.1.2210 `[FAQ]`.
- 12.1.2310 encerrada em junho de 2025; atualizações posteriores só para clientes dessa release com Garantia Estendida `[FAQ]`.
- Quem não tem Garantia Estendida deve planejar a migração (o artigo cita a 2410 como destino) `[FAQ]`.
- O artigo dos campos da TES declara como ambiente "a partir do release 12.1.2510" e informa que o planejamento prevê a migração completa das operações fiscais para o Configurador até 2027 `[FAQ]`. Ver [[campos-da-tes-que-permanecem]].

### Release mínima citada por recurso

| Recurso | Release citada no artigo |
|---|---|
| Campo Status e aprovação de regra | A partir da 12.1.2310 `[FAQ]` |
| Importação da tabela cClassTrib | A partir da 12.1.2410 `[FAQ]` |
| Importação da tabela de indicador de operação (IndOp) | A partir da 12.1.2410 `[FAQ]` |
| Operandos `T:ALQ:000060` e `T:ALQ:000062` em fórmula de base | A partir da 12.1.2510 `[FAQ]` |
| IBS e CBS na base do ICMS no modo híbrido | A partir da 12.1.2510, com pacotes para 2310, 2410, 2510 e 2610 e a correção DSERFISI-19077 `[FAQ]` |
| Integração do Importador XML com o Configurador | "A partir da versão 12" `[FAQ]` |
| Integração com o SIGAEIC por operandos de integração | A partir da 12.1.2210 `[FAQ]` |

As releases acima são as declaradas no campo Ambiente de cada artigo; vários artigos trazem apenas "Todas as versões".

### Atualização exigida para a reforma tributária

- Incluir o arquivo `SDFBRA` na pasta `systemload` e aplicar o compatibilizador `UPDDISTR` `[FAQ]`.
- Sem ambiente atualizado e sem o `UPDDISTR`, a tabela cClassTrib não pode ser importada e a carga de IBS e CBS devolve o help ARQVAZIO `[FAQ]`. Ver [[erros-e-mensagens-conhecidas]].
- Pacotes da Nota Técnica 2025.002 (fonte `nfesefaz`, patch fiscal de expedição e TSS): disponíveis para 12.1.2510 (e 12.1.2610 no patch de `nfesefaz`); para 12.1.2310 e 12.1.2410, somente com Garantia Estendida `[FAQ]`. Ver [[nfe-nota-tecnica-2025-002-pre-requisitos]].
- TSS em 12.1.2410 sem Garantia Estendida precisa migrar para a 12.1.2510 `[FAQ]`.

### Pacote corretivo citado

- Erro `CHARGECK2` ao abrir o Configurador: pacote 1211905 para a 12.1.2510 (1211906 para 2410, 1211907 para 2310, 1211908 para 2210) `[FAQ]`.

## Quando não se aplica

- Os artigos não informam a data ou o número da expedição contínua mínima para cada recurso; isso precisa ser conferido no TDN.
- As datas que a API da Central devolve são de 2026 e refletem a republicação dos artigos, não a data em que foram escritos; ver o aviso em [[_indice]].

## Fontes

- Central de Atendimento TOTVS, artigo 56891805980307 — "Os recursos do Configurador de Tributos estão disponíveis em quais versões do Protheus?" — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891805980307 — atualizado em 2026-12-04, acesso em 2026-12-17. Versão anterior: artigo 56520972594323.
- Central de Atendimento TOTVS, artigo 56863283568787 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863283568787 — atualizado em 2026-12-05, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56862755059475 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56862755059475 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56863390239891 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863390239891 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56520985316627 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56520985316627 — atualizado em 2026-10-17, acesso em 2026-12-17.
- As demais releases da tabela vêm dos artigos 56520983388307, 56893767667219, 58580537245971, 58395892061971, 56893953126163 e 56863071981971, citados nas notas de cada assunto.
- Leitura indicada e não lida aqui: TDN "Expedição Contínua" (pageId 525823851).

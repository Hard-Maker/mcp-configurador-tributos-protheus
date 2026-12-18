---
titulo: IBS e CBS em serviços — indicador de operação (IndOp) e IBS municipal
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56893767667219 — Como importar a tabela de indicadores de operação (IndOp) — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893767667219 (atualizado em 2026-12-09, acesso em 2026-12-17)"
  - "FAQ: artigo 56893894198675 — CBS/IBS em serviços no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893894198675 (atualizado em 2026-12-04, acesso em 2026-12-17)"
  - "FAQ: artigo 56892177261331 — IBS Municipal no Configurador de Tributos — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892177261331 (atualizado em 2026-12-04, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, reforma-tributaria, ibs, cbs, servico, indop, ibs-municipal]
---

# IBS e CBS em serviços — indicador de operação (IndOp) e IBS municipal

## Pergunta

O que muda na configuração de IBS e CBS quando a nota é de serviço, e como configurar o IBS municipal?

## Resposta curta

Em serviço, além de CBSFED e IBSEST, há o tributo IBSMUN (IBS municipal), e a regra de escrituração recebe o indicador de operação no campo "Indic. Opera" (`CJ2_INDOP`), que alimenta a tag cIndOp da NFS-e `[FAQ]`. A tabela de indicadores é importada de um CSV, como a de cClassTrib `[FAQ]`. A regra de escrituração é sempre criada manualmente `[FAQ]`.

## Detalhes

### Tabela de indicadores de operação (artigo 56893767667219)

1. Baixar o Anexo VII (IndOp IBS/CBS, versão 1.00.00) no portal da NFS-e `[FAQ]`.
2. Salvar em CSV `[FAQ]`.
3. No FISA170: Cadastros > Tabela código indicadores de operação > Outras Ações > Importar Tabelas `[FAQ]`.
4. Na regra de escrituração, preencher o campo "Indic. Opera" (`CJ2_INDOP`), com consulta à tabela CI1 `[FAQ]`.

- O valor é gravado em `CJ3_INDOP` e preenche a tag cIndOp da NFS-e `[FAQ]`.
- Base normativa citada: LC 214/2025 e Nota Técnica SE/CGNFS-e 004/2025 `[FAQ]`.
- Versão citada: a partir da 12.1.2410 `[FAQ]`.

### IBS e CBS na nota de serviço (artigo 56893894198675)

| Cadastro | Valor |
|---|---|
| Regra de base | TB0001 (a da carga automática) `[FAQ]` |
| Alíquota CBSFED | TA0001: 0,90 `[FAQ]` |
| Alíquota IBSEST | TA0002: 0,10 `[FAQ]` |
| Alíquota IBSMUN | 0,00 `[FAQ]` |
| Regra de escrituração | Criada manualmente, com cClassTrib e IndOp `[FAQ]` |
| Gravação | F2D e CJ3 `[FAQ]` |

- Pré-requisito: tabelas de cClassTrib e de IndOp já importadas `[FAQ]`.
- O ISS da mesma nota é configurado à parte. Ver [[iss-e-aliquota-por-municipio]].
- Versão citada: a partir da 12.1.2310 `[FAQ]`.

### IBS municipal (artigo 56892177261331)

- Tributo "IBSMUN - IBS MUNICIPAL" `[FAQ]`.
- Perfis genéricos, como os de IBSEST e CBSFED `[FAQ]`.
- Regra de base com valor de origem 11 (fórmula manual) `[FAQ]`.
- O cClassTrib deve ser definido pelo fiscal `[FAQ]`.
- No cadastro de tributos, o ID TOTVS do IBSMUN é 000061 `[FAQ]`. Ver [[id-totvs-e-cadastro-de-tributos]].

### Para a planilha

- A coluna "indicador de operação" da aba "Jornada Unificada" corresponde a `CJ2_INDOP` e só faz sentido em linhas de serviço (NFS-e) `[inferência]` — deduzido da finalidade do campo.
- Operação de serviço tem três linhas de reforma (CBSFED, IBSEST, IBSMUN), contra duas na carga automática de mercadoria `[inferência]` — deduzido de a carga não criar IBSMUN.

## Quando não se aplica

- No artigo de serviços, o código da regra de alíquota do IBSMUN aparece como TA0002, igual ao do IBSEST, embora o percentual seja 0,00; é provável erro do artigo, e o código correto deve ser definido no ambiente.
- A fórmula da base do IBSMUN está só em imagem.
- Não foi localizado artigo sobre a divisão da alíquota de IBS entre estado e município depois de 2026.

## Fontes

- Central de Atendimento TOTVS, artigo 56893767667219 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893767667219 — atualizado em 2026-12-09, acesso em 2026-12-17. Leitura indicada e não feita: TDN pageId 1016684365.
- Central de Atendimento TOTVS, artigo 56893894198675 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56893894198675 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56892177261331 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56892177261331 — atualizado em 2026-12-04, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56863071981971 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56863071981971 — atualizado em 2026-12-09, acesso em 2026-12-17 (ID 000061 do IBSMUN).

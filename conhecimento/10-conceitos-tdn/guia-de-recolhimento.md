---
titulo: Regra de guia de recolhimento
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cadastro de Regras de Cálculo no Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/releaseview.action?pageId=887731155 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, guia, gnre, recolhimento]
---

# Regra de guia de recolhimento

## Resumo

Além do título financeiro, a regra de cálculo pode gerar guia de recolhimento (GNRE) para o tributo. Isso é feito por uma regra de guia (tabela `CJ4`, rotina `FISA160L`), informada na regra de cálculo no campo "Reg. Ger. Guia" (`F2B_RGGUIA`). A regra de guia tem a própria configuração de vencimento, distinta da regra de vencimento das regras financeiras.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

- A rotina `FISA160L` aparece na lista de rotinas como "Guia de Escrituração" e a tabela `CJ4` como regra de guia. `[TDN]`
- Na Regra de Cálculo - Documentos Fiscais, a seção Regras Complementares tem o campo "Reg. Ger. Guia" (`F2B_RGGUIA`), que recebe o código da regra usada para gerar a GNRE. `[TDN]`
- A geração de guia é uma das regras complementares da regra de cálculo, ao lado da influência de outros tributos. `[TDN]`
- O cadastro de guia usa campos da `CJ4` para o modo de geração e para o tipo de importação/exportação. `[TDN]`
- A regra de guia também pode ser ligada pela regra de ajuste de lançamento, no campo `CJA_GUIA`. `[TDN]` Ver [[regra-de-ajuste-de-lancamento]].

### Vencimento da guia (campo `CJ4_CFVENC`)

| Código | Opção |
|---|---|
| 1 | Somar dias úteis `[TDN]` |
| 2 | Dia fixo mês atual `[TDN]` |
| 3 | Dia fixo mês subsequente `[TDN]` |
| 4 | Dia fixo meses subsequentes `[TDN]` |
| 5 | Data de emissão da guia `[TDN]` |

- O campo de dia fixo (`CJ4_DTFIXA`) só é habilitado quando `CJ4_CFVENC` está na opção 2 ou 3. `[TDN]`

## O que pode, o que deve e o que não pode

- Deve: cadastrar a regra de guia antes de informá-la na regra de cálculo; o sistema não traz dados iniciais para a geração de guia pelo Configurador. `[TDN]`
- Pode: usar a mesma regra de cálculo para gerar título (regra financeira) e guia (regra de guia), pois são campos distintos da regra. `[inferência]` — deduzido de `F2B_RFIN` e `F2B_RGGUIA` serem campos separados; a convivência dos dois não foi lida em nenhum trecho.
- Não pode: preencher o dia fixo com `CJ4_CFVENC` diferente de 2 ou 3; o campo fica desabilitado. `[TDN]`

## Relação com a planilha modelo

- A aba "Jornada Unificada" não tem coluna para a regra de guia; os campos "Dia Vcto" e "Base Vcto" pertencem à regra financeira. Se o cliente precisa de GNRE por operação, a ferramenta terá de tratar a regra de guia fora das colunas atuais. `[inferência]` — comparação entre a lista de colunas e os campos documentados.

## A validar

- Demais campos da `CJ4` (modo de geração, tipo de importação/exportação, código de receita, UF, dias a somar).
- Em que momento a guia é gerada (inclusão do documento, apuração) e em que tabela fica.
- Se a guia e o título podem coexistir para o mesmo tributo na mesma regra de cálculo.
- Relação entre a regra de guia e a "Regra de Título da Apuração" (`FISA176`). Ver [[apuracao-de-tributos-genericos]].

## Fontes

- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cadastro de Regras de Cálculo no Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/releaseview.action?pageId=887731155 (acesso em 2026-12-17, via trechos de busca)

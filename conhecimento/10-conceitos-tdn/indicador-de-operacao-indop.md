---
titulo: Indicador de Operação (IndOp) de IBS e CBS
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "TDN: CFGTRIB - Indicadores da Operação (IndOp) — https://tdn.totvs.com/pages/releaseview.action?pageId=1016684365 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Protheus 12.1.2610 - Destaques do release - Backoffice — https://tdn.totvs.com/display/public/PROT/Protheus+12.1.2610+-+Destaques+do+release+-+Backoffice (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Pacotes de Atualização - Fiscal — https://tdn.totvs.com/pages/releaseview.action?pageId=525823851 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: 3526902 - Limeira - SP (TSS) — https://tdn.totvs.com/display/public/TSS/3526902+-+Limeira+-+SP (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, reforma-tributaria, indop, nfs-e, ibs, cbs]
---

# Indicador de Operação (IndOp) de IBS e CBS

## Resumo

O Indicador de Operação (IndOp) é um código exigido para IBS e CBS na NFS-e pela Nota Técnica SE/CGNFS-e nº 004/2025. No Protheus, a tabela de indicadores é importada para a tabela `CI1` e cada regra de escrituração recebe o seu código no campo `CJ2_INDOP`. Importar a tabela não classifica as operações: o código precisa ser informado regra a regra. O cadastro foi publicado em pacote de 24/11/2025 e é destaque da 12.1.2610.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

- A Nota Técnica SE/CGNFS-e nº 004/2025 obriga a informar o IndOp de IBS e de CBS na NFS-e; por isso o Configurador passou a guardar esse código. `[TDN]`
- Existe uma rotina de importação que carrega a tabela de indicadores; os dados ficam na tabela `CI1`. `[TDN]`
- Foi criado o campo Indic. Opera (`CJ2_INDOP`), na regra de escrituração, para ligar os códigos da `CI1` à regra. `[TDN]`
- Na NFS-e, as tags `cIndOp` e `cClasTrib` são alimentadas pela parametrização do Configurador (`FISA170`), e a partir de 2026 a transmissão exige o cálculo de IBS e CBS. `[TDN]`
- Linha do tempo: DT DSERFIS4-2969, de 24/11/2025; destaque do release 12.1.2610. `[TDN]`

## O que pode, o que deve e o que não pode

- Deve: importar a tabela de IndOp antes de preencher as regras. `[TDN]`
- Deve: informar o IndOp na regra de escrituração das regras de IBS e de CBS usadas em serviço. `[TDN]`
- Não pode: esperar que a importação da tabela configure as operações sozinha. `[inferência]` — deduzido de o vínculo ser um campo da regra de escrituração; a afirmação explícita aparece só em material de terceiros.

## Relação com a planilha modelo

- Coluna "Indicador de Operação" (bloco de escrituração da "Jornada Unificada"): corresponde a `CJ2_INDOP`, com código existente na `CI1`. `[TDN]`
- A coluna é relevante para linhas de serviço (NFS-e); nos trechos lidos, a exigência do IndOp é declarada apenas para a NFS-e. `[TDN]`
- Em XML de NFS-e do padrão nacional emitido com IBS/CBS, o valor a levar para a coluna é o da tag `cIndOp`. `[inferência]` — deduzido de a tag ser alimentada por esse campo.

## A validar

- Se o recurso está disponível na 12.1.2510 por pacote (a DT é de 24/11/2025) ou apenas a partir da 12.1.2610.
- Estrutura da `CI1` e formato dos códigos.
- Layout e origem do arquivo importado: um artigo da Central de Atendimento indica baixar a tabela do portal do governo federal (anexo VII, IndOp IBS/CBS); não confirmado no TDN.
- Se o IndOp é usado em outros documentos além da NFS-e (NF-e, CT-e).
- Se o campo é obrigatório na regra de escrituração e o que acontece na transmissão quando está vazio.

## Fontes

- TDN: CFGTRIB - Indicadores da Operação (IndOp) — https://tdn.totvs.com/pages/releaseview.action?pageId=1016684365 (acesso em 2026-12-17, via trechos de busca)
- TDN: Protheus 12.1.2610 - Destaques do release - Backoffice — https://tdn.totvs.com/display/public/PROT/Protheus+12.1.2610+-+Destaques+do+release+-+Backoffice (acesso em 2026-12-17, via trechos de busca)
- TDN: Pacotes de Atualização - Fiscal — https://tdn.totvs.com/pages/releaseview.action?pageId=525823851 (acesso em 2026-12-17, via trechos de busca)
- TDN: 3526902 - Limeira - SP (TSS) — https://tdn.totvs.com/display/public/TSS/3526902+-+Limeira+-+SP (acesso em 2026-12-17, via trechos de busca)

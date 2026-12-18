---
titulo: Convivência do Configurador de Tributos com o TES e o cálculo legado
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "TDN: CFGTRIB - Perguntas e Respostas - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Perguntas+e+Respostas+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: FAQ - Descontinuação das operações fiscais da TES e adoção do Configurador de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=923184811 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Guia para adequações à Reforma Tributária - Escritórios de Advocacia — https://tdn.totvs.com/pages/releaseview.action?pageId=928942962 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: RTC - Transmissão de documentos eletrônicos — https://tdn.totvs.com/pages/releaseview.action?pageId=995199956 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Simulador de Operação — https://tdn.totvs.com/pages/releaseview.action?pageId=877863294 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Glossário - Nomenclaturas utilizadas no Configurador de Tributos e Classificação Tributária by Systax — https://tdn.totvs.com/pages/releaseview.action?pageId=893426939 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, tes, legado, hibrido, migracao]
---

# Convivência do Configurador de Tributos com o TES e o cálculo legado

## Resumo

O Configurador foi feito para trabalhar de forma híbrida com o motor de cálculo legado (TES), mas a TOTVS declara que a configuração fiscal do TES está sendo descontinuada e recomenda a migração. Quando um tributo legado está configurado nos dois lugares, o Configurador prevalece no cálculo e na escrituração. A principal restrição do modo híbrido é a dependência entre tributos: o que fica no legado não pode usar como adição ou dedução um tributo calculado pelo Configurador.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### O que é "legado"

- "Legado" é o cálculo feito pelo TES. `[TDN]`
- O Protheus trata ICMS, IPI, PIS, COFINS e ISS como tributos legados; para que o Configurador grave a escrituração deles nas tabelas de livro fiscal (`SF3`/`SFT`), o tributo precisa ter um ID TOTVS amarrado. `[TDN]` Ver [[cadastro-de-tributos-e-id-totvs]].

### Precedência

- Se um tributo legado, como o ICMS, está configurado no Configurador e também no TES, o Configurador sobrescreve as configurações do legado no momento do cálculo ou da escrituração. `[TDN]`
- Os campos do TES tratam apenas a escrituração dos tributos legados (ICMS, IPI e ISS). `[TDN]`
- Se a regra de cálculo não tem regra de escrituração amarrada, valem as informações de Livro Fiscal, CST e aplicação do valor do tributo no Total da Nota do TES usado no documento. `[TDN]`
- Sem uma regra de escrituração com CST, o CST gravado nos documentos é o do TES. `[TDN]`

### Modo híbrido

- É possível configurar só parte dos tributos do documento no Configurador. `[TDN]`
- Os tributos que continuam no legado não podem depender, para deduções ou adições, de tributos calculados pelo Configurador. `[TDN]`
- A FAQ de descontinuação repete a restrição no outro sentido: tributos calculados pelo Configurador não servem de base de dedução para tributos processados pelas rotinas legadas. `[TDN]`

### Descontinuação da parte fiscal do TES

- A FAQ "Descontinuação das operações fiscais da TES e adoção do Configurador de Tributos" declara que a configuração fiscal do TES está sendo descontinuada. `[TDN]`
- O Configurador absorve apenas as regras fiscais do cadastro de TES; os campos ligados a Estoque, Financeiro e Ativo permanecem no TES. `[TDN]`
- A convivência entre TES e Configurador vai até o release 12.1.2710, prazo ligado à extinção de PIS e COFINS prevista para janeiro de 2027. `[TDN]`
- Para quem não migrar no prazo, a FAQ diz que as atualizações futuras do Protheus não darão suporte à parte fiscal do TES. `[TDN]`

### Documentos eletrônicos

- As tags novas da Reforma Tributária (grupos de IBS, CBS e IS) só são geradas se o parâmetro correspondente estiver configurado com data válida na emissão. `[TDN]`
- A configuração no Configurador precisa incluir os tributos IBS/CBS; com apenas o ICMS configurado, as tags novas não são geradas. `[TDN]` Ver [[reforma-tributaria-ibs-cbs-is]].

### Simulador

- Com o parâmetro `MV_INITES` em Falso, o Simulador de Operação cria um TES fictício para simular ICMS e IPI, sem considerar os impostos do legado. `[TDN]` Ver [[simulador-e-diagnostico]].

## O que pode, o que deve e o que não pode

- Pode: migrar tributo a tributo, mantendo o restante no TES, até o release 12.1.2710. `[TDN]`
- Deve: para tirar a escrituração de um tributo do Configurador em uma operação, desvincular ou ajustar a regra de escrituração (`F2B_CODESC`) na regra de cálculo, e não alterar o TES. `[TDN]`
- Não pode: deixar no legado um tributo cuja base dependa (adição ou dedução) de um tributo que já foi para o Configurador. `[TDN]`
- Não pode: contar com o TES para IBS e CBS; as tags só saem com esses tributos configurados no Configurador. `[TDN]`

## Relação com a planilha modelo

- Ao preencher a "Jornada Unificada" para um cliente em modo híbrido, cada tributo que entra na planilha passa a prevalecer sobre o TES; a ferramenta deve alertar quando um tributo deixado fora da planilha depende de outro incluído nela (por exemplo, base de um tributo legado que deduz tributo configurado). `[inferência]` — deduzido da regra de dependência descrita na página de Perguntas e Respostas.
- As colunas de escrituração (Livro/Incidência, CST, Total NF/Duplicata), quando vazias, não significam "sem escrituração": significam que o Protheus usará o TES. `[inferência]` — deduzido da regra de fallback para o TES.

## A validar

- Nome do parâmetro que habilita as tags de IBS/CBS/IS por data: o trecho do TDN não trouxe o nome; material de terceiros cita `MV_RTC55`, e o TDN tem uma página própria para `MV_CSTGXML` (geração do grupo `gIBSCBS` por CST).
- Se as configurações de TES são migradas automaticamente: material de terceiros afirma, citando a FAQ, que não são; o trecho oficial não foi obtido.
- Declaração de que IBS e CBS devem ser calculados exclusivamente pelo Configurador (cenário "100% Configurador"): apareceu em artigo da Central de Atendimento, não em trecho do TDN.
- Uma página do TDN (guia de Reforma Tributária) afirma que o cadastro de TES não será descontinuado; a FAQ fala em descontinuação da configuração fiscal do TES. Conferir a redação atual das duas.
- Existência e conteúdo da aba "Estoque / Custos" citada na FAQ.

## Fontes

- TDN: CFGTRIB - Perguntas e Respostas - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Perguntas+e+Respostas+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: FAQ - Descontinuação das operações fiscais da TES e adoção do Configurador de Tributos — https://tdn.totvs.com/pages/releaseview.action?pageId=923184811 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: Guia para adequações à Reforma Tributária - Escritórios de Advocacia — https://tdn.totvs.com/pages/releaseview.action?pageId=928942962 (acesso em 2026-12-17, via trechos de busca)
- TDN: RTC - Transmissão de documentos eletrônicos — https://tdn.totvs.com/pages/releaseview.action?pageId=995199956 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Simulador de Operação — https://tdn.totvs.com/pages/releaseview.action?pageId=877863294 (acesso em 2026-12-17, via trechos de busca)
- TDN: Glossário - Nomenclaturas utilizadas no Configurador de Tributos e Classificação Tributária by Systax — https://tdn.totvs.com/pages/releaseview.action?pageId=893426939 (acesso em 2026-12-17, via trechos de busca)

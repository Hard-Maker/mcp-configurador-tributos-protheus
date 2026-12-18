---
titulo: Regra de Cálculo - Documentos Fiscais (FISA160) e vigência
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cadastro de Regras de Cálculo no Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/releaseview.action?pageId=887731155 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Complemento de Imposto no Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Complemento+de+Imposto+no+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Perguntas e Respostas - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Perguntas+e+Respostas+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - CIDE (Contribuição de Intervenção no Domínio Econômico) — https://tdn.totvs.com/pages/releaseview.action?pageId=862600973 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cadastro de Perfis do Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/viewpage.action?pageId=825324831 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, regra-de-calculo, regra-tributaria, vigencia, fisa160]
---

# Regra de Cálculo - Documentos Fiscais (FISA160) e vigência

## Resumo

A Regra de Cálculo - Documentos Fiscais (rotina `FISA160`, tabela `F2B`) é o cadastro central do Configurador: ela junta o tributo, a regra de base, a regra de alíquota, os quatro perfis, a regra de escrituração e a vigência, e pode apontar regras complementares (financeira, apuração, guia, deduções). É ela que determina em que operação o tributo incide, como se compõe o valor e como ele vai ao livro fiscal. Cada linha da aba "Jornada Unificada" da planilha equivale a uma regra de cálculo.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### O que a regra determina

- A operação a que o tributo se aplica, o tributo calculado, o período de vigência, a composição da base, a alíquota, o valor calculado, a escrituração no Livro Fiscal e os perfis a que se aplica. `[TDN]`
- Os perfis (origem/destino, participante, operação e produto) são o fator determinante para o enquadramento e a apresentação do cálculo no documento fiscal. `[TDN]`

### Campos citados na documentação

| Campo | Significado | Observação |
|---|---|---|
| Código (`F2B_REGRA`) | Identificador da regra de cálculo `[TDN]` | |
| Descrição | Descrição da regra `[TDN]` | |
| Tributo | Tributo do Cadastro de Tributo `[TDN]` | Ver [[cadastro-de-tributos-e-id-totvs]] |
| Vigência Inicial (`F2B_VIGINI`) | Data em que a regra começa a valer `[TDN]` | Obrigatória `[TDN]` |
| Vigência Final | Data final da regra `[TDN]` | Pode ser informada depois, se a regra precisar `[TDN]` |
| Regra de base | Regra de Base de Cálculo `[TDN]` | Ver [[regra-de-base-de-calculo]] |
| Regra de alíquota | Regra de Alíquota `[TDN]` | Ver [[regra-de-aliquota]] |
| Perfis | Origem/Destino, Participante, Operação, Produto `[TDN]` | Ver [[perfis-tributarios]] |
| Escrituração (`F2B_CODESC`) | Regra de escrituração `[TDN]` | Sem ela, valem os dados do TES `[TDN]` |
| Regra Financeira (`F2B_RFIN`) | Regra financeira do tributo `[TDN]` | Opcional `[TDN]` |
| Regra de Apuração (`F2B_RAPUR`) | Como o tributo é demonstrado e calculado na apuração dos tributos genéricos `[TDN]` | Ver [[apuracao-de-tributos-genericos]] |
| Reg. Ger. Guia (`F2B_RGGUIA`) | Regra usada para gerar a GNRE `[TDN]` | Seção Regras Complementares `[TDN]` |
| Arredondamento (`F2B_RND`) | Configuração de arredondamento `[TDN]` | 1 - Arredonda; 2 - Trunca `[TDN]` |
| Dedução por Dependentes (`F2B_DEDDEP`) | Regra de dedução por dependentes `[TDN]` | |
| Tabela Progressiva (`F2B_DEDPRO`) | Código da regra de dedução da tabela progressiva `[TDN]` | |
| Status (`F2B_STATUS`) | Situação da regra `[TDN]` | 1 - Em teste; 2 - Aprovada, a partir da 12.1.2510 `[TDN]` |

- A regra aceita uma base de cálculo auxiliar para cenários de pauta: duas bases são calculadas e a maior é usada. `[TDN]`
- A rotina tem uma aba com a fórmula que o Protheus irá interpretar ("Detalhamento da Fórmula de Cálculo"). `[TDN]` Ver [[formulas-e-operandos]].
- Na fórmula existe o campo de referência do tributo (`CIN_ORITRB`), para usar dados do documento de origem. `[TDN]` Ver [[devolucao-e-documento-referenciado]].

### Complemento de imposto

- Para que o valor digitado no documento seja tratado como valor do imposto, a regra de cálculo deve ter o operando `O:VAL_MERCADORIA` na fórmula, em "Detalhamento da Fórmula de Cálculo". `[TDN]`

### Carga de regras

- O sistema não traz carga inicial de regras de cálculo; cada uma precisa ser cadastrada. `[TDN]`
- Exceção: a carga de CBS/IBS, em Regra de Cálculo - Documentos Fiscais → Outras Ações → Carga Regras de Cálculo CBS/IBS. `[TDN]` Ver [[carga-inicial-facilitadores-e-importacoes]].

## O que pode, o que deve e o que não pode

- Deve: informar a vigência inicial; ela é obrigatória. `[TDN]`
- Deve: vincular uma regra de apuração se o tributo precisa aparecer na apuração dos tributos genéricos. `[TDN]`
- Pode: deixar a vigência final em branco e preenchê-la depois. `[TDN]`
- Pode: deixar a regra financeira em branco. `[TDN]`
- Pode: configurar apenas parte dos tributos do documento pelo Configurador. `[TDN]`
- Não pode: fazer tributo que ficou no legado depender, para adição ou dedução, de tributo calculado por regra do Configurador. `[TDN]` Ver [[convivencia-com-tes-e-calculo-legado]].
- Não pode: na fórmula de um tributo com certo ID TOTVS, referenciar variáveis desse mesmo ID. `[TDN]`

## Relação com a planilha modelo

| Coluna (Jornada Unificada) | Campo da regra de cálculo |
|---|---|
| REGRA | `F2B_REGRA` `[TDN]` |
| TRIBUTO | Tributo da regra `[TDN]` |
| STATUS | `F2B_STATUS` (1 - Em teste, 2 - Aprovada) `[inferência]` — o campo está documentado; a ligação com a coluna é dedução pelo nome |
| FILIAL | Filial da regra; a carga de CBS/IBS grava apenas na filial logada `[TDN]` |
| BASE DE CALCULO, REDUCAO BC | Regra de base apontada pela regra `[TDN]` |
| ALIQUOTA, REDUCAO ALQ, MAJORACAO | Regra de alíquota e Regra por NCM `[TDN]` |
| Fórmula da memória de cálculo | Aba "Detalhamento da Fórmula de Cálculo" `[TDN]` |
| Regra financeira (bloco) | `F2B_RFIN` `[TDN]` |
| Código da Escrituração | `F2B_CODESC` `[TDN]` |
| Regra de Apuração | `F2B_RAPUR` `[TDN]` |
| ORIGEM_DESTINO, PARTICIPANTE, OPERACAO, PRODUTO | Os quatro perfis da regra `[TDN]` |

- A planilha não tem colunas de vigência inicial e final, e a vigência inicial é obrigatória no ERP: a ferramenta precisa obter essa data por outro meio. `[inferência]` — comparação entre a lista de colunas e os campos documentados.

## A validar

- Nomes técnicos dos campos de tributo, vigência final, regra de base, regra de alíquota e dos quatro perfis na `F2B`.
- Critério de desempate quando duas regras do mesmo tributo enquadram o mesmo item (prioridade entre perfis, sobreposição de vigência).
- Se a regra pode ser alterada depois de usada em documento, e como se versiona (a página de Documento Referenciado fala em "versão" atualizada da regra).
- Campos da seção Regras Complementares além de `F2B_RGGUIA` (tributo majorado, dependências entre tributos).
- Rótulo exato do campo de arredondamento ("Config Arred" ou "Configuração de Arredondamento", conforme a página).

## Fontes

- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cadastro de Regras de Cálculo no Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/releaseview.action?pageId=887731155 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Complemento de Imposto no Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Complemento+de+Imposto+no+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Perguntas e Respostas - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Perguntas+e+Respostas+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - CIDE (Contribuição de Intervenção no Domínio Econômico) — https://tdn.totvs.com/pages/releaseview.action?pageId=862600973 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cadastro de Perfis do Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/viewpage.action?pageId=825324831 (acesso em 2026-12-17, via trechos de busca)

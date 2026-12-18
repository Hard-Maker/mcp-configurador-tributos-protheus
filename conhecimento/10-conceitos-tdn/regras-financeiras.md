---
titulo: Regras financeiras — regra financeira, título, vencimento, retenção e cumulatividade
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "TDN: Configurador de Tributos - Regras Financeiras — https://tdn.totvs.com/display/public/PROT/Configurador+de+Tributos+-+Regras+Financeiras (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Suporte Configurador de Tributos- Regras Financeiras — https://tdn.totvs.com/display/public/PROT/Suporte+Configurador+de+Tributos-+Regras+Financeiras (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Guia para adequações à Reforma Tributária - Escritórios de Advocacia — https://tdn.totvs.com/pages/releaseview.action?pageId=928942962 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Perguntas e Respostas - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Perguntas+e+Respostas+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo de Impostos Retidos na Fonte em Prestações de Serviços — https://tdn.totvs.com/pages/releaseview.action?pageId=758506302 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, regra-financeira, titulo, retencao, cumulatividade, vencimento]
---

# Regras financeiras — regra financeira, título, vencimento, retenção e cumulatividade

## Resumo

As Regras Financeiras do Configurador definem como o tributo vira título no Financeiro: em que carteira, em que momento (emissão ou baixa), com que tipo, natureza e prefixo, com que vencimento e sob quais regras de retenção e cumulatividade. A Regra Financeira (tabela `FKK`) agrega três regras filhas: Regra de Título (`FKL`), Regra de Vencimento (`FKP`) e Regra de Retenção (`FKO`). Em documento fiscal, ela é ligada à regra de cálculo pelo campo `F2B_RFIN`.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Papel e alcance

- As regras financeiras ficam no `FISA170` e definem a retenção do tributo aplicado a títulos gerados diretamente no módulo Financeiro. `[TDN]`
- Elas não se sobrepõem à regra fiscal quando o título se origina de um documento fiscal. `[TDN]`
- Elas se relacionam com o cadastro de Regra de Cálculo - Documentos Fiscais; nele, o campo de regra financeira (`F2B_RFIN`) é opcional. `[TDN]`
- Para que os tributos das regras financeiras sejam calculados nos títulos, as regras precisam estar amarradas ao Fornecedor ou Cliente e à Natureza; só as configurações coincidentes são calculadas. `[TDN]`
- As regras financeiras não têm amarração por ID TOTVS: para tributo legado, a sigla (por exemplo PIS) deve ser informada na aba Tributos da regra. `[TDN]`
- Cada alíquota de tributo precisa de regra financeira própria, com tipo de título exclusivo daquele tributo. `[TDN]`

### Regra Financeira (`FKK`)

| Campo | Significado | Valores |
|---|---|---|
| Carteira | Carteira em que o título do tributo será gerado `[TDN]` | 1 - Pagar; 2 - Receber `[TDN]` |
| Aplica-se a carteira | Indica se a regra se aplica a títulos da carteira Pagar ou Receber `[TDN]` | Pagar; Receber `[TDN]` |
| Fato Gerador | Momento da retenção `[TDN]` | Emissão (competência); pagamento ou baixa da nota/título (caixa) `[TDN]` |
| Parcelamento (`FKK_PARCTO`) | Como o tributo se distribui entre os títulos `[TDN]` | 1 - retém o valor total na primeira parcela ou baixa; 2 - Retém parcela a parcela ou a cada baixa, com o valor dividido proporcionalmente `[TDN]` |
| Regra de Título | Regra que define o título gerado para o tributo `[TDN]` | Código da `FKL` |
| Regra de Vencimento | Relaciona a regra de vencimento de títulos de tributos à regra financeira `[TDN]` | Código da `FKP` |
| Regra de Retenção | Regra de retenção aplicada para compor o cálculo do imposto `[TDN]` | Código da `FKO` |
| Gerar Provisão | Aplica-se quando a retenção segue o regime de caixa; gera provisão do tributo para o fluxo de caixa `[TDN]` | Não obtido |

- As vigências de regras do mesmo tipo de tributo não podem se sobrepor. `[TDN]`

### Regra de Título (`FKL`)

| Campo | Significado | Valores |
|---|---|---|
| Código | Código da regra de geração de títulos de impostos `[TDN]` | |
| Descrição | Descrição da regra `[TDN]` | |
| Tp. Movto. | Tipo de movimento na geração do título de imposto `[TDN]` | Abatimento; Imposto `[TDN]` |
| Participante | Participante do título do tributo `[TDN]` | Fornecedor ou cliente `[TDN]` |
| Loja | Loja do fornecedor `[TDN]` | |
| Natureza | Natureza usada na emissão do título destacado `[TDN]` | |
| Tipo Título | Tipo do título gerado para o imposto `[TDN]` | |
| Prefixo | Prefixo dado ao título de recolhimento do imposto `[TDN]` | |

- Para ser tratado como título de recolhimento, a regra financeira não deve ter regra de retenção atrelada. `[TDN]`
- Com regra de retenção atrelada, o título do tributo recebe o mesmo prefixo do título principal. `[TDN]`
- Um trecho registra, para um dos campos deste cadastro, que a regra só se aplica quando o Tipo de Movimento é igual a Impostos; o campo a que se refere não ficou identificado. `[TDN]`
- Há um campo "Retenção" que recebe o código de retenção considerado na emissão do título de imposto; os trechos não deixam claro se ele pertence à regra de título ou à regra de retenção. `[TDN]`

### Regra de Vencimento (`FKP`)

- Informa como são calculadas as datas de vencimento dos títulos de tributos. `[TDN]`
- Pode fixar o dia do mês ou da semana do vencimento do título de retenção, ou contar uma quantidade de períodos. `[TDN]`
- Exemplo da documentação: vencimento no 5º dia útil do mês subsequente. `[TDN]`
- As regras de vencimento mudam com a legislação; a página alerta que os exemplos podem estar desatualizados. `[TDN]`

### Regra de Retenção (`FKO`) e cumulatividade (`FKT`)

- A regra de retenção define cumulatividade, valores mínimo e máximo de retenção e outros detalhes. `[TDN]`
- Campos citados: Código (código da regra de retenção de tributos) e Descrição. `[TDN]`
- O campo Gerar Provisão aparece na mesma lista de campos; os trechos não deixam claro se ele fica na regra financeira ou na regra de retenção. `[TDN]`
- Cumulatividade: sem acúmulo, acúmulo de valores de base ou acúmulo de valores de tributo. `[TDN]`
- Período de cumulatividade: diário, semanal, decendial ou mensal. `[TDN]`
- As regras de cumulatividade se aplicam quando mais de um tributo deve ser considerado na verificação do valor mínimo de retenção. `[TDN]`
- Algumas regras da carteira a receber valem só para baixa (caixa) e definem o mínimo que dispensa a retenção. `[TDN]`
- Um trecho cita a opção "2 – Sempre retém" entre as regras de valor mínimo. `[TDN]`

### Títulos gerados a partir de documento fiscal

- Para gerar os títulos dos tributos retidos, é preciso regra financeira ligada a esses tributos. `[TDN]`
- No exemplo de retenções em serviços, o Total da NF é o valor dos serviços menos os tributos retidos. `[TDN]`
- Ao gerar título por documento fiscal ou pela apuração, havendo regra financeira atrelada, o sistema grava a sigla TG (tributo genérico) no início da numeração do título. `[TDN]`
- Outro trecho diz que, sem regra financeira preenchida, o tributo é gerado no Financeiro com o prefixo "TG" e sem vínculo com o título principal. `[TDN]`
- Os títulos de tributos vinculados a notas ficam na tabela `F2F`. `[TDN]`

## O que pode, o que deve e o que não pode

- Deve: criar a regra financeira antes da regra de cumulatividade. `[TDN]`
- Deve: amarrar a regra a Fornecedor/Cliente e Natureza para que o cálculo ocorra em títulos lançados direto no Financeiro. `[TDN]`
- Deve: informar a sigla do tributo legado na aba Tributos. `[TDN]`
- Não pode: alterar valores de campos das regras de vencimento, de título e de retenção depois de vinculadas a uma regra financeira; o sistema valida o vínculo e bloqueia. `[TDN]`
- Não pode: sobrepor vigências do mesmo tipo de tributo. `[TDN]`
- Não pode: usar a regra financeira para se sobrepor à regra fiscal quando o título nasce de documento fiscal. `[TDN]`

## Relação com a planilha modelo

| Coluna (Jornada Unificada) | Cadastro e campo | Valores aceitos |
|---|---|---|
| Fato Gerador | Regra Financeira (`FKK`), campo Fato Gerador `[TDN]` | Emissão ou baixa `[TDN]` |
| Carteira (regra financeira) | Carteira `[TDN]` | 1 - Pagar; 2 - Receber `[TDN]` |
| Parcelamento | `FKK_PARCTO` `[TDN]` | 1 - total na primeira parcela; 2 - parcela a parcela `[TDN]` |
| Vlr. Título | Não identificado nos trechos; ver A validar | |
| Dia Vcto, Base Vcto | Regra de Vencimento (`FKP`): dia fixo e contagem de períodos `[TDN]` | Opções não obtidas |
| Tipo Movimento | Regra de Título (`FKL`), "Tp. Movto." `[TDN]` | Abatimento; Imposto `[TDN]` |
| Participante, For/Cli + Loja | Regra de Título: participante e loja `[TDN]` | Fornecedor ou cliente `[TDN]` |
| Natureza, Tipo, Prefixo | Regra de Título `[TDN]` | Cadastros do Financeiro |
| Cumulatividade | Regra de Retenção/cumulatividade `[TDN]` | Sem acúmulo; acumula base; acumula tributo `[TDN]` |
| Vlr. Mín. Ret. | Valor mínimo de retenção da regra de retenção `[TDN]` | Valor |
| Período de Cumulatividade | Período `[TDN]` | Diário; semanal; decendial; mensal `[TDN]` |

## A validar

- Códigos numéricos gravados para Fato Gerador, Tipo de Movimento, Cumulatividade e Período (os trechos trouxeram só os rótulos).
- Campo "Vlr. Título" da planilha: nenhum trecho o definiu na regra financeira.
- Campos exatos da `FKP` para "Dia Vcto" e "Base Vcto" e suas opções; a única lista de opções de vencimento obtida é a da regra de guia (`CJ4_CFVENC`), que é outro cadastro. Ver [[guia-de-recolhimento]].
- Em qual tabela ficam Participante, Loja e Carteira da regra de título e se "Carteira" aparece nas duas regras, como sugere a planilha.
- Comportamento do "TG": os dois trechos divergem (sigla no início do número quando há regra financeira; prefixo TG quando não há).
- Fontes citados para estes cadastros (`FINA024RFI`, `FINA024RET`, `FINXRET`) e papel das tabelas `FKS` (cabeçalho das tabelas financeiras) e `FKT`.
- Lista completa das opções de valor mínimo de retenção.

## Fontes

- TDN: Configurador de Tributos - Regras Financeiras — https://tdn.totvs.com/display/public/PROT/Configurador+de+Tributos+-+Regras+Financeiras (acesso em 2026-12-17, via trechos de busca)
- TDN: Suporte Configurador de Tributos- Regras Financeiras — https://tdn.totvs.com/display/public/PROT/Suporte+Configurador+de+Tributos-+Regras+Financeiras (acesso em 2026-12-17, via trechos de busca)
- TDN: Guia para adequações à Reforma Tributária - Escritórios de Advocacia — https://tdn.totvs.com/pages/releaseview.action?pageId=928942962 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Perguntas e Respostas - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Perguntas+e+Respostas+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo de Impostos Retidos na Fonte em Prestações de Serviços — https://tdn.totvs.com/pages/releaseview.action?pageId=758506302 (acesso em 2026-12-17, via trechos de busca)

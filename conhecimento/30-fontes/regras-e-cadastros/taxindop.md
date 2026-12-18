---
titulo: Tabela de Códigos Indicadores de Operação (CI1)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.indop.registration.tlpp :: taxindop (linha ~14)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.indop.registration.tlpp :: menuDef (linha ~36)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.indop.registration.tlpp :: modelDef (linha ~55)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.indop.registration.tlpp :: validateIdentifierCode (linha ~102)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.indop.registration.tlpp :: validateDtFim (linha ~129)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.indop.registration.tlpp :: FisaLocPres (linha ~151)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: VldIndOp (linha ~1501)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: GetDesIdOp (linha ~1539)"
tags: [configurador-tributos, indicador-de-operacao, indop, ci1, ibs, cbs, reforma-tributaria]
---

# Tabela de Códigos Indicadores de Operação (CI1)

## Para que serve

- Mantém a tabela de códigos de indicador de operação, com data inicial e final de validade. `[código]`
- A regra de escrituração aponta para um código desta tabela em `CJ2_INDOP` (ver [[fisa160j]]). `[código]`
- O mesmo fonte tem a função `FisaLocPres`, que devolve a lista de opções de local de prestação. `[código]`

## Como acessar

- [[fisa170]] → Regras Fiscais → Cadastros → "Tabela Códigos Indicadores de Operação" (nó 013). O nó só aparece quando a função do cadastro está compilada no ambiente. `[código]`
- Menu: visualizar, incluir, alterar, excluir, copiar e "Importa Tabela". A importação é feita por outra rotina, fora deste escopo. `[código]`

## Tabelas e campos

Tabela `CI1`. Campos citados nos fontes lidos: `[código]`

| Campo | Significado | Observação |
|-------|-------------|------------|
| `CI1_CODIGO` | Código do indicador de operação | Só editável na inclusão `[código]` |
| `CI1_DTINI` | Data inicial | Só editável na inclusão `[código]` |
| `CI1_DTFIM` | Data final | `[código]` |
| `CI1_TPOPER` | Descrição do tipo de operação | Exibida na regra de escrituração ao informar o indicador `[código]` |

## Regras e validações

- **Duplicidade:** bloqueia o mesmo código com a mesma data inicial. `[código]`
- **Datas:** a data final não pode ser menor que a inicial ("Data Final não pode ser menor que Data Inicial."). `[código]`
- **Código e data inicial fixos:** não podem ser alterados depois da inclusão. `[código]`
- **Sem versão:** a alteração grava direto no registro. `[código]`
- **Exclusão:** não foi encontrada verificação de uso do código em regras de escrituração. `[código]`

## Valores de domínio

Lista devolvida por `FisaLocPres` (local de prestação): `[código]`

| Código | Significado |
|--------|-------------|
| `1` | Localidade do imóvel |
| `2` | Estabelecimento do fornecedor |
| `3` | Endereço do adquirente |
| `4` | Endereço do destinatário |
| `5` | Endereço diverso do fornecedor, adquirente ou destinatário |
| `6` | Local do evento |
| `7` | Local da prestação |
| `8` | Local de início do transporte |
| `9` | Endereço fornecido para entrega |
| `10` | Local da retirada |
| `11` | Local da prestação, correspondente à extensão da via explorada e proporcional ao território dos entes tributantes |
| `12` | Local do domicílio principal do adquirente |
| `13` | Local do domicílio do destinatário, nos casos de adquirente residente ou domiciliado no exterior |
| `14` | Local do domicílio principal do destinatário |

## Relação com a planilha modelo

| Coluna da planilha | Campo | Valores aceitos |
|--------------------|-------|-----------------|
| Indicador de Operação | `CJ2_INDOP`, que aponta para `CI1_CODIGO` | Código existente na `CI1`: a regra de escrituração recusa código não cadastrado na inclusão e na alteração `[código]` |

## Pontos de atenção

- Em ambiente sem o fonte compilado, o nó não existe e o campo de indicador de operação da escrituração fica sem tabela de apoio. `[inferência]` — deduzido da condição de montagem do nó 013 no [[fisa170]].
- A tabela não vem carregada pela carga do [[fisa170]]: precisa da opção "Importa Tabela" ou de inclusão manual. `[inferência]` — a carga inicial lida não grava a `CI1`; a rotina de importação está fora deste escopo.

## A validar

- Qual campo usa a lista de `FisaLocPres`; o comentário do fonte cita um campo de local de prestação, mas o campo não está nos fontes deste escopo.
- Formato do código do indicador e demais campos da `CI1` (dicionário).
- Origem e layout do arquivo usado por "Importa Tabela".

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.indop.registration.tlpp :: taxindop (linha ~14)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.indop.registration.tlpp :: menuDef (linha ~36)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.indop.registration.tlpp :: modelDef (linha ~55)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.indop.registration.tlpp :: viewDef (linha ~82)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.indop.registration.tlpp :: validateIdentifierCode (linha ~102)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.indop.registration.tlpp :: validateDtFim (linha ~129)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/backoffice.fiscal.configurador.tax.indop.registration.tlpp :: FisaLocPres (linha ~151)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: VldIndOp (linha ~1501)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: GetDesIdOp (linha ~1539)

---
titulo: Perfis tributários — origem/destino, participante, operação e produto
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "TDN: CFGTRIB - Cadastro de Perfis do Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/viewpage.action?pageId=825324831 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Guia para adequações à Reforma Tributária - Escritórios de Advocacia — https://tdn.totvs.com/pages/releaseview.action?pageId=928942962 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Cálculo de Pis e Cofins Importação com exclusão do ISS na Base de Cálculo — https://tdn.totvs.com/pages/releaseview.action?pageId=759927819 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Código de Serviço ISS por Perfil de Operação (ambiente de homologação do TDN) — https://tdn-homolog.totvs.com/pages/releaseview.action?pageId=883676152 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Protheus 12.1.2610 - Destaques do release - Backoffice — https://tdn.totvs.com/display/public/PROT/Protheus+12.1.2610+-+Destaques+do+release+-+Backoffice (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CLASSTRIB - Como enviar um cenário na Classificação Tributária by Systax? — https://tdn.totvs.com/pages/releaseview.action?pageId=865008299 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, perfis, origem-destino, participante, operacao, produto]
---

# Perfis tributários — origem/destino, participante, operação e produto

## Resumo

Os perfis são os quatro filtros que decidem se uma regra de cálculo se aplica a um item de documento: de onde para onde (origem/destino), com quem (participante), em que operação (CFOP, tipo de operação, código de serviço) e para qual produto. A regra de cálculo aponta um perfil de cada tipo, e o enquadramento do item nesses perfis é o fator determinante para o tributo ser calculado. Um perfil agrupa vários elementos e é reutilizável em várias regras.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Perfil de Origem/Destino (tabela `F21`)

- Define as UFs de origem e de destino das operações. `[TDN]`
- O cadastro pede um código que identifique o perfil e uma descrição. `[TDN]`
- No primeiro acesso ao `FISA170`, o sistema carrega perfis padrão de operações internas, de todas as UFs e de entradas e saídas interestaduais, com base no parâmetro `MV_ESTADO` da filial; esses perfis podem ser ajustados e outros podem ser criados. `[TDN]`

### Perfil de Participante (tabela `F22`)

- Define quais participantes, clientes ou fornecedores, entram na regra de cálculo. `[TDN]`
- Campo Tipo: 1 - Fornecedor (`SA2`); 2 - Cliente (`SA1`). `[TDN]`
- Campo Participante: recebe o código correspondente; o F3 abre a lista de acordo com o Tipo escolhido. `[TDN]`
- As boas práticas sugerem agrupar por tipo de cliente ou fornecedor (consumidor final, solidário, atacadista, revendedor, contribuinte, não contribuinte) ou por operação. `[TDN]`
- Rotina: `FISA164`. `[TDN]`

### Perfil de Operação (tabelas `F23`, `F26` e `CIO`)

- Define os CFOPs e os tipos de operação usados no cálculo. `[TDN]`
- É permitido mais de um CFOP e mais de um tipo de operação por perfil, independentemente de a operação ser entrada ou saída. `[TDN]`
- O cadastro tem três abas: CFOP, tipo de operação e código de serviço; o código de serviço é selecionado quando a operação envolve serviços. `[TDN]`
- Regra de busca: o sistema procura perfis que correspondam exatamente ao tipo de operação do documento e ao CFOP ou código de serviço; além disso, procura perfis com tipo de operação "Todos", desde que também correspondam ao CFOP ou código de serviço do documento. `[TDN]`
- No primeiro acesso ao Configurador, o sistema carrega nos perfis de operação os CFOPs conhecidos pelo Protheus. `[TDN]`
- Tabelas: `F23` (perfil tributário de operação), `F26` (perfil tipo de operação) e `CIO` (código de serviço municipal do perfil de operações). `[TDN]`

### Perfil de Produto (tabelas `F24` e `F25`)

- Define quais produtos serão usados no cálculo, segundo critérios escolhidos pelo próprio cliente. `[TDN]`
- Um perfil pode conter mais de um produto, e o mesmo perfil serve a operações de compra e de venda. `[TDN]`
- O enquadramento considera a origem informada na linha do item quando o documento fiscal (pedido de venda, documento de entrada) é criado. `[TDN]`
- Há um facilitador para incluir ou retirar códigos de produto (`SB1`) do perfil, acessado por "Outras Ações" na tela inicial do perfil de produto. `[TDN]`
- Rotina: `FISA166`; tabelas `F24` (perfil tributário de produto) e `F25` (perfil produto x origem). `[TDN]`

### Tabela comum

- `F20` é a tabela de perfis tributários. `[TDN]`

### Casos especiais

- Devolução cujo documento original foi calculado pelo Configurador não aplica os perfis para determinar os tributos. `[TDN]` Ver [[devolucao-e-documento-referenciado]].
- Os perfis de produto e de participante criados no Configurador são usados depois nos cenários da Classificação Tributária by Systax. `[TDN]`
- O release 12.1.2610 traz dois novos facilitadores, um para perfil de produto e outro para perfil de participante. `[TDN]`

## O que pode, o que deve e o que não pode

- Deve: informar código e descrição em todo perfil. `[TDN]`
- Deve: ter os perfis cadastrados antes da regra de cálculo, já que ela os referencia. `[inferência]` — deduzido de a regra de cálculo apontar para os quatro perfis e de o simulador exigir perfis e regras já cadastrados.
- Pode: reunir no mesmo perfil de operação CFOPs de entrada e de saída. `[TDN]`
- Pode: usar tipo de operação "Todos" para que o perfil valha para qualquer tipo, mantendo a exigência de coincidência do CFOP ou código de serviço. `[TDN]`
- Pode: ajustar os perfis de origem/destino carregados automaticamente. `[TDN]`
- Não pode: contar com carga automática em todo ambiente; uma página referente à 12.1.22.10 afirma que o sistema não traz carga inicial dos perfis e que cada um deve ser cadastrado manualmente. `[TDN]`

## Relação com a planilha modelo

| Coluna (Jornada Unificada) | Cadastro no ERP |
|---|---|
| ORIGEM_DESTINO (por UF) | Perfil de Origem/Destino (`F21`) `[TDN]` |
| PARTICIPANTE | Perfil de Participante (`F22`), tipo 1 - Fornecedor ou 2 - Cliente `[TDN]` |
| OPERACAO | Perfil de Operação (`F23`/`F26`/`CIO`) `[TDN]` |
| PRODUTO | Perfil de Produto (`F24`/`F25`) `[TDN]` |
| CFOP | Aba CFOP do Perfil de Operação `[TDN]` |
| E/S | Não é campo do perfil de operação: o perfil aceita CFOPs de entrada e saída juntos; o sentido decorre do CFOP e do tipo de operação do documento `[inferência]` — deduzido da regra de busca do perfil |
| DESC_OP | Descrição do perfil de operação `[inferência]` — deduzido do nome da coluna |

- Ao ler XMLs, a ferramenta deve extrair, por item, UF de origem e de destino, participante, CFOP (ou código de serviço) e produto, pois são as quatro chaves de enquadramento. `[inferência]` — deduzido da definição dos quatro perfis.

## A validar

- Nomes técnicos dos campos de cada perfil e lista de valores do campo "tipo de operação".
- Conteúdo exato da carga inicial de perfis de origem/destino (um artigo da Central de Atendimento usa o perfil `000002` como "todas as UFs") e se ela ocorre na 12.1.2510, dado o conflito entre páginas.
- Se o perfil de participante aceita curinga ou "todos" e como se trata participante não cadastrado no perfil.
- Como o perfil de produto usa a origem do produto (`F25`) e se aceita agrupamento por NCM, grupo ou tipo.
- Rotinas dos perfis de origem/destino e de operação (`FISA163` e `FISA165` aparecem só em material de terceiros).
- A página de código de serviço de ISS por perfil de operação só foi encontrada no ambiente de homologação do TDN.

## Fontes

- TDN: CFGTRIB - Cadastro de Perfis do Configurador de Tributos - Boas Práticas — https://tdn.totvs.com/pages/viewpage.action?pageId=825324831 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: Guia para adequações à Reforma Tributária - Escritórios de Advocacia — https://tdn.totvs.com/pages/releaseview.action?pageId=928942962 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Cálculo de Pis e Cofins Importação com exclusão do ISS na Base de Cálculo — https://tdn.totvs.com/pages/releaseview.action?pageId=759927819 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Código de Serviço ISS por Perfil de Operação (ambiente de homologação do TDN) — https://tdn-homolog.totvs.com/pages/releaseview.action?pageId=883676152 (acesso em 2026-12-17, via trechos de busca)
- TDN: Protheus 12.1.2610 - Destaques do release - Backoffice — https://tdn.totvs.com/display/public/PROT/Protheus+12.1.2610+-+Destaques+do+release+-+Backoffice (acesso em 2026-12-17, via trechos de busca)
- TDN: CLASSTRIB - Como enviar um cenário na Classificação Tributária by Systax? — https://tdn.totvs.com/pages/releaseview.action?pageId=865008299 (acesso em 2026-12-17, via trechos de busca)

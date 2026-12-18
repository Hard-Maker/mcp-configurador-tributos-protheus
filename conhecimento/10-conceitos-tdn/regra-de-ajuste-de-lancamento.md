---
titulo: Regra de ajuste de lançamento, códigos de ajuste e cBenef
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Frete Pauta considerado nos registros C195 e C197 — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Frete+Pauta+considerado+nos+registros+C195+e+C197 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: SPDFIS - Informações Adicionais da Apuração de ICMS (E115 e 1925) — https://tdn.totvs.com/pages/releaseview.action?pageId=702823009 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Simulador de Operação — https://tdn.totvs.com/pages/releaseview.action?pageId=877863294 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, ajuste-de-lancamento, efd, c197, cbenef]
---

# Regra de ajuste de lançamento, códigos de ajuste e cBenef

## Resumo

A Regra de Ajuste de Lançamento centraliza, no Configurador, os códigos de ajuste de documento fiscal que alimentam a EFD ICMS/IPI (registros C195 e C197, e informações adicionais E115/1925). Tem cabeçalho na tabela `CJ9` e itens na `CJA`; cada item aponta uma regra de cálculo criada pelo cliente e define como o valor vai para o ajuste. Sobre cBenef, nenhum trecho do TDN referente ao Protheus foi obtido: o tema fica registrado como lacuna.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Estrutura

- A proposta é centralizar os códigos de lançamento, para não ser preciso cadastrar várias regras de ajuste para perfis parecidos. `[TDN]`
- `CJ9` é o cabeçalho e `CJA` são os itens da regra; o campo `CJA_CODREG` liga os itens ao cabeçalho. `[TDN]`

### Campos citados dos itens (`CJA`)

| Campo | Significado |
|---|---|
| `CJA_CODREG` | Código da regra de ajuste (ligação com `CJ9`) `[TDN]` |
| `CJA_REGCAL` | Regra de tributo a que o ajuste se refere; precisa ser uma regra criada pelo cliente `[TDN]` |
| `CJA_CODMSG` | Mensagem pré-cadastrada na rotina `FISA178`, levada ao campo 3 do registro C197 da EFD ICMS/IPI `[TDN]` |
| `CJA_GERMSG` | Tipo de geração da mensagem; deve seguir a regra do estado gerador, para as informações adicionais E115/1925 `[TDN]` |
| `CJA_GUIA` | Regra de guia ligada ao ajuste `[TDN]` |

### Efeito na EFD

- A regra define se o valor do ICMS alimenta o registro C197 pelo campo Valor ou pelo campo ICMS Outros; o lançamento na tabela `CDA` é gravado automaticamente. `[TDN]`
- Existe página de exemplo para frete pauta considerado nos registros C195 e C197. `[TDN]`
- No lançamento manual do exemplo de E115/1925, o código de ajuste do documento é o campo `CDV_CODAJU`. `[TDN]`

### Mensagens

- O cadastro de mensagens fica no menu Regra de Ajuste de Lançamento → Cadastro de Mensagem; depois de criada, a mensagem é amarrada à regra de ajuste na aba Mensagem, com Identificador e Grupo de Mensagens. `[TDN]` Ver [[mensagens-vinculadas-a-regras]].

### Simulador

- O Simulador de Operação avisa quando não há ajuste configurado na regra de ajuste de lançamento. `[TDN]` Ver [[simulador-e-diagnostico]].

## O que pode, o que deve e o que não pode

- Deve: apontar em `CJA_REGCAL` uma regra de tributo criada pelo cliente. `[TDN]`
- Deve: cadastrar a mensagem em `FISA178` antes de selecioná-la em `CJA_CODMSG`. `[TDN]`
- Deve: escolher em `CJA_GERMSG` a opção correspondente à regra do estado. `[TDN]`
- Pode: reunir numa mesma regra de ajuste os códigos de lançamento de perfis parecidos. `[TDN]`

## Relação com a planilha modelo

- A "Jornada Unificada" não tem coluna de código de ajuste nem de cBenef. Operações com benefício fiscal, Difal, ST ou crédito presumido, que exigem ajuste na EFD, precisam de tratamento fora das colunas atuais. `[inferência]` — comparação entre a lista de colunas e os campos documentados.
- O ajuste depende de uma regra de cálculo já existente (`CJA_REGCAL`): a ordem de carga é regra de cálculo primeiro, regra de ajuste depois. `[inferência]` — deduzido do campo `CJA_REGCAL`.

## A validar

- cBenef no Protheus: onde se cadastra, como é ligado à regra (ajuste, escrituração ou cálculo) e como chega à tag da NF-e. Os resultados sobre cBenef vieram da linha Datasul e não se aplicam.
- Campos do cabeçalho `CJ9` (UF, vigência, descrição) e demais campos da `CJA` (código de ajuste, valor ou ICMS Outros, sentido da operação).
- Opções de `CJA_GERMSG`.
- Se a regra de ajuste gera E111 (ajuste de apuração) ou apenas ajustes de documento (C197).
- Relação entre `CDA` e `CDV` no ajuste gerado pelo Configurador.

## Fontes

- TDN: CFGTRIB - Configurador de Tributos — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Configurador+de+Tributos (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Frete Pauta considerado nos registros C195 e C197 — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Frete+Pauta+considerado+nos+registros+C195+e+C197 (acesso em 2026-12-17, via trechos de busca)
- TDN: SPDFIS - Informações Adicionais da Apuração de ICMS (E115 e 1925) — https://tdn.totvs.com/pages/releaseview.action?pageId=702823009 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Simulador de Operação — https://tdn.totvs.com/pages/releaseview.action?pageId=877863294 (acesso em 2026-12-17, via trechos de busca)
- TDN: CFGTRIB - Processo de Documento Referenciado — https://tdn.totvs.com/display/public/PROT/CFGTRIB+-+Processo+de+Documento+Referenciado (acesso em 2026-12-17, via trechos de busca)

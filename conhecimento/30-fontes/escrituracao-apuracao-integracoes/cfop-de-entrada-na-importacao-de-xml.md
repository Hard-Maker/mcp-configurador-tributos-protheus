---
titulo: CFOP de entrada na importação de XML — de onde vem e por que não é o CFOP do XML
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/MATA140I.PRW :: ImpXML_NFe (linhas ~1733, ~3457 e ~3505)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: ColAtuImp (linha ~7219)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: MontaSD1 (linhas ~3305 e ~3410)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: COMCOLTES (linha ~2607)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: ColConDHJ (linha ~7571)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW :: COMCOLIMP (linha ~9206)"
tags: [importador-xml, totvs-colaboracao, cfop, tes, entrada]
---

# CFOP de entrada na importação de XML

## Resumo

O XML que o fornecedor emite traz o CFOP **dele**, de saída (5xxx, 6xxx, 7xxx). O importador ([[comxcol]]) guarda esse valor sem converter em `SDT.DT_CODCFOP`. O CFOP **de entrada** (1xxx, 2xxx, 3xxx) fica em outro campo, `SDT.DT_CODCFEN`, e não é derivado do XML por tabela de conversão: ele nasce da **TES** escolhida para o item (CFOP cadastrado na TES, ajustado pelo motor fiscal) ou da digitação do usuário no monitor. `[código]` Como o CFOP é enviado ao documento de entrada depois da TES, é esse CFOP de entrada que o Configurador de Tributos enxerga ao calcular. `[código]`

## Como funciona

**1. Na importação do XML** (`ImpXML_NFe`): `[código]`

- o CFOP do item do XML é gravado como veio em `DT_CODCFOP`;
- `DT_CFOP` recebe apenas `S` ou `N`, conforme o CFOP do XML esteja ou não na lista do parâmetro de CFOPs tratados à parte (`MV_XMLCFND`, ver [[comxcol]]);
- se o item foi amarrado a um pedido de compra, `DT_TES` recebe a TES do pedido (`C7_TES`) e, havendo TES e existindo o campo, `DT_CODCFEN` recebe o CFOP cadastrado nessa TES (`F4_CF`);
- ao final, para cada item que ficou com TES, o importador chama `ColAtuImp`, que recalcula impostos e CFOP.

**2. No recálculo** (`ColAtuImp`): monta cabeçalho e item e executa o documento de entrada (`MATA103`) por rotina automática em modo de simulação, só para obter os valores calculados. Do resultado, copia o CFOP calculado (`D1_CF`) para `DT_CODCFEN`. `[código]`

- A mesma função é a validação dos campos `DT_TES` e `DT_CODCFEN` na tela do monitor. `[código]`
- Se a chamada veio do campo CFOP, exige a TES preenchida antes ("Preencha a TES antes de prosseguir para o CFOP") e envia o CFOP digitado para a simulação. `[código]`
- O CFOP calculado só substitui o conteúdo do campo quando a chamada **não** veio do campo CFOP ou quando o campo está vazio. Ou seja: o que o usuário digita é preservado. `[código]`

**3. Na geração do documento** (`MontaSD1`): `[código]`

- a TES vem de `COMCOLTES` (ordem de busca abaixo);
- `D1_CF` só é enviado quando `DT_CODCFEN` está preenchido **e começa com dígito menor que 5**; é enviado depois da TES, com o comentário de que isso é necessário "para cálculo do conf. tributos";
- o tipo de operação (`D1_OPER`) vem de `DT_OPER` ou de `ColConDHJ(DT_CODCFEN, "E")` quando os campos de compra governamental existem; caso contrário, de `ColConDHJ(DT_CODCFOP)`, isto é, da tabela `DHJ` pesquisada pelo CFOP **do XML**.

**4. Ordem de busca da TES** (`COMCOLTES`), por tipo de documento: `[código]`

| Tipo do documento | Ordem |
|---|---|
| `C` (complemento) | `DT_TES` → `A5_TESCP` (produto x fornecedor) → `B1_TE` (produto) |
| `O` | `DT_TES` → `A5_TESBP` → `B1_TE` |
| `T` (transporte, CT-e) | `DT_TES` → `CTe_RetTES` (regra própria do CT-e) → `B1_TE` |
| demais (`N`, `D`, `B`…) | `DT_TES` → em devolução, `F4_TESDV` da TES da nota de saída original → `C7_TES` do pedido → TES inteligente (`MaTESInt`) com o tipo de operação obtido em `DHJ` pelo CFOP do XML → `B1_TE` |

Ao final, o ponto de entrada `COMCOLF4` pode trocar a TES, desde que a TES devolvida exista em `SF4`. `[código]`

**5. Do CFOP da TES ao CFOP gravado.** O motor fiscal (`matxfis.prx :: MaFisCFO`) parte do CFOP da TES e consulta `MV_ESTADO`, `MV_CONVCFO` e `MV_CFOTES` (este último lista CFOPs que não sofrem alteração e ficam como cadastrados na TES). `[código]` A troca do primeiro dígito conforme a operação seja interna, interestadual ou do exterior é o comportamento esperado dessa função, mas o trecho não foi lido aqui. `[inferência]` — só o início de `MaFisCFO` foi consultado; ver [[matxfis]].

**Caminho completo, em uma linha:** CFOP do XML → `DHJ` (tipo de operação) → TES inteligente → `F4_CF` → motor fiscal → `D1_CF` → `DT_CODCFEN`. A "conversão" de CFOP de saída em CFOP de entrada é indireta e depende de cadastro (DHJ, TES inteligente, TES); não há tabela "de-para" de CFOP no importador. `[código]` — `DT_CODCFEN` só é gravado nos pontos descritos acima.

## O que pode, o que deve e o que não pode

- **Pode:** digitar o CFOP de entrada no monitor (campo editável) ou informá-lo em lote na Classificação em Lote, onde é validado contra a tabela 13 do `SX5`. `[código]`
- **Deve:** preencher a TES antes do CFOP; sem TES o campo CFOP é recusado. `[código]`
- **Deve:** informar CFOP de entrada (primeiro dígito 1, 2 ou 3). Um CFOP iniciado por 5, 6 ou 7 em `DT_CODCFEN` é simplesmente **ignorado** na geração do documento, sem mensagem; vale então o CFOP que a TES e o motor calcularem. `[código]`
- **Não pode:** tomar `DT_CODCFOP` (ou a tag `CFOP` do XML) como CFOP da operação de entrada. É dado do emitente. `[código]`
- **Atenção:** `DT_CODCFEN` é campo opcional do dicionário; todo o tratamento é condicionado à existência dele. Em ambiente sem o campo, o CFOP de entrada é só o que a TES gerar. `[código]`
- **Atenção:** se o recálculo em lote falhar para um item, o importador limpa `DT_TES` e `DT_CODCFEN` para conferência manual. `[código]`

## Relação com a planilha modelo

| Coluna da planilha | O que este conceito determina |
|---|---|
| CFOP | Para linhas de **entrada**, o valor é o CFOP de entrada (`DT_CODCFEN` → `D1_CF`), nunca o CFOP lido do XML do fornecedor. A ferramenta que lê XML de entrada precisa converter (5xxx → 1xxx, 6xxx → 2xxx, 7xxx → 3xxx) e, além disso, escolher o CFOP de entrada **da natureza correta** (compra para industrialização, revenda, uso e consumo, ativo), informação que não está no XML. `[inferência]` — a natureza vem da TES no ERP; o XML só traz a visão do emitente. |
| CFOP (saídas) | Para XML de emissão própria (saída), o CFOP do XML já é o da operação e pode ser usado diretamente. `[inferência]` — decorre de o emitente ser a própria empresa; fora do importador. |
| Regra/perfil que usa CFOP | O Configurador recebe `D1_CF` depois da TES; regras cujo perfil de operação filtra por CFOP serão enquadradas pelo CFOP de entrada. `[inferência]` — o comentário do fonte liga o envio do CFOP ao cálculo do Configurador; o uso do CFOP no perfil está em [[fisa160]] e nas notas de perfis. |

## A validar

- Nome e conteúdo exatos do parâmetro que alimenta a lista de CFOPs de `DT_CFOP` (a nota [[comxcol]] registra `MV_XMLCFND`); confirmar no ambiente.
- Lógica completa de `MaFisCFO` (troca de dígito, `MV_CONVCFO`) — pertence a [[matxfis]].
- Comportamento quando a TES inteligente não encontra tipo de operação em `DHJ` para o CFOP do XML: o código cai em `B1_TE`; confirmar em teste se o documento fica pendente de classificação.
- No CT-e (`MATA116I`) e na NFS-e (`COMXCOL2`), `DT_CODCFEN` não é gravado pelo importador; o CFOP de entrada vem só do recálculo ou da TES. Conferir em teste.

## Fontes

- `Gestão de Suprimentos/Gestão de Compras/MATA140I.PRW` — `ImpXML_NFe`: CFOP do XML (linha ~1733), TES e CFOP pelo pedido (linha ~3457), recálculo pós-importação (linha ~3505).
- `Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW` — `MontaTela` (linhas ~634 e ~1195), `COMCOLTES` (linha ~2607), `MontaSD1` (linhas ~3305 e ~3410), `ColAtuImp` (linhas ~7219, ~7313 e ~7367–7389), `ColConDHJ` (linha ~7571), `COLCLALOT` (linha ~8878), `COMCOLIMP` (linhas ~9206–9270).
- `Livros Fiscais/matxfis.prx` — `MaFisCFO` (linha ~9997) — consultado apenas no início, para entender a chamada.
- Nota relacionada: [[comxcol]], [[conversao-de-produto-do-fornecedor]].

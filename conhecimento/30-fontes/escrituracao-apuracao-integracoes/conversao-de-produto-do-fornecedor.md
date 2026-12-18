---
titulo: Conversão do código de produto do fornecedor na importação de XML
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/MATA140I.PRW :: ImpXML_NFe (linhas ~1023 e ~1218–1314)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/MATA140I.PRW :: A140IPRDESP (linha ~4518)"
  - "Fonte: Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL2.PRW :: ImpCadAutP (linha ~1502)"
tags: [importador-xml, totvs-colaboracao, produto, fornecedor, sa5, sa7]
---

# Conversão do código de produto do fornecedor

## Resumo

O XML traz o código de produto **do emitente** (tag `cProd`). O importador de NF-e ([[comxcol]], função `ImpXML_NFe`) precisa trocá-lo pelo código interno (`B1_COD`) antes de gravar o item em `SDT`. A troca é feita pela amarração **produto x fornecedor** (`SA5`, campo `A5_CODPRF`) ou, em devolução e beneficiamento, **produto x cliente** (`SA7`, campo `A7_CODCLI`). Sem amarração, o XML é rejeitado com a ocorrência `COM012` (fornecedor) ou `COM027` (cliente). `[código]`

## Como funciona

Para cada item do XML, nesta ordem: `[código]`

1. **Ponto de entrada `A140IPRD`**, se compilado. Recebe código e loja do emitente, o código de produto do XML, o nó do item, a tabela de amarração (`SA5` ou `SA7`) e o XML inteiro. O retorno só é aceito se for texto e existir em `SB1`; caso contrário é descartado e a busca padrão segue.
2. **Importação pelo módulo de transporte** (quando aplicável): procura antes na tabela produto x embarcador (`DE7`).
3. **Amarração padrão**, por consulta ao banco:
   - tipo de documento `D` (devolução) ou `B` (beneficiamento): tabela `SA7`, comparando `A7_CODCLI`, filtrando `A7_CLIENTE` e `A7_LOJA`;
   - demais tipos: tabela `SA5`, comparando `A5_CODPRF`, filtrando `A5_FORNECE` e `A5_LOJA`;
   - registros bloqueados (`A5_MSBLQL` ou `A7_MSBLQL` igual a `1`) são ignorados quando o campo existe;
   - o código interno precisa estar preenchido (`A5_PRODUTO` ou `A7_PRODUTO`).
4. **Não encontrou:** com a automação cadastral do importador ligada, o item segue sem produto e o documento fica com situação `B`, aguardando o cadastro; sem ela, o XML é rejeitado com `COM012` ou `COM027`, e a mensagem cita emitente, código e descrição do produto no XML.

**Como a comparação é feita.** Dos dois lados o código é passado para maiúsculas e tem os espaços removidos. Do lado do XML, a função `A140IPRDESP` ainda retira o apóstrofo e mantém apenas letras, dígitos e um conjunto fixo de caracteres especiais (ponto, hífen, barra, sublinhado, parênteses e outros); qualquer outro caractere é descartado. `[código]`

**O que mais vem da amarração.** Da mesma linha de `SA5`/`SA7` o importador lê a unidade de medida da NF-e (`A5_UMNFE` / `A7_UMNFE`) e a unidade (`A5_UNID` / `A7_UNID`), usadas na conversão de quantidade e preço. `[código]`

**O que fica gravado.** `DT_COD` recebe o código interno; `DT_PRODFOR` e `DT_DESCFOR` guardam o código e a descrição originais do XML. `[código]`

**TES pela amarração.** A mesma `SA5` pode fornecer a TES em documentos de complemento (`A5_TESCP`) e do tipo `O` (`A5_TESBP`); ver [[cfop-de-entrada-na-importacao-de-xml]]. `[código]`

## O que pode, o que deve e o que não pode

- **Deve:** existir amarração para cada par emitente + código de produto do XML antes da importação; é a causa mais comum de rejeição (`COM012`). `[inferência]` — é a única validação de produto no trecho lido; a frequência não se mede pelo fonte.
- **Pode:** personalizar a identificação com o ponto de entrada `A140IPRD` (por exemplo, por código de barras). `[código]` — o fonte só define a chamada; o uso por código de barras é exemplo.
- **Não pode:** esperar que o importador localize o produto por EAN, NCM ou descrição. No trecho de identificação lido, a única chave padrão é o código do emitente. `[código]`
- **Atenção:** o Configurador de Tributos não participa desta etapa. Ele entra depois, no cálculo do documento, já com o produto interno. `[código]`

## Relação com a planilha modelo

| Coluna da planilha | Relação |
|---|---|
| (sem coluna direta) | As regras do Configurador usam atributos do produto **interno** (NCM, origem, grupo e o que o perfil de produto exigir). Ao ler XML de entrada para preencher a planilha, o `cProd` do XML não identifica o produto do ERP; é preciso passar por `SA5`/`SA7`. `[inferência]` — o cálculo recebe `D1_COD` já convertido; os atributos usados pelos perfis estão nas notas de perfis. |

## A validar

- Funcionamento da automação cadastral (`ImpXTra`, `ImpCadAutP`, `ImpCadAutA`): em `COMXCOL2.PRW`, `ImpCadAutP` apenas devolve um código em branco; o cadastro efetivo acontece depois, em `ImpCadAutA`, que não foi lida a fundo.
- CT-e (`MATA116I`) e NFS-e (`COMXCOL2 :: ImpXMLNFsT`) usam outra lógica de produto (produto de frete/serviço por parâmetro); ver [[comxcol]].
- Se existe busca alternativa por código de barras em outro ponto do importador (fora do trecho de identificação lido).

## Fontes

- `Gestão de Suprimentos/Gestão de Compras/MATA140I.PRW` — `ImpXML_NFe`: escolha de `SA5`/`SA7` (linha ~1023), ponto de entrada `A140IPRD` (linha ~1238), consulta de amarração (linhas ~1264–1293), ocorrências `COM012`/`COM027` (linha ~1298), gravação de `DT_COD`, `DT_PRODFOR`, `DT_DESCFOR` (linha ~2444); `A140IPRDESP` (linha ~4518).
- `Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL2.PRW` — `ImpCadAutP` (linha ~1502), `ImpCadAutA` (linha ~1518).
- `Gestão de Suprimentos/Gestão de Compras/Genéricos/COMXCOL.PRW` — `COMCOLTES` (linha ~2607), para `A5_TESCP` e `A5_TESBP`.

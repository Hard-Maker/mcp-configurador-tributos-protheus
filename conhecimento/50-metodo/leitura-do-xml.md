---
titulo: Leitura do XML sem perder o contexto
tipo: metodo
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Método da equipe — levantamento do piloto de ICMS (dezembro de 2026)"
  - "Manual de Orientação do Contribuinte da NF-e e NFC-e — https://www.nfe.fazenda.gov.br/portal/principal.aspx (leiaute das tags)"
  - "Implementação: motor/extrair.py e motor/ESQUEMA.md"
tags: [metodo, xml, nfe]
---

# Leitura do XML sem perder o contexto

## Resumo

Cada item de nota é lido com o contexto do documento: quem emitiu, para quem, em que sentido, por qual percurso e com qual finalidade. Os valores são guardados como texto, exatamente como vieram. Tag que não veio fica ausente; nunca vira zero.

## Quais documentos entram

- `nfeProc` de modelo 55 (NF-e) ou 65 (NFC-e), com ambiente de produção (`tpAmb` 1) no documento e no protocolo, retorno 100 ou 150 e chave do protocolo igual à do documento.
- Chave repetida: fica a primeira ocorrência; a outra é registrada como repetida. Mesma chave com conteúdo diferente fica separada para revisão.
- Arquivo de zero bytes é registrado como vazio, para ser recuperado.
- Evento de cancelamento presente no lote retira o documento da análise.
- CT-e é separado para análise de transporte; NFS-e tem leitura própria.
- O leitor não consulta a SEFAZ, não confere assinatura e não valida o esquema completo. A situação considerada é a registrada nos arquivos recebidos.

## Como o contexto é montado

| Origem no XML | Interpretação |
| --- | --- |
| `emit`, `dest` e `ide/tpNF` | Se a filial emitiu, `tpNF` 0 é entrada e 1 é saída. Nota de terceiro destinada à filial é entrada. Sem vínculo claro, o documento vai para revisão. |
| `enderEmit` e `enderDest` | Definem UF de origem e de destino. Na entrada de emissão própria, o percurso é o inverso dos endereços. UF ausente permanece ausente. |
| `entrega` e `retirada` | Quando a UF diverge do percurso inferido, o item é sinalizado: é preciso decidir qual endereço governa o perfil. |
| `prod/CFOP` e `prod/cProd` | São códigos de quem emitiu. Em nota de terceiros, o CFOP de entrada e o código interno do produto vêm do ERP, não do XML. |
| `prod/NCM` e `ICMS/*/orig` | Oito dígitos e código de origem da mercadoria, como texto. `orig` não é UF. |
| `ICMS/*/CST` ou `CSOSN` | Guardar o nome do grupo (`ICMS00`, `ICMS20`, `ICMSSN102`…), o regime e os zeros à esquerda. |
| `ide/finNFe` | Finalidade: devolução (4) e complemento (2) não se misturam com a operação normal. |
| `dest/indIEDest`, `ide/indFinal`, `emit/CRT` | Tipo de destinatário e regime do emitente; mudam o cenário. |

## Tributos lidos por item

| Grupo | O que guardar | Cuidado |
| --- | --- | --- |
| ICMS próprio | `orig`, CST ou CSOSN, `modBC`, `vBC`, `pRedBC`, `pICMS`, `vICMS`, `cBenef`, diferimento, desoneração | Usar `pICMS`. Não substituir por `pICMSST`, `pST` ou `pCredSN`. |
| ICMS-ST | `vBCST`, `pMVAST`, `pICMSST`, `vICMSST`, valores retidos anteriormente | Regra distinta do ICMS próprio. |
| DIFAL e FCP | Grupo `ICMSUFDest` e tags de FCP | Vai para a observação do cenário, salvo pedido de campo próprio. |
| IPI | `cEnq`, CST, `vBC`, `pIPI`, `vIPI` | O valor do IPI também serve para testar a base do ICMS. |
| PIS e COFINS | CST, base, alíquota e valor | CST define direito a crédito; conferir com a natureza da aquisição. |
| IBS e CBS | CST, `cClassTrib`, bases, alíquotas por ente, reduções, diferimentos e valores | Tratamento independente do ICMS. Alíquota efetiva só quando as tags a demonstram. |
| IS | Grupo próprio, quando presente | — |

## Três armadilhas

1. **Tag ausente não é zero.** Um item de CST 60 não traz `pICMS`; tratá-lo como alíquota zero distorce a tabela.
2. **O nome da pasta engana.** Pasta de "saídas" pode conter entradas de emissão própria. O sentido vem de `tpNF` e de quem emitiu.
3. **CFOP do fornecedor não é CFOP de entrada.** Não troque o primeiro dígito por regra fixa: o CFOP de entrada é atribuído no ERP. Ver [[cfop-de-entrada-na-importacao-de-xml]].

## Referência do item

Cada item é citado pela chave do documento e por `det/@nItem`. Em lote recebido como ZIP, usa-se também a posição da entrada no arquivo (`Z0252 / 2` é o item 2 da 252ª entrada). Recompactar muda as posições; a chave não muda.

## Fontes

- Método consolidado pela equipe; leiaute oficial da NF-e para o significado das tags.
- Formato dos arquivos gerados: `motor/ESQUEMA.md` no repositório.

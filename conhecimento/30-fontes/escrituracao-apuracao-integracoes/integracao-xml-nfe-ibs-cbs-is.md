---
titulo: Integração do XML da NF-e com IBS, CBS e IS (Configurador → TSS)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Integracoes/tss/backoffice.fiscal.integration.xml.nfe.isibscbs.tlpp :: TaxInformation:getXmlIS (linha ~101)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Integracoes/tss/backoffice.fiscal.integration.xml.nfe.isibscbs.tlpp :: TaxInformation:getXmlIBSCBS (linha ~149)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Integracoes/tss/backoffice.fiscal.integration.xml.nfe.isibscbs.tlpp :: TaxInformation:setDocumentItemTaxes (linha ~660)"
  - "Fonte: Sped/TSS Motor Tributário/backoffice.fiscal.tss.xml.tlpp :: TaxInformation:getXmlIBSCBS (linha ~232)"
  - "Fonte: Rdmake Padrao/expedicao/sped nf-e/nfesefaz.prw :: XmlNfeSef (linha ~7099), NfeItem (linha ~9684), NfeTotal (linha ~10062)"
  - "Fonte: Livros Fiscais/backoffice.fiscal.taxconfiguratorintegration.tciclass.tlpp :: TCIWritten:setIdData (linhas ~1952 e ~2193)"
tags: [configurador-tributos, nfe, tss, ibs, cbs, imposto-seletivo, cclasstrib, cst, reforma-tributaria]
---

# Integração do XML da NF-e com IBS, CBS e IS

## Para que serve

Monta, no XML que o Protheus envia ao TSS, os grupos de **IBS, CBS e Imposto Seletivo** de cada item e os totais do documento. A classe não calcula nada: lê o que o Configurador de Tributos já calculou e **escriturou** para o item e transforma em tags. `[código]`

Existem duas classes `TaxInformation` com a mesma finalidade: `[código]`

| Classe | Fonte | Quando é usada |
|---|---|---|
| `totvs.protheus.backoffice.tss.engine.xml.TaxInformation` | `Sped/TSS Motor Tributário/backoffice.fiscal.tss.xml.tlpp` | **Preferida.** Usada quando o integrador do Configurador está ativo na transmissão e a classe existe no repositório. |
| `totvs.protheus.backoffice.fiscal.integration.TaxInformation` | `.../Integracoes/tss/backoffice.fiscal.integration.xml.nfe.isibscbs.tlpp` | **Reserva.** Usada só quando a primeira não está disponível. É a versão inicial, mais simples. |

A escolha é feita em `nfesefaz.prw :: XmlNfeSef`, e só acontece quando a data-base é igual ou posterior à data de entrada em vigor da reforma tributária no ambiente. `[código]`

## Como acessar

Não tem tela. É chamada pela transmissão da NF-e (`nfesefaz.prw`): em `NfeItem`, para cada item com identificador de tributos genéricos, chama `GetXmlIs` e `GetXmlIbsCbs`; em `NfeTotal`, chama `getXmlTotalIbsCbsIs`. `[código]`

## Tabelas e campos

| Alias | Uso |
|---|---|
| `F2D` | Tributos genéricos calculados por item; chave é o identificador do item (`D2_IDTRIB` / `D1_IDTRIB`). Lida por meio de `TCIWritten`. `[código]` |
| `CJ3` | Dados **escriturados** do tributo no item: `CJ3_CST`, `CJ3_CCT`, `CJ3_VLDIFE`, `CJ3_PEDIFE`, `CJ3_VLTRIB`, percentuais de redução de alíquota, `CJ3_INDOP`. É a origem de CST, cClassTrib e indicador de operação do XML. `[código]` |
| `CJ2` | Regra de escrituração ([[fisa160j]]): `CJ2_CST`, `CJ2_CCT`, `CJ2_CSTCCT`, `CJ2_INDOP`, `CJ2_INCIDE`, `CJ2_STOTNF`. É de onde `CJ3` é alimentada no cálculo. `[inferência]` — `TCIWritten` lê os dois conjuntos lado a lado e os nomes coincidem; a gravação de `CJ3` está fora deste recorte. |
| `SD2` / `SD1` | Unidade e quantidade do item, para as tags de quantidade do IS. `[código]` |

## Regras e validações

**Seleção dos tributos.** A classe separa os tributos do item pelo **identificador TOTVS do tributo** (campo "tributo relacionado" do cadastro do tributo). Tributo do Configurador sem um desses identificadores não entra no XML. `[código]`

| ID TOTVS | Tributo | Onde aparece |
|---|---|---|
| `000060` | IBS estadual | `gIBSUF` |
| `000061` | IBS municipal | `gIBSMun` |
| `000062` | CBS | `gCBS` |
| `000063` | Imposto Seletivo | grupo `IS` |
| `000064`, `000065`, `000066` | IBS estadual, IBS municipal e CBS da tributação regular | `gTribRegular` |
| `000067`, `000068` | Crédito presumido de IBS e de CBS | `gIBSCredPres`, `gCBSCredPres` |
| `000069`, `000070` | IBS e CBS monofásicos (padrão) | `gIBSCBSMono` (só na classe preferida) |
| `000073` a `000076` | Monofásico com retenção e retido anteriormente | só na classe preferida |

**Tags por item — grupo IBSCBS.** `[código]`

| Tag | Origem do dado | Condição |
|---|---|---|
| `CST` | CST escriturado (`CJ3_CST`) do IBS estadual; na falta, do IBS municipal; na falta de ambos, da CBS | Sempre que houver IBS ou CBS no item |
| `cClassTrib` | `CJ3_CST` + `CJ3_CCT` concatenados, do mesmo tributo de onde veio o CST | Campo `CJ3_CCT` precisa existir e estar preenchido; senão a tag sai vazia |
| `vBC` | Base de cálculo do IBS estadual (ou municipal, ou CBS) | — |
| `pIBSUF`, `vIBSUF` | Alíquota e valor do tributo `000060` | — |
| `pIBSMun`, `vIBSMun` | Alíquota e valor do tributo `000061` | — |
| `vIBS` | Soma dos dois valores de IBS | — |
| `pCBS`, `vCBS` | Alíquota e valor do tributo `000062` | — |
| `gDif` (`pDif`, `vDif`) | Percentual e valor diferidos escriturados | Valor diferido maior que zero |
| `gRed` (`pRedAliq`, `pAliqEfet`) | Percentual de redução de alíquota escriturado | Redução maior que zero |
| `gTribRegular` (`CSTReg`, `cClassTribReg`, alíquotas e valores) | Tributos `000064` a `000066`, com CST e cClassTrib próprios | Existir ao menos um deles no item |
| `gIBSCredPres`, `gCBSCredPres` | Alíquota e valor dos tributos `000067` e `000068` | Existir o tributo no item |

**Tags por item — grupo IS.** `CSTIS` e `cClassTribIS` (mesma regra de CST e cClassTrib, do tributo `000063`), `vBCIS`, `pIS`, `uTrib` e `qTrib` (unidade e quantidade do item do documento), `vIS`. `[código]`

**Totais.** `ISTot/vIS`; `IBSCBSTot` com `vBCIBSCBS` (soma das bases por item), `gIBS` (`gIBSUF`, `gIBSMun`, `vIBS`), `gCBS` e `gMono`. Os totais são a soma do que foi gerado por item. `[código]`

**Diferenças da classe preferida** (`Sped/TSS Motor Tributário`), que é a que vale na prática: `[código]`

- O grupo `gIBSCBS` só é gerado quando o CST está na lista do parâmetro `MV_CSTGXML` (padrão `000/200/210/220/510/550/830`). Para os demais CST saem apenas `CST` e `cClassTrib`.
- Só considera o tributo se ele tiver **regra de escrituração**; tributo calculado sem regra de escrituração não gera o grupo.
- `cCredPres` vem do **dado adicional `CCREDPRES`** da regra de cálculo do tributo de crédito presumido; `CONDSUSPRE` indica condição suspensiva. Na classe de reserva o código é fixo (`5` para IBS, `3` para CBS).
- O indicador de doação vem do dado adicional `INDDOACAO` do **perfil de operação**.
- Estorno de crédito (`gEstornoCred`) é gerado quando o cClassTrib é `410026` ou `410030`.
- Trata compra governamental (`gTribCompraGov`), monofásico em três modalidades, NFS-e e outros modelos de documento, e não gera `gDevTrib` para os modelos 55 e 65.
- `gRed`: `pAliqEfet` recebe a alíquota efetivamente aplicada; na classe de reserva recebe a alíquota original.

**Indicador de operação.** Em `nfesefaz.prw`, a tag `cIndOp` do cabeçalho é lida do campo escriturado `indicador_operacao` (`CJ3_INDOP`) e só é gerada quando o valor é `010104` ou `010105`. `[código]`

## Valores de domínio

- `MV_CSTGXML`: lista de CST de IBS/CBS que geram o grupo de valores; padrão `000/200/210/220/510/550/830`. `[código]`
- `MV_INDOPER`: lista usada para decidir a tag de tipo de operação em serviços. `[código]`
- cClassTrib tem seis dígitos: os três do CST seguidos dos três do complemento (`CJ3_CCT`). `[código]`

## Relação com a planilha modelo

| Coluna da planilha | Tag do XML | Onde fica no ERP |
|---|---|---|
| CST | `CST`, `CSTIS`, `CSTReg` | Regra de escrituração (`CJ2_CST`) → escriturado em `CJ3_CST` `[código]` |
| cClassTrib | `cClassTrib`, `cClassTribIS`, `cClassTribReg` | Regra de escrituração (`CJ2_CCT`; o valor completo em `CJ2_CSTCCT`) → escriturado como `CJ3_CST` + `CJ3_CCT` `[código]` |
| Indicador de Operação | `cIndOp` | Regra de escrituração (`CJ2_INDOP`) → `CJ3_INDOP` `[código]` |
| Código da Escrituração | (não vai ao XML) | `CJ2_CODIGO`; sem regra de escrituração o tributo não entra no XML (classe preferida) `[código]` |

Consequências para quem preenche a planilha a partir de XML: `[inferência]` — decorrem das regras acima.

- O par CST + cClassTrib do XML é, no ERP, uma propriedade da **regra de escrituração**, não da regra de cálculo. Itens com o mesmo cálculo e cClassTrib diferentes exigem regras de escrituração diferentes.
- Como CST e cClassTrib saem de um único tributo (IBS estadual em primeiro lugar), as regras de IBS estadual, IBS municipal e CBS do mesmo cenário devem usar a mesma regra de escrituração ou regras com CST e cClassTrib iguais. Se divergirem, o XML mostra só o do IBS estadual.
- Os três primeiros dígitos do cClassTrib precisam ser o CST; a tag é montada por concatenação.
- Tributo cadastrado sem o identificador TOTVS correto calcula, mas não aparece no XML.

## Pontos de atenção

- Sem o campo `CJ3_CCT` no dicionário, `cClassTrib` sai vazio e a nota tende a ser rejeitada. `[inferência]` — o código protege a leitura; a rejeição é da SEFAZ.
- A classe de reserva ainda tem trechos comentados (monofásico, transferência de crédito, ZFM) e valores fixos; não deve ser tomada como referência do leiaute atual. `[código]`
- Na classe de reserva, em `gTribRegular`, a alíquota e o valor do IBS municipal regular saem fixos em zero. `[código]`

## A validar

- Data de entrada em vigor usada pela transmissão (variável `dDataRTC` em `nfesefaz.prw`): origem do valor não lida.
- Como `CJ3` é gravada a partir de `CJ2` (motor de cálculo, fora deste recorte); ver [[fisa160j]].
- Conteúdo completo dos grupos de monofásico, ZFM, ajuste de competência e NFS-e na classe preferida: apenas localizados.
- Tabela de códigos válidos de CST e cClassTrib: cadastros `CJ0`/`CJ1` e `CKB`, tratados em [[fisa160i]] e nas notas de cadastros.
- NFC-e, CT-e, NFCom e NFS-e: outros fontes de transmissão usam a mesma classe preferida com outro modelo; não lidos.

## Fontes

- `Livros Fiscais/Configurador de Tributos/Integracoes/tss/backoffice.fiscal.integration.xml.nfe.isibscbs.tlpp` — definições de ID (linhas ~4–14), `getXmlIS` (linha ~101), `getXmlIBSCBS` (linha ~149), `getXmlgIBSCBS` (linha ~261), `getXmlgDif` (linha ~315), `getXmlgRed` (linha ~349), `getXmlgTribRegular` (linha ~423), `getXmlgIBSCredPres` (linha ~488), `getXmlgCBSCredPres` (linha ~508), `setDocumentItemId` (linha ~603), `setDocumentItemTaxes` (linha ~660), `getXmlTotalIbsCbs` (linha ~758).
- `Sped/TSS Motor Tributário/backoffice.fiscal.tss.xml.tlpp` — `getXmlIS` (linha ~145), `getXmlIBSCBS` (linha ~232), `getXmlgIBSCBS` (linha ~532), `getXmlgRed` (linha ~698), `getXmlgIBSCredPres` (linha ~902), `setIbsCBSbyCST` (linha ~1420), `getXmlgEstornoCred` (linha ~1590), `getXmlgIBSCBSCredPres` (linha ~1642) — consultado por ser a classe efetivamente priorizada.
- `Rdmake Padrao/expedicao/sped nf-e/nfesefaz.prw` — `XmlNfeSef` (linha ~7099), `NfeIde` (linha ~7636), `NfeItem` (linha ~9684), `NfeTotal` (linha ~10062), `GetIndOper` (linha ~14616).
- `Livros Fiscais/backoffice.fiscal.taxconfiguratorintegration.tciclass.tlpp` — `TCIProcessing:setBookDetail` (linha ~926), `TCIWritten:setIdData` (linhas ~1952 e ~2193), leitura da regra de escrituração (linha ~2392).

# Esquema dos arquivos do extrator

`motor/extrair.py` lê um lote de XMLs fiscais (ZIP ou pasta) e grava quatro arquivos na pasta de saída. `motor/localizar.py` volta de uma referência ao item no lote.

```
python3 -I motor/extrair.py <zip-ou-pasta> <cnpj-filial> <pasta-saida>
python3 -I motor/localizar.py <zip-ou-pasta> "Z0252 / 2" [--inventario <inventario.json>] [--xml]
```

Os arquivos gerados contêm dado de cliente (chaves, CNPJ, descrições). Ficam na pasta de execução do cliente, fora do controle de versão.

## Convenções

- **Valor do XML é texto.** Todo valor lido de uma tag fica como veio: zeros à esquerda, casas decimais, espaços. Nada é convertido para número.
- **Tag ausente é chave ausente.** O extrator nunca grava zero, vazio ou `null` no lugar de uma tag que não existe. Tag presente e vazia vira `""`.
- **Nomes.** Chaves com o nome da tag (`CFOP`, `pICMS`, `dhEmi`) vêm do XML. Chaves em minúsculas com sublinhado (`uf_origem`, `percurso_divergente`) são calculadas pelo extrator. Exceções calculadas que usam nome de tag: `nDup` e `tPag` (ver abaixo).
- **Determinismo.** A mesma entrada gera arquivos idênticos byte a byte: UTF-8, fim de linha `\n`, chaves em ordem alfabética, linhas na ordem do lote. Não há data de execução nem caminho absoluto nos arquivos.
- **Referência.** `Znnnn` é a posição da entrada no diretório do ZIP, contada a partir de 1 e incluindo pastas e arquivos auxiliares (quatro dígitos no mínimo). A referência do item é `Znnnn / nItem`. Recompactar o ZIP muda as posições. Quando a origem é uma pasta não há `Z`: a referência é o caminho relativo com `/`, e os arquivos são lidos em ordem alfabética de caminho.

## Critérios de leitura

Entra em `itens.jsonl` o `nfeProc` de modelo 55 ou 65 com `tpAmb` 1 no documento e no protocolo, `cStat` 100 ou 150 no protocolo e `chNFe` do protocolo igual à chave do `infNFe`. O extrator não consulta a SEFAZ, não confere assinatura e não valida o esquema.

| Tratamento | Quando |
| --- | --- |
| `INCLUIDO` | Documento aceito, primeira ocorrência da chave. |
| `REPETIDO` | Mesma chave e mesmo conteúdo de `infNFe` de uma entrada anterior. Fica a primeira. |
| `DIVERGENTE` | Mesma chave de uma entrada anterior, com `infNFe` diferente. Fica fora dos itens; a primeira ocorrência recebe o alerta `CHAVE_COM_CONTEUDO_DIVERGENTE`. |
| `CANCELADO` | Protocolo com `cStat` 101, 151 ou 155, ou evento de cancelamento registrado para a chave em qualquer arquivo do lote. |
| `EVENTO` | Arquivo de evento de NF-e (`procEventoNFe`, `evento`, `envEvento`, `retEvento`, `retEnvEvento`). |
| `REJEITADO` | XML que não atende aos critérios: homologação, outro `cStat`, chave diferente, modelo fora do escopo, sem protocolo, malformado, com DTD ou raiz não reconhecida. O motivo diz qual. |
| `CTE` | Documento no namespace do CT-e. Vai para `cte.jsonl`. |
| `VAZIO` | Arquivo `.xml` com zero bytes. |
| `AUXILIAR` | Arquivo sem extensão `.xml`. Não entra na soma de XMLs. |
| `PASTA` | Entrada de diretório do ZIP. Não entra na soma de XMLs. |

Evento de cancelamento reconhecido: `tpEvento` 110111 ou 110112 com retorno `cStat` 135, 136 ou 155. Evento sem retorno registrado não cancela; gera o alerta `EVENTO_CANCELAMENTO_SEM_REGISTRO`.

Alertas (lista `alertas` da entrada no inventário, só em documentos incluídos):

| Alerta | Significado |
| --- | --- |
| `NOME_SUGERE_CANCELAMENTO` | O nome do arquivo contém `canc`, mas o conteúdo é um documento autorizado e o lote não traz o evento. Confirmar a situação fora do lote. |
| `CHAVE_COM_CONTEUDO_DIVERGENTE` | Outra entrada tem a mesma chave com conteúdo diferente. |
| `EVENTO_CANCELAMENTO_SEM_REGISTRO` | Há evento de cancelamento para a chave, sem retorno de registro. |
| `REVISAR_SENTIDO` | O sentido não pôde ser definido com segurança (ver `revisar` no item). |

## Visão da filial

O CNPJ da filial é comparado com a identificação do emitente e do destinatário.

| Situação | `sentido` | `grupo` |
| --- | --- | --- |
| Filial emitiu, `tpNF` 0 | `ENTRADA` | `PROPRIA_ENTRADA` (modelo 55) ou `NFCE_ENTRADA` (65) |
| Filial emitiu, `tpNF` 1 | `SAIDA` | `PROPRIA_SAIDA` (55) ou `NFCE_SAIDA` (65) |
| Outro CNPJ emitiu para a filial | `ENTRADA` | `TERCEIROS` (55) ou `NFCE_TERCEIROS` (65) |
| Filial não é emitente nem destinatária | `REVISAR` | `TERCEIROS` ou `NFCE_TERCEIROS` |

Quando a filial está nos dois polos vale o `tpNF`, e o item recebe `filial_nos_dois_polos: true`. Nota de terceiro destinada à filial com `tpNF` diferente de 1 continua `ENTRADA`, mas recebe `revisar`.

Percurso: `uf_origem` é a UF de `enderEmit` e `uf_destino` a de `enderDest`. Na entrada de emissão própria o percurso é invertido. UF que não está no XML não vira chave (por exemplo NFC-e sem destinatário). `percurso_divergente` é `true` quando `uf_entrega` difere de `uf_destino` ou `uf_retirada` difere de `uf_origem`; só compara quando as duas UFs existem.

## inventario.json

Objeto com `origem` (`tipo` zip ou pasta, `nome` do arquivo ou da pasta, `entradas`), `cnpj_filial` e `entradas`, uma por posição do lote:

| Campo | Conteúdo |
| --- | --- |
| `posicao` | Posição a partir de 1 (inteiro). |
| `ref` | `Znnnn` no ZIP; caminho relativo na pasta. |
| `nome` | Caminho da entrada dentro do lote. |
| `tamanho` | Bytes descompactados (inteiro). |
| `tratamento`, `motivo` | Ver a tabela de tratamentos. |
| `sha256` | Hash do arquivo. Só em XML com conteúdo. |
| `chave` | Chave do documento, quando pôde ser lida (NF-e, NFC-e e CT-e). |
| `primeira_ocorrencia` | `ref` da entrada mantida. Só em `REPETIDO` e `DIVERGENTE`. |
| `modelo`, `grupo`, `sentido`, `itens` | Só em `INCLUIDO`. `itens` é a quantidade de `det`. |
| `alertas` | Lista ordenada. Só quando há alerta. |

## itens.jsonl

Uma linha JSON por item (`det`) de documento incluído, na ordem do lote e do XML.

Identificação e documento:

| Campo | Origem |
| --- | --- |
| `ref` | `Znnnn / nItem` (ou caminho relativo ` / nItem`). |
| `arquivo` | Caminho da entrada no lote. |
| `chave` | `infNFe/@Id` sem o prefixo `NFe`. |
| `mod`, `serie`, `nNF`, `dhEmi`, `tpNF`, `finNFe`, `natOp`, `idDest`, `indFinal`, `indPres` | `ide`. |
| `data` | Os dez primeiros caracteres de `dhEmi` (AAAA-MM-DD), no fuso informado na nota. |
| `grupo`, `sentido`, `uf_origem`, `uf_destino`, `percurso_divergente`, `filial_nos_dois_polos`, `revisar` | Visão da filial. Os dois últimos só aparecem quando se aplicam; `revisar` traz o motivo. |
| `uf_entrega`, `uf_retirada` | `entrega/UF` e `retirada/UF`. |
| `cita_suspensao_icms` | `true` quando `infAdic/infCpl` ou `infAdic/infAdFisco` cita suspensão e ICMS na mesma frase; ausente nos demais. O texto não é copiado, porque pode ter dado pessoal. |
| `nDup` | Quantidade de `cobr/dup` do documento (inteiro; 0 sem o grupo). |
| `tPag` | Lista ordenada e sem repetição dos códigos `pag/detPag/tPag` (lista vazia sem o grupo). |

Partes:

| Campo | Origem |
| --- | --- |
| `emit` | Objeto com `CNPJ` ou `CPF`, `UF` (`enderEmit/UF`), `CRT` e `IE`. |
| `dest` | Objeto com `CNPJ`, `CPF` ou `idEstrangeiro`, `UF` (`enderDest/UF`), `indIEDest` e `IE`. Ausente quando o XML não tem `dest`. `idEstrangeiro` só existe quando a tag existe. |

Produto: `nItem` (`det/@nItem`), `cProd`, `xProd`, `NCM`, `CEST`, `EXTIPI`, `CFOP`, `cBenef`, `uCom`, `qCom`, `vUnCom`, `uTrib`, `qTrib`, `vUnTrib`, `vProd`, `vFrete`, `vSeg`, `vDesc`, `vOutro`, `indTot` (de `prod`), `vItem` (de `det`) e `vTotTrib` (de `imposto`).

Tributos: cada grupo de `det/imposto` é um objeto com todas as tags como vieram, mais `grupo`.

| Chave | `grupo` | Observação |
| --- | --- | --- |
| `ICMS` | `ICMS00`, `ICMS60`, `ICMSSN102`, `ICMSST`… | Traz `orig` e `CST` ou `CSOSN`, conforme o regime. |
| `ICMSUFDest` | `ICMSUFDest` | DIFAL e FCP da UF de destino. |
| `IPI` | `IPITrib` ou `IPINT` | Inclui as tags diretas do IPI (`cEnq`, `CNPJProd`, `cSelo`, `qSelo`). |
| `II` | `II` | |
| `PIS`, `COFINS` | `PISAliq`, `PISQtde`, `PISNT`, `PISOutr` e equivalentes | |
| `PISST`, `COFINSST` | o próprio nome | |
| `ISSQN` | `ISSQN` | |
| `IBSCBS` | `gIBSCBS`, `gIBSCBSMono`, `gTransfCred`, `gAjusteCompet`, ou `IBSCBS` quando só há `CST` e `cClassTrib` | Reforma tributária. |
| `IS` | `IS` | Imposto seletivo. |

Regras do objeto de tributo:

- `grupo` é o nome do subgrupo que o emitente escolheu; as tags desse subgrupo ficam no primeiro nível (`CST`, `vBC`, `pICMS`). Tributo sem subgrupo usa o próprio nome.
- Qualquer outro grupo aninhado é achatado com o caminho separado por ponto, sem perder tag: `gIBSUF.pIBSUF`, `gIBSUF.gRed.pRedAliq`, `gCBS.gDif.pDif`, `gTribRegular.CSTReg`.
- Tag repetida no mesmo caminho recebe sufixo `#2`, `#3`.
- A situação da alíquota de ICMS depende da presença da tag: `pICMS` ausente não é `pICMS` igual a zero.

Outros: `outros_tributos` (objeto por nome, para grupo de `imposto` que não está na lista acima) e `impostoDevol` (achatado, por exemplo `pDevol` e `IPI.vIPIDevol`). Só aparecem quando existem no XML.

## resumo.json

Contagens do lote. Onde aparece `{documentos, itens}`, `documentos` conta chaves distintas.

| Campo | Conteúdo |
| --- | --- |
| `origem`, `cnpj_filial` | Como no inventário. |
| `arquivos` | `entradas`, `xml` (arquivos com extensão `.xml`), `por_tratamento`, `xml_por_tratamento` e `alertas`. |
| `total` | Documentos e itens incluídos. |
| `por_grupo`, `por_sentido`, `por_modelo`, `por_mes`, `por_finNFe`, `por_crt_emitente` | `{documentos, itens}` por valor. `por_mes` usa `data` (AAAA-MM). |
| `periodo` | `inicio` e `fim`, pela `data` de emissão. |
| `filial_nos_dois_polos` | `{documentos, itens}` e `por_sentido`. |
| `percurso_divergente` | `{documentos, itens}` com entrega ou retirada fora do percurso. |
| `revisar` | `{documentos, itens}` por motivo de revisão do sentido. |
| `pICMS` | Itens com `pICMS` `positivo`, `zero` (tag presente com valor zero) e `ausente` (sem a tag). `invalido` só aparece se houver texto não numérico. |
| `csosn_por_sentido` | `{documentos, itens}` com `CSOSN` no ICMS. |
| `tributos` | Por tributo: `documentos`, `itens`, `por_grupo` e, quando a tag existe, `por_CST`, `por_CSOSN`, `por_cClassTrib`, `por_CSTIS`, `por_cClassTribIS`. |
| `cfop` | Lista ordenada de `{CFOP, grupo, sentido, uf_origem, uf_destino, documentos, itens}`. UF ausente fica `null`. |
| `cte` | `documentos`: quantidade de linhas de `cte.jsonl`. |

## cte.jsonl

Uma linha por CT-e, sem filtro de situação (o `cStat` do protocolo vai junto). Leitura simples, para análise de transporte em separado.

| Campo | Origem |
| --- | --- |
| `ref`, `arquivo`, `chave` | Como nos itens; a chave vem de `infCte/@Id`. |
| `CFOP`, `natOp`, `mod`, `serie`, `nCT`, `dhEmi`, `tpAmb`, `tpCTe`, `tpServ`, `modal`, `UFIni`, `UFFim` | `ide`. |
| `data` | Dez primeiros caracteres de `dhEmi`. |
| `emit`, `rem`, `exped`, `receb`, `dest` | Objetos com `CNPJ` ou `CPF`, `UF` e `IE` (e `CRT` no emitente). Só as partes presentes. |
| `toma`, `tomador_papel`, `tomador`, `tomador_e_filial` | Código do tomador (`toma3/toma` ou `toma4`), o papel (`rem`, `exped`, `receb`, `dest` ou `outro`), os dados da parte e se é a filial. |
| `vTPrest`, `vRec` | `vPrest`. |
| `ICMS`, `IBSCBS` | Objetos de tributo, com as mesmas regras dos itens (`grupo` `ICMS00`, `ICMS60`, `ICMSOutraUF`, `gIBSCBS`…). |
| demais grupos e tags de `imp` | Com o nome que têm no XML (`ICMSUFFim`, `vTotTrib`, `vTotDFe`). |
| `cStat` | Situação no protocolo. |

## localizar.py

Imprime um JSON com `ref`, `posicao`, `arquivo`, `tamanho` e `item` (a linha do item). Sem o número do item, devolve `documento` e a quantidade de `itens`; para CT-e, devolve `cte`.

- Com `--inventario`, confere nome, tamanho e `sha256` da entrada contra o inventário, acrescenta `inventario` (tratamento, motivo, alertas) e calcula a visão da filial: o `item` sai igual à linha de `itens.jsonl`.
- Sem `--inventario`, o `item` traz só o que está no XML, sem `grupo`, `sentido` e percurso.
- Com `--xml`, imprime o trecho `<det>` (sem namespace) em vez do JSON.
- Códigos de saída: 0 achou; 1 não achou; 2 uso incorreto; 3 o inventário não corresponde ao lote.

## Limites conhecidos

- A situação do documento é a dos arquivos do lote. Cancelamento ou carta de correção que não veio no lote não é visto.
- Só são reconhecidos eventos de cancelamento no leiaute de evento (não o `procCancNFe` antigo, que fica `REJEITADO` com a raiz no motivo).
- O nome de entrada do ZIP gravado sem o indicador de UTF-8 é decodificado como CP437, padrão do formato.
- CFOP, `cProd` e classificações de notas de terceiros são do emitente, não da filial.

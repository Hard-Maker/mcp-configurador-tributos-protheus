---
titulo: Listas de domínio da planilha modelo
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Planilha: docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx, lida com motor/planilha.py (layout.json e listas.json)"
tags: [planilha-modelo, listas, dominio]
---

# Listas de domínio da planilha modelo

A aba Listas reúne 24 tabelas do Excel, uma por lista, todas com o cabeçalho na linha 1. As validações de dados das abas Jornada Unificada e Regras por NCM apontam para elas com `INDIRECT("tabela[cabeçalho]")`, de modo que o nome da tabela e o texto do cabeçalho fazem parte do contrato: renomear qualquer um dos dois quebra a validação.

Os valores abaixo são os do modelo em branco, na ordem em que aparecem. A comparação com a lista deve ser exata, inclusive espaços e acentos.

## Resumo

| Tabela | Intervalo | Cabeçalho | Itens | Usada em | Natureza |
| --- | --- | --- | ---: | --- | --- |
| `tbListaBaseCalculo` | A1:A4 | `Base de Cálculo` | 3 | Jornada I (apoio, sem validação) | cadastro do projeto |
| `tbListaIncidencia` | C1:C9 | `Incidencia (Escrituração)` | 8 | Jornada AG, Jornada AO | opções fixas |
| `tbListaTotalNota` | E1:E10 | `Total da Nota (Escrituração)` | 9 | Jornada AH | opções fixas |
| `tbListaIncParcRed` | G1:G3 | `Incidencia Parcela Reduzida (Escrituração)` | 2 | Jornada AJ, Jornada AP | opções fixas |
| `tbListaRegraApuracao` | I1:I3 | `Regra de Apuração (Regra Tributária` | 2 | Jornada AF | cadastro do projeto |
| `tbListaFatoGerador` | L1:L3 | `Fato Gerador (Regra Financeira)` | 2 | Jornada O | opções fixas |
| `tbListaAplicaCarteira` | N1:N3 | `Aplica-se a Carteira (Regra Financeira)` | 2 | Jornada P | opções fixas |
| `tbListaValorTitulo` | P1:P4 | `Vlr. Titulo (Regra Financeira)` | 3 | Jornada Q | opções fixas |
| `tbListaParcelamento` | R1:R3 | `Parcelamento (Regra Financeira)` | 2 | Jornada R | opções fixas |
| `tbListaTipoMovimento` | T1:T3 | `Tp. Movto. (Regra de Titulo` | 2 | Jornada U | opções fixas |
| `tbListaParticipanteTitulo` | V1:V3 | `Participante (Regra de Titulo` | 2 | Jornada V | opções fixas |
| `tbListaCarteiraTitulo` | X1:X3 | `Carteira (Regra de Titulo` | 2 | Jornada X | opções fixas |
| `tbListaCumulatividade` | Z1:Z4 | `Cumulatividade (Regra de Retenção)` | 3 | Jornada AB | opções fixas |
| `tbListaPeriodoCum` | AB1:AB5 | `Periodo Cum. (Regra de Retenção)` | 4 | Jornada AD | opções fixas |
| `tbListaStatus` | AD1:AD6 | `STATUS` | 5 | Jornada D, Regras por NCM B | opções fixas |
| `tbListaTributo` | AF1:AF78 | `TRIBUTO` | 77 | Jornada H, Regras por NCM E | opções fixas |
| `tbListaIndicador` | AH1:AH27 | `INDOP` | 26 | Jornada AQ | opções fixas |
| `tbListaPerfilOperacao` | AJ1:AJ9 | `PERFIL DE OPERAÇÃO` | 8 | Jornada AT (apoio, sem validação) | cadastro do projeto |
| `tbListaOrigemDestino` | AL1:AL5 | `PERFIL DE ORIGEM E DESTINO` | 4 | Jornada AR | cadastro do projeto |
| `tbListaRegraAliquota` | AN1:AN14 | `REGRA DE ALIQUOTA` | 13 | Jornada K (apoio, sem validação) | cadastro do projeto |
| `tbListaPerfilProduto` | AP1:AP2 | `PERFIL DE PRODUTO` | 1 | Jornada AU (apoio, sem validação) | cadastro do projeto |
| `tbListaPerfilParticipante` | AR1:AR5 | `PERFIL DE PARTICIPANTE` | 4 | Jornada AS | cadastro do projeto |
| `tbListaEntradaSaida` | AT1:AT3 | `E/S` | 2 | Jornada E, Regras por NCM A | opções fixas |
| `tbListaRegraEscrituracao` | AV1:AW12 | `REGRA DE ESCRITURAÇÃO / OBSERVAÇÕES` | 11 | Jornada AE | cadastro do projeto |

**Natureza** é classificação deste projeto `[inferência]`, feita pela forma dos itens: "opções fixas" são itens numerados que parecem reproduzir opções de campo do ERP; "cadastro do projeto" são itens com código de cadastro (base, alíquota, perfil, regra de escrituração ou de apuração), que mudam a cada implantação e no modelo servem de exemplo.

## tbListaBaseCalculo

Intervalo A1:A4; cabeçalho `Base de Cálculo`; usada em: Jornada I (apoio, sem validação).

1. `BC0001 \| (MERCADORIA + FRETE + SEGURO + DESPESAS ) - ( DESCONTO )`
2. `BC0002 \| (MERCADORIA + FRETE + SEGURO + DESPESAS ) - ( DESCONTO ) - (ICMS)`
3. `BC0003 \| (ZERO)`

## tbListaIncidencia

Intervalo C1:C9; cabeçalho `Incidencia (Escrituração)`; usada em: Jornada AG, Jornada AO.

1. `1-Tributado`
2. `2-Isento`
3. `3-Outros`
4. `4-Tributado e Isento`
5. `5-Tributado e Outros`
6. `6-Isento e Outros`
7. `7-Trib, Isento e Outros`
8. `8-Integração`

## tbListaTotalNota

Intervalo E1:E10; cabeçalho `Total da Nota (Escrituração)`; usada em: Jornada AH.

1. `1-Sem Ação`
2. `2-Subtrai Total NF`
3. `3-Subtrai NF e Duplicata`
4. `4-Subtrai Duplicata`
5. `5-Soma Total NF`
6. `6-Soma NF e Duplicata`
7. `7-Soma Duplicata`
8. `8-Gross Up Duplicata`
9. `9 - Soma no total e não soma nas despesas acessórias`

## tbListaIncParcRed

Intervalo G1:G3; cabeçalho `Incidencia Parcela Reduzida (Escrituração)`; usada em: Jornada AJ, Jornada AP.

1. `1-Isento`
2. `2-Outros`

## tbListaRegraApuracao

Intervalo I1:I3; cabeçalho `Regra de Apuração (Regra Tributária`; usada em: Jornada AF.

1. `000001 - Tributo Não Cumulativo`
2. `000002 - Tributo Cumulativo`

## tbListaFatoGerador

Intervalo L1:L3; cabeçalho `Fato Gerador (Regra Financeira)`; usada em: Jornada O.

1. `1 - Comp/Emissão`
2. `2 - CAIXA/PAGTO`

## tbListaAplicaCarteira

Intervalo N1:N3; cabeçalho `Aplica-se a Carteira (Regra Financeira)`; usada em: Jornada P.

1. `1 - Pagar`
2. `2 - Receber`

## tbListaValorTitulo

Intervalo P1:P4; cabeçalho `Vlr. Titulo (Regra Financeira)`; usada em: Jornada Q.

1. `1-Subtrair`
2. `2-Somar`
3. `3-Sem Ação`

## tbListaParcelamento

Intervalo R1:R3; cabeçalho `Parcelamento (Regra Financeira)`; usada em: Jornada R.

1. `1-Retém na primeira parcela ou baixa`
2. `2-Retém Parcela/Parcela ou a cada baixa`

## tbListaTipoMovimento

Intervalo T1:T3; cabeçalho `Tp. Movto. (Regra de Titulo`; usada em: Jornada U.

1. `1-Abatimento`
2. `2-Impostos`

## tbListaParticipanteTitulo

Intervalo V1:V3; cabeçalho `Participante (Regra de Titulo`; usada em: Jornada V.

1. `1- Fornecedor`
2. `2- Cliente`

## tbListaCarteiraTitulo

Intervalo X1:X3; cabeçalho `Carteira (Regra de Titulo`; usada em: Jornada X.

1. `1- Pagar`
2. `2- Receber`

## tbListaCumulatividade

Intervalo Z1:Z4; cabeçalho `Cumulatividade (Regra de Retenção)`; usada em: Jornada AB.

1. `1-Não Acumula`
2. `2-Acumula Valores de Base`
3. `3-Acumula por valor de impostos`

## tbListaPeriodoCum

Intervalo AB1:AB5; cabeçalho `Periodo Cum. (Regra de Retenção)`; usada em: Jornada AD.

1. `1-Diária`
2. `2-Semanal`
3. `3-Decendial`
4. `4-Mensal`

## tbListaStatus

Intervalo AD1:AD6; cabeçalho `STATUS`; usada em: Jornada D, Regras por NCM B.

1. `Regra Aprovada Fiscalmente`
2. `Aguardando Correção Técnica ` (termina com espaço)
3. `Aguardando Validação Fiscal`
4. `Regra Criada, Pendente Validação`
5. `Bloqueados, Pendente Totvs`

## tbListaTributo

Intervalo AF1:AF78; cabeçalho `TRIBUTO`; usada em: Jornada H, Regras por NCM E.

`AFRMM`, `ANTEC`, `CBSCRP`, `CBSFED`, `CBSMON`, `CBSMRA`, `CBSMRT`, `CBSREG`, `CIDE`, `CMP`, `COF`, `COFMAJ`, `COFRET`, `COFST`, `CPPROD`, `CPRB`, `CRDOUT`, `CRDPCT`, `CRDPRE`, `CRPRST`, `CSL`, `DED`, `DIFAL`, `DZFCOF`, `DZFPIS`, `ESTICM`, `FABOV`, `FACS`, `FAMAD`, `FASEMT`, `FCPCMP`, `FCPST`, `FECPIC`, `FEEF`, `FETHAB`, `FRTAUT`, `FRTEMB`, `FUMIPQ`, `FUNDER`, `FUNDES`, `FUNRUR`, `FUNTTE`, `FUST`, `IBSCRP`, `IBSERG`, `IBSEST`, `IBSMON`, `IBSMRA`, `IBSMRG`, `IBSMRT`, `IBSMUN`, `ICMDES`, `ICMS`, `ICMSST`, `ICMS SIMP.NAC`, `II`, `IMAMT`, `INSS`, `INSSPT`, `IPI`, `IRF`, `ISFED`, `ISS`, `ISSBI`, `PIS`, `PISMAJ`, `PISRET`, `PISST`, `PROTEG`, `RENDME`, `SECP15`, `SECP20`, `SECP25`, `SENAR`, `SEST`, `STMONO`, `TPDP`

## tbListaIndicador

Intervalo AH1:AH27; cabeçalho `INDOP`; usada em: Jornada AQ.

1. `20101 - Localidade do imovel (1)`
2. `20201 - Localidade do imovel (1)`
3. `20301 - Localidade do imovel (1)`
4. `30101 - Estabelecimento do fornecedor`
5. `30102 - Endereco do adquirente`
6. `30103 - Endereco do destinatario`
7. `30104 - Endereco diverso do fornecedor, adquirente ou destinatario`
8. `40101 - Local do Evento`
9. `50101 - Estabelecimento do fornecedor`
10. `50102 - Endereco do adquirente`
11. `50103 - Endereco do destinatario`
12. `50104 - Endereco diverso do fornecedor, adquirente ou destinatario`
13. `50201 - Local da prestacao`
14. `60101 - Local de inicio do transporte`
15. `70101 - Endereco fornecido para entrega`
16. `70102 - Local da retirada`
17. `80101 - Local da prestacao, correspondente a extensao da via explorada e proporcional ao territorio dos entes tributantes`
18. `100101 - Local do domicilio principal do adquirente (3)`
19. `100102 - Local do domicilio do destinatario, nos casos de adquirente residente ou domiciliado no exterior (5)(6)`
20. `100201 - Local do domicilio principal do destinatario (6)`
21. `100301 - Local do domicilio principal do adquirente (3)`
22. `100302 - Local do domicilio do destinatario, nos casos de adquirente residente ou domiciliado no exterior (5)(6)`
23. `100401 - Local do domicilio principal do destinatario (6)`
24. `100501 - Local do domicilio principal do adquirente (3)`
25. `100502 - Local do domicilio do destinatario, nos casos de adquirente residente ou domiciliado no exterior (5)(6)`
26. `100601 - Local do domicilio principal do destinatario (6)`

## tbListaPerfilOperacao

Intervalo AJ1:AJ9; cabeçalho `PERFIL DE OPERAÇÃO`; usada em: Jornada AT (apoio, sem validação).

1. `5102` (número)
2. `6102` (número)
3. `5910` (número)
4. `1556` (número)
5. `1353` (número)
6. `2353` (número)
7. `1352` (número)
8. `2352` (número)

## tbListaOrigemDestino

Intervalo AL1:AL5; cabeçalho `PERFIL DE ORIGEM E DESTINO`; usada em: Jornada AR.

1. `000001 - ORIGEM SP \| DESTINO SP`
2. `000002 - ORIGEM TODAS UFS \| DESTINO TODAS UFS`
3. `000003 - ORIGEM SP \| DESTINO TODAS UFS (EXCETO SP)`
4. `000004 - ORIGEM TODAS UFS (EXCETO SP) \| DESTINO SP`

## tbListaRegraAliquota

Intervalo AN1:AN14; cabeçalho `REGRA DE ALIQUOTA`; usada em: Jornada K (apoio, sem validação).

1. `ALQ001 - REGRA NCM`
2. `ALQ002 - 1,65%`
3. `ALQ003 - 7,60%`
4. `ALQ004 - 0,65%`
5. `ALQ005 - 3%`
6. `ALQ006 - Alíquota ISS por municipio`
7. `ALQ007 - Alíquota Zero`
8. `ALQ008 - 1,00%`
9. `ALQ009 - 7%`
10. `ALQ010 - 11,00%`
11. `ALQ011 - 1,50%`
12. `ALQ012 - 12%`
13. `ALQ013 - 7%`

## tbListaPerfilProduto

Intervalo AP1:AP2; cabeçalho `PERFIL DE PRODUTO`; usada em: Jornada AU (apoio, sem validação).

1. `ALL - Todos os produtos`

## tbListaPerfilParticipante

Intervalo AR1:AR5; cabeçalho `PERFIL DE PARTICIPANTE`; usada em: Jornada AS.

1. `ALL - Todos os participantes`
2. `FORX01 - Fornecedores exterior`
3. `TODOS (exceto simples nacional)`
4. `TODOS (exceto simples nacional)`

## tbListaEntradaSaida

Intervalo AT1:AT3; cabeçalho `E/S`; usada em: Jornada E, Regras por NCM A.

1. `ENTRADA`
2. `SAÍDA`

## tbListaRegraEscrituracao

Intervalo AV1:AW12; cabeçalho `REGRA DE ESCRITURAÇÃO / OBSERVAÇÕES`; usada em: Jornada AE.

| `REGRA DE ESCRITURAÇÃO` | `OBSERVAÇÕES` |
| --- | --- |
| `IC1021 - ICMS \|CSOSN 102` | — |
| `IC4001 - ICMS \|CSOSN 400` | — |
| `PI4901 - PIS \| CST 49` | — |
| `CF4901 - COFINS \| CST 49` | — |
| `CF0101 - COFINS \| CST 01` | — |
| `IP4901 - IPI \| CST 49` | — |
| `PI7001 - PIS \| CST 70` | — |
| `CF7001 - COFINS \| CST 70` | — |
| `IC0001 - ICMS \| CST 00` | — |
| `PI5001 - PIS \| CST 50` | — |
| `CF5001 - COFINS \| CST 50` | — |

## Pontos de atenção

- `tbListaStatus`: o segundo item termina com espaço. Quem compara ou grava precisa manter o espaço.
- `tbListaTributo`: há um item com espaço no meio (`ICMS SIMP.NAC`). ICMS de substituição é `ICMSST`, sem espaço.
- `tbListaTotalNota`: nove itens, embora o cabeçalho da coluna AH da Jornada fale em opções de 1 a 8.
- `tbListaPerfilOperacao`: os itens são números (CFOPs), não textos.
- `tbListaPerfilParticipante`: o mesmo texto aparece duas vezes.
- `tbListaRegraAliquota`: dois códigos diferentes têm a mesma descrição de percentual.
- `tbListaRegraApuracao`, `tbListaTipoMovimento`, `tbListaParticipanteTitulo` e `tbListaCarteiraTitulo`: o cabeçalho tem parêntese aberto sem fechar; as validações usam esse texto exato.
- A grafia do separador dos itens numerados varia de lista para lista (`1-`, `1- ` e `1 - `). Não normalizar: gravar o item como está em cada lista.
- `tbListaRegraEscrituracao` é a única tabela com duas colunas; a segunda (`OBSERVAÇÕES`) está vazia no modelo.
- Dentro da própria aba Listas há duas validações de dados sobre células das listas `tbListaRegraAliquota` (AN9 e AN11:AN14) e `tbListaRegraEscrituracao` (AV11:AV12), cada uma apontando para a própria tabela. Parecem sobra de cópia `[inferência]`.
- `tbListaBaseCalculo`, `tbListaRegraAliquota`, `tbListaPerfilOperacao` e `tbListaPerfilProduto` não estão ligadas a nenhuma validação da Jornada no modelo.

## A validar

- Quais listas reproduzem opções fixas de campo do ERP e quais são cadastro do projeto. Conferir cada uma com a rotina correspondente do Configurador de Tributos.
- Se os itens das listas de cadastro do projeto (bases, alíquotas, perfis, regras de escrituração) devem ser substituídos a cada cliente antes do preenchimento.
- Se a lista de tributos acompanha o cadastro de tributos da release 12.1.2510 (códigos da reforma tributária incluídos).
- Se o item repetido de `tbListaPerfilParticipante` e a descrição repetida de `tbListaRegraAliquota` são erro do modelo.

## Fontes

- Planilha: docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx, lida com motor/planilha.py (layout.json e listas.json).

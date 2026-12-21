---
titulo: Levantamento de regras por NCM
tipo: metodo
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-21
fontes:
  - "Regra da equipe, complemento do prompt do analista fiscal, passada pelo Sergio em 21/12/2026"
  - "Implementação: motor/gerar.py; especificação: motor/ESPECIFICACAO-GERAR.md, seção 3"
tags: [metodo, ncm, regras-por-ncm, icms-st, fcp, difal]
---

# Levantamento de regras por NCM

## Resumo

Como a aba Regras por NCM é levantada a partir dos XMLs: quais tributos entram, o que vai em cada coluna, quando abrir uma linha nova e como sinalizar o que o XML não confirma. A regra vale só para esta aba. O mapeamento tributário geral (a Jornada Unificada e o mapa por cenário) segue as outras notas do método.

## A regra da equipe

Texto em uso pela equipe como complemento do [[prompt-analista-fiscal]]:

```text
Levantamento de regras por NCM
Esta seção aplica-se exclusivamente às regras fiscais específicas condicionadas a aba de REGRAS POR NCM. Ela não altera o mapeamento tributário geral dos XMLs.
Para essa aba de REGRAS POR NCM, busque nos XMLS os tributos e particularidades relacionadas somente a: ICMS próprio; IPI; ICMS-ST; MVA; FCP; FCP-ST; DIFAL; Imposto de Importação.
Entregar o resultado utilizando exatamente estas colunas:
TIPO_MOV SITUAÇÃO N.C.M DESCRIÇÃO TRIBUTO ALIQUOTA MVA PAUTA MAJORACAO UF_ORIGEM UF_DESTINO ORIG_PROD
Preencher da seguinte forma:
TIPO_MOV: tipo da movimentação, como ENTRADA, SAÍDA
SITUAÇÃO: Regra Criada, Pendente Validação
N.C.M: NCM do produto com oito dígitos;
DESCRIÇÃO: desc xml;
TRIBUTO: tratamento identificado, como ICMS-ST, FCP, FCP-ST, DIFAL etc..
ALIQUOTA: alíquota aplicável ao tributo;
MVA: percentual de MVA original ou ajustada utilizado no cálculo do ICMS-ST. Deixar em branco quando não se aplicar;
PAUTA: valor da pauta fiscal ou preço fixado utilizado como base de cálculo. Deixar em branco quando não houver pauta fiscal;
MAJORACAO: percentual de majoração aplicado à pauta, base de cálculo, MVA ou alíquota, conforme a regra fiscal. Deixar em branco quando não se aplicar;
UF_ORIGEM: UF de origem da operação; UF_DESTINO: UF de destino da operação;
ORIG_PROD: código de origem da mercadoria, de 0 a 8, conforme informado no XML.
Criar linhas diferentes quando o mesmo NCM possuir variação de: tributo; alíquota; MVA; pauta fiscal; majoração; UF de origem; UF de destino; origem da mercadoria.
Se houver um cenário totalmente igual com alíquotas, MVA diferente deixe sinalizado para VALIDAR
Quando uma informação não estiver disponível ou não puder ser confirmada pelo XML, deixar o campo em branco e registrar na descrição: VALIDAR REGRA POR NCM E CONDIÇÕES DA OPERAÇÃO.
```

## Como o motor aplica

As colunas são as 12 da aba (ver [[dicionario-regras-por-ncm]]). O `motor/gerar.py` preenche assim:

| Coluna | De onde vem | Quando fica em branco |
| --- | --- | --- |
| `TIPO_MOV` | Sentido do ponto de vista da filial. | Nunca. |
| `SITUAÇÃO` | "Regra Criada, Pendente Validação", item exato da lista de status. | Nunca. O gerador não marca aprovação. |
| `N.C.M` | `prod/NCM`, oito dígitos, como texto. | Nunca. NCM `00000000` fica fora da aba. |
| `DESCRIÇÃO` | `xProd` mais frequente entre os itens da linha; havendo outras, " (e mais N descrições)". No fim, as marcas VALIDAR. | Nunca: sem `xProd`, leva só a marca. |
| `TRIBUTO` | Código da lista de tributos da planilha (tabela abaixo). | Nunca. |
| `ALIQUOTA` | A tag de alíquota do tributo, em pontos percentuais. | No Imposto de Importação e na linha de pauta. |
| `MVA` | `pMVAST`, só em linha de ICMS-ST. | Nos outros tributos; e no ICMS-ST quando o XML não traz a tag. |
| `PAUTA` | `vUnid` do IPI, quando o IPI é por unidade. | Nos demais casos: o XML não traz o valor unitário da pauta de ICMS-ST. |
| `MAJORACAO` | — | Sempre: não há tag no XML. |
| `UF_ORIGEM`, `UF_DESTINO` | Percurso da operação. | Nunca: item sem UF fica fora da aba. |
| `ORIG_PROD` | `orig` do grupo de ICMS. | Nunca. |

Tributos e tags. Os códigos são os da lista da planilha; os três FCP são tributos distintos no cadastro do ERP `[código]` ([[fisa168]]), e a saída com diferencial usa ICMS, DIFAL e FCPCMP `[FAQ]` ([[difal-e-fcp]]):

| Na regra | Código | Tag do XML |
| --- | --- | --- |
| ICMS próprio | `ICMS` | `pICMS` |
| ICMS-ST | `ICMSST` | `pICMSST` (MVA em `pMVAST`) |
| FCP | `FECPIC` | `pFCP` |
| FCP-ST | `FCPST` | `pFCPST` |
| IPI | `IPI` | `pIPI`, ou `vUnid` quando é por unidade |
| Imposto de Importação | `II` | `vII` (o XML não traz a alíquota) |
| DIFAL | `DIFAL` | `pICMSUFDest` |
| FCP do diferencial | `FCPCMP` | `pFCPUFDest` |

O tributo só gera linha com alíquota positiva (ou valor positivo, no II e na pauta). Zero e ausente não geram linha: ausência não é zero ([[leitura-do-xml]]). O recorte dos itens é o mesmo da conferência: modelo 55, sem NCM zerada e sem devolução de emissão própria ([[reconstrucao-de-aliquotas-por-ncm]]).

## Quando abrir uma linha

Uma linha para cada combinação de movimento, NCM, tributo, UF de origem, UF de destino, origem da mercadoria, alíquota, MVA e pauta. A majoração não separa linhas porque o XML não a informa.

## As duas marcas VALIDAR

As marcas vão no fim da `DESCRIÇÃO`, separadas por " | ". Nenhuma outra coluna leva texto de alerta: o que falta fica em branco.

| Marca | Quando | O que acompanha |
| --- | --- | --- |
| `VALIDAR REGRA POR NCM E CONDIÇÕES DA OPERAÇÃO.` | O XML não informa um campo da linha: a alíquota do Imposto de Importação, a MVA do ICMS-ST ou a própria descrição. | A célula vazia tem uma pendência com a pergunta. No II, a pendência sugere a conta `vII ÷ vBC` observada; no ICMS-ST, cita a modalidade da base (`modBCST`). |
| `VALIDAR: MESMO CENÁRIO COM ALÍQUOTA, MVA OU PAUTA DIFERENTE.` | Duas ou mais linhas iguais em tudo, menos na alíquota, na MVA ou na pauta. | Todas as linhas ficam. Uma pendência lista as variações com a quantidade de itens de cada uma. |

Além das marcas, o gerador avisa quando a mesma NCM, tributo, par de UF e origem aparece na entrada e na saída: com os mesmos valores, é para cadastrar uma vez; com valores diferentes, é conflito, porque a regra adicional por NCM do ERP não distingue entrada de saída `[inferência]`.

## Cuidados

- **A conta `vII ÷ vBC` não é a alíquota da NCM.** É a alíquota efetiva do item, que pode refletir redução ou regime especial. Por isso vai como sugestão, não na célula.
- **ICMS-ST sem `pMVAST`.** Pode ser base por pauta, preço tabelado ou margem não informada. O XML não diz qual; a pergunta vai ao Fiscal.
- **`xProd` não é a descrição da NCM.** A mesma NCM reúne produtos diferentes. A descrição serve para o Fiscal reconhecer o produto; a descrição oficial da NCM pode ser informada pelo parâmetro `descricoes_ncm`, que tem precedência.
- **FCP próprio e FCP-ST só nesta aba.** A Jornada Unificada não ganha linha desses tributos. Quando eles aparecem, o resumo da geração traz o aviso `NCM_SEM_REGRA_NA_JORNADA`.

## A validar

- Se a regra adicional por NCM do ERP usa a mesma chave para alíquota, margem e pauta (hoje a comparação entre entrada e saída assume que sim) `[inferência]`.
- Pauta de ICMS-ST e de PIS/COFINS por unidade: fora desta versão.
- Decisão registrada em [[2026-12-21-regra-de-levantamento-por-ncm]].

## Fontes

- Regra da equipe, passada pelo Sergio em 21/12/2026.
- `motor/gerar.py` e `motor/ESPECIFICACAO-GERAR.md`, seção 3.

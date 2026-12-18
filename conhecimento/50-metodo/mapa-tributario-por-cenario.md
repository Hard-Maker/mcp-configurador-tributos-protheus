---
titulo: Mapa tributário por cenário
tipo: metodo
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Prompt de analista fiscal da equipe, ver [[prompt-analista-fiscal]]"
  - "Implementação: motor/mapa.py e motor/testes/test_conferir.py"
tags: [metodo, mapa-tributario, cenario]
---

# Mapa tributário por cenário

## Resumo

O mapa tributário é a lista dos cenários que os XMLs mostram, uma linha por cenário, no layout de 28 colunas que a equipe cola no Excel. O motor entrega o que o XML informa e marca como `VALIDAR` o que depende do Fiscal. Ele não decide enquadramento. É o insumo para preencher a planilha de mapeamento e para comparar com uma planilha já preenchida.

## Como gerar

```text
python3 -I motor/extrair.py <zip-ou-pasta> <cnpj-da-filial> <pasta-execucao>
python3 -I motor/conferir.py <pasta-execucao>        (opcional: liga cada cenário às linhas da Jornada)
python3 -I motor/mapa.py <pasta-execucao> [--uf percurso|detalhada]
```

Saídas em `<pasta-execucao>/mapa/`:

| Arquivo | Conteúdo |
| --- | --- |
| `mapa-nfe-saida.tsv` | NF-e de emissão própria, saída. |
| `mapa-nfe-entrada-emissao-propria.tsv` | NF-e de entrada emitida pela própria filial (devolução, retorno, importação). |
| `mapa-nfe-entrada-terceiros.tsv` | NF-e recebida de fornecedor. |
| `mapa-nfce-saida.tsv` | NFC-e. |
| `mapa-cte.tsv` | CT-e em que a filial é tomadora. |
| `cenarios.json` | Cada cenário com a chave completa, contagens, período, NCMs, documentos-chave, pontos a validar e, quando há conferência, as linhas da Jornada por tributo. |
| `resumo.json` | Documentos analisados, critérios de separação, quantidade de cenários e pontos a validar por tipo. |

Um arquivo por tipo de documento porque o layout não tem coluna para o tipo, e misturar entrada de terceiros com saída na mesma tabela induz a erro.

## Como o cenário é formado

A regra está em [[criterios-de-cenario]]: dois itens ficam no mesmo cenário só quando todos os campos de parametrização são iguais. A chave usada pelo motor:

| Dimensão | Campos |
| --- | --- |
| Documento | tipo (emissão própria ou de terceiros, modelo), sentido, `finNFe`. |
| Operação | CFOP e percurso (interna, interestadual, exterior). Com `--uf detalhada`, o par de UFs. |
| Participante | `indIEDest`, `indFinal` e `CRT` do emitente. |
| ICMS | CST ou CSOSN, `pICMS`, `pRedBC`, `pDif`, `cBenef`, `pICMSST`, ST retido anteriormente, presença de DIFAL e de FCP de destino. |
| IPI | CST, `cEnq`, `pIPI`. |
| PIS e COFINS | CST e alíquota de cada um. |
| IBS e CBS | CST, `cClassTrib`, `pIBSUF`, `pIBSMun`, `pCBS`, redução de alíquota, diferimento, presença de tributação regular. |

Tag ausente e tag com zero são valores diferentes da chave. Ver [[leitura-do-xml]].

O NCM, a MVA e a alíquota interna do destino (`pICMSUFDest`) ficam fora da chave e são listados no cenário: variam por produto ou por UF sem mudar a parametrização da regra.

## O papel do NCM

O motor agrupa os cenários por **operação** (a chave sem os tributos) e olha os NCMs:

- **NCM determinante**: nenhum NCM do cenário aparece em outro cenário da mesma operação. O NCM explica a diferença e vai para a observação, porque é por ele que o perfil de produto precisa separar a regra.
- **Mesmo NCM em mais de um cenário**: o NCM não explica a diferença. Vira ponto a validar: falta achar a condição anterior ao cálculo (produto, participante, benefício, vigência).

## As 28 colunas e de onde vem cada uma

| Colunas | Origem | Estado |
| --- | --- | --- |
| CFOP, DESCRIÇÃO | CFOP do item e natureza da operação mais frequente. | Observado. |
| ESTOQUE, PODER DE TERCEIROS | O XML não informa. | Sempre `VALIDAR`. |
| GERA DUPLICATA | `SIM` se todas as notas têm duplicata; `NÃO` se nenhuma tem e a forma de pagamento é "sem pagamento"; senão `VALIDAR`. | Indício. |
| CALCULA, ALIQ., RED., SIT.TRIB. de cada tributo | Tags do item. Alíquota ausente fica vazia; zero aparece como 0,00%. | Observado. |
| CREDITA de cada tributo | Entrada: `VALIDAR`. Saída: `N/A`. | Interpretação. |
| LIVRO FISC. | O XML não informa. | Sempre `VALIDAR`. |
| OBS. (ICMS) | NCMs determinantes, `cBenef`, redução com carga efetiva, ST, DIFAL e FCP, `indIEDest` e `indFinal`, finalidade, UFs, pontos a validar, quantidade de itens e documentos e uma referência de documento. | Observado e validação. |
| OBS. (IPI) | `cEnq` e pontos a validar do IPI. | Observado e validação. |

DIFAL e FCP ficam só na observação, como pede o prompt. A carga efetiva é conta: `pICMS × (1 − pRedBC ÷ 100)`, arredondada com meio para cima. A base legal nunca é preenchida pelo motor.

## Nota de terceiros

O CFOP do XML é o do fornecedor. A coluna CFOP sai como `VALIDAR` e o CFOP do emitente vai na descrição. O CFOP de entrada **não** é obtido trocando o primeiro dígito: quem o define é o ERP na entrada da nota. Ver [[cfop-de-entrada-na-importacao-de-xml]].

## Pontos a validar gerados automaticamente

São verificações de coerência dentro do próprio XML, não regras fiscais:

- CST de ICMS tributado sem alíquota destacada, ou CST sem destaque com alíquota;
- CST com redução sem `pRedBC`;
- redução de base, com a carga efetiva calculada, para conferir a base legal;
- venda interestadual com CFOP de contribuinte para destinatário não contribuinte, informando se há tags de DIFAL;
- PIS, COFINS ou IPI com CST tributado e alíquota zero ou ausente; CST de PIS diferente do de COFINS;
- item sem grupo IBS/CBS; IBS/CBS com redução de alíquota;
- mesmo NCM com outro tratamento na mesma operação;
- item de emissão própria sem linha na Jornada, por tributo (quando a conferência foi rodada).

## O que o motor não faz

- Não decide estoque, poder de terceiros, crédito nem livro fiscal.
- Não pesquisa legislação nem atribui base legal.
- Não lê NFS-e. Retenções de serviço tomado ficam fora.
- Não gera a planilha de mapeamento preenchida: o mapa é o insumo dessa etapa. Ver [[roteiro]].

## Divisão de trabalho com o assistente de IA

O motor responde "o que os XMLs mostram", sempre igual para a mesma entrada. O assistente, com o [[prompt-analista-fiscal]], interpreta: sugere estoque, crédito e livro, pesquisa legislação quando pedido e redige observações. Cada campo que o assistente preencher por interpretação continua com o estado declarado. Ver [[estados-da-evidencia]].

## A validar

- A opção de UF por percurso junta destinos diferentes na mesma linha. Em cliente com benefício por UF de destino, usar `--uf detalhada`.
- A leitura de "gera duplicata" pela forma de pagamento não foi conferida com o financeiro de nenhum cliente.
- O mapa de CT-e cobre só CFOP, ICMS e IBS/CBS. Tomador, natureza do frete e crédito de PIS/COFINS ficam para o analista.

## Fontes

- Layout e regras de agrupamento: [[prompt-analista-fiscal]].
- Implementação: `motor/mapa.py`. Testes com dados fictícios: `motor/testes/test_conferir.py`.

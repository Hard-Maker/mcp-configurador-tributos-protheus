# Registros do ERP nos cenários

`<plugin>` é a pasta do plugin indicada no SKILL.md. Troque o marcador por ela antes de rodar qualquer comando, mantendo as aspas.

Com o registro real na planilha, o time inclui o pedido sem procurar cliente, produto e TES. Os dados vêm de exportações que o analista roda no ambiente do cliente ou de um conector de ERP **apontando para o ambiente desse cliente**. Conector de outro cliente ou de outro ambiente não é usado; nada é gravado no ERP.

## 1. Gerar as consultas e pedir a exportação

```text
python3 -I -B "<plugin>/motor/cenarios.py" consultas "<pasta>/cenarios.json" "<pasta>/consultas-erp.sql" --sufixo 010 --pasta-csv "<pasta-dos-csv>"
```

O motor parte de `"<plugin>/skills/cenarios-de-teste/referencia/consultas-erp.sql"`, põe os CNPJs, produtos e UFs do campo `referencia` dos cenários, troca o sufixo das tabelas e omite a consulta que ficaria sem filtro, dizendo qual e por quê. Não edite o SQL à mão. Diga ao analista:

- **Rode a Q00 primeiro.** Ela dá o código da empresa e da filial de cada CNPJ. O código da empresa define o sufixo das tabelas (`01` é `010`): se for outro, gere de novo com `--sufixo`. `[observado]`
- Filial que não aparece na Q00 pode estar em outra base; não quer dizer que não existe. `[observado]`
- As consultas só leem. Cada resultado vai para um CSV separado por `;`, com cabeçalho e o nome que está no comentário (`Q01_clientes.csv`), num diretório fora do git. Não abrir e salvar no Excel: ele corta os zeros à esquerda.
- Mais de uma empresa: rode uma vez para cada sufixo e separe os CSVs em subpastas com o sufixo (`010`, `020`) dentro do mesmo diretório.

| Consulta | Traz | Quando entra |
| --- | --- | --- |
| Q00 | Empresa, filial, CNPJ | Sempre. |
| Q01 | Clientes pelos CNPJs, inclusive as filiais do grupo | Há cliente com CNPJ (venda ou devolução de venda). |
| Q02 | Pessoas físicas, até 5 por UF, sem CPF | Há cenário com pessoa física e UF. |
| Q03 | Contribuintes da UF do cenário | Há cenário preventivo com UF. |
| Q04 | Fornecedores pelos CNPJs, inclusive as filiais | Pedido `D` ou `B`, entrada de fornecedor ou transferência. |
| Q05 | Cadastro fiscal dos produtos | Há produto. |
| Q06, Q09 | Preços das tabelas ativas; condições de pagamento | Há pedido de venda. |
| Q07, Q08 | TES de saída; TES e CFOP já usados | Sempre. |
| Q10 | NF de compra, por fornecedor e produto | Há pedido `D`. |
| Q11 | TES inteligente (`SFM`) | Sempre no arquivo, opcional. O motor não lê: serve para você conferir a TES. |
| Q12 | TES de entrada | Há cenário de entrada. |
| Q13 | NF de saída, por cliente e produto | Devolução de venda ou transferência. |
| Q14 | Últimas entradas do produto, com fornecedor, TES e CFOP | Entrada de fornecedor, importação ou transferência. |
| Q15 | Produtos liberados de mesmo NCM e origem | Só com `--alternativas "<produto>"`, quando pedirem outro produto. |

A TES guarda o CFOP interno (`5xxx` ou `1xxx`), e o documento troca para `6xxx`, `2xxx` ou `3xxx` pela UF: procurar TES por `6949` não devolve nada. `[observado]`

## 2. Preencher os registros

```text
python3 -I -B "<plugin>/motor/cenarios.py" registros "<pasta>/cenarios.json" "<pasta-dos-csv>" "<pasta>/cenarios-erp.json"
```

O motor acrescenta ao `como_incluir` de cada cenário, depois de uma linha em branco:

```text
Registros no ERP:
- Empresa/filial: 01/00 FILIAL EXEMPLO
- Cliente: 000000/01 RAZAO SOCIAL (CIDADE, UF), contribuinte
- Produto: 000000 DESCRICAO (NCM 95030099, origem 1, grupo tributário 007, IPI 6.5, armazém 01)
- TES: 512 VENDA (CFOP 5102 no cadastro, ICMS sim, IPI sim, CST 00, duplicata sim, estoque sim)
- Tabela de preço: 001, R$ 10,00
- Condição de pagamento: 001 (30 DDL); não muda o cálculo dos tributos
Atenção:
- ...
```

Pedido `D`, `B` e entradas usam "Fornecedor", "NF de origem" e "Entrada de referência". Pessoa física sai por código/loja e cidade, sem nome nem CPF.

| Item | Como o motor escolhe |
| --- | --- |
| Filial | Q00 pelo CNPJ. Nome de pasta de XML ("Filial 01") não é código do ERP. `[observado]` |
| Cliente | O CNPJ da referência. Vários cadastros: primeiro os liberados; entre eles, o da última NF (Q13); senão o que não é financeiro nem de brindes e tem tabela, condição ou grupo tributário. Os outros vão para Atenção. |
| Fornecedor | Q04. Do exterior (sem CNPJ), o da última entrada do produto (Q14). |
| TES | A já usada (Q13, Q14, Q08) que bate com o CST esperado; senão a `B1_TS`, se bater; senão pelos atributos e pela natureza da NF. |
| Preço | A tabela do cliente; senão a ativa mais recente. Zero ou ausente: "digitar o preço unitário no item". |
| Condição | TES sem duplicata: diz isso. Com duplicata: a do cliente. |
| NF de origem | Com saldo, da mesma filial, a mais recente. |

`MSBLQL = 1` é bloqueado; `2` ou vazio, liberado.

## 3. Revisar antes de gravar

- **A TES é sugestão.** Em `registros_erp.tes`, no `cenarios-erp.json`, estão a escolhida, o critério e as candidatas. Confirme cada uma pela natureza da operação. Se a certa for outra candidata, corrija a linha "TES:" no `como_incluir`. Sem a Q08, avise o analista que a TES saiu dos atributos.
- **O que não veio.** O motor lista os CSVs que faltam e o que cada um deixa sem preencher.
- **Coluna Filial.** Confira que o texto de `filial` usa o nome do ERP ou a cidade, não o nome da pasta de XML. O nome está em `registros_erp.filial`.
- **Atenção.** O motor acusa: cadastro bloqueado (com alternativa, quando a exportação tem); contribuinte vazio ou diferente da NF; NCM ou origem diferente do XML; CST da NF diferente do previsto na regra; TES com CST diferente do esperado; produto de origem 0 comprado do exterior; registro que não veio; e exportação de várias empresas numa pasta só.
- **Bloqueio que o cadastro não mostra.** O time já achou cadastro que não podia ser usado mesmo com `2`. Quando ele disser que está bloqueado, ofereça outro: mesmo CNPJ, ou produto de mesmo NCM e origem (`--alternativas`). `[observado]`

Cenário que já tem o bloco não é refeito. Para refazer com CSVs novos, rode a partir do `cenarios.json` original.

## 4. Gravar

Planilha nova: `gerar` com o `cenarios-erp.json`. Planilha que o time já usa: `acrescentar`, como em `destinos.md`; para pôr os registros em cenários que já estão nela, `--coluna E`.

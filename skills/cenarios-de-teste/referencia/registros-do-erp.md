# Registros do ERP nos cenários

`<plugin>` é a pasta do plugin indicada no SKILL.md. Troque o marcador por ela antes de rodar qualquer comando, mantendo as aspas.

Com o registro real na planilha, o time inclui o pedido sem procurar cliente, produto e TES. Os dados vêm de exportações que o analista roda no ambiente do cliente (as consultas de `consultas-erp.sql`) ou de um conector de ERP **apontando para o ambiente desse cliente**. Conector de outro cliente ou de outro ambiente não é usado; nada é gravado no ERP.

## 1. Pedir as exportações

Copie `"<plugin>/skills/cenarios-de-teste/referencia/consultas-erp.sql"` para a pasta de trabalho e troque os marcadores pelos valores dos cenários:

- `<CNPJS_CLIENTES>`: CNPJs dos destinatários das NF de referência (só os números, entre aspas simples, separados por vírgula);
- `<CNPJS_FORNECEDORES>`: CNPJs dos fornecedores dos pedidos tipo D e B;
- `<PRODUTOS>`: códigos de produto das NF de referência;
- `<UFS_PF>`: UFs dos cenários com pessoa física;
- `<PARES_NF_ORIGEM>`: um `(A2.A2_CGC = '...' AND D1.D1_COD = '...')` por devolução;
- o sufixo das tabelas (`010` é a empresa 01; troque por empresa e rode uma vez em cada).

Diga ao analista que as consultas só leem, que cada resultado vai para um CSV com o nome indicado (`Q01_clientes.csv`...) e que a pasta dos CSVs deve ficar na pasta de trabalho. Lembre também que a TES guarda o CFOP interno (5xxx): o pedido troca para 6xxx pela UF do destinatário, então procurar TES por CFOP 6xxx não acha nada.

## 2. Escolher o registro de cada cenário

| Item | Como escolher | Onde |
| --- | --- | --- |
| Empresa/filial | O código da filial do cenário. | Q00 |
| Cliente | O cadastro com o CNPJ da NF de referência. Mais de um código para o mesmo CNPJ: prefira o comercial (o que tem tabela, condição ou grupo tributário) e não os financeiros. Pessoa física: um código/loja da UF, não contribuinte, com outros dois como alternativa. | Q01, Q02, Q03 |
| Fornecedor | Pedido D ou B: o cadastro de fornecedor com o CNPJ. | Q04 |
| Produto | O código da NF de referência; confira NCM e origem do cadastro contra o XML. | Q05 |
| TES | Uma TES do CFOP (interno) cujo ICMS, IPI, CST, duplicata e estoque batem com o resultado esperado. Prefira a da própria NF de referência (Q08, nota com o mesmo número) ou a mais usada com esse CFOP na filial. | Q07, Q08, Q11 |
| Preço | Tabela ativa: a do cliente, se tiver; senão a tabela geral mais recente com o produto. Sem preço: "digitar o preço unitário no item". | Q06 |
| Condição | Sem duplicata na TES: a condição que não gera duplicata. Com duplicata: a do cliente, ou uma de 30 dias; não muda o cálculo. | Q09 |
| NF de origem | Pedido D: nota de entrada do fornecedor com o produto e saldo (`D1_QUANT` maior que `D1_QTDEDEV`) na mesma filial. | Q10 |

`MSBLQL = 1` é bloqueado; `2` ou vazio, liberado.

## 3. Texto na coluna "Como incluir"

Mantenha o texto do cenário e acrescente, depois de uma linha em branco:

```text
Registros no ERP:
- Empresa/filial: 01/02 FILIAL EXEMPLO
- Cliente: 000000/001 RAZÃO SOCIAL (CIDADE, UF), contribuinte
- Produto: 000000 DESCRIÇÃO (NCM 95030099, origem 1, grupo tributário 007, armazém 21)
- TES: 512 VENDA MERC (CFOP 5102 no cadastro, ICMS sim, IPI sim, CST 00, duplicata sim, estoque sim), a mesma da NF de referência; o pedido troca o CFOP para 6102 pela UF do destinatário
- Tabela de preço: 241 TABELA GERAL, R$ 92,70
- Condição de pagamento: 006 (30 dias); não muda o cálculo dos tributos
Atenção:
- Produto bloqueado (B1_MSBLQL = 1): desbloquear para o teste ou usar outro com o mesmo NCM e origem, como o 000001.
```

O bloco "Atenção" só aparece quando há o que conferir antes do pedido:

- cliente, fornecedor, produto ou TES bloqueados (com uma alternativa de mesmo NCM e origem, quando houver);
- contribuinte do cadastro diferente do da NF de referência (o Configurador decide pelo cadastro);
- NCM ou origem do cadastro diferente do XML;
- TES com CST diferente do esperado ("o CST 41 esperado deve vir do Configurador");
- CFOP da TES diferente do CFOP do cenário, sem ser só a troca 5xxx/6xxx;
- registro que não veio na exportação (NF de origem de outra empresa, TES do CFOP inexistente);
- dados tirados das tabelas de outra empresa do grupo: conferir na empresa do cenário.

Pessoa física: só código/loja e cidade, nunca o nome nem o CPF.

## 4. Gravar

Na primeira versão, os registros entram no `como_incluir` do `cenarios.json` antes do `gerar`. Numa planilha que o time já usa, siga `montar.md`, "Atualizar uma planilha em uso": só a coluna E muda.

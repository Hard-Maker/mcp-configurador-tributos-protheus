# Montar os cenários

`<plugin>` é a pasta do plugin indicada no SKILL.md. Troque o marcador por ela antes de rodar qualquer comando, mantendo as aspas.

Como sair das linhas de `regras-*.json` e dos grupos de `referencias-*.json` para a lista de cenários do `cenarios.json` (formato em `cenarios-json.md`). Método usado no primeiro projeto (dez/2026), com 50 cenários: 37 da consultoria e 13 do cliente.

## 1. Quais linhas viram cenário

- Só as linhas com `"vermelha": false`. Em vermelho já foi validado pelo cliente.
- Agrupe as linhas da mesma filial que têm o mesmo CFOP, o mesmo perfil de origem/destino, de participante e de produto: são os vários tributos de uma regra. **Um grupo, um cenário.** O resultado esperado lista os tributos do grupo.
- Quando o mesmo CFOP aparece com perfis diferentes (contribuinte e não contribuinte, ZFM, NCM com ST), cada perfil é um cenário: o título diz a diferença ("6910 - Bonificação interestadual para não contribuinte (DIFAL)").
- **O CST que vale é o mais recente.** Quando a mesma operação (participante, produto e CFOP) aparece com CST diferente ao longo do tempo, o cenário usa o mais recente, e o anterior vai para Observações como ponto a validar, não vira outro cenário. `referencias` marca isso em `cst_superados`; com `convivem` verdadeiro, os dois períodos se cruzam e não houve troca limpa: leve ao Fiscal. `[informado]`
- **Duas alíquotas para a mesma chave.** A regra por NCM aceita uma só por NCM, UF de origem, UF de destino e origem da mercadoria. `[informado]` Cenário de NCM com a pendência `CONFLITO_ALIQUOTA_NCM` (ou em `conflito_na_planilha` do `conferir-ncm`) leva em Observações as duas alíquotas e os produtos de cada lado.
- **Todo tributo esperado precisa de regra.** Se a planilha não tem a linha de um tributo que a NF de referência traz, diga em Observações "falta a regra de X". Importação (CFOP `3xxx`): liste os tributos aduaneiros (II, IPI, PIS, COFINS e ICMS da importação) como pré-requisito. No primeiro projeto as importações foram reprovadas por falta deles. `[observado]`
- Linha de entrada (E/S = ENTRADA) e linha que só se confere na nota (cancelamento, complemento) não viram pedido: vão para os cenários do cliente (seção 4).

## 2. Quem testa

| Operação | Responsável | Como |
| --- | --- | --- |
| Saída de emissão própria que nasce de pedido de venda | consultoria | Pedido de venda, salvo sem liberar nem faturar; conferir a Planilha Financeira. |
| Devolução de compra (5201, 5202, 6201, 6202, 5411...) | consultoria | Pedido tipo D, informando a NF de entrada de origem. |
| Remessa a fornecedor (industrialização, conserto, retorno de comodato: 5901, 6901, 5915, 5909...) | consultoria | Pedido tipo B (utiliza fornecedor). |
| Devolução de venda, retorno de remessa, compra, entrada entre empresas do grupo | cliente | Documento de entrada (formulário próprio quando for o caso), transmitido em homologação. |
| Faturamento e transmissão dos pedidos aprovados | cliente | Um cenário por empresa. |
| Cancelamento e inutilização, apuração, EFD, financeiro e contábil | cliente | Um cenário por empresa para cada assunto. |

Abra também, por empresa, um cenário **"Cadastros pré-requisito dos testes"** da consultoria: filial, códigos de operação provisórios da planilha de mapeamento, perfis de UF, produto e participante do Configurador, NCM e origem dos produtos, contribuinte (`A1_CONTRIB`) e indIEDest dos clientes, filiais de transferência cadastradas como cliente e fornecedor, regra por NCM igual à planilha, e **status e vigência das regras**. Escreva nesse cenário o que fazer em cada caso: regra em teste só calcula no Simulador; o pedido só usa regra aprovada e vigente, e a aprovação não tem volta. `[FAQ]`

## 3. NF-e de referência

Para cada cenário, procure em `referencias-*.json` da filial o grupo com o mesmo CFOP, o mesmo `uf_destino` (ou percurso), o mesmo contribuinte (`indIEDest`: 1 contribuinte, 2 isento, 9 não contribuinte) e, se a regra depende de produto, a mesma origem e NCM. Use a NF mais recente do grupo (`exemplo.chave`). Ela dá:

- a filial (`exemplo.emitente.documento`, nas notas de emissão própria) e o cliente (`exemplo.destinatario.documento`, o CNPJ; pessoa física aparece como "pessoa física": não procure o CPF);
- o produto (`exemplo.cProd`, NCM e origem);
- a alíquota real, que vai entre parênteses no resultado esperado: "ICMS CST 00: alíquota da regra por NCM (18% na NF de ref.)".

Leve esses dados também para o campo `referencia` do cenário (`cenarios-json.md`): é dele, e não do texto livre, que saem as consultas e os registros do ERP. Na nota emitida por terceiro (`TERCEIROS`), o fornecedor é o emitente e a filial é o destinatário. A mesma NF pode ter vários produtos: a referência é chave e produto.

Sem grupo que sirva, o cenário fica sem chave e leva em Observações "Sem NF no lote para este caso: teste preventivo." Descreva o perfil do cliente e do produto no lugar dos códigos.

## 4. Textos

**Cenário (coluna D):** `<CFOP> - <descrição curta>`, com o perfil quando houver mais de um ("5102 - Venda interna com IPI tributado (NCM 34070090, 95030022)").

**Como incluir (coluna E):** uma linha por item, nesta ordem:

```text
Tipo do pedido: N (normal)
Cliente: 00.000.000/0001-91 (SP, contribuinte)
Produto: 000000 (NCM 95030099, origem 1)
Operação: 6949 (tipo de operação, quando a regra é restrita por ele)
Quantidade 1, preço de tabela. Salvar sem liberar nem faturar.
```

Todo cenário traz tipo do pedido, cliente ou fornecedor, produto, TES e preço, do ERP ou pelo perfil: sem isso ele fica sem validação. `[observado]` Destinatário fornecedor num pedido de venda é tipo D ou B, nunca N. `[informado]` Quando a regra é restrita por tipo de operação, o pedido tem de informá-lo. `[confirmado]`

No pedido tipo D, diga "informando a NF de entrada de origem" e use "Fornecedor:" no lugar de "Cliente:". Pessoa física: "Cliente: pessoa física (RS, não contribuinte)". Nos cenários do cliente, descreva o documento ("Documento de entrada com formulário próprio, referenciando a NF de venda").

**Resultado esperado (coluna F):** uma linha por tributo, `<TRIBUTO> CST <cst>: <alíquota>`, DIFAL e FECP quando a regra tiver. Liste **todos** os tributos da regra, inclusive os de alíquota zero e de CST sem débito (41, 53, 99, 08, 49), com "sem valor": linha que não aparece na Planilha Financeira reprova o teste. `[informado]` Comece a linha pelo nome do tributo, que é por ele que o `registros` confere se há regra. Termine com "Cada tributo aparece uma vez: uma linha por tributo." Duas linhas do mesmo tributo reprovam, e a observação leva os códigos das duas regras. `[observado]` Venda ZFM: diga a isenção e o IPI 55.

**Observações (coluna N):** o que muda a execução: "Pedido sem duplicata (bonificação/brinde).", "Cliente precisa ter inscrição SUFRAMA cadastrada.", "Regra com ponto a validar com o Fiscal: confirmar antes de aprovar.", o vínculo entre venda à ordem e remessa por conta e ordem, a filial cadastrada como cliente numa transferência.

## 5. Ordem e IDs

Por empresa; dentro dela, cadastros primeiro, depois os cenários da consultoria por filial e CFOP, depois os do cliente. IDs `CT-001` em diante, na ordem final (deixe o campo `id` em branco e o motor numera). Numa planilha que já está em uso, não renumere: acrescente no fim.

## 6. Atualizar uma planilha em uso

Depois de publicada, a planilha vira do time: colunas Quem?, datas, Status, Nº do pedido, Observações e Evidência mudam todo dia, e entram imagens. O `gerar` é para a primeira versão, ou para uma planilha nova. Para acrescentar cenários, ou preencher uma coluna que o analista pediu, use `acrescentar`, como em `destinos.md`. Não edite o arquivo por outro meio: biblioteca de planilha perde imagens, filtros e validações.

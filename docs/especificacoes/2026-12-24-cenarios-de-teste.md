# Especificação: cenários de testes com destino, consultas do ERP e inclusão em planilha existente (0.4.0)

Escrita em 24/12/2026 a partir do primeiro uso real do método, num projeto com três empresas (70 cenários). É o roteiro para um agente atualizar este repositório. Nenhum dado de cliente está aqui, e nenhum pode entrar na implementação.

## 0. Antes de começar

- Leia `CLAUDE.md`, `README.md` (Regras do projeto) e `motor/LEIA-ME.md`.
- Git só por subagente Haiku. **Nenhum commit ou push sem o OK do Sergio.** Outras sessões podem estar mexendo no repositório: confira o `git status` antes e separe no commit só o que é seu.
- Motor: só biblioteca padrão, sempre `python3 -I -B`, saída determinística, nada específico de cliente no código.
- Testes com dados fictícios. Toda afirmação sobre o ERP leva a origem: `[código]`, `[TDN]`, `[FAQ]`, `[inferência]`, ou `[observado]` para o que só foi visto no primeiro projeto.

## 1. O que já existe (0.3.0)

| Item | Situação |
| --- | --- |
| `skills/cenarios-de-teste/` | `SKILL.md` e `referencia/` (`montar.md`, `cenarios-json.md`, `registros-do-erp.md`, `consultas-erp.sql`). |
| `skills/mapeamento/` | Pergunta, ao fim, se deve gerar a planilha de cenários. |
| `motor/cenarios.py` | `regras`, `referencias`, `gerar`, `xmls`. |
| `docs/(Projeto) - Cenarios de testes.xlsx` | Modelo sem dado de cliente. |
| `motor/testes/test_cenarios.py`, `test_plugin.py` | Passam (13 e 27 testes). |

Falhas conhecidas em 24/12/2026, no Windows, fora deste assunto: `test_extrair.py` (3, codificação da saída do subprocesso), `test_gerar.py` (1, criar link simbólico pede privilégio) e `test_xlsx.py` (1, permissão de arquivo).

**Lacunas que o primeiro uso mostrou.** As três coisas abaixo foram feitas com scripts avulsos, contra a regra 8 da própria skill. É o que falta no motor:

1. gerar as consultas do ERP já filtradas pelos cenários;
2. ler os CSVs exportados e escrever o bloco "Registros no ERP";
3. acrescentar cenários, ou preencher uma coluna, numa planilha que o time já usa.

## 2. O que entregar

1. A skill pergunta **onde gerar a planilha**: local, Google Drive ou SharePoint.
2. A skill pergunta **onde estão os XMLs e as planilhas de regras**.
3. Um **comando para exportar as consultas** do ERP: `/configurador-tributos:consultas-erp`.
4. A skill pergunta **o diretório com os resultados das consultas**.
5. Três subcomandos novos no motor: `consultas`, `registros` e `acrescentar`.

## 3. Premissas de negócio

Todas vieram de pedidos ou correções do usuário. A implementação não pode afrouxá-las.

### Escopo e responsáveis

1. A consultoria testa **até a inclusão do pedido de venda**. Não libera, não fatura, não transmite.
2. O que depende de faturamento, transmissão ou documento de entrada vai para o responsável do cliente.
3. Linha em **vermelho** na planilha de mapeamento já foi validada pelo cliente: não vira cenário.
4. Três abas: Orientação, Painel de Gestão, Cenários de testes. Texto resumido.
5. Cada cenário diz como incluir o pedido de venda (ou como testar), o resultado esperado, a NF-e de referência e quem testa.
6. O responsável do cliente pode ser o mesmo para várias empresas do grupo: pergunte, não deduza pelo nome da empresa.
7. Colunas, na ordem: ID, Cliente, Filial, Cenário, Como incluir o pedido de venda (ou como testar), Resultado esperado (Planilha Financeira do pedido), NF-e de referência (chave), Responsável, Quem?, Data prevista, Data execução, Status, Nº do pedido / documento, Observações, Evidência do Teste.

### Planilha em uso

8. Publicada, a planilha é do time. **Só acrescente dados.** Nunca altere o que existe: status, datas, textos, imagens, filtro, título, Orientação.
9. Preencher uma coluna (por exemplo, registros do ERP na coluna E) só quando o usuário pedir aquela coluna.
10. IDs continuam do maior existente. Nunca renumere.
11. Se algo que existe precisaria mudar (título que cita só as empresas antigas, lista suspensa sem a empresa nova, Painel sem a linha dela), diga e pergunte.

### ERP

12. Registro citado na planilha (cliente, fornecedor, produto, TES, preço, NF de origem) vem de exportação ou consulta **do ambiente daquele cliente**. Conector de outro cliente não é usado. Nada é gravado no ERP.
13. **Rode a Q00 primeiro.** Uma empresa do grupo pode estar em outra base: não aparecer na Q00 de um ambiente não quer dizer que não existe. O código da empresa define o sufixo das tabelas (`01` é `010`). `[observado]`
14. **Código de filial vem da Q00, casado pelo CNPJ.** Nome de pasta de XML ("Filial 01", "Filial 02") não é código do ERP: no primeiro projeto eram `00` e `01`. `[observado]`
15. A TES guarda o CFOP interno (`5xxx` ou `1xxx`); o documento troca para `6xxx`, `2xxx` ou `3xxx` pela UF. Procurar TES por `6949` não devolve nada. `[observado]`
16. `MSBLQL = 1` é bloqueado; `2` ou vazio, liberado. O time achou cadastro que não podia ser usado mesmo com `2`: quando ele disser que está bloqueado, ofereça outro (mesmo CNPJ, ou produto de mesmo NCM e origem). `[observado]`
17. Sem CPF e sem nome de pessoa física na planilha.

### Ambiente de testes

18. Pergunte se os testes serão em homologação ou produção. Regra de Configurador criada em produção pode entrar no faturamento atual: avise antes e aponte `conhecimento/30-fontes/motor-de-calculo/enquadramento-de-regras.md`, `conhecimento/10-conceitos-tdn/aprovacao-de-regras.md` e `conhecimento/10-conceitos-tdn/convivencia-com-tes-e-calculo-legado.md`. A skill orienta; quem muda o ERP é o usuário.

## 4. Fluxo da skill e perguntas

Pergunte só o que a conversa ainda não disse. Escolhas fechadas vão com `AskUserQuestion`; caminhos e nomes, em texto, todos numa mensagem só.

| Passo | Pergunta ou ação |
| --- | --- |
| 1 | **Onde gerar:** local, Google Drive ou SharePoint. |
| 2 | **Planilha nova ou incluir numa que já existe?** Se existe, o link ou o caminho. No Drive ou SharePoint, a pasta ou o site. |
| 3 | **Onde estão os XMLs?** ZIP ou pasta, por empresa e filial. Ou as pastas de execução já geradas. |
| 4 | **Onde estão as planilhas de regras** (mapeamento preenchido, entradas e saídas)? |
| 5 | Dados do projeto: consultoria, responsável do cliente, empresas, filiais com CNPJ, pessoas do time. |
| 6 | `filtrar.py`, `extrair.py`, `cenarios.py regras`, `cenarios.py referencias`. |
| 7 | Montar `cenarios.json` e mostrar a contagem por empresa e responsável. |
| 8 | `cenarios.py consultas` e entregar o `.sql`. |
| 9 | **Em que diretório estão os resultados das consultas?** Aceite "ainda não rodei": siga sem os registros e diga isso. |
| 10 | `cenarios.py registros`, revisar as escolhas de TES e os alertas. |
| 11 | `gerar` (nova) ou `acrescentar` (existente), e enviar ao destino. |
| 12 | Oferecer copiar os XMLs de referência (`cenarios.py xmls`) para o mesmo destino. |

Nos passos 3 e 4, confira que o caminho existe e mostre o que achou (quantidade de XMLs, nomes das planilhas) antes de rodar.

## 5. Comandos

### 5.1 Comandos do plugin

| Comando | O que faz |
| --- | --- |
| `/configurador-tributos:mapeamento` | Planilha de mapeamento. Já oferece os cenários ao fim. |
| `/configurador-tributos:cenarios-de-teste` | O fluxo da seção 4. |
| `/configurador-tributos:consultas-erp` | **Novo.** Só as consultas: a partir de um `cenarios.json` (ou das planilhas e XMLs, montando o rascunho), grava o `.sql`, explica como exportar e pergunta o diretório dos resultados. Pode ser chamado a qualquer momento. |

### 5.2 Motor

`<plugin>` é a pasta do plugin; todo caminho entre aspas.

Existentes:

```text
python3 -I -B "<plugin>/motor/filtrar.py" "<lote>" "<cnpj>" "<exec>"
python3 -I -B "<plugin>/motor/extrair.py" "<exec>/lote-filtrado.zip" "<cnpj>" "<exec>"
python3 -I -B "<plugin>/motor/cenarios.py" regras "<mapeamento.xlsx>" "<pasta>/regras.json"
python3 -I -B "<plugin>/motor/cenarios.py" referencias "<exec>" "<pasta>/referencias.json" [--cfop N]
python3 -I -B "<plugin>/motor/cenarios.py" gerar "<pasta>/cenarios.json" "<pasta>/<nome>.xlsx" [--substituir]
python3 -I -B "<plugin>/motor/cenarios.py" xmls "<pasta>/cenarios.json" "<lote>" "<pasta>/<pasta_xmls>"
```

Novos:

```text
python3 -I -B "<plugin>/motor/cenarios.py" consultas "<pasta>/cenarios.json" "<pasta>/consultas-erp.sql" [--sufixo 010] [--pasta-csv "<dir>"]
python3 -I -B "<plugin>/motor/cenarios.py" registros "<pasta>/cenarios.json" "<dir-dos-csv>" "<pasta>/cenarios-erp.json"
python3 -I -B "<plugin>/motor/cenarios.py" acrescentar "<atual.xlsx>" "<pasta>/cenarios-erp.json" "<pasta>/<nova>.xlsx"
python3 -I -B "<plugin>/motor/cenarios.py" acrescentar "<atual.xlsx>" "<valores.json>" "<pasta>/<nova>.xlsx" --coluna E
```

### 5.3 `cenarios.json`: o campo que falta

`consultas` e `registros` não podem adivinhar CNPJ e produto a partir do texto livre. Cada cenário com NF de referência passa a levar:

```json
"referencia": {
  "tipo": "N",
  "filial_cnpj": "00000000000191",
  "documento": "00000000000272",
  "uf": "SP",
  "produto": "000000",
  "ncm": "95030099",
  "origem": "1",
  "cfop": "5102",
  "natureza": "VENDA DE MERCADORIA",
  "cst": {"ICMS": "00", "IPI": "50"}
}
```

`tipo`: `N`, `D` (devolução de compra), `B` (utiliza fornecedor) ou `entrada`. Pessoa física: `"documento": "pessoa física"`. A mesma NF pode ter vários produtos: a referência é chave **e** produto.

## 6. Consultas do ERP (`consultas`)

O motor parte de `referencia/consultas-erp.sql`, troca os marcadores pelos valores dos cenários, aplica o sufixo, escreve no cabeçalho como usar e **omite a consulta que ficaria sem filtro** (dizendo qual e por quê).

| Consulta | Traz | Quando entra |
| --- | --- | --- |
| Q00 filiais | Empresa, filial, CNPJ | Sempre; rodar primeiro. |
| Q01 clientes | Cadastros pelos CNPJs, inclusive as filiais do grupo | Há venda ou devolução de venda. |
| Q02 clientes PF | Até 5 por UF, sem CPF | Há cenário com pessoa física. |
| Q03 contribuintes de outra UF | Para cenário sem NF | Há cenário preventivo. |
| Q04 fornecedores | Pelos CNPJs, inclusive as filiais | Pedido `D` ou `B`, ou transferência. |
| Q05 produtos | Cadastro fiscal | Sempre. |
| Q06 preços | Tabelas ativas | Há pedido de venda. |
| Q07 TES de saída | `F4_CODIGO >= '500'` | Sempre. |
| Q08 TES usada | TES e CFOP de pedidos e notas | Sempre; ajuda a escolher a TES. |
| Q09 condições | Condições de pagamento | Há pedido de venda. |
| Q10 NF de origem de compra | Por fornecedor e produto | Há pedido `D`. |
| Q11 TES inteligente | `SFM` | Opcional. |
| Q12 TES de entrada | `F4_CODIGO < '500'` | Há cenário de entrada. **Novo.** |
| Q13 NF de saída de origem | Por cliente e produto | Devolução de venda ou transferência. **Novo.** |
| Q14 entradas por produto | Fornecedor (inclusive do exterior), TES e CFOP | Importação ou transferência. **Novo.** |
| Q15 alternativas | Produtos de mesmo NCM e origem, não bloqueados | Só quando pedirem outro produto. **Novo.** |

SQL a acrescentar em `consultas-erp.sql` `[observado: Q12 a Q14 devolveram dados no primeiro projeto; Q15 não foi executada]`:

```sql
-- Q12_tes_entrada
SELECT F4_FILIAL, F4_CODIGO, F4_TEXTO, F4_CF, F4_ICM, F4_IPI, F4_PISCOF, F4_DUPLIC,
       F4_ESTOQUE, F4_PODER3, F4_SITTRIB, F4_MSBLQL
FROM SF4010
WHERE D_E_L_E_T_ = ' ' AND F4_CODIGO < '500'
ORDER BY F4_CODIGO;

-- Q13_nf_saida_origem : <PARES_NF_SAIDA> = (A1.A1_CGC = '...' AND D2.D2_COD = '...') OR ...
SELECT * FROM (
  SELECT D2.D2_FILIAL, D2.D2_DOC, D2.D2_SERIE, D2.D2_ITEM, D2.D2_EMISSAO, D2.D2_CLIENTE,
         D2.D2_LOJA, A1.A1_CGC, D2.D2_COD, D2.D2_QUANT, D2.D2_QTDEDEV, D2.D2_PRCVEN,
         D2.D2_TES, D2.D2_CF,
         ROW_NUMBER() OVER (PARTITION BY A1.A1_CGC, D2.D2_COD ORDER BY D2.D2_EMISSAO DESC) AS N
  FROM SD2010 D2
  JOIN SA1010 A1 ON A1.A1_COD = D2.D2_CLIENTE AND A1.A1_LOJA = D2.D2_LOJA AND A1.D_E_L_E_T_ = ' '
  WHERE D2.D_E_L_E_T_ = ' ' AND (<PARES_NF_SAIDA>)
) X WHERE N <= 5;

-- Q14_entradas_por_produto
SELECT * FROM (
  SELECT D1.D1_FILIAL, D1.D1_DOC, D1.D1_SERIE, D1.D1_ITEM, D1.D1_DTDIGIT, D1.D1_FORNECE,
         D1.D1_LOJA, A2.A2_NOME, A2.A2_EST, A2.A2_CGC, D1.D1_COD, D1.D1_QUANT, D1.D1_VUNIT,
         D1.D1_TES, D1.D1_CF,
         ROW_NUMBER() OVER (PARTITION BY D1.D1_FILIAL, D1.D1_COD ORDER BY D1.D1_DTDIGIT DESC) AS N
  FROM SD1010 D1
  JOIN SA2010 A2 ON A2.A2_COD = D1.D1_FORNECE AND A2.A2_LOJA = D1.D1_LOJA AND A2.D_E_L_E_T_ = ' '
  WHERE D1.D_E_L_E_T_ = ' ' AND D1.D1_COD IN (<PRODUTOS>)
) X WHERE N <= 5;

-- Q15_alternativas_produto : <PARES_NCM_ORIGEM> = (B1_POSIPI = '...' AND B1_ORIGEM = '...') OR ...
SELECT * FROM (
  SELECT B1_COD, B1_DESC, B1_POSIPI, B1_ORIGEM, B1_GRTRIB, B1_IPI, B1_TS, B1_MSBLQL,
         ROW_NUMBER() OVER (PARTITION BY B1_POSIPI, B1_ORIGEM ORDER BY B1_COD) AS N
  FROM SB1010
  WHERE D_E_L_E_T_ = ' ' AND B1_MSBLQL <> '1' AND (<PARES_NCM_ORIGEM>)
) X WHERE N <= 5;
```

Saída pedida ao usuário: um CSV por consulta, separado por `;`, com cabeçalho, nome `Qnn_nome.csv`, num diretório fora do git. Os valores vão para o SQL entre aspas simples: o motor recusa valor com aspas ou `;`.

## 7. Registros do ERP (`registros`)

Lê os CSVs (UTF-8 com ou sem BOM; aceite também cp1252, nomes `Qnn_*.csv`), diz quais faltam e o que cada falta deixa sem preencher. Acrescenta a `como_incluir`, depois de uma linha em branco:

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

Pedido `D` e `B` e entradas usam "Fornecedor" e "NF de origem" ou "Entrada de referência".

| Item | Regra |
| --- | --- |
| Filial | Q00 pelo CNPJ. O rótulo da coluna Filial usa o nome do ERP ou a cidade. |
| Cliente | CNPJ da referência. Vários cadastros: o da última NF (Q13); senão o que tem tabela, condição ou grupo tributário. Fuja de cadastro financeiro ou de brindes. Liste as outras lojas em Atenção. |
| Fornecedor | Q04; do exterior (sem CNPJ), o das últimas entradas do produto (Q14). |
| TES | Primeiro a usada de verdade (Q13, Q14, Q08) que bate com o CST esperado; senão `B1_TS` se bater; senão pelos atributos e pela natureza da NF (remessa em garantia, mercadoria não entregue, uso e consumo). |
| Preço | Tabela do cliente, senão a ativa mais recente. Zero ou ausente: "digitar o preço unitário no item". |
| Condição | TES sem duplicata: dizer isso. Com duplicata: a do cliente. |
| NF de origem | Com saldo (`QUANT` maior que `QTDEDEV`), mesma filial, a mais recente. |

**A escolha da TES é sugestão.** O motor grava os candidatos e o critério usado; o agente confirma e, sem Q08, avisa que a TES saiu dos atributos.

Atenção, quando houver: cadastro bloqueado (com alternativa); `A1_CONTRIB` vazio ou diferente da NF; NCM ou origem diferente do XML; CST da NF de referência diferente do previsto na regra; produto de origem 0 comprado do exterior; registro que não veio na exportação.

## 8. Destino da planilha

Comum aos três: a versão pronta fica sempre também na pasta de trabalho (`cenarios-<AAAA-MM-DD>-<rótulo>/`). Publicar em Drive ou SharePoint só com o destino que o usuário escolheu. Conector ausente ou desligado: diga qual e pergunte; não troque de destino por conta própria.

| Destino | Nova | Incluir na existente |
| --- | --- | --- |
| Local | `gerar` no caminho informado. Não sobrescreve sem `--substituir`. | `acrescentar` sobre o arquivo, gravando em arquivo novo; substituir o original só com OK. |
| SharePoint | `gerar` e enviar à pasta informada. | Baixar (`read_resource ...?as=file`), `acrescentar`, enviar com `sharepoint_update_file` e `ifVersion`; conferir baixando de novo. |
| Google Drive | `gerar` e enviar com conversão para Planilhas `[não testado]`; conferir fórmulas, listas e cores. | Planilha do Google: escrever só as linhas novas pelo conector do Sheets. Chave de 44 dígitos como texto. `[não testado com a saída do motor]` |

O que o primeiro uso mostrou no SharePoint `[observado]`:

- **Conflito** (alguém salvou no meio): baixar a versão nova e refazer sobre ela.
- **423, arquivo bloqueado** (alguém com ele aberto): não force. Guarde a versão pronta, avise e pergunte: tentar depois ou salvar como cópia. Nunca crie cópia sem OK.
- **Tamanho:** o envio por referência de arquivo vai até 10 MB. Com as evidências em imagem, a planilha passa disso depressa. Acima do limite, entregue o arquivo local e peça o envio manual.
- Copie o identificador do arquivo do retorno do conector; não o redigite.

## 9. `acrescentar`: regras de implementação

Cirurgia no XML da aba, com `xlsx.ler_pacote` e `gravar_pacote`. **Não regravar com openpyxl**: perde imagens (`xl/richData`), filtros e validações.

1. Achar a última linha com valor; as novas vêm logo depois, copiando os estilos dela. Célula em linha de destino com valor, fórmula ou imagem: parar.
2. Recusar ID repetido ou menor que o maior existente, e planilha sem as 15 colunas esperadas.
3. Conferir antes: empresa e responsável nas listas suspensas, linha da empresa no Painel, limite da linha 400. Faltando, sair com código 2 dizendo o quê.
4. Textos como `inlineStr`; `sharedStrings.xml` não muda.
5. Linha nova sem `hidden` (as vazias podem estar ocultas por filtro) e com altura estimada.
6. Ligar `fullCalcOnLoad` para o Painel recalcular.
7. Conferir depois: só a aba de cenários e o `workbook.xml` mudaram, byte a byte nas outras partes; fora das linhas novas, o XML da aba é o mesmo. Falhou: código 4, nada gravado.
8. Havendo filtro ativo, avisar na saída que reaplicá-lo pode esconder as linhas novas.

`--coluna E` usa as mesmas garantias, mudando só as células daquela coluna nos IDs do `valores.json` (`{"CT-001": "texto"}`), e listando os IDs não encontrados.

## 10. Passos de implementação

1. `motor/cenarios.py`: campo `referencia` em `conferir_cenarios`; subcomandos `consultas`, `registros`, `acrescentar`.
2. `referencia/consultas-erp.sql`: marcadores e Q12 a Q15. `cenarios-json.md` e `registros-do-erp.md`: atualizar.
3. `skills/cenarios-de-teste/SKILL.md`: perguntas da seção 4 e destinos da seção 8. A regra de privacidade e a de só acrescentar continuam no corpo.
4. `skills/consultas-erp/SKILL.md`: nova, com `allowed-tools` só para `cenarios.py` nas três formas do Python e as checagens já usadas. Sem segunda cópia do SQL: cite o arquivo da outra skill.
5. `test_cenarios.py` e `test_plugin.py` (regras da skill nova, caminhos, referências).
6. `README.md`, `motor/LEIA-ME.md`, versão `0.4.0` em `.claude-plugin/plugin.json`.
7. Todos os testes, `claude plugin validate .`, e abrir no Excel uma planilha gerada e uma acrescentada.
8. Pedir o OK do Sergio para commit; push é outro OK. Depois, `claude plugin update configurador-tributos@configurador-tributos-protheus` e reiniciar.

## 11. Critérios de aceite

- [ ] A skill pergunta destino, XMLs, planilhas de regras e, depois das consultas, o diretório dos resultados.
- [ ] `/configurador-tributos:consultas-erp` funciona sozinho e gera SQL com o sufixo pedido e sem marcador sobrando.
- [ ] `registros` com CSVs fictícios preenche o bloco, sinaliza bloqueado e preço zero, e não escreve CPF.
- [ ] `acrescentar` numa planilha com imagem, filtro e linhas preenchidas não muda nada do que existia.
- [ ] `acrescentar` recusa ID repetido e empresa fora da lista.
- [ ] Nenhum nome, CNPJ, chave ou código de cliente no repositório.
- [ ] Carregamento das duas skills provado dentro do Claude Code (em 0.3.0 só o motor e os textos foram testados).

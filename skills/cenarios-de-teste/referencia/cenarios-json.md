# Formato do cenarios.json

`<plugin>` é a pasta do plugin indicada no SKILL.md. Troque o marcador por ela antes de rodar qualquer comando, mantendo as aspas.

O `cenarios.py` lê este arquivo no `gerar`, no `consultas`, no `registros`, no `acrescentar` e no `xmls`. O `gerar` grava a planilha a partir do modelo `"<plugin>/docs/(Projeto) - Cenarios de testes.xlsx"`. Grave-o em UTF-8, na pasta `cenarios-<AAAA-MM-DD>-<rótulo>/`. Exemplo com dados fictícios:

```json
{
  "projeto": "Alfa e Beta",
  "consultoria": "Consultoria X",
  "responsavel_cliente": "Alfa",
  "empresas": ["Alfa", "Beta"],
  "filiais": ["Alfa SP", "Beta SC"],
  "pessoas": ["Ana", "Bruno"],
  "pasta_xmls": "XMLs dos cenarios de teste",
  "fora_do_escopo": "Inclui todas as regras de IBS/CBS.",
  "cenarios": [
    {
      "empresa": "Alfa",
      "filial": "Alfa SP (00.000.000/0001-91)",
      "cenario": "5102 - Venda interna de mercadoria de terceiros",
      "como_incluir": "Tipo do pedido: N (normal)\nCliente: 00.000.000/0002-72 (SP, contribuinte)\nProduto: 000000 (NCM 95030099, origem 1)\nOperação: 5102\nQuantidade 1, preço de tabela. Salvar sem liberar nem faturar.",
      "resultado_esperado": "ICMS CST 00: alíquota da regra por NCM (18% na NF de ref.)\nIPI CST 99: sem valor\nPIS CST 01: 0,65%\nCOFINS CST 01: 3%",
      "chave": "35000000000000000000000000000000000000000001",
      "responsavel": "Consultoria X",
      "observacoes": "",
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
        "cst": {"ICMS": "00", "IPI": "50"},
        "indIEDest": "1"
      }
    }
  ]
}
```

| Campo | Obrigatório | Vai para |
| --- | --- | --- |
| `projeto` | sim | Título da aba Cenários de testes. |
| `consultoria` | sim | Quem testa até o pedido de venda. Lista da coluna Responsável, Painel e Orientação. |
| `responsavel_cliente` | sim | Quem fatura, transmite e testa as entradas. Diferente de `consultoria`. As linhas dele ficam destacadas. |
| `empresas` | sim | Lista da coluna Cliente e linhas "Por cliente" do Painel. |
| `filiais` | sim | Texto da Orientação ("Entrar na filial indicada... (Alfa SP ou Beta SC)"). |
| `pessoas` | não | Lista da coluna Quem? e linhas "Por pessoa" do Painel. Sem pessoas, a lista fica só com a consultoria e o Painel sem essa seção. |
| `pasta_xmls` | não | Nome da pasta dos XMLs citada na Orientação. Padrão `xmls-dos-cenarios`. |
| `fora_do_escopo` | não | Frase acrescentada a "Regras em vermelho... já validadas pelo cliente." |
| `cenarios[].id` | não | Coluna ID. Em branco, o motor numera `CT-001`, `CT-002`... na ordem da lista; no `acrescentar`, a partir do maior ID da planilha. |
| `cenarios[].empresa` | sim | Coluna Cliente. Precisa estar em `empresas`. |
| `cenarios[].filial` | sim | Coluna Filial ("Alfa SP (CNPJ)"). |
| `cenarios[].cenario` | sim | Coluna Cenário. |
| `cenarios[].como_incluir` | sim | Coluna "Como incluir o pedido de venda (ou como testar)". Quebra de linha com `\n`. |
| `cenarios[].resultado_esperado` | sim | Coluna "Resultado esperado (Planilha Financeira do pedido)". |
| `cenarios[].chave` | não | Coluna NF-e de referência: 44 dígitos. |
| `cenarios[].responsavel` | sim | Coluna Responsável: `consultoria` ou `responsavel_cliente`. |
| `cenarios[].observacoes` | não | Coluna Observações. |
| `cenarios[].bloqueio` | não | Lista de textos com o que impede o teste. O `registros` preenche; o `gerar` lista os cenários bloqueados. O motivo vai no `como_incluir`, não numa coluna. |
| `cenarios[].referencia` | não | Não vai para a planilha. É o que o `consultas` e o `registros` usam. Preencha em todo cenário com NF de referência. |

Campos de `referencia` (todos em texto):

| Campo | Obrigatório | Conteúdo |
| --- | --- | --- |
| `tipo` | sim | `N` (pedido normal), `D` (devolução de compra), `B` (utiliza fornecedor) ou `entrada` (documento de entrada). |
| `filial_cnpj` | sim | CNPJ da filial do cenário, a que inclui o pedido ou recebe a entrada. |
| `cfop` | sim | CFOP da NF de referência ou da regra. Diz também se é devolução de venda, transferência ou importação. |
| `documento` | não | CNPJ do outro participante: o cliente no pedido `N` e na devolução de venda; o fornecedor no `D`, no `B` e nas outras entradas. Pessoa física: `"pessoa física"`. Exterior: `"estrangeiro"`. CPF é recusado. Sem o campo, o cenário é preventivo (sem NF) e o motor busca clientes contribuintes da `uf`. |
| `uf` | não | UF do participante. Necessária para pessoa física e para cenário preventivo. |
| `produto`, `ncm`, `origem` | não | Código do produto, NCM e origem do XML. Sem o produto, não há filtro de produto, preço nem NF de origem. |
| `natureza` | não | Natureza da operação da NF (`natOp`): ajuda a escolher a TES pelos atributos. |
| `cst` | não | CST por tributo na NF. O motor compara com o previsto no `resultado_esperado` (linhas "ICMS CST 00: ..."). |
| `indIEDest` | não | Como na NF: 1 contribuinte, 2 isento, 9 não contribuinte. Serve para acusar cadastro diferente. |

O motor põe "Não iniciado" no Status de todos e deixa em branco Quem?, datas, Nº do pedido e Evidência, que são do time.

Limites que o motor confere (código 2 se passar): nomes das listas sem vírgula nem aspas e sem repetição; cada lista com até 255 caracteres somados (limite do Excel para lista de validação); até 396 cenários (linhas 5 a 400 do modelo); texto de célula com até 32.767 caracteres; IDs sem repetição.

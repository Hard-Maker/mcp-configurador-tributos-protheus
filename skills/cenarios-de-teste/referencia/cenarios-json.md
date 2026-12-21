# Formato do cenarios.json

`<plugin>` é a pasta do plugin indicada no SKILL.md. Troque o marcador por ela antes de rodar qualquer comando, mantendo as aspas.

O `cenarios.py gerar` lê este arquivo e grava a planilha a partir do modelo `"<plugin>/docs/(Projeto) - Cenarios de testes.xlsx"`. Grave-o em UTF-8, na pasta `cenarios-<AAAA-MM-DD>-<rótulo>/`. Exemplo com dados fictícios:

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
      "observacoes": ""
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
| `cenarios[].id` | não | Coluna ID. Em branco, o motor numera `CT-001`, `CT-002`... na ordem da lista. |
| `cenarios[].empresa` | sim | Coluna Cliente. Precisa estar em `empresas`. |
| `cenarios[].filial` | sim | Coluna Filial ("Alfa SP (CNPJ)"). |
| `cenarios[].cenario` | sim | Coluna Cenário. |
| `cenarios[].como_incluir` | sim | Coluna "Como incluir o pedido de venda (ou como testar)". Quebra de linha com `\n`. |
| `cenarios[].resultado_esperado` | sim | Coluna "Resultado esperado (Planilha Financeira do pedido)". |
| `cenarios[].chave` | não | Coluna NF-e de referência: 44 dígitos. |
| `cenarios[].responsavel` | sim | Coluna Responsável: `consultoria` ou `responsavel_cliente`. |
| `cenarios[].observacoes` | não | Coluna Observações. |

O motor põe "Não iniciado" no Status de todos e deixa em branco Quem?, datas, Nº do pedido e Evidência, que são do time.

Limites que o motor confere (código 2 se passar): nomes das listas sem vírgula nem aspas e sem repetição; cada lista com até 255 caracteres somados (limite do Excel para lista de validação); até 396 cenários (linhas 5 a 400 do modelo); texto de célula com até 32.767 caracteres; IDs sem repetição.

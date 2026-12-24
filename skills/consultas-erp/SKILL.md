---
name: consultas-erp
description: Gera as consultas SQL do Protheus (só leitura) já filtradas pelos cenários de testes do Configurador de Tributos, para o analista exportar do ambiente do cliente os registros que os testes usam (filiais, clientes, fornecedores, produtos, preços, TES, condições, NF de origem, status das regras e regra por NCM). Explica como exportar os CSVs, pergunta em que diretório ficaram os resultados e, com eles, preenche o bloco "Registros no ERP" dos cenários. Use quando o analista pedir as consultas ou o SQL do ERP para os testes, quiser exportar cadastros e TES do Protheus, ou disser que já exportou os CSVs. Pode ser chamada a qualquer momento, sem passar pela skill cenarios-de-teste.
allowed-tools:
  - 'Bash(python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" *)'
  - 'Bash(python -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" *)'
  - 'Bash(py -3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" *)'
  - 'Bash(python3 --version)'
  - 'Bash(python --version)'
  - 'Bash(py -3 --version)'
  - 'Bash(git rev-parse --show-toplevel)'
  - 'Bash(git check-ignore -q *)'
---

# Consultas do ERP para os cenários de testes

Você entrega ao analista um arquivo `.sql` pronto para rodar no ambiente do cliente e, depois, lê os resultados que ele exportou. O motor escreve o SQL e escolhe os registros; você não acessa o ERP.

## Regras que valem sempre

1. **Só o ambiente do próprio cliente.** Conector de ERP apontando para outro cliente ou ambiente não é usado.
2. **Nada é gravado no ERP.** As consultas são todas `SELECT`.
3. **Não escreva nem edite SQL à mão.** O modelo é `"${CLAUDE_PLUGIN_ROOT}/skills/cenarios-de-teste/referencia/consultas-erp.sql"`, e quem troca os valores é o motor. Falta no modelo é assunto para o Sergio.
4. **Privacidade.** CPF não entra no `cenarios.json`, no SQL nem na planilha. Pessoa física aparece por código/loja e cidade.
5. **Dado de cliente fica na pasta de trabalho**, fora do git e fora da pasta do plugin. Os CSVs também.
6. **Erro do motor:** mostre a mensagem e diga o que fazer. Não contorne com script próprio.

## Caminhos e comandos

Nas referências, `<plugin>` é esta pasta: "${CLAUDE_PLUGIN_ROOT}". Troque `<plugin>` por ela antes de rodar qualquer comando, sem usar variável de ambiente. Todo caminho vai entre aspas duplas.

Cada comando roda sozinho, começando pelo comando Python, sem `cd ... &&`, sem `;` e sem variável: só assim ele bate com as regras pré-aprovadas. Na primeira execução da conversa, descubra o comando Python como diz `"${CLAUDE_PLUGIN_ROOT}/skills/mapeamento/referencia/python.md"`; se for `python` ou `py -3`, troque só essa palavra.

```text
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" consultas "<pasta>/cenarios.json" "<pasta>/consultas-erp.sql" --sufixo 010 --pasta-csv "<pasta-dos-csv>" --mapeamento "<planilha-de-mapeamento.xlsx>"
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" registros "<pasta>/cenarios.json" "<pasta-dos-csv>" "<pasta>/cenarios-erp.json" --data 2026-12-24
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" conferir-ncm "<pasta-dos-csv>/Q16_regra_ncm.csv" "<planilha-de-mapeamento.xlsx>" "<pasta>/conferencia-ncm.json" --data 2026-12-24
```

A pasta de trabalho segue as regras da skill `cenarios-de-teste`: recuse a pasta do plugin e confira o git (`git rev-parse --show-toplevel` e `git check-ignore -q "<pasta>/cenarios.json"`). Se o arquivo não estiver ignorado, avise e só siga com a confirmação do analista.

## Fluxo

1. **De onde partir.** Pergunte onde está o `cenarios.json`, se a conversa não disse. Sem ele, monte um rascunho: peça as planilhas de mapeamento e os XMLs ou pastas de execução e siga a skill `cenarios-de-teste`, passos 3 a 6, só até o `cenarios.json`. Não gere a planilha: ela é opcional, e quem decide é o analista.
2. **Campo `referencia`.** É dele que saem CNPJ, produto e UF. Se o motor avisar que há cenário com chave e sem o campo, complete-o a partir de `cenarios.py referencias`, no formato de `"${CLAUDE_PLUGIN_ROOT}/skills/cenarios-de-teste/referencia/cenarios-json.md"`.
3. **Sufixo.** Pergunte o código da empresa no Protheus, se o analista souber (`01` é `010`). Se não souber, gere com `010` e avise que a Q00 confirma.
4. **Gerar.** Rode `consultas`, com `--mapeamento` para cada planilha de mapeamento que o analista tiver: sem ela, a Q16 só pede as NCMs dos cenários. Mostre quais consultas entraram, quais ficaram de fora e por quê, e onde está o `.sql`.
5. **Explicar a exportação**, com `"${CLAUDE_PLUGIN_ROOT}/skills/cenarios-de-teste/referencia/registros-do-erp.md"`, seção 1: Q00 primeiro; um CSV por consulta, separado por `;`, com cabeçalho e o nome do comentário; subpastas por sufixo quando houver mais de uma empresa.
6. **Em que diretório estão os resultados das consultas?** Aceite "ainda não rodei": encerre dizendo que este comando pode ser chamado de novo quando os CSVs estiverem prontos.
7. **Registros.** Com o diretório, pergunte a data de emissão dos testes e rode `registros` e, havendo planilha de mapeamento, `conferir-ncm`. Mostre os cenários bloqueados e o motivo, o que não veio e o que não foi conferido, e revise as escolhas de TES e os alertas, como nas seções 3 a 6 da mesma referência.
8. **Seguir ou parar.** Pergunte se o analista quer gerar a planilha de cenários, ou acrescentar numa que já existe, com o `cenarios-erp.json` (skill `cenarios-de-teste`). Se não quiser, pare: os arquivos ficam na pasta de trabalho.

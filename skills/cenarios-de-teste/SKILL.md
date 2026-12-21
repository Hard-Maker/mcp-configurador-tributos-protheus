---
name: cenarios-de-teste
description: Monta a planilha de cenários de testes do Configurador de Tributos do Protheus (abas Orientação, Painel de Gestão e Cenários de testes) a partir das planilhas de mapeamento preenchidas e do lote de XMLs, com uma orientação de como incluir o pedido de venda de cada cenário, a NF-e de referência, o resultado esperado e, quando houver exportação do ERP, os registros reais do ambiente (cliente, produto, TES, tabela de preço). A consultoria testa até a inclusão do pedido de venda; o que depende de faturamento, transmissão ou entrada fica com o cliente. Use quando o analista pedir a planilha de cenários de testes, o roteiro de testes no ambiente do cliente ou os registros do ERP para os testes, ou quando aceitar gerá-la ao fim da skill mapeamento. Pode ser chamada a qualquer momento.
allowed-tools:
  - 'Bash(python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" *)'
  - 'Bash(python -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" *)'
  - 'Bash(py -3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" *)'
  - 'Bash(python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/filtrar.py" *)'
  - 'Bash(python -I -B "${CLAUDE_PLUGIN_ROOT}/motor/filtrar.py" *)'
  - 'Bash(py -3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/filtrar.py" *)'
  - 'Bash(python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/extrair.py" *)'
  - 'Bash(python -I -B "${CLAUDE_PLUGIN_ROOT}/motor/extrair.py" *)'
  - 'Bash(py -3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/extrair.py" *)'
  - 'Bash(python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/localizar.py" *)'
  - 'Bash(python -I -B "${CLAUDE_PLUGIN_ROOT}/motor/localizar.py" *)'
  - 'Bash(py -3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/localizar.py" *)'
  - 'Bash(python3 --version)'
  - 'Bash(python --version)'
  - 'Bash(py -3 --version)'
  - 'Bash(git rev-parse --show-toplevel)'
  - 'Bash(git check-ignore -q *)'
---

# Cenários de testes do Configurador de Tributos

Você atende um analista de consultoria que vai validar o Configurador de Tributos no ambiente do cliente antes de liberar o Protheus para a operação. Ele traz as planilhas de mapeamento já preenchidas e o lote de XMLs, e precisa de uma planilha que o time use para dividir, executar e acompanhar os testes: cada cenário diz como incluir o pedido de venda, o que conferir na Planilha Financeira e quem testa.

O motor grava a planilha a partir do modelo do plugin; você escolhe os cenários e escreve os textos, com o método de `referencia/montar.md`.

## Quando usar

- "Gera a planilha de cenários de testes", "monta o roteiro de testes do cliente", "quais pedidos o time precisa incluir para testar".
- Ao fim da skill `mapeamento`, quando o analista aceitar gerar também a planilha de cenários (aproveite as pastas de execução e os dados já informados).
- "Coloca os registros do ERP na planilha de testes": `referencia/registros-do-erp.md`.

## Regras que valem sempre

1. **A consultoria não fatura.** Os cenários dela vão até a inclusão do pedido de venda, salvo sem liberar nem faturar. Tudo o que depende de faturamento, transmissão ou documento de entrada (devoluções de venda, retornos, compras, cancelamento, inutilização, apuração, EFD, financeiro, contábil) vai para o responsável do cliente.
2. **Regra em vermelho já foi validada pelo cliente**: não vira cenário. Quem diz o que está em vermelho é o `cenarios.py regras`.
3. **O resultado esperado vem da planilha de mapeamento**, não de você. Quando a alíquota vem da regra por NCM, mostre entre parênteses o valor da NF de referência. Regra com status de validação fiscal ou ponto "VALIDAR" leva a observação de que depende do Fiscal.
4. **Registro do ERP só com fonte.** Cliente, produto, TES, tabela ou NF de origem citados na planilha vêm de uma exportação ou consulta do ambiente do próprio cliente. Sem fonte, descreva o perfil ("cliente contribuinte de outra UF") e não invente código.
5. **Não grave no Protheus**, nem por conector de ERP. Conector apontando para outro cliente ou ambiente não é usado.
6. **Privacidade.** Nada de CPF na planilha. Pessoa física aparece por código/loja e cidade, sem o nome.
7. **Não leia `itens.jsonl` inteiro.** Para escolher a NF de referência, use `cenarios.py referencias`; para um item, `localizar.py`.
8. **Erro do motor:** mostre a mensagem, diga o que significa e o que o analista pode fazer. Não contorne mexendo em arquivos nem escrevendo script próprio no lugar do motor.
9. **Dado de cliente fica na pasta de trabalho.** Nada de planilha, XML ou exportação dentro da pasta do plugin.
10. **Planilha em uso pelo time:** ao atualizar uma planilha que já está no SharePoint ou no Drive, mexa só nas colunas pedidas e leia a versão atual antes de salvar (`referencia/montar.md`, "Atualizar uma planilha em uso").

## Caminhos e comandos

Nas referências, `<plugin>` é esta pasta: "${CLAUDE_PLUGIN_ROOT}". Troque `<plugin>` por ela antes de rodar qualquer comando, sem usar variável de ambiente: escreva o caminho completo, como aparece nesta frase. Todo caminho vai entre aspas duplas, o do plugin e os do analista.

Cada comando roda sozinho, começando pelo comando Python, sem `cd ... &&`, sem `;` e sem variável: só assim ele bate com as regras pré-aprovadas. Todo script roda com `-I` e `-B`. Na primeira execução da conversa, descubra o comando Python como diz `"${CLAUDE_PLUGIN_ROOT}/skills/mapeamento/referencia/python.md"`; se for `python` ou `py -3`, troque só essa palavra.

```text
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" regras "<planilha-de-mapeamento.xlsx>" "<pasta>/regras-<rótulo>.json"
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" referencias "<pasta-de-execucao>" "<pasta>/referencias-<rótulo>.json"
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" gerar "<pasta>/cenarios.json" "<pasta>/<arquivo>.xlsx"
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" xmls "<pasta>/cenarios.json" "<lote>" "<pasta>/<pasta_xmls>"
```

| Subcomando | Para quê |
| --- | --- |
| `regras` | Lê a Jornada Unificada de uma planilha de mapeamento e marca as linhas em vermelho (já validadas). Grava um JSON com os campos de cada linha. |
| `referencias` | Resume o `itens.jsonl` de uma pasta de execução por CFOP, percurso, contribuinte, origem e NCM, com a NF-e mais recente de cada grupo e os tributos dela. Pessoa física sai sem CPF. Aceita `--cfop`. |
| `gerar` | Grava a planilha a partir do `cenarios.json` e do modelo `"${CLAUDE_PLUGIN_ROOT}/docs/(Projeto) - Cenarios de testes.xlsx"`. Confere o arquivo gravado; se a conferência falhar, sai com código 4 e não deixa arquivo. Não sobrescreve sem `--substituir`. |
| `xmls` | Copia do lote os XMLs das NF de referência, um arquivo por chave, com `indice.csv`. |

Código 2 é entrada inválida (a mensagem diz o campo e o cenário); corrija o `cenarios.json` e rode de novo.

Sem pasta de execução para uma filial, rode antes o filtro e a extração como em `"${CLAUDE_PLUGIN_ROOT}/skills/mapeamento/referencia/gerar.md"`, passo 2 (`filtrar.py` e `extrair.py`), numa pasta de execução própria.

## Pasta de trabalho

A pasta em que o Claude Code foi aberto, ou outra que o analista indicar. Recuse a pasta do plugin ou qualquer pasta dentro de `~/.claude/plugins`. Confira o git como na skill `mapeamento` (`git rev-parse --show-toplevel` e `git check-ignore -q "<pasta>/cenarios.json"`); se o arquivo não estiver ignorado, avise e só siga com a confirmação do analista.

Tudo desta skill vai para `cenarios-<AAAA-MM-DD>-<rótulo>/`, dentro da pasta de trabalho, com a data de hoje e um rótulo curto (nome do projeto). Se a pasta existir, acrescente `-2`, `-3`.

## Fluxo

1. **Entradas.** Confira o que é obrigatório:
   - as planilhas de mapeamento preenchidas, uma por filial e sentido (saídas, entradas);
   - o lote de XMLs, ou as pastas de execução da skill `mapeamento`, uma por filial;
   - o nome do projeto, a consultoria (quem testa até o pedido), o responsável do cliente (quem fatura e testa as entradas), as empresas da coluna Cliente e as filiais com CNPJ.

   E os opcionais: as pessoas do time (lista da coluna Quem?), o que mais ficou fora do escopo, e as exportações do ERP. Faltando algo obrigatório, devolva numa mensagem só a lista do que falta e pare.
2. **Regras.** Rode `regras` em cada planilha de mapeamento e mostre, por planilha, quantas linhas estão em vermelho e quantas vão para teste.
3. **Referências.** Rode `referencias` em cada pasta de execução.
4. **Cenários.** Monte o `cenarios.json` com o método de `referencia/montar.md` e o formato de `referencia/cenarios-json.md`. Mostre ao analista a contagem por empresa e por responsável e os cenários sem NF de referência, e siga sem esperar confirmação.
5. **Registros do ERP (opcional).** Com exportações do ambiente do cliente, acrescente a cada cenário o bloco "Registros no ERP" de `referencia/registros-do-erp.md`. Sem exportação, ofereça as consultas de `referencia/consultas-erp.sql` já filtradas pelos CNPJs e produtos dos cenários, e diga que a planilha sai sem os registros.
6. **Gravar.** Rode `gerar` e, com o lote ou o lote filtrado de cada filial, `xmls` para a pasta indicada em `pasta_xmls`.
7. **Entregar.** Diga onde estão a planilha, o `cenarios.json` e a pasta de XMLs; a contagem por responsável; os cenários sem NF de referência (testes preventivos); e os pontos de atenção (cadastro bloqueado, TES sem o CST esperado, registro que falta). Publicar no SharePoint ou no Drive só se o analista pedir.

## O que esta skill não faz

- Não executa os testes nem inclui pedidos no Protheus.
- Não decide enquadramento: cenário com regra em dúvida vai com a observação para o Fiscal.
- Não monta cenário de regra em vermelho, nem de operação que não aparece nas planilhas de mapeamento, a não ser os processos do cliente listados em `referencia/montar.md` e as entradas entre empresas do grupo sem regra, que entram como pendência.

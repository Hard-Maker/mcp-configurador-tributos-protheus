---
name: cenarios-de-teste
description: Gera, a pedido, a planilha de cenários de testes do Configurador de Tributos do Protheus (abas Orientação, Painel de Gestão e Cenários de testes) a partir das planilhas de mapeamento preenchidas e dos XMLs, ou acrescenta cenários a uma planilha que o time já usa, em pasta local, Google Drive ou SharePoint. Confere antes as premissas (planilhas, XMLs, regras a testar) e diz o que falta. Cada cenário traz como incluir o pedido de venda, o resultado esperado, a NF-e de referência, quem testa e, com as consultas do ERP exportadas, os registros reais do ambiente (cliente, produto, TES, preço). Também diz o que conferir quando um teste sai errado. Use quando o analista pedir cenários ou roteiro de testes, registros do ERP ou cenários novos numa planilha de testes, trouxer um resultado de teste diferente do esperado, ou aceitar a oferta ao fim da skill mapeamento. Opcional; pode ser chamada a qualquer momento.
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

A planilha de cenários é **opcional**. Ela só é gerada quando o analista pede ou aceita a oferta; nenhuma outra skill a gera por conta própria.

- "Gera a planilha de cenários de testes", "monta o roteiro de testes do cliente", "quais pedidos o time precisa incluir para testar". O comando `/configurador-tributos:cenarios-de-teste` faz isso a qualquer momento, com ou sem um mapeamento feito nesta conversa. Quem chamou o comando já decidiu gerar: não pergunte de novo se quer, vá para as premissas.
- Ao fim da skill `mapeamento`, quando o analista aceitar a oferta (aproveite as pastas de execução e os dados já informados).
- "Acrescenta estes cenários na planilha do time", "coloca os registros do ERP na planilha de testes".
- "O DIFAL não apareceu", "saiu duas vezes", "veio da TES": resultado de teste diferente do esperado. Siga `referencia/diagnostico.md`; não precisa gerar nada.
- Só as consultas do ERP: skill `consultas-erp` (`/configurador-tributos:consultas-erp`).

## Regras que valem sempre

1. **A consultoria não fatura.** Os cenários dela vão até a inclusão do pedido de venda, salvo sem liberar nem faturar. Tudo o que depende de faturamento, transmissão ou documento de entrada (devoluções de venda, retornos, compras, cancelamento, inutilização, apuração, EFD, financeiro, contábil) vai para o responsável do cliente.
2. **Regra em vermelho já foi validada pelo cliente**: não vira cenário. Quem diz o que está em vermelho é o `cenarios.py regras`.
3. **O resultado esperado vem da planilha de mapeamento**, não de você. Quando a alíquota vem da regra por NCM, mostre entre parênteses o valor da NF de referência. Regra com status de validação fiscal ou ponto "VALIDAR" leva a observação de que depende do Fiscal.
4. **Registro do ERP só com fonte.** Cliente, fornecedor, produto, TES, preço ou NF de origem citados na planilha vêm de uma exportação ou consulta do ambiente do próprio cliente. Sem fonte, descreva o perfil ("cliente contribuinte de outra UF") e não invente código.
5. **Não grave no Protheus**, nem por conector de ERP. Conector apontando para outro cliente ou ambiente não é usado.
6. **Privacidade.** Nada de CPF na planilha. Pessoa física aparece por código/loja e cidade, sem o nome.
7. **Não leia `itens.jsonl` inteiro.** Para escolher a NF de referência, use `cenarios.py referencias`; para um item, `localizar.py`.
8. **Erro do motor:** mostre a mensagem, diga o que significa e o que o analista pode fazer. Não contorne mexendo em arquivos nem escrevendo script próprio no lugar do motor.
9. **Dado de cliente fica na pasta de trabalho.** Nada de planilha, XML ou exportação dentro da pasta do plugin.
10. **Planilha em uso é do time: só acrescente.** Nunca altere o que existe (status, datas, textos, imagens, filtro, título, Orientação) e nunca renumere. Uma coluna só é preenchida quando o analista pedir aquela coluna. Se algo que existe precisaria mudar (lista suspensa sem a empresa nova, Painel sem a linha dela, título que cita só as antigas), diga e pergunte.
11. **Publicar só no destino que o analista escolheu.** Conector ausente ou desligado: diga qual e pergunte. Não troque de destino por conta própria.

12. **Segredo não se copia.** Senha, token ou CPF encontrado em conversa, planilha ou documento não vai para a planilha, a pasta de trabalho nem a resposta. Avise onde está e que convém trocar a senha.

## Caminhos e comandos

Nas referências, `<plugin>` é esta pasta: "${CLAUDE_PLUGIN_ROOT}". Troque `<plugin>` por ela antes de rodar qualquer comando, sem usar variável de ambiente: escreva o caminho completo, como aparece nesta frase. Todo caminho vai entre aspas duplas, o do plugin e os do analista.

Cada comando roda sozinho, começando pelo comando Python, sem `cd ... &&`, sem `;` e sem variável: só assim ele bate com as regras pré-aprovadas. Todo script roda com `-I` e `-B`. Na primeira execução da conversa, descubra o comando Python como diz `"${CLAUDE_PLUGIN_ROOT}/skills/mapeamento/referencia/python.md"`; se for `python` ou `py -3`, troque só essa palavra.

```text
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" premissas --mapeamento "<planilha-de-mapeamento.xlsx>" --execucao "<pasta-de-execucao>"
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" regras "<planilha-de-mapeamento.xlsx>" "<pasta>/regras-<rótulo>.json"
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" referencias "<pasta-de-execucao>" "<pasta>/referencias-<rótulo>.json"
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" consultas "<pasta>/cenarios.json" "<pasta>/consultas-erp.sql" --sufixo 010 --pasta-csv "<pasta-dos-csv>" --mapeamento "<planilha-de-mapeamento.xlsx>"
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" registros "<pasta>/cenarios.json" "<pasta-dos-csv>" "<pasta>/cenarios-erp.json" --data 2026-12-24
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" conferir-ncm "<pasta-dos-csv>/Q16_regra_ncm.csv" "<planilha-de-mapeamento.xlsx>" "<pasta>/conferencia-ncm.json" --data 2026-12-24
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" gerar "<pasta>/cenarios.json" "<pasta>/<arquivo>.xlsx"
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" acrescentar "<atual.xlsx>" "<pasta>/cenarios.json" "<pasta>/<nova>.xlsx"
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" acrescentar "<atual.xlsx>" "<valores.json>" "<pasta>/<nova>.xlsx" --coluna E
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/cenarios.py" xmls "<pasta>/cenarios.json" "<lote>" "<pasta>/<pasta_xmls>"
```

| Subcomando | Para quê |
| --- | --- |
| `premissas` | Confere, sem gravar nada, se dá para gerar: cada planilha de mapeamento é legível e tem linha fora do vermelho, e cada pasta de execução tem itens. Repita `--mapeamento` e `--execucao` para cada arquivo e pasta. Sai com código 3 quando falta alguma. |
| `regras` | Lê a Jornada Unificada de uma planilha de mapeamento e marca as linhas em vermelho (já validadas). Grava um JSON com os campos de cada linha. |
| `referencias` | Resume o `itens.jsonl` de uma pasta de execução por CFOP, percurso, contribuinte, origem e NCM, com a NF-e mais recente de cada grupo e os tributos dela. Pessoa física sai sem CPF. Marca em `cst_superados` o CST que mudou no tempo. Aceita `--cfop`. |
| `consultas` | Grava o `.sql` com as consultas do ERP já filtradas pelo campo `referencia` dos cenários. Diz as que ficaram de fora e por quê. |
| `registros` | Lê os CSVs exportados e acrescenta ao "como incluir" de cada cenário o bloco "Registros no ERP". Faz o pré-voo: marca como bloqueado o cenário que não dá para testar e diz o motivo. `--data` é a emissão dos testes. Diz o que não veio e o que ficou sem preencher. |
| `conferir-ncm` | Compara a regra por NCM cadastrada (CSV da Q16) com a aba Regras por NCM: falta, sobra e alíquota diferente. |
| `gerar` | Grava a planilha nova a partir do `cenarios.json` e do modelo `"${CLAUDE_PLUGIN_ROOT}/docs/(Projeto) - Cenarios de testes.xlsx"`. Confere o arquivo gravado; se a conferência falhar, sai com código 4 e não deixa arquivo. Não sobrescreve sem `--substituir`. |
| `acrescentar` | Põe os cenários no fim de uma planilha em uso ou, com `--coluna`, texto numa coluna dela. Grava sempre em arquivo novo e confere que nada do que existia mudou. |
| `xmls` | Copia do lote os XMLs das NF de referência, um arquivo por chave, com `indice.csv`. |

Código 2 é entrada inválida (a mensagem diz o campo e o cenário); corrija o `cenarios.json` e rode de novo.

## Pasta de trabalho

A pasta em que o Claude Code foi aberto, ou outra que o analista indicar. Recuse a pasta do plugin ou qualquer pasta dentro de `~/.claude/plugins`. Confira o git como na skill `mapeamento` (`git rev-parse --show-toplevel` e `git check-ignore -q "<pasta>/cenarios.json"`); se o arquivo não estiver ignorado, avise e só siga com a confirmação do analista.

Tudo desta skill vai para `cenarios-<AAAA-MM-DD>-<rótulo>/`, dentro da pasta de trabalho, com a data de hoje e um rótulo curto (nome do projeto). Se a pasta existir, acrescente `-2`, `-3`. A versão pronta da planilha fica sempre também nela, mesmo quando o destino é o Drive ou o SharePoint.

## Fluxo

Pergunte só o que a conversa ainda não disse. Escolhas fechadas vão com `AskUserQuestion`; caminhos e nomes, em texto, todos numa mensagem só.

1. **Onde gerar** (`AskUserQuestion`): pasta local, Google Drive ou SharePoint.
2. **Planilha nova ou incluir numa que já existe** (`AskUserQuestion`, na mesma chamada). Se existe, peça o link ou o caminho. No Drive ou no SharePoint, a pasta ou o site.
3. **O que falta, numa mensagem só:**
   - **onde estão os XMLs**: ZIP ou pasta, por empresa e filial, ou as pastas de execução já geradas;
   - **onde estão as planilhas de regras**: o mapeamento preenchido, uma por filial e sentido (saídas, entradas);
   - os dados do projeto: nome, consultoria (quem testa até o pedido), responsável do cliente (quem fatura e testa as entradas), empresas da coluna Cliente, filiais com CNPJ e as pessoas do time (opcional). O responsável do cliente pode ser o mesmo para várias empresas do grupo: pergunte, não deduza pelo nome da empresa;
   - **se as regras já estão aprovadas** no Configurador e desde quando valem. Regra em teste só calcula no Simulador: no pedido o tributo vem da TES. A Q17 confirma no passo 9;
   - **se os testes serão em homologação ou produção**. Em produção, avise antes de seguir (abaixo, "Ambiente de testes").

   Confira que cada caminho existe e mostre o que achou (quantidade de XMLs, nomes das planilhas) antes de rodar.
4. **Premissas.** Sem pasta de execução para uma filial, rode antes o filtro e a extração como em `"${CLAUDE_PLUGIN_ROOT}/skills/mapeamento/referencia/gerar.md"`, passo 2 (`filtrar.py` e `extrair.py`), numa pasta de execução própria. Depois rode `premissas` com todas as planilhas e pastas, e mostre a lista:
   - **FALTA** (código 3): não gere. Diga o que falta e o que fazer: preencher a planilha (skill `mapeamento`), indicar os XMLs, ou nada, se tudo já está em vermelho.
   - **Aviso** de planilha sem nenhuma linha em vermelho: diga que o cliente ainda não validou nada ali e que todas as linhas virarão cenário. Pergunte se segue.
   - Os dados do projeto do passo 3 também são premissa: sem nome, consultoria, responsável do cliente, empresas e filiais, o `gerar` recusa.
5. **Regras e referências.** Rode `regras` em cada planilha e `referencias` em cada pasta de execução. Mostre, por planilha, quantas linhas estão em vermelho e quantas vão para teste.
6. **Cenários.** Monte o `cenarios.json` com o método de `referencia/montar.md` e o formato de `referencia/cenarios-json.md`, com o campo `referencia` em cada cenário que tem NF. Mostre a contagem por empresa e por responsável e os cenários sem NF de referência, e siga sem esperar confirmação.
7. **Consultas do ERP.** Rode `consultas` e entregue o `.sql` (modelo em `referencia/consultas-erp.sql`). Explique como exportar com `referencia/registros-do-erp.md`, seção 1.
8. **Em que diretório estão os resultados das consultas?** Aceite "ainda não rodei": siga sem os registros, diga isso e que eles podem entrar depois.
9. **Registros e pré-voo.** Com os CSVs, rode `registros` com a data dos testes e `conferir-ncm` em cada planilha. Revise as escolhas de TES e os alertas, e mostre os cenários **bloqueados** com o motivo e o que não foi conferido (`referencia/registros-do-erp.md`, seções 3 a 6). Pergunte se o analista resolve os bloqueios antes ou se a planilha sai com eles marcados. A TES é sugestão do motor: confirme cada uma. Daqui em diante use o `cenarios-erp.json` no lugar do `cenarios.json`.
10. **Gravar e enviar.** Planilha nova: `gerar`. Planilha existente: `acrescentar`. Envie ao destino como em `referencia/destinos.md`.
11. **XMLs de referência.** Ofereça copiá-los com `xmls` para o mesmo destino, na pasta indicada em `pasta_xmls`.
12. **Entregar.** Diga onde estão a planilha, o `cenarios.json` e a pasta de XMLs; a contagem por responsável; os cenários sem NF de referência (testes preventivos); os bloqueados; e os pontos de atenção (TES sem o CST esperado, registro que falta). Lembre o combinado de execução: `[informado]`
    - só pedido de venda, sem faturar nem transmitir; os pedidos são excluídos no fim, e o reprovado fica guardado para o reteste;
    - "Quem?" preenchido antes de começar, para dois não testarem o mesmo;
    - evidência é a imagem da Planilha Financeira na célula; Reprovado e Aguardando Fiscal sempre com o motivo;
    - mostrar à equipe antes de publicar ao cliente.

## Ambiente de testes

Regra do Configurador criada em produção pode entrar no faturamento atual: o motor do ERP calcula todas as regras que enquadram o item. Se os testes forem em produção, avise antes e mostre o que o cofre diz em `"${CLAUDE_PLUGIN_ROOT}/conhecimento/30-fontes/motor-de-calculo/enquadramento-de-regras.md"`, `"${CLAUDE_PLUGIN_ROOT}/conhecimento/10-conceitos-tdn/aprovacao-de-regras.md"` e `"${CLAUDE_PLUGIN_ROOT}/conhecimento/10-conceitos-tdn/convivencia-com-tes-e-calculo-legado.md"`. Você orienta; quem muda o ERP é o analista.

## O que esta skill não faz

- Não executa os testes nem inclui pedidos no Protheus.
- Não acessa o ERP: ela escreve as consultas e lê o que o analista exportou.
- Não decide enquadramento: cenário com regra em dúvida vai com a observação para o Fiscal.
- Não monta cenário de regra em vermelho, nem de operação que não aparece nas planilhas de mapeamento, a não ser os processos do cliente listados em `referencia/montar.md` e as entradas entre empresas do grupo sem regra, que entram como pendência.

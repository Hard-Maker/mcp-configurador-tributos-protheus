# Motor

Scripts que leem documentos fiscais e a planilha de mapeamento, e devolvem arquivos JSON, JSONL e TSV para pessoas e assistentes de IA trabalharem. Python 3.10 ou superior, só biblioteca padrão. Nenhum dado de cliente fica nesta pasta.

O método que os scripts implementam está em `conhecimento/50-metodo/`.

## Sequência

Rodar na raiz do repositório. `<exec>` é a pasta de execução do cliente, em `clientes/<cliente>/execucao`.

```text
python3 -I motor/filtrar.py <zip-ou-pasta-de-xml> <cnpj-da-filial> <exec>
python3 -I motor/extrair.py <exec>/lote-filtrado.zip <cnpj-da-filial> <exec>
python3 -I motor/planilha.py <planilha.xlsx> <exec>/planilha
python3 -I motor/conferir.py <exec> [--planilha <pasta>] [--piloto CFOP:UF_ORIGEM:UF_DESTINO]
python3 -I motor/retrospectiva.py <exec> <data-de-corte AAAA-MM-DD> [--recorte-cst CFOP:UF_ORIGEM:UF_DESTINO]
python3 -I motor/mapa.py <exec> [--uf percurso|detalhada]
python3 -I motor/localizar.py <zip-ou-pasta-de-xml> "Z0252 / 2" [--inventario <exec>/inventario.json] [--xml]
python3 -I motor/gerar.py <exec> [--modelo <modelo.xlsx>] [--parametros <arquivo>] [--saida <pasta>] [--substituir] [--sem-difal]
python3 -I motor/consultar.py resumo <exec> [--saida <pasta>]
python3 -I motor/consultar.py pendencias <exec> [--saida <pasta>] [--tipo T] [--tributo T] [--coluna C] [--cfop N] [--limite 20] [--json]
python3 -I motor/consultar.py estado <exec> [--saida <pasta>] (--celula <aba>!<célula> | --linha <id>) [--json]
python3 -I motor/consultar.py itens <exec> [--saida <pasta>] --pendencia <id> [--json]
python3 -I motor/consultar.py fiscal <exec> [--saida <pasta>] [--perguntas <arquivo>]
python3 -I motor/consultar.py revisao <exec>
python3 -I motor/cenarios.py premissas --mapeamento <planilha-de-mapeamento.xlsx> --execucao <exec>
python3 -I motor/cenarios.py regras <planilha-de-mapeamento.xlsx> <saida.json>
python3 -I motor/cenarios.py referencias <exec> <saida.json> [--cfop N]
python3 -I motor/cenarios.py gerar <cenarios.json> <saida.xlsx> [--modelo <modelo.xlsx>] [--substituir]
python3 -I motor/cenarios.py xmls <cenarios.json> <zip-ou-pasta-de-xml> <pasta-destino>
python3 -I motor/cenarios.py consultas <cenarios.json> <saida.sql> [--sufixo 010] [--pasta-csv <pasta>] [--alternativas <produto>]
python3 -I motor/cenarios.py registros <cenarios.json> <pasta-dos-csv> <saida.json> [--data AAAA-MM-DD]
python3 -I motor/cenarios.py conferir-ncm <Q16.csv> <planilha.xlsx> <saida.json> --data AAAA-MM-DD [--filial 01]
python3 -I motor/cenarios.py acrescentar <atual.xlsx> <cenarios.json> <nova.xlsx>
python3 -I motor/cenarios.py acrescentar <atual.xlsx> <valores.json> <nova.xlsx> --coluna E [--trocar-texto]
```

`filtrar.py` vem primeiro: separa do lote só as notas em que o CNPJ da filial é emitente ou destinatário (mais os CT-e em que a filial é parte e os eventos dessas notas) e grava `<exec>/lote-filtrado.zip`, sem alterar o lote original. Os outros scripts leem o lote filtrado; o `extrair.py` ainda aceita o lote original, mas aí as notas de outra filial entram com sentido REVISAR e o `gerar.py` para com código 4.

`extrair.py` e `mapa.py` bastam para gerar o mapa tributário de um lote. `extrair.py` e `gerar.py` bastam para gerar a planilha de mapeamento preenchida. `planilha.py`, `conferir.py` e `retrospectiva.py` servem para comparar o lote com uma planilha já preenchida, inclusive a que o `gerar.py` produziu.

`consultar.py` só lê as saídas de uma execução, sem precisar abrir os arquivos inteiros. Depois do `gerar.py`: `resumo` mostra o que foi gerado, `pendencias`, `estado` e `itens` respondem sobre uma pendência ou uma célula, e `fiscal` grava `<exec>/pendencias-para-o-fiscal.md`, o arquivo que o analista leva ao Fiscal do cliente. Depois de `extrair.py`, `planilha.py` e `conferir.py`, numa pasta de execução só da revisão, `revisao` grava `<exec>/revisao.md`, com os erros e os ajustes. É o que a skill do plugin usa; ver "Instalar a skill" no `README.md`.

`cenarios.py` monta a planilha de cenários de testes (skill `cenarios-de-teste`), depois da planilha de mapeamento validada pelo Fiscal: `regras` lista as linhas da Jornada Unificada e marca as em vermelho (já validadas pelo cliente), `referencias` resume o `itens.jsonl` por CFOP, percurso, contribuinte, origem e NCM com a NF-e mais recente de cada grupo, `gerar` grava a planilha a partir do `cenarios.json` que a skill monta e do modelo `docs/(Projeto) - Cenarios de testes.xlsx`, e `xmls` copia os XMLs das NF de referência, um por chave. Antes de tudo, `premissas` diz se dá para gerar (código 3 quando falta algo), sem gravar nada.

Com o campo `referencia` nos cenários, `consultas` grava o SQL do ERP já filtrado, a partir de `skills/cenarios-de-teste/referencia/consultas-erp.sql`, e `registros` lê os CSVs exportados e acrescenta a cada cenário o bloco "Registros no ERP", com os candidatos e o critério da TES em `registros_erp`. Com a Q17 e a Q18, marca em `bloqueio` o cenário com cadastro bloqueado, tributo sem regra, ou regra em teste ou fora da vigência. `conferir-ncm` compara a Q16 com a aba Regras por NCM. `acrescentar` põe cenários novos, ou uma coluna, numa planilha que o time já usa: mexe só no XML das linhas pedidas, grava em arquivo novo e confere, byte a byte, que as outras partes e linhas são as mesmas.

## O que cada script faz

| Script | Entrada | Saída | Método |
| --- | --- | --- | --- |
| `filtrar.py` | ZIP ou pasta com XMLs; CNPJ da filial | `lote-filtrado.zip` (só os XMLs da filial, nome e conteúdo como no lote), `filtro.json` (contagens e emitentes do que saiu), `filtro-entradas.jsonl` (a decisão de cada entrada). Código 3: nenhum documento da filial | `leitura-do-xml` |
| `extrair.py` | ZIP ou pasta com XMLs (o lote filtrado); CNPJ da filial | `itens.jsonl` (um item por linha), `inventario.json`, `resumo.json`, `cte.jsonl` | `leitura-do-xml` |
| `localizar.py` | Referência de um item ("Z0252 / 2") | O documento e o item, para conferência | `leitura-do-xml` |
| `planilha.py` | Planilha de mapeamento `.xlsx` | `layout.json`, `jornada.json`, `regras_ncm.json`, `listas.json`, `csts.json`, `iss.json` | `40-planilha-modelo` |
| `conferir.py` | Pasta de execução com `itens.jsonl` e `planilha/` | `conferencia/`: `ncm.json`, `extras.json`, `jornada.json`, `sem_linha.json`, `vinculos.jsonl`, `tributos.json`, `vinculos_tributos.jsonl`, `piloto.jsonl`, `comparacao.json` | `reconstrucao-de-aliquotas-por-ncm`, `triagem-da-jornada`, `memoria-de-calculo` |
| `retrospectiva.py` | Pasta de execução e data de corte | `retrospectiva.json` | `retrospectiva-temporal` |
| `mapa.py` | Pasta de execução | `mapa/`: `cenarios.json`, `mapa-<tipo>.tsv` (28 colunas), `resumo.json` | `criterios-de-cenario`, `mapa-tributario-por-cenario` |
| `gerar.py` | Pasta de execução com `itens.jsonl`; modelo em `docs/`; `parametros.json` com o nome do cliente e o código da filial | `geracao/`: a planilha `.xlsx` preenchida, `linhas.json`, `estado.jsonl`, `pendencias.tsv`, `perfis.json`, `candidatos_terceiros.json`, `resumo.json` | `ESPECIFICACAO-GERAR.md` |
| `consultar.py` | Pasta de execução; subcomandos `resumo`, `pendencias`, `estado`, `itens`, `fiscal` e `revisao` | Texto na tela (ou JSON, com `--json`); `fiscal` grava `<exec>/pendencias-para-o-fiscal.md` e `revisao` grava `<exec>/revisao.md`. Não altera nenhuma saída dos outros scripts. | `docs/especificacoes/2026-12-19-skill-portatil.md` |
| `cenarios.py` | Planilha de mapeamento (`regras`); pasta de execução (`referencias`); `cenarios.json` e modelo em `docs/` (`gerar`); `cenarios.json` e lote (`xmls`); `cenarios.json` e CSVs do ERP (`consultas`, `registros`); CSV da Q16 e planilha de mapeamento (`conferir-ncm`); planilha em uso (`acrescentar`) | `regras` e `referencias`: JSON; `gerar`: a planilha `.xlsx` com as abas Orientação, Painel de Gestão (fórmulas montadas para as empresas, responsáveis e pessoas) e Cenários de testes; `xmls`: `<chave>.xml` e `indice.csv`; `consultas`: `.sql`; `registros`: o `cenarios.json` com os registros; `acrescentar`: planilha nova, sem tocar na atual. Pessoa física sai sem CPF | `skills/cenarios-de-teste/` |
| `cenarios_erp.py` | — | Montagem das consultas e escolha dos registros, usadas pelo `cenarios.py` | `docs/especificacoes/2026-12-24-cenarios-de-teste.md` |
| `cfop.py` | Página do Anexo II do Convênio s/nº de 1970 (tabela de CFOP), salva do site do CONFAZ | `dados/cfop.json`: a descrição oficial de cada CFOP, que o `gerar.py` usa na coluna DESC_OP da Jornada. Não acessa a rede. Rodar de novo quando um Ajuste SINIEF mudar o anexo | `ESPECIFICACAO-GERAR.md` |
| `xlsx.py` | — | Gravação do `.xlsx` a partir de uma cópia do modelo, sem tocar no original, e conferência do pacote gravado | `ESPECIFICACAO-GERAR.md` |
| `comum.py` | — | Funções compartilhadas (números, textos, leitura dos arquivos) | — |

O formato de `itens.jsonl` está em `ESQUEMA.md`. O dicionário das colunas da planilha está em `dados/campos.json`. Os textos que o `consultar.py fiscal` escreve para o Fiscal, um por tipo de pendência, estão em `dados/perguntas.json`, ainda para revisão do Sergio.

## Regras do motor

- **Ausência não é zero.** Tag ausente no XML fica ausente na saída.
- **Valores como texto.** O que vem do XML é guardado como veio; a conta usa decimal com arredondamento de meio para cima.
- **Mesma entrada, mesmos bytes.** As saídas são determinísticas, para permitir comparação entre execuções.
- **Nada de cliente no código.** CNPJ, caminhos e recortes entram por argumento.
- **Modo isolado.** Rodar sempre com `python3 -I`: os scripts leem arquivos recebidos de terceiros.
- **O motor não decide enquadramento.** Ele mostra o que os documentos trazem e o que a planilha prevê. O `gerar.py` propõe linhas, e cada célula leva um estado em `estado.jsonl`: O (observado no XML), S (sugerido, com o motivo) ou P (pendente, vazia na planilha). Quem decide é o Fiscal.
- **O gerador não grava planilha duvidosa.** Antes de gravar, ele confere que nenhum item cai em duas linhas, que nenhum item sem o tributo cai em linha, e relê o arquivo gravado. Se algo falhar, sai com código 4 e não deixa arquivo.

## Testes

```text
python3 -I motor/testes/test_filtrar.py
python3 -I motor/testes/test_extrair.py
python3 -I motor/testes/test_planilha.py
python3 -I motor/testes/test_conferir.py
python3 -I motor/testes/test_xlsx.py
python3 -I motor/testes/test_gerar.py
python3 -I motor/testes/test_cfop.py
python3 -I motor/testes/test_consultar.py
python3 -I motor/testes/test_cenarios.py
python3 -I motor/testes/test_plugin.py
```

Todos de uma vez: `for t in motor/testes/test_*.py; do python3 -I "$t" || exit 1; done`.

Todos os dados dos testes são fictícios e montados nos próprios arquivos de teste. `test_plugin.py` confere o empacotamento do plugin (os dois JSON de `.claude-plugin/`, os caminhos citados em `skills/` e que a skill não cita `clientes/`).

Para experimentar o motor e a skill sem dado de cliente, `testes/lote_ficticio.py` grava um ZIP de XMLs inventados: `python3 -I motor/testes/lote_ficticio.py <destino.zip> [--so-uma-filial]`.

## O que ainda não existe

- Abertura da planilha gerada no Excel, conferida à mão (as 9 perguntas da `ESPECIFICACAO-GERAR.md`).
- Leitura de NFS-e.
- Servidor MCP. Ver `conhecimento/60-projeto/roteiro.md`.

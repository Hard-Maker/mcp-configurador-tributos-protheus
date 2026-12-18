# Motor

Scripts que leem documentos fiscais e a planilha de mapeamento, e devolvem arquivos JSON, JSONL e TSV para pessoas e assistentes de IA trabalharem. Python 3.10 ou superior, só biblioteca padrão. Nenhum dado de cliente fica nesta pasta.

O método que os scripts implementam está em `conhecimento/50-metodo/`.

## Sequência

Rodar na raiz do repositório. `<exec>` é a pasta de execução do cliente, em `clientes/<cliente>/execucao`.

```text
python3 -I motor/extrair.py <zip-ou-pasta-de-xml> <cnpj-da-filial> <exec>
python3 -I motor/planilha.py <planilha.xlsx> <exec>/planilha
python3 -I motor/conferir.py <exec> [--planilha <pasta>] [--piloto CFOP:UF_ORIGEM:UF_DESTINO]
python3 -I motor/retrospectiva.py <exec> <data-de-corte AAAA-MM-DD> [--recorte-cst CFOP:UF_ORIGEM:UF_DESTINO]
python3 -I motor/mapa.py <exec> [--uf percurso|detalhada]
python3 -I motor/localizar.py <zip-ou-pasta-de-xml> "Z0252 / 2" [--inventario <exec>/inventario.json] [--xml]
```

`extrair.py` e `mapa.py` bastam para gerar o mapa tributário de um lote. `planilha.py`, `conferir.py` e `retrospectiva.py` servem para comparar o lote com uma planilha já preenchida.

## O que cada script faz

| Script | Entrada | Saída | Método |
| --- | --- | --- | --- |
| `extrair.py` | ZIP ou pasta com XMLs; CNPJ da filial | `itens.jsonl` (um item por linha), `inventario.json`, `resumo.json`, `cte.jsonl` | `leitura-do-xml` |
| `localizar.py` | Referência de um item ("Z0252 / 2") | O documento e o item, para conferência | `leitura-do-xml` |
| `planilha.py` | Planilha de mapeamento `.xlsx` | `layout.json`, `jornada.json`, `regras_ncm.json`, `listas.json`, `csts.json`, `iss.json` | `40-planilha-modelo` |
| `conferir.py` | Pasta de execução com `itens.jsonl` e `planilha/` | `conferencia/`: `ncm.json`, `extras.json`, `jornada.json`, `sem_linha.json`, `vinculos.jsonl`, `tributos.json`, `vinculos_tributos.jsonl`, `piloto.jsonl`, `comparacao.json` | `reconstrucao-de-aliquotas-por-ncm`, `triagem-da-jornada`, `memoria-de-calculo` |
| `retrospectiva.py` | Pasta de execução e data de corte | `retrospectiva.json` | `retrospectiva-temporal` |
| `mapa.py` | Pasta de execução | `mapa/`: `cenarios.json`, `mapa-<tipo>.tsv` (28 colunas), `resumo.json` | `criterios-de-cenario`, `mapa-tributario-por-cenario` |
| `comum.py` | — | Funções compartilhadas (números, textos, leitura dos arquivos) | — |

O formato de `itens.jsonl` está em `ESQUEMA.md`. O dicionário das colunas da planilha está em `dados/campos.json`.

## Regras do motor

- **Ausência não é zero.** Tag ausente no XML fica ausente na saída.
- **Valores como texto.** O que vem do XML é guardado como veio; a conta usa decimal com arredondamento de meio para cima.
- **Mesma entrada, mesmos bytes.** As saídas são determinísticas, para permitir comparação entre execuções.
- **Nada de cliente no código.** CNPJ, caminhos e recortes entram por argumento.
- **Modo isolado.** Rodar sempre com `python3 -I`: os scripts leem arquivos recebidos de terceiros.
- **O motor não decide enquadramento.** Ele mostra o que os documentos trazem e o que a planilha prevê.

## Testes

```text
python3 -I motor/testes/test_extrair.py
python3 -I motor/testes/test_planilha.py
python3 -I motor/testes/test_conferir.py
```

Todos os dados dos testes são fictícios e montados nos próprios arquivos de teste.

## O que ainda não existe

- Gerador da planilha preenchida.
- Leitura de NFS-e.
- Servidor MCP e skill. Ver `conhecimento/60-projeto/roteiro.md`.

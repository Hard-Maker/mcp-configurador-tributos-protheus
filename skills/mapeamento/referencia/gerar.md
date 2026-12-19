# Gerar a planilha e o mapa de um lote

`<plugin>` é a pasta do plugin indicada no SKILL.md. Troque o marcador por ela antes de rodar qualquer comando, mantendo as aspas.

Do lote de XMLs à planilha preenchida, ao mapa tributário e às pendências para o Fiscal. Os comandos usam `python3`; troque pelo comando descoberto (`python.md`). `<exec>` é a pasta de execução, dentro da pasta de trabalho (caminho absoluto se a pasta de trabalho não for a pasta em que o Claude Code foi aberto). Cada comando roda sozinho, sem `cd ... &&` (SKILL.md).

## 1. O que pedir ao analista

Pergunte só o que faltar:

- **Lote:** o ZIP ou a pasta com os XMLs, de uma filial e de um período.
- **CNPJ da filial:** 14 posições; pontos, barra e hífen são aceitos e tirados pelo motor.
- **Nome do cliente:** curto. Ele vira o nome da aba "`<nome> - Jornada Unificada`", que o Excel limita a 31 caracteres: o nome tem no máximo 11, sem `: \ / ? * [ ]` e sem começar por apóstrofo. Ele também dá nome ao arquivo da planilha.
- **Código da filial no ERP** (por exemplo `0101`): preenche a coluna FILIAL. Sem ele, a coluna fica em branco e vira pendência de cadastro.
- **Rótulo** da pasta de execução, se o analista quiser um.

## 2. Ler o lote

Confira a pasta de trabalho (SKILL.md), escolha a pasta de execução nova e rode:

```text
python3 -I -B "<plugin>/motor/extrair.py" "<lote>" "<cnpj>" "<exec>"
```

O script só lê o lote e grava `itens.jsonl`, `inventario.json`, `resumo.json` e `cte.jsonl` em `<exec>`. A saída na tela já traz arquivos por tratamento e documentos por grupo. Código 1 é lote que não pôde ser lido (a mensagem diz por quê); código 2, uso errado.

## 3. Escopo e confirmação

Monte o escopo com a saída do `extrair.py` e com `<exec>/resumo.json` (é um resumo; pode ler). Do `inventario.json`, só contagens:

```text
grep -o '"motivo": "[^"]*"' "<exec>/inventario.json" | sort | uniq -c | sort -rn
```

Mostre ao analista, em poucas linhas:

- **Arquivos:** XMLs no lote, documentos incluídos, e os que ficaram de fora por motivo (cancelados, repetidos, homologação, malformados...). Período (`periodo`).
- **Filial:** CNPJ, documentos por grupo (`por_grupo`): `PROPRIA_SAIDA` e `NFCE_SAIDA` (saídas da filial), `PROPRIA_ENTRADA` (entradas emitidas pela filial), `TERCEIROS` e `NFCE_TERCEIROS` (notas de fornecedor).
- **Outra filial ou CNPJ:** `por_sentido.REVISAR` e `revisar` contam as notas em que a filial não é emitente nem destinatária. Para ver de quem são:

  ```text
  grep '"sentido":"REVISAR"' "<exec>/itens.jsonl" | grep -o '"emit":{"CNPJ":"[0-9A-Z]*"' | sort | uniq -c
  ```

  Hoje o `gerar.py` não grava a planilha quando o lote tem essas notas (sai com código 4, "valor fora da lista tbListaEntradaSaida"). **Não rode `gerar.py` nem `consultar.py` nesse lote**, mesmo que o analista já tenha dito que confirma o escopo: a confirmação dele não cobre uma geração que se sabe que vai parar. Pare no escopo, diga quantas notas e de qual CNPJ, e peça um lote só desta filial; ofereça uma execução para cada filial, cada uma com o seu lote. Não separe os XMLs você mesmo. O mapa (`mapa.py`) roda mesmo assim, se o analista quiser só o mapa; então diga que não haverá planilha nem pendências para o Fiscal.
- **Notas de compra** (`TERCEIROS`, `NFCE_TERCEIROS`): entram no mapa e em `geracao/candidatos_terceiros.json`, mas não geram linhas de ENTRADA. Vira a pendência `TERCEIROS_CFOP_INTERNO`.
- **CT-e** (`cte.documentos`): só no inventário e no mapa, em `mapa/mapa-cte.tsv`.
- **NFS-e:** o motor não lê. Aparecem como `REJEITADO` com motivo "raiz não reconhecida (...)" com nome de NFS-e (`CompNfse`, `Nfse`, `NFSe`...). Diga quantos arquivos são.
- **Sem nota própria** (nenhum grupo `PROPRIA_*` ou `NFCE_SAIDA`): a Jornada Unificada sai vazia; só a aba Regras por NCM é preenchida.
- **O que vai rodar:** `mapa.py`, `gerar.py`, `consultar.py resumo` e `consultar.py fiscal`, na pasta `<exec>`.
- **Parâmetros:** o `<exec>/parametros.json` que você vai gravar:

  ```json
  {
    "cliente": "<nome curto>",
    "filiais": {"<cnpj com 14 posições, sem pontuação>": "<código da filial>"}
  }
  ```

  Sem código da filial, grave só `cliente`. Outras chaves (`status_inicial`, `descricoes_cfop`, `descricoes_ncm`) só se o analista pedir.

Escreva o escopo e o `parametros.json` na conversa, em texto, antes de gravar qualquer arquivo e antes de rodar o `mapa.py`. Espere a confirmação. Se o analista já a deu no próprio pedido (numa execução sem interação, por exemplo), diga numa linha que segue com a confirmação do pedido e continue; o escopo e os parâmetros aparecem do mesmo jeito. Só depois grave o `parametros.json`.

## 4. Gerar

```text
python3 -I -B "<plugin>/motor/mapa.py" "<exec>"
python3 -I -B "<plugin>/motor/gerar.py" "<exec>"
```

O `gerar.py` usa o modelo do plugin, `"<plugin>/docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx"`, e nunca o altera. Lê `<exec>/parametros.json` e grava em `<exec>/geracao/`.

| Código | O que houve | O que fazer |
| --- | --- | --- |
| 0 | Planilha gravada. | Siga para o passo 5. |
| 2 | Uso ou dado de entrada: nome de cliente que não cabe na aba, parâmetro de tipo errado, UF da filial indeterminada ou com mais de uma UF (CNPJ errado, ou lote de outra filial), `itens.jsonl` vazio, saída já existente. | Mostre a mensagem. Corrija com o analista o que for dele (nome, CNPJ, lote). Saída já existente: rode de novo com `--substituir` só se for a geração anterior desta mesma pasta e o analista concordar. |
| 3 | O modelo mudou durante a geração. | Rode de novo. Se repetir, o plugin está corrompido: o analista atualiza ou reinstala o plugin. |
| 4 | A verificação do gerador falhou: a planilha **não** foi gravada; os arquivos de apoio sim. | Rode `consultar.py resumo`: ele começa dizendo por quê. Caso conhecido: notas de outra filial no lote (passo 3). Outro motivo: é falha do motor; mostre a mensagem e diga que vai para o Sergio. Não entregue planilha. |
| 5 | O modelo do plugin não tem a assinatura esperada. | O analista atualiza o plugin; se continuar, avisar o Sergio. |

Erro do `mapa.py` (código diferente de 0): mostre a mensagem; o mapa não saiu.

## 5. Resumo e pendências

```text
python3 -I -B "<plugin>/motor/consultar.py" resumo "<exec>"
python3 -I -B "<plugin>/motor/consultar.py" fiscal "<exec>"
```

O `resumo` traz escopo, linhas por aba e tributo, pendências por tipo, células por estado, avisos e verificações. O `fiscal` grava `<exec>/pendencias-para-o-fiscal.md` (veja `pendencias.md`) e recusa, com código 2, a geração que parou na verificação.

## 6. Entrega

Na conversa, curto:

- documentos lidos e período; linhas geradas por aba; células O, S e P; pendências por tipo (os maiores primeiro); avisos do `resumo`;
- o que o motor não atendeu neste lote (compras, CT-e, NFS-e, outra filial), como no escopo;
- o `parametros.json` usado (cliente e código da filial), numa linha;
- os padrões provisórios que pesaram (abaixo);
- onde estão os arquivos:
  - planilha: `<exec>/geracao/<cliente> - Mapeamento Configurador de Tributos.xlsx`;
  - mapa tributário: `<exec>/mapa/mapa-<tipo>.tsv` e `<exec>/mapa/resumo.json`;
  - para o Fiscal: `<exec>/pendencias-para-o-fiscal.md`;
  - oficiais, ao lado da planilha: `geracao/pendencias.tsv` e `geracao/estado.jsonl`.

## Padrões provisórios (D1 a D7)

O gerador segue padrões que ainda esperam decisão do Sergio (`"<plugin>/motor/ESPECIFICACAO-GERAR.md"`, §11.2). Avise só os que pesaram no lote:

| # | Padrão de hoje | Quando avisar |
| --- | --- | --- |
| D1 | O `.xlsx` não mostra o estado das células; ele está em `estado.jsonl` e `pendencias.tsv`. | Sempre, numa linha. |
| D2 | Produto com dois tratamentos na mesma operação vira `PERFIL_INSEPARAVEL` e não entra em linha. | Quando houver `PERFIL_INSEPARAVEL`: esses itens ficam sem linha até o Fiscal definir o separador. |
| D3 | Status inicial "Aguardando Validação Fiscal" em toda linha. | Sempre, numa linha. |
| D4 | IPI na base do ICMS: memória com "+ VAL:IPI", como sugestão S, com a pergunta C1. | Quando a primeira contagem abaixo der mais que zero. |
| D5 | DIFAL e FECPIC entram por padrão (`--sem-difal` tira). | Quando houver linha de DIFAL ou FECPIC. Só rode com `--sem-difal` se o analista pedir. |
| D6 | Perfil de UF de IBS e CBS pela regra de cobertura; a equipe costuma usar 000002 (todas as UFs). | Quando houver linha de CBSFED, IBSEST ou IBSMUN. |
| D7 | NF-e e NFC-e do mesmo produto no IPI 5102 e 5405 viram `PERFIL_INSEPARAVEL`. | Quando a segunda contagem abaixo mostrar CFOP 5102 ou 5405. |

```text
grep -c 'VAL:IPI' "<exec>/geracao/estado.jsonl"
grep -o 'tratamentos em IPI [^ ]* CFOP [0-9]*' "<exec>/geracao/pendencias.tsv" | sort | uniq -c
```

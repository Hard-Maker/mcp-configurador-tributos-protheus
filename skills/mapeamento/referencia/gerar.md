# Gerar a planilha e o mapa de um lote

`<plugin>` é a pasta do plugin indicada no SKILL.md. Troque o marcador por ela antes de rodar qualquer comando, mantendo as aspas.

Do lote de XMLs ao lote filtrado da filial, e dele à planilha preenchida, ao mapa tributário e às pendências para o Fiscal. Os comandos usam `python3`; troque pelo comando descoberto (`python.md`). `<exec>` é a pasta de execução, dentro da pasta de trabalho (caminho absoluto se a pasta de trabalho não for a pasta em que o Claude Code foi aberto). Cada comando roda sozinho, sem `cd ... &&` (SKILL.md).

## 1. O que pedir ao analista

Antes de rodar qualquer script, confira se já tem os três itens obrigatórios:

- **Lote:** o ZIP ou a pasta com os XMLs de um período. Pode trazer notas de outras filiais: o filtro do passo 2 as separa.
- **CNPJ da filial:** 14 posições; pontos, barra e hífen são aceitos e tirados pelo motor.
- **Nome do cliente:** curto. Ele vira o nome da aba "`<nome> - Jornada Unificada`", que o Excel limita a 31 caracteres: o nome tem no máximo 11, sem `: \ / ? * [ ]` e sem começar por apóstrofo. Ele também dá nome ao arquivo da planilha.

E dos dois opcionais:

- **Código da filial no ERP** (por exemplo `0101`): preenche a coluna FILIAL. Sem ele, a coluna fica em branco e vira pendência de cadastro.
- **Rótulo** da pasta de execução, se o analista quiser um.

Ao pedir o lote, diga o que ele precisa ter para cobrir as entradas: as **notas de compra dos fornecedores** e os **CT-e**. Sem eles as entradas não são mapeadas, e isso só aparece nos testes. `[observado]` Não segura o fluxo: se não vierem, diga na entrega.

Faltando lote, CNPJ ou nome do cliente, não rode nada: devolva numa mensagem só a lista do que falta (com o limite do nome) e pare. Faltando só os opcionais, siga e diga na entrega o que ficou sem eles.

## 2. Filtrar e ler o lote

Este passo roda sempre, sem esperar confirmação. Confira a pasta de trabalho (SKILL.md), escolha a pasta de execução nova e rode primeiro o filtro:

```text
python3 -I -B "<plugin>/motor/filtrar.py" "<lote>" "<cnpj>" "<exec>"
```

O filtro lê o lote original sem alterá-lo e grava em `<exec>`:

- `lote-filtrado.zip`: só os XMLs em que o CNPJ é **emitente ou destinatário** (NF-e e NFC-e), os CT-e em que a filial é qualquer parte (emitente, remetente, expedidor, recebedor, destinatário ou tomador) e os eventos dessas notas;
- `filtro.json`: o que ficou e o que saiu, por motivo, e `cnpjs_fora`, os emitentes das notas que saíram. É um resumo; pode ler;
- `filtro-entradas.jsonl`: a decisão de cada arquivo do lote, uma por linha. Não leia inteiro; para um arquivo, `grep` pelo nome dele.

| Código | O que houve | O que fazer |
| --- | --- | --- |
| 0 | Lote filtrado gravado. | Rode o `extrair.py` sobre ele. |
| 1 | Lote ilegível ou CNPJ inválido. | Mostre a mensagem e peça o dado certo. Pare. |
| 2 | Uso errado, ou a pasta de execução já tem saída. | Use uma pasta de execução nova. |
| 3 | Nenhum documento com esse CNPJ. | Pare e devolva: o CNPJ digitado e os emitentes mais frequentes do lote (a saída na tela e `cnpjs_fora`). Provável CNPJ errado ou lote de outra filial: pergunte qual é. |

Com código 0, rode a extração **sobre o lote filtrado**, nunca sobre o original:

```text
python3 -I -B "<plugin>/motor/extrair.py" "<exec>/lote-filtrado.zip" "<cnpj>" "<exec>"
```

Ele grava `itens.jsonl`, `inventario.json`, `resumo.json` e `cte.jsonl` em `<exec>`. As referências dos itens (`Z0004 / 1`) passam a ser posições do `lote-filtrado.zip`: é esse o lote do `localizar.py` (`explicar.md`). Código 1 é lote que não pôde ser lido (a mensagem diz por quê); código 2, uso errado.

## 3. Escopo

Monte o escopo com a saída dos dois scripts, `<exec>/filtro.json` e `<exec>/resumo.json`. Do `inventario.json`, só contagens:

```text
grep -o '"motivo": "[^"]*"' "<exec>/inventario.json" | sort | uniq -c | sort -rn
```

Mostre ao analista, em poucas linhas:

- **Filtro:** entradas do lote original, quantas ficaram (`arquivos.mantidos`), a filial como emitente e como destinatária (`mantidos_por_papel`), e o que saiu por decisão: `OUTRO_CNPJ` (notas de outra filial ou de outros CNPJs, com os emitentes de `cnpjs_fora`), `EVENTO_SEM_NOTA` e `NAO_LIDO` (pastas, arquivos que não são XML, vazios, malformados, NFS-e). Diga que o lote original não foi alterado.
- **Arquivos:** documentos incluídos pelo `extrair.py`, e os que ficaram de fora por motivo (cancelados, repetidos, homologação...). Diga quantas canceladas havia na pasta. Período (`periodo`).
- **Filial:** CNPJ, documentos por grupo (`por_grupo`): `PROPRIA_SAIDA` e `NFCE_SAIDA` (saídas da filial), `PROPRIA_ENTRADA` (entradas emitidas pela filial), `TERCEIROS` e `NFCE_TERCEIROS` (notas de fornecedor, inclusive transferência recebida de outra filial).
- **Notas de compra** (`TERCEIROS`, `NFCE_TERCEIROS`): entram no mapa e em `geracao/candidatos_terceiros.json`, mas não geram linhas de ENTRADA. Vira a pendência `TERCEIROS_CFOP_INTERNO`.
- **CT-e** (`cte.documentos`): só no inventário e no mapa, em `mapa/mapa-cte.tsv`.
- **NFS-e:** o motor não lê. No filtro aparecem como `NAO_LIDO` com motivo "raiz não reconhecida (...)" com nome de NFS-e (`CompNfse`, `Nfse`, `NFSe`...). Diga quantos arquivos são.
- **Sem nota própria** (nenhum grupo `PROPRIA_*` ou `NFCE_SAIDA`): a Jornada Unificada sai vazia; só a aba Regras por NCM é preenchida.
- **Parâmetros:** o `<exec>/parametros.json` que vai gravar:

  ```json
  {
    "cliente": "<nome curto>",
    "filiais": {"<cnpj com 14 posições, sem pontuação>": "<código da filial>"}
  }
  ```

  Sem código da filial, grave só `cliente`. Outras chaves (`status_inicial`, `descricoes_cfop`, `descricoes_ncm`) só se o analista pedir.

Escreva o escopo e o `parametros.json` na conversa e **siga sem esperar confirmação**: grave o `parametros.json` e vá para o passo 4. Pare aqui só se:

- `por_sentido.REVISAR` aparecer no `resumo.json` (nota da filial sem `tpNF` 0 ou 1, ou outro caso que o filtro não separa): o `gerar.py` sairia com código 4. Diga quantas notas e quais (`revisar`), rode só o `mapa.py` e diga que não haverá planilha nem pendências para o Fiscal;
- o `extrair.py` não incluiu nenhum documento (`total.documentos` zero): devolva os motivos da contagem acima.

## 4. Gerar

```text
python3 -I -B "<plugin>/motor/mapa.py" "<exec>"
python3 -I -B "<plugin>/motor/gerar.py" "<exec>"
```

O `gerar.py` usa o modelo do plugin, `"<plugin>/docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx"`, e nunca o altera. Lê `<exec>/parametros.json` e grava em `<exec>/geracao/`.

| Código | O que houve | O que fazer |
| --- | --- | --- |
| 0 | Planilha gravada. | Siga para o passo 5. |
| 2 | Uso ou dado de entrada: nome de cliente que não cabe na aba, parâmetro de tipo errado, UF da filial indeterminada ou com mais de uma UF (CNPJ errado), `itens.jsonl` vazio, saída já existente. | Mostre a mensagem. Corrija com o analista o que for dele (nome, CNPJ, lote). Saída já existente: rode de novo com `--substituir` só se for a geração anterior desta mesma pasta e o analista concordar. |
| 3 | O modelo mudou durante a geração. | Rode de novo. Se repetir, o plugin está corrompido: o analista atualiza ou reinstala o plugin. |
| 4 | A verificação do gerador falhou: a planilha **não** foi gravada; os arquivos de apoio sim. | Rode `consultar.py resumo`: ele começa dizendo por quê. Caso conhecido: nota com sentido `REVISAR` (passo 3). Outro motivo: é falha do motor; mostre a mensagem e diga que vai para o Sergio. Não entregue planilha. |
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
- o que o filtro tirou do lote (outros CNPJs, NFS-e, arquivos ilegíveis) e o que o motor não atendeu (compras, CT-e), como no escopo;
- na aba Regras por NCM, quantas linhas levam VALIDAR na descrição (a linha "com VALIDAR na descrição" do `resumo`): são as que o XML não confirma (alíquota do Imposto de Importação, MVA do ICMS-ST) ou que repetem o cenário com alíquota, MVA ou pauta diferente. Cada uma tem a sua pergunta no arquivo do Fiscal. A descrição dessa aba é a do produto na nota, não a oficial da NCM;
- o aviso `NCM_SEM_REGRA_NA_JORNADA`, se aparecer: a aba Regras por NCM tem FCP próprio (FECPIC) ou FCP-ST (FCPST) e o gerador não monta a regra desses tributos na Jornada Unificada;
- o `parametros.json` usado (cliente e código da filial), numa linha;
- os padrões provisórios que pesaram (abaixo);
- onde estão os arquivos:
  - lote filtrado: `<exec>/lote-filtrado.zip` e o que saiu dele em `<exec>/filtro.json`;
  - planilha: `<exec>/geracao/<cliente> - Mapeamento Configurador de Tributos.xlsx`;
  - mapa tributário: `<exec>/mapa/mapa-<tipo>.tsv` e `<exec>/mapa/resumo.json`;
  - para o Fiscal: `<exec>/pendencias-para-o-fiscal.md`;
  - oficiais, ao lado da planilha: `geracao/pendencias.tsv` e `geracao/estado.jsonl`.

Feche com uma pergunta (`AskUserQuestion`): "Quer que eu gere também a planilha de cenários de testes?". Ela é opcional: sem o sim do analista, não gere; diga que o comando fica disponível a qualquer momento. Ela organiza os testes do Configurador no ambiente do cliente: a consultoria inclui os pedidos de venda sem faturar e o cliente testa o que depende de faturamento, transmissão ou entrada. Se o analista aceitar, siga a skill `cenarios-de-teste` (`/configurador-tributos:cenarios-de-teste`) com as pastas de execução já gravadas. Ela usa as planilhas de mapeamento depois da validação do Fiscal (regras validadas em vermelho); se ainda não houver validação, diga que os cenários sairão de todas as linhas.

## Padrões provisórios (D1 a D7)

O gerador segue padrões que ainda esperam decisão do Sergio (`"<plugin>/motor/ESPECIFICACAO-GERAR.md"`, §11.2). Avise só os que pesaram no lote:

| # | Padrão de hoje | Quando avisar |
| --- | --- | --- |
| D1 | O `.xlsx` não mostra o estado das células; ele está em `estado.jsonl` e `pendencias.tsv`. | Sempre, numa linha. |
| D2 | Produto com dois tratamentos na mesma operação vira `PERFIL_INSEPARAVEL` e não entra em linha. | Quando houver `PERFIL_INSEPARAVEL`: esses itens ficam sem linha até o Fiscal definir o separador. |
| D3 | Status inicial "Aguardando Validação Fiscal" nas linhas da Jornada Unificada e "Regra Criada, Pendente Validação" nas de Regras por NCM. | Sempre, numa linha. |
| D4 | IPI na base do ICMS: memória com "+ VAL:IPI", como sugestão S, com a pergunta C1. | Quando a primeira contagem abaixo der mais que zero. |
| D5 | DIFAL e FCPCMP (o FCP do diferencial) entram por padrão (`--sem-difal` tira). | Quando houver linha de DIFAL ou FCPCMP. Só rode com `--sem-difal` se o analista pedir. |
| D6 | Perfil de UF de IBS e CBS pela regra de cobertura; a equipe costuma usar 000002 (todas as UFs). | Quando houver linha de CBSFED, IBSEST ou IBSMUN. |
| D7 | NF-e e NFC-e do mesmo produto no IPI 5102 e 5405 viram `PERFIL_INSEPARAVEL`. | Quando a segunda contagem abaixo mostrar CFOP 5102 ou 5405. |

```text
grep -c 'VAL:IPI' "<exec>/geracao/estado.jsonl"
grep -o 'tratamentos em IPI [^ ]* CFOP [0-9]*' "<exec>/geracao/pendencias.tsv" | sort | uniq -c
```

# Plano de implementação: skill portátil (plugin do Claude Code)

> **Para quem executa:** cada tarefa é feita por um subagente e revista por outro antes da seguinte (superpowers:subagent-driven-development). Passos com caixa de marcação (`- [ ]`).

**Objetivo:** plugin `configurador-tributos` com a skill `mapeamento`, que leva o motor e o cofre ao analista no Claude Code.

**Arquitetura:** a raiz do repositório é a raiz do plugin e do catálogo. A skill é texto (`SKILL.md` e as referências) que chama os scripts do motor pelo caminho `${CLAUDE_PLUGIN_ROOT}/motor/…`. O único código novo é `motor/consultar.py`, só de leitura sobre as saídas de uma execução, com a tabela `motor/dados/perguntas.json`.

**Tecnologia:** Python 3.10+, só biblioteca padrão, testes com `unittest`; plugin do Claude Code.

**Especificação:** `docs/especificacoes/2026-12-19-skill-portatil.md`. Ler antes de cada tarefa.

## Restrições globais

- Python 3.10 ou superior, só biblioteca padrão. Rodar sempre com `python3 -I` (e `-B` quando o script estiver no cache do plugin).
- `extrair.py`, `planilha.py`, `conferir.py`, `mapa.py`, `gerar.py`, `xlsx.py`, `localizar.py` e `comum.py` **não mudam**.
- Mesma entrada, mesmos bytes: toda saída de `consultar.py` é determinística (ordenação explícita, JSON com `sort_keys` quando for JSON).
- Nenhum dado de cliente em código, testes ou textos. Testes só com dados fictícios. **Não ler nada em `clientes/`.**
- Textos para pessoas em português, no tom dos documentos do projeto: frases diretas, sem jargão desnecessário.
- Códigos de saída de `consultar.py`: 0 ok; 2 uso ou execução incompleta (a mensagem diz qual arquivo falta e qual script o produz).
- **Git:** nenhum subagente roda `git add`, `commit` ou `push`. Ao fim do plano, a sessão principal propõe os commits ao Sergio, e quem roda o git é um subagente Haiku (regra do `CLAUDE.md`).
- Rodar todos os testes do motor ao fim de cada tarefa: `for t in motor/testes/test_*.py; do python3 -I "$t" || exit 1; done`.

## Pontos a vigiar na revisão

1. Execução só com `extrair.py` e `mapa.py`, sem `geracao/`: `consultar.py` sai com código 2 e diz "rode motor/gerar.py", sem erro do Python (teste na tarefa 2).
2. Geração que terminou com código 4 (`resumo.verificacoes.ok == false`, sem `.xlsx`): o `resumo` avisa em primeiro lugar que a planilha não foi gravada e por quê (teste na tarefa 2).
3. Pendência `CAMPO_FISCAL` de coluna sem texto na tabela: usa a pergunta do próprio motor e não falha. Tipo de pendência fora da tabela: falha com código 2, nomeando o tipo (testes na tarefa 3).
4. Lote sem nenhuma pendência de um tipo, ou sem pendência alguma: `pendencias-para-o-fiscal.md` sai válido e diz que não há (teste na tarefa 3).
5. Caminho com espaço, parênteses e acento (Windows; o modelo se chama "(Cliente) - …"): todo caminho na skill vem entre aspas duplas (teste na tarefa 5, em `test_plugin.py`).

---

### Tarefa 1: esqueleto do plugin e teste de empacotamento

**Arquivos:**
- Criar: `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`
- Teste: `motor/testes/test_plugin.py`

**Interfaces:**
- Produz: `motor/testes/test_plugin.py`, que as tarefas 5 e 7 ampliam. Constantes `RAIZ` (raiz do repositório) e `SKILLS = RAIZ/skills`.

- [ ] **Passo 1: escrever `test_plugin.py`** (unittest, mesmo cabeçalho de comentário dos outros testes) com:
  - `test_manifestos_coerentes`: os dois JSON são válidos; `plugin.json["name"] == "configurador-tributos"`; `marketplace.json["name"] == "configurador-tributos-protheus"`; `marketplace.json` tem `owner.name` e um único plugin com `name == "configurador-tributos"` e `source == "./"`; `version` existe no `plugin.json` e **não** existe na entrada do catálogo.
  - `test_caminhos_da_skill_existem`: todo `${CLAUDE_PLUGIN_ROOT}/<caminho>` encontrado em arquivos `.md` sob `skills/` aponta para um arquivo ou pasta que existe em `RAIZ`. Passa vazio enquanto `skills/` não existir.
  - `test_skill_nao_cita_clientes`: nenhum arquivo sob `skills/` contém `clientes/`.
- [ ] **Passo 2:** rodar `python3 -I motor/testes/test_plugin.py`. Esperado: falha por falta dos manifestos.
- [ ] **Passo 3: criar os manifestos.** `plugin.json`: `name`, `version` "0.1.0", `description` em português (uma frase), `author.name` "Sergio Artero". `marketplace.json`: `name`, `owner.name` "Sergio Artero", `plugins` com a entrada acima e `description`.
- [ ] **Passo 4:** rodar o teste. Esperado: OK. Rodar `claude plugin validate .` se o comando `claude` existir no ambiente; anotar o resultado no relatório. Se não existir, dizer isso.

### Tarefa 2: `motor/consultar.py`, leitura das saídas

**Arquivos:**
- Criar: `motor/consultar.py`
- Teste: `motor/testes/test_consultar.py`

**Interfaces:**
- Consome: as saídas de `gerar.py` descritas em `motor/ESPECIFICACAO-GERAR.md` §2 e §7 (`resumo.json`, `linhas.json`, `estado.jsonl`, `pendencias.tsv`); `comum.ler_json`.
- Produz (usado pelas tarefas 3, 4 e 5):
  - `class ExecucaoIncompleta(Exception)`: mensagem em português com o arquivo que falta e o script que o produz.
  - `carregar_geracao(pasta_execucao: str, saida: str | None = None) -> dict` com as chaves `pasta`, `resumo`, `linhas` (por `id`), `pendencias` (lista de dict, colunas do TSV, `itens` e `documentos` como int) e `celulas` (dict `id da pendência -> registro de estado.jsonl` para os registros com estado P). `saida` padrão: `<pasta_execucao>/geracao`. O `id` da pendência de célula é recomputado com `gerar._sha1([aba, celula, regra])`, como em `gerar.pendencias_de_celulas`.
  - `agrupar_pendencias(geracao: dict, tipo=None, tributo=None, coluna=None, cfop=None) -> list[dict]`: grupos com as chaves `tipo`, `coluna`, `cabecalho`, `tributo`, `pendencias` (quantidade), `itens`, `documentos`, `exemplos` (até 3), `perguntas` (perguntas distintas do motor, até 3) e `ids`. O grupo é (tipo, coluna, tributo) para pendência de célula e (tipo, "", tributo) para as demais. O tributo vem de `linhas[linha_id]["tributo"]` (para `linha_id` com vírgulas, a primeira) e é "" quando não há linha. Ordem: tipo, tributo, coluna.
  - `texto_resumo(geracao: dict) -> str`.
  - `main(argv=None) -> int`, com os subcomandos `resumo`, `pendencias`, `estado` e `itens` (a tarefa 3 acrescenta `fiscal`, e a 4, `revisao`).
- CLI: `consultar.py resumo <exec> [--saida <pasta>]`; `consultar.py pendencias <exec> [--tipo T] [--tributo T] [--coluna C] [--cfop N] [--limite 20]`; `consultar.py estado <exec> (--celula <aba>!<célula> | --linha <id>)`; `consultar.py itens <exec> --pendencia <id>`. A saída é texto para leitura, com `--json` em `pendencias`, `estado` e `itens`.

- [ ] **Passo 1: escrever os testes.** Montar a execução fictícia com `test_gerar.preparar(pasta)` e gravar a geração com `gerar.gravar_saidas(gerar.processar(pasta, test_gerar.modelo(), gerar.ler_parametros(None)), os.path.join(pasta, "geracao"))`, como em `G11Execucao`. Testes:
  - `test_incompleta`: pasta sem `geracao/` → `carregar_geracao` levanta `ExecucaoIncompleta` com "gerar.py" na mensagem; `main(["resumo", pasta])` devolve 2 sem traceback no stderr.
  - `test_toda_pendencia_de_celula_tem_estado`: todo registro de `pendencias` com `escopo == "celula"` tem `id` em `celulas`.
  - `test_agrupamento_soma`: a soma de `pendencias` dos grupos é igual a `len(geracao["pendencias"])`; com `tipo="CAMPO_FISCAL"`, todo grupo tem `coluna` preenchida.
  - `test_filtros`: o filtro por tributo, coluna e CFOP só devolve grupos que casam.
  - `test_deterministico`: duas chamadas de `main(["pendencias", pasta, "--json"])` produzem o mesmo texto.
  - `test_geracao_bloqueada`: com `resumo["verificacoes"]["ok"] = False` regravado no fixture, `texto_resumo` começa com o aviso de que a planilha não foi gravada e lista `verificacoes.falhas`.
  - `test_estado_e_itens`: `estado --linha <id>` traz os registros daquela linha; `itens --pendencia <id>` traz os exemplos e indica como abrir cada um com `localizar.py`.
- [ ] **Passo 2:** rodar. Esperado: falha de importação.
- [ ] **Passo 3: implementar `consultar.py`.** Cabeçalho docstring no padrão dos outros scripts (uso, entradas, saídas). `texto_resumo` mostra: escopo (CNPJ, UF, filial, período, XMLs, itens), linhas por aba e tributo, pendências por tipo, avisos, situação das verificações e a lista de arquivos de `geracao/`.
- [ ] **Passo 4:** rodar este teste e todos os do motor. Esperado: OK.

### Tarefa 3: perguntas ao Fiscal e `pendencias-para-o-fiscal.md`

**Arquivos:**
- Criar: `motor/dados/perguntas.json`
- Modificar: `motor/consultar.py` (subcomando `fiscal`)
- Teste: `motor/testes/test_consultar.py`

**Interfaces:**
- Consome: `carregar_geracao` e `agrupar_pendencias` (tarefa 2).
- Produz: `TIPOS_DE_PENDENCIA` (tupla com os 18 tipos da `ESPECIFICACAO-GERAR.md` §7); `carregar_perguntas(caminho: str = PERGUNTAS_PADRAO) -> dict`; `texto_fiscal(geracao: dict, perguntas: dict) -> str`; o subcomando `consultar.py fiscal <exec>`, que grava `<exec>/pendencias-para-o-fiscal.md` e imprime o caminho.
- Formato de `perguntas.json`: `{"versao": 1, "tipos": {"<TIPO>": {"titulo": str, "pergunta": str, "impacto": str}}, "campo_fiscal": {"<COLUNA>": {"titulo": str, "pergunta": str}}}`. `impacto` diz em uma frase o que a resposta muda na planilha.

- [ ] **Passo 1: escrever os testes.**
  - `test_tabela_cobre_os_tipos`: `set(carregar_perguntas()["tipos"]) == set(TIPOS_DE_PENDENCIA)`, sem texto vazio.
  - `test_tipo_fora_da_tabela_falha`: com uma tabela sem `VIGENCIA`, `main(["fiscal", pasta, "--perguntas", <tabela>])` devolve 2 e cita `VIGENCIA`; nenhum arquivo é gravado.
  - `test_coluna_sem_texto_usa_pergunta_do_motor`: com `campo_fiscal` vazio, o arquivo sai e cada grupo `CAMPO_FISCAL` traz a pergunta do motor.
  - `test_fiscal_deterministico`: dois `fiscal` seguidos geram arquivos iguais byte a byte.
  - `test_fiscal_sem_pendencias`: com `pendencias` vazio, o texto diz que não há pendências e continua com o cabeçalho de escopo.
  - `test_fiscal_nao_inventa`: todo tipo citado no arquivo existe em `geracao["pendencias"]`.
- [ ] **Passo 2:** rodar. Esperado: falha.
- [ ] **Passo 3: escrever `perguntas.json`.** Textos para o Fiscal do cliente, partindo das perguntas que o `gerar.py` já escreve (dicionário `PERGUNTA` e textos fixos) e do `motor/dados/campos.json`. Em `campo_fiscal`, uma entrada para cada coluna que o gerador deixa P por desenho (`AM`, `AF`, `AJ` e as que aparecerem no fixture). Sem afirmação sobre o ERP que não esteja no cofre.
- [ ] **Passo 4: implementar `texto_fiscal` e o subcomando.** Estrutura do arquivo:
  - escopo (cliente, CNPJ, filial, período, XMLs);
  - como ler: O, S e P, e o lembrete de que a planilha e o `pendencias.tsv` são os arquivos oficiais;
  - um bloco por tipo na ordem de `TIPOS_DE_PENDENCIA`, com título, pergunta, impacto, total de itens e documentos e uma tabela dos grupos (tributo, coluna, itens, exemplos). `CAMPO_FISCAL` é subdividido por coluna e tributo.
  - Sem data de geração no texto: ela quebraria o "mesmos bytes".
- [ ] **Passo 5:** rodar todos os testes. Esperado: OK.
- [ ] **Passo 6: pausa para o Sergio.** A sessão principal mostra `perguntas.json` ao Sergio e aplica a revisão dele antes da tarefa 5.

### Tarefa 4: revisão de planilha pronta e `revisao.md`

**Arquivos:**
- Modificar: `motor/consultar.py` (subcomando `revisao`)
- Teste: `motor/testes/test_consultar.py`

**Interfaces:**
- Consome: `<exec>/conferencia/comparacao.json`, gravado por `conferir.executar` (`motor/conferir.py`, linhas 714–789).
- Produz: `classificar_revisao(comparacao: dict) -> dict` com as chaves `erros`, `ajustes` e `nao_conferido`, cada uma uma lista de `{"codigo", "tributo", "descricao", "quantidade", "linhas", "exemplos"}`; `texto_revisao(classificacao: dict, comparacao: dict) -> str`; o subcomando `consultar.py revisao <exec>`, que grava `<exec>/revisao.md`.
- Classificação (leitura ampla; os números da leitura estrita aparecem como informação):
  - **Erros:** `SEM_LINHA`, que são os grupos de `tributos[T].sem_linha_por_grupo`, e `jornada` para ICMS; `MAIS_DE_UMA_LINHA`, quando `itens_com_mais_de_uma_linha > 0`; `ALIQUOTA_DIVERGENTE`, de `linhas_com_aliquota_divergente`; na aba NCM, `NCM_CONFLITO`, de `ncm.chaves_com_mais_de_uma_aliquota`, `NCM_REPETIDA`, de `ncm.linhas_repetidas`, e `NCM_FALTANDO`, de `ncm.no_recorte_e_fora_da_planilha > 0`.
  - **Ajustes a verificar:** `LINHA_SEM_ITEM`, de `linhas_sem_item`; `LINHA_COM_VALIDAR`, de `linhas_com_validar`; `NCM_SEM_EVIDENCIA`, de `ncm.linhas_sem_evidencia`; `NCM_SO_FORA_DO_RECORTE`, de `ncm.linhas_so_fora_do_recorte`.
  - **Não conferido:** cada tributo com `classe == "Tributo sem leitura no XML do lote"`, mais duas entradas fixas: a aba NCM é conferida só para ICMS, e a NFC-e fica fora do universo da conferência.

- [ ] **Passo 1: escrever os testes.**
  - `test_classificacao_por_codigo`: um `comparacao` montado à mão com um caso de cada código cai na lista certa.
  - `test_nao_conferido_sempre_presente`: com `comparacao` sem problemas, `erros` e `ajustes` vazios e `nao_conferido` com as duas entradas fixas.
  - `test_ponta_a_ponta`: gerar o `.xlsx` do fixture com `gerar.main([pasta, "--saida", <g>])`, ler a planilha com `planilha.main([<xlsx>, <exec>/planilha])`, rodar `conferir.executar(<exec>)` e depois `main(["revisao", <exec>])`. Esperado: código 0 e `revisao.md` gravado. A planilha gerada pelo próprio motor não pode ter `SEM_LINHA` de ICMS para itens que viraram linha. Se tiver, investigar antes de mexer no teste.
  - `test_revisao_sem_conferencia`: sem `conferencia/comparacao.json`, código 2 e "conferir.py" na mensagem.
- [ ] **Passo 2:** rodar. Esperado: falha.
- [ ] **Passo 3: implementar.** `revisao.md` traz: escopo; erros; ajustes; o que não foi conferido; e como achar o detalhe de cada código (arquivo de `conferencia/` e campo).
- [ ] **Passo 4:** rodar todos os testes. Esperado: OK.

### Tarefa 5: a skill

**Arquivos:**
- Criar: `skills/mapeamento/SKILL.md` e `skills/mapeamento/referencia/{gerar,revisar,explicar,pendencias,python}.md`
- Modificar: `motor/testes/test_plugin.py`

**Interfaces:**
- Consome: a CLI de todos os scripts (`motor/LEIA-ME.md`) e a de `consultar.py` (tarefas 2 a 4).

- [ ] **Passo 1: ampliar `test_plugin.py`.**
  - `test_frontmatter`: `SKILL.md` começa com frontmatter YAML que tem `name: mapeamento`, `description` (até 1.024 caracteres, citando mapa tributário, planilha de mapeamento e Configurador de Tributos) e `allowed-tools`.
  - `test_caminhos_entre_aspas`: toda ocorrência de `${CLAUDE_PLUGIN_ROOT}/` em `skills/` está dentro de aspas duplas.
  - `test_scripts_com_modo_isolado`: toda linha de comando que chama `motor/*.py` em `skills/` tem `-I`.
  - `test_referencias_citadas_existem`: todo `referencia/*.md` citado no `SKILL.md` existe e todo arquivo de `referencia/` é citado.
- [ ] **Passo 2:** rodar. Esperado: falha.
- [ ] **Passo 3: escrever `SKILL.md`** (curto, até cerca de 150 linhas):
  - quando usar;
  - as regras de §2 e §5.2 da especificação: não decidir enquadramento, estados O, S e P, não ler XML nem `itens.jsonl` inteiros, não gravar no Protheus, não mexer na planilha gerada para resolver pendência;
  - a pasta de trabalho: recusar a pasta do plugin; quando `git rev-parse --show-toplevel` funciona e `git check-ignore` não cobre a pasta, avisar e pedir confirmação;
  - o fluxo de §6 com o ponteiro para cada referência;
  - a pasta de execução `execucao-<AAAA-MM-DD>-<rótulo>/` e a de revisão `revisao-<AAAA-MM-DD>-<rótulo>/`;
  - `allowed-tools` com `Bash(<py> -I -B "${CLAUDE_PLUGIN_ROOT}/motor/<script>.py" *)` para cada script e cada forma do Python (`python3`, `python`, `py -3`).
- [ ] **Passo 4: escrever as referências.**
  - `python.md`: descobrir o comando, conferir que a versão é 3.10 ou mais nova, o que dizer quando o Python falta.
  - `gerar.md`: confirmação do escopo, inclusive filiais, notas de compra, CT-e e NFS-e, a partir de `inventario.json` e `resumo.json` do `extrair.py`; `parametros.json`; a sequência `extrair.py`, `mapa.py`, `gerar.py`, `consultar.py resumo` e `consultar.py fiscal`; o que fazer com cada código de saída; os avisos dos padrões provisórios D1 a D7.
  - `explicar.md`: `consultar.py pendencias`, `estado` e `itens`, `localizar.py` e o cofre a partir de `"${CLAUDE_PLUGIN_ROOT}/conhecimento/00-inicio/como-usar-o-cofre.md"`, separando o que está no XML, o que é interpretação e o que precisa de validação.
  - `revisar.md`: a pasta de revisão, `extrair.py`, `planilha.py`, `conferir.py` e `consultar.py revisao`; os códigos da tarefa 4 e onde está o detalhe de cada um.
  - `pendencias.md`: o que o `pendencias-para-o-fiscal.md` traz, como apresentá-lo ao analista e que o arquivo não se edita à mão.
- [ ] **Passo 5:** rodar todos os testes e `claude plugin validate .` (se houver). Esperado: OK.

### Tarefa 6: lote fictício e prova de uso

**Arquivos:**
- Criar: `motor/testes/lote_ficticio.py`
- Teste: o próprio uso

**Interfaces:**
- Consome: os construtores de XML de `motor/testes/test_extrair.py`.
- Produz: `python3 -I motor/testes/lote_ficticio.py <destino.zip>`, um ZIP com NF-e de saída fictícias de uma filial (ICMS, IPI, PIS, COFINS e IBS/CBS, dois CFOPs), uma NFC-e, uma nota de compra de terceiro e uma nota própria de outro CNPJ.

- [ ] **Passo 1:** escrever `lote_ficticio.py` e conferir que `extrair.py` lê o ZIP gerado sem erro e que `gerar.py` grava a planilha.
- [ ] **Passo 2: prova sem interação.** Numa pasta temporária fora do repositório, com o ZIP, rodar `claude -p --plugin-dir <raiz do repositório> "<pedido>"`, autorizando as ferramentas da skill, em três pedidos: gerar a planilha do lote (CNPJ, cliente e filial informados no pedido); explicar uma pendência; revisar a planilha gerada. Registrar o que deu certo e o que não deu. Conferir que nada foi gravado fora da pasta temporária (comparar `git status` do repositório antes e depois) e que o escopo avisou sobre a nota de compra e o outro CNPJ. Se `claude` não estiver disponível no ambiente do subagente, dizer isso e parar: a sessão principal faz este passo.
- [ ] **Passo 3:** corrigir na skill o que a prova mostrou e rodar todos os testes.

### Tarefa 7: documentação e fechamento

**Arquivos:**
- Modificar: `README.md`, `motor/LEIA-ME.md`, `conhecimento/60-projeto/roteiro.md`
- Criar: `conhecimento/60-projeto/diario/2026-12-19.md` e uma nota de decisão em `conhecimento/60-projeto/decisoes/` (formato das que já existem; atualizar o `_indice.md`)

- [ ] **Passo 1:** README: seção "Instalar a skill", com a credencial do GitHub (`gh auth login` e `gh auth setup-git`, ou chave SSH), `/plugin marketplace add`, `/plugin install configurador-tributos@configurador-tributos-protheus`, como atualizar (`/plugin marketplace update configurador-tributos-protheus` e `/reload-plugins`, ou ligar a atualização automática) e como usar.
- [ ] **Passo 2:** `motor/LEIA-ME.md`: `consultar.py` na sequência, na tabela e na lista de testes (`test_consultar.py`, `test_plugin.py`); tirar "skill" de "O que ainda não existe".
- [ ] **Passo 3:** roteiro: etapa 8 com a situação; diário de 19/12 com o feito, o aprendido e as pendências (a rodada com o lote do piloto e a revisão do Sergio no `pendencias-para-o-fiscal.md`); nota de decisão "a skill é um plugin do Claude Code com o repositório como catálogo", com o motivo e as alternativas, apontando para a especificação.
- [ ] **Passo 4:** rodar todos os testes. Esperado: OK.

### Depois do plano (sessão principal, com o Sergio)

- Rodada com o lote do piloto, fora do git, e leitura do `pendencias-para-o-fiscal.md` pelo Sergio.
- Instalação a partir do GitHub numa segunda máquina ou conta, se possível em Windows nativo (§9 da especificação).
- Proposta de commits ao Sergio, separando o trabalho do gerador (que ainda não foi commitado) do trabalho da skill.

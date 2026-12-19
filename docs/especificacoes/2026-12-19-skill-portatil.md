# Especificação: skill portátil (plugin do Claude Code)

Etapa 8 do [roteiro](../../conhecimento/60-projeto/roteiro.md), primeira porta da [decisão de arquitetura](../../conhecimento/60-projeto/decisoes/2026-12-17-arquitetura-da-ferramenta.md). Escrita em 19/12/2026 a partir da conversa com o Sergio.

## 1. Intenção

O analista da equipe recebe os XMLs de um cliente e precisa entregar a planilha de mapeamento do Configurador de Tributos preenchida segundo o método da equipe, mais as pendências que só o Fiscal do cliente pode decidir. Hoje ele faz isso colando o [prompt de analista fiscal](../../conhecimento/50-metodo/prompt-analista-fiscal.md) num assistente, que lê amostras de XML: não escala, não se reproduz e gasta contexto com dado bruto.

O motor (`motor/`) já faz o trabalho pesado de forma determinística. A skill é a porta que põe o motor e o cofre nas mãos do analista dentro do Claude Code, sem servidor: o analista aponta os XMLs, a skill roda o motor e conversa sobre o resultado.

**Fluxo de trabalho real:** o analista não decide as pendências. Ele as leva ao Fiscal do cliente. A entrega da skill tem de ser algo que o analista repassa, não só uma conversa.

## 2. Objetivos, não objetivos e antiobjetivos

**Objetivos**

- O analista instala uma vez, de um repositório privado, e usa a skill em qualquer pasta da sua máquina.
- Do lote de XMLs à planilha preenchida, ao mapa tributário e às pendências, numa conversa, com confirmação de escopo antes de rodar.
- Revisão de uma planilha já preenchida contra o lote, devolvendo só erros e ajustes.
- Explicação de cada pendência com a evidência do XML e, quando ajudar, com a nota do cofre que trata do assunto.
- Atualização simples quando o motor ou o cofre mudarem.

**Não objetivos (primeira versão)**

- claude.ai, ChatGPT ou outro assistente web. Servidor MCP. n8n.
- `retrospectiva.py`.
- As opções ainda não implementadas do gerador (D1 a D7 da `motor/ESPECIFICACAO-GERAR.md` §11.2). A skill usa os padrões provisórios como estão e os menciona quando pesarem no resultado.
- Integração com o conector de ERP que a equipe já usa (ver §8).

**Antiobjetivos: seria fracasso mesmo funcionando**

- Dado de cliente (XML, planilha preenchida, saídas do motor, parâmetros) dentro do repositório da ferramenta ou da pasta do plugin.
- A skill decidir enquadramento, "resolver" pendência alterando a planilha gerada ou apresentar sugestão como fato. Todo valor mantém o estado O, S ou P do motor.
- A skill ler XML ou `itens.jsonl` inteiros para o contexto, refazendo à mão o que o motor faz.
- Gravar no Protheus.

## 3. Restrições

- **Claude Code** na máquina do analista. Pode ser Linux, macOS, WSL ou Windows nativo (Git Bash).
- **Python 3.10 ou superior**, só biblioteca padrão. O nome do comando varia: `python3`, `python` ou `py -3`.
- **Repositório privado no GitHub.** Para instalar e atualizar, o analista precisa de acesso ao repositório e de credencial de git que funcione sem pergunta: chave SSH sem senha (ou no ssh-agent), ou `gh auth login` seguido de `gh auth setup-git`.
- **Atualização automática vem desligada** por padrão em catálogos de terceiros. O analista atualiza o plugin à mão (`claude plugin update configurador-tributos@configurador-tributos-protheus`, ou `/plugin` > Installed > Update now), ou liga a atualização em `/plugin` > Marketplaces. *Corrigido em 19/12/2026:* o texto dizia que era por o catálogo ser privado, e o `/plugin marketplace update` sozinho só renova a lista, não o plugin instalado.
- **Na instalação, o Claude Code copia a pasta do plugin para `~/.claude/plugins/cache/<catálogo>/<plugin>/<versão>/`.** O caminho muda a cada versão.
- **`${CLAUDE_PLUGIN_ROOT}` e `${CLAUDE_SKILL_DIR}` são substituídos no texto do `SKILL.md` e nas regras `Bash(...)` de `allowed-tools`, mas não existem como variáveis de ambiente** nos comandos que o assistente roda. O caminho tem de estar escrito no texto da skill.
- Regras do projeto: dado de cliente fora do git; fonte da TOTVS descrito, não copiado; toda afirmação sobre o ERP com a marca de origem; a ferramenta não grava no Protheus.

Fontes das restrições de plugin: documentação do Claude Code consultada em 19/12/2026 (manifest-reference, marketplace-reference, host-marketplace, loading e skills, em code.claude.com/docs/en/).

## 4. Abordagens consideradas

| Abordagem | Troca | Situação |
| --- | --- | --- |
| Skill dentro deste repositório (`.claude/skills/`) | Menor trabalho, atualiza com `git pull`; só funciona nesta pasta, dados de cliente ficam dentro do repositório da ferramenta protegidos só pelo `.gitignore`, analista lida com o projeto inteiro. | Descartada. |
| **Plugin do Claude Code, com este repositório como catálogo** | Instala uma vez, funciona em qualquer pasta, dados longe do repositório; mais empacotamento e ainda exige acesso ao repositório privado. | **Escolhida pelo Sergio em 19/12/2026.** |
| Pasta da skill copiada à mão para `~/.claude/skills` | Simples, mas cada analista com uma versão e sem atualização. | Descartada. |

O assistente-alvo foi decidido antes: **Claude Code** (Sergio, 19/12/2026). A decisão de arquitetura deixava isso em aberto.

## 5. O que foi decidido

### 5.1 Pelo Sergio

- Claude Code primeiro; plugin com este repositório como catálogo.
- O uso descrito em §6 está certo.
- O analista leva as pendências ao Fiscal do cliente; não é ele quem decide.
- Lote com notas de compra (emitidas por fornecedor): a primeira versão aceita, entrega o mapa e a lista de candidatos de terceiros e avisa, no escopo e na entrega, que as linhas de entrada não foram geradas. O de-para de CFOP de entrada continua para depois.

### 5.2 Escolhas de desenho (minhas, com motivo)

1. **A raiz do repositório é a raiz do plugin** (`"source": "./"`). Assim `motor/`, `conhecimento/` e o modelo em `docs/` chegam ao cache sem mudar de lugar, e os caminhos de README, LEIA-ME e testes continuam valendo. O custo é levar ao cache cerca de 3 MB a mais (testes, diário, especificações), sem dado de cliente: o catálogo é um clone do git, e `clientes/` não é versionado. A alternativa, uma subpasta `plugins/…` com cópia do motor e do cofre, criaria duas fontes da verdade.
2. **Uma skill só**, `mapeamento`, chamada como `/configurador-tributos:mapeamento` e também acionada quando o analista pede o mapa ou a planilha em texto livre. O `SKILL.md` fica curto: quando usar, regras, fluxo. Os detalhes de cada fluxo ficam em arquivos de referência ao lado, lidos só quando o fluxo começa.
3. **O cofre vai inteiro** no plugin e é lido nota a nota, nunca carregado de uma vez. Ponto de entrada: `conhecimento/00-inicio/como-usar-o-cofre.md`.
4. **Pasta de trabalho do analista.** É a pasta em que o Claude Code foi aberto, ou outra que o analista indicar. A skill recusa trabalhar dentro da pasta do plugin, e avisa e pede confirmação quando a pasta está dentro de um repositório git em que ela não está ignorada.
5. **Uma pasta de execução por lote**, dentro da pasta de trabalho: `execucao-<AAAA-MM-DD>-<rótulo>/`, criada pela skill. Fica fácil rodar dois lotes sem um sobrescrever o outro, e o motor já recusa saída perigosa.
6. **`parametros.json` montado pela skill** com o que o analista informar (nome do cliente e `filiais {cnpj: código}`), mostrado ao analista antes de gravar.
7. **Python:** a skill descobre o comando na primeira execução (`python3`, depois `python`, depois `py -3`) e confere a versão. Todo script roda com `-I` (modo isolado, como o motor exige) e `-B` (não grava `__pycache__` no cache do plugin).
8. **`allowed-tools`** pré-aprova `Bash` para os scripts do motor por caminho completo (`"${CLAUDE_PLUGIN_ROOT}/motor/<script>.py"`, com cada forma do comando Python, sempre com `-I -B`), para a consulta de versão do Python (`python3 --version`, `python --version`, `py -3 --version`) e para duas formas de git só de leitura, na pasta atual: `git rev-parse --show-toplevel` e `git check-ignore -q *`. As de git servem ao aviso do item 4, quando a pasta de trabalho está dentro de um repositório. O modo automático ainda pode barrar.

   *Alterado na implementação, 19/12/2026:* o texto original dizia "só os scripts do motor". Sem a consulta de versão e as formas de git na lista, a skill pediria aprovação ao analista em cada conversa para descobrir o Python e para cumprir o aviso do item 4.

   *Alterado na revisão final, 19/12/2026:* a lista tinha também `git -C * rev-parse --show-toplevel` e `git -C * check-ignore -q *`. Foram retiradas: o `*` casa opções globais do git antes do subcomando, como `-c core.fsmonitor=<comando>`, que executam comandos arbitrários (provado pela revisão). Quando a pasta de trabalho não é a pasta atual, a skill usa `git -C "<pasta>" ...` sem pré-aprovação, e o Claude Code pede a aprovação do analista, o que é esperado. Um teste de `test_plugin.py` confere cada regra de `allowed-tools` contra uma lista explícita e falha se aparecer outra.
9. **Entrega ao Fiscal: um arquivo próprio para repassar**, `pendencias-para-o-fiscal.md`, gravado na pasta de execução por `motor/consultar.py` (ver 12) a partir de `geracao/pendencias.tsv` e `geracao/resumo.json`: pendências agrupadas por tipo, cada grupo com a pergunta em linguagem do Fiscal, quantos itens, exemplos de produto e NCM e onde a resposta muda a planilha. A planilha `.xlsx` e o `pendencias.tsv` continuam sendo os arquivos oficiais. O arquivo sai do script, não do modelo: mesma execução, mesmo texto, e nenhuma pergunta que o motor não levantou.
10. **Versão no `plugin.json`**, aumentada a cada mudança que precise chegar aos analistas. Sem versão no catálogo.
11. **Nome do catálogo:** `configurador-tributos-protheus`. **Nome do plugin:** `configurador-tributos`.
12. **Script novo `motor/consultar.py`**, só leitura sobre as saídas de uma execução, biblioteca padrão, com testes e entrada própria em `allowed-tools`. Subcomandos previstos: resumo da execução, pendências agrupadas (com filtro por tipo, tributo, coluna e CFOP), estado de uma célula ou linha, itens de uma pendência, resultado da revisão e gravação do `pendencias-para-o-fiscal.md` e do `revisao.md`. Motivo: sem ele, o assistente escreveria código descartável a cada pergunta, diferente a cada vez, sem aprovação prévia e com comportamento diferente no Windows. No piloto foram cerca de 1.700 pendências, que não cabem lidas inteiras. Não é ajuste escondido no motor: é um script novo, documentado no `LEIA-ME.md`, que não altera nenhuma saída existente.
13. **Perguntas ao Fiscal em tabela fixa**, `motor/dados/perguntas.json`: um texto por tipo de pendência, partindo da coluna `pergunta` do motor; `CAMPO_FISCAL` (1.097 no piloto) é subdividido por coluna da planilha e tributo. O Sergio revisa os textos antes da primeira versão sair.
14. **Revisão de planilha pronta em execução própria**: `revisao-<AAAA-MM-DD>-<rótulo>/`, com `extrair.py`, `planilha.py` e `conferir.py`, porque o `conferir.py` sobrescreve `conferencia/`. Classificação dos achados: item sem linha e divergência de valor são **erros**; linha sem evidência no lote é **ajuste a verificar**. A correspondência exata entre cada arquivo de `conferencia/` e essas duas classes fica para quem constrói, documentada em `referencia/revisar.md`. O resultado vai para a conversa e para `revisao.md`. A revisão diz o que não confere hoje: a aba NCM só para ICMS e a NFC-e fora do recorte (`motor/ESPECIFICACAO-GERAR.md` §12).
15. **Uma filial por execução.** `extrair.py` recebe um CNPJ. Se o lote tiver notas próprias de outro CNPJ, a skill mostra quantas no escopo e oferece uma execução para cada filial; não mistura.
16. **Lote de compras ou com tipo não atendido.** NF-e de terceiros: aceita, com o aviso de 5.1. CT-e: entra no inventário e no mapa como o motor já faz. NFS-e: o motor não lê; a skill diz no escopo quantos arquivos ficaram de fora. Nenhum desses casos é apresentado como planilha completa.

## 6. Como o analista usa

1. **Instala uma vez:** `/plugin marketplace add <dono>/mcp-configurador-tributos-protheus`, depois `/plugin install configurador-tributos@configurador-tributos-protheus`.
2. **Abre o Claude Code numa pasta de trabalho do cliente** e pede o que quer ("monta a planilha deste lote", ou chama `/configurador-tributos:mapeamento`).
3. **Escopo.** A skill pede o que falta: ZIP ou pasta de XMLs, CNPJ da filial, nome do cliente, código da filial. Mostra o escopo entendido (arquivos, CNPJ, pasta de execução, o que vai rodar e o que o motor não atende neste lote: outras filiais, notas de compra, NFS-e) e espera a confirmação, como o prompt da equipe manda.
4. **Gerar.** Roda `extrair.py`, `mapa.py` e `gerar.py`. Em erro, mostra a mensagem do motor e o que fazer; não contorna o erro mexendo nos arquivos.
5. **Entregar.** Mostra na conversa um resumo curto (documentos lidos, cenários, linhas geradas, pendências por tipo, avisos) e onde estão os arquivos: planilha, mapa, `pendencias-para-o-fiscal.md`. Avisa quando um padrão provisório (D1 a D7) pesou no resultado, como a pendência de NF-e × NFC-e no IPI.
6. **Explicar.** Quando o analista pergunta sobre uma pendência ou item, a skill usa `consultar.py` sobre `geracao/` e `localizar.py` para mostrar o trecho do XML, e a nota do cofre quando a dúvida é de conceito. Sempre separa o que está no XML, o que é interpretação e o que precisa de validação.
7. **Revisar uma planilha pronta.** Se o analista traz uma planilha preenchida (dele ou a gerada, depois de mexida), a skill abre uma execução de revisão (5.2, 14), roda `extrair.py`, `planilha.py` e `conferir.py` e devolve só os erros e ajustes, na conversa e em `revisao.md`, sem reescrever a tabela.

## 7. Estrutura

```text
.claude-plugin/
  plugin.json            nome, versão, descrição
  marketplace.json       catálogo com um plugin, "source": "./"
skills/
  mapeamento/
    SKILL.md             quando usar, regras, fluxo, caminhos
    referencia/
      gerar.md           passo 3 a 5 em detalhe, leitura do resumo e das pendências
      revisar.md         passo 7
      explicar.md        passo 6: onde achar cada coisa nas saídas e no cofre
      pendencias.md      como montar pendencias-para-o-fiscal.md a partir do motor
      python.md          descoberta do comando e problemas comuns (Windows, versão)
motor/
  consultar.py           novo (5.2, 12)
  dados/perguntas.json   novo (5.2, 13)
  testes/test_consultar.py, testes/test_plugin.py, testes/lote_ficticio.py
conhecimento/ docs/      como hoje
```

O texto de `SKILL.md` usa `${CLAUDE_PLUGIN_ROOT}` para todo caminho do motor, do cofre e do modelo. Nas referências, o caminho do plugin é o marcador `<plugin>`, que o assistente troca pelo caminho que o `SKILL.md` indica, entre aspas.

*Alterado na implementação, 19/12/2026:* o texto original dizia que o `SKILL.md` e as referências usavam `${CLAUDE_PLUGIN_ROOT}`. O Claude Code só substitui a variável no `SKILL.md` e nas regras de `allowed-tools` (§3), não nos arquivos que a skill lê depois, e ela também não existe como variável de ambiente. Por isso as referências usam `<plugin>`. O `lote_ficticio.py` entrou na árvore pelo mesmo motivo de §10: o lote de teste ficou a cargo de quem constrói.

## 8. Fora deste trabalho, registrado

- **Conector de ERP da equipe.** A sessão de 18/12 tinha conectado um conector de ERP com uma ferramenta `assistente_tributos`. A decisão de arquitetura pede avaliar publicar as ferramentas num conector de ERP já em uso. Isso pertence à porta MCP; vale saber o que a ferramenta faz antes de começá-la.
- `extrair.py`, `planilha.py`, `conferir.py`, `mapa.py` e `gerar.py` não mudam. Se a skill revelar falta no motor, vira item do roteiro, não ajuste escondido na skill.

## 9. Como saber que ficou pronto

- `claude plugin validate .` passa.
- `motor/testes/test_consultar.py` com dados fictícios: cada subcomando, o agrupamento de `CAMPO_FISCAL`, e o `pendencias-para-o-fiscal.md` igual byte a byte em duas execuções.
- Teste automático (`motor/testes/test_plugin.py`, biblioteca padrão): os dois JSON são válidos e coerentes (mesmo nome, `source` `./`, versão só no `plugin.json`); todo caminho `${CLAUDE_PLUGIN_ROOT}/…` citado em `skills/` existe no repositório; nenhum arquivo de `skills/` cita `clientes/`.
- Instalação real a partir de um catálogo local, numa pasta fora do repositório, com um lote fictício montado a partir dos testes: os passos 3 a 7 de §6 funcionam e nada é escrito fora da pasta de trabalho. O catálogo local tem de ser um `git clone` novo, numa pasta temporária (`/plugin marketplace add <caminho do clone>`), nunca a cópia de trabalho: com `"source": "./"`, o Claude Code copiaria a pasta inteira para o cache do plugin, inclusive `clientes/`, que não é versionado.
- Instalação a partir do GitHub numa segunda máquina ou conta, se possível em Windows nativo.
- Rodada com o lote do piloto, com o Sergio olhando o `pendencias-para-o-fiscal.md`.
- README e `motor/LEIA-ME.md` explicam instalação e atualização; roteiro e diário atualizados.

## 10. Deixado a quem constrói

- O texto exato do `SKILL.md` e das referências, dentro das regras acima.
- O formato do resumo na conversa.
- Como montar o lote fictício de teste.
- O rótulo da pasta de execução quando o analista não der um.

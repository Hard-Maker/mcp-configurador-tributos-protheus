---
titulo: A skill é um plugin do Claude Code com o repositório como catálogo
tipo: decisao
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-19
situacao: vigente
aprovado_por: Sergio Artero (19/12/2026)
fontes:
  - "Especificação: docs/especificacoes/2026-12-19-skill-portatil.md"
  - "Documentação do Claude Code (manifest-reference, marketplace-reference, host-marketplace, loading e skills, em code.claude.com/docs/en/) — acesso em 2026-12-19"
tags: [decisao, arquitetura, skill, plugin]
---

# A skill é um plugin do Claude Code com o repositório como catálogo

## Contexto

A [[2026-12-17-arquitetura-da-ferramenta]] pôs a skill portátil como primeira porta, mas não escolheu o assistente e deixou em "A validar" quais a equipe usa de fato. O analista recebe os XMLs de um cliente e precisa entregar a planilha de mapeamento preenchida e as pendências que só o Fiscal do cliente decide. Hoje ele cola o [[prompt-analista-fiscal]] num assistente, que lê amostras de XML: não escala, não se reproduz e gasta contexto com dado bruto.

O motor já faz o trabalho pesado de forma determinística. Falta a porta que o põe nas mãos do analista.

## Decisão

1. **O assistente da primeira versão é o Claude Code**, escolhido pelo Sergio em 19/12/2026.
2. **A skill é entregue como plugin do Claude Code, e este repositório é o catálogo.** A raiz do repositório é a raiz do plugin: `.claude-plugin/plugin.json` e `.claude-plugin/marketplace.json`, com `"source": "./"`. O catálogo se chama `configurador-tributos-protheus`, o plugin `configurador-tributos`, e há uma skill só, `mapeamento`, em `skills/mapeamento/`.
3. **O analista instala uma vez**, de um repositório privado do GitHub, e usa a skill em qualquer pasta. O dado do cliente fica na pasta de trabalho dele, nunca no repositório nem na pasta do plugin.
4. **A skill roda o motor e conversa sobre o resultado.** O arquivo que o analista leva ao Fiscal, `pendencias-para-o-fiscal.md`, sai de um script novo, `motor/consultar.py`, a partir de `motor/dados/perguntas.json`, e não do modelo. A skill não decide enquadramento, não altera a planilha gerada e não grava no Protheus.
5. **A versão fica só no `plugin.json`** e sobe a cada mudança que precise chegar aos analistas.

Os detalhes de desenho, o fluxo de uso e o que foi decidido na conversa com o Sergio estão na especificação, `docs/especificacoes/2026-12-19-skill-portatil.md` (§5 e §6).

## Motivo

- **Instala uma vez e funciona em qualquer pasta.** O analista trabalha na pasta do cliente, não neste repositório.
- **Dado de cliente longe do repositório da ferramenta.** Com a skill dentro do repositório, a única proteção seria o `.gitignore`.
- **Uma fonte da verdade.** Com a raiz do repositório como raiz do plugin, o motor, o cofre e o modelo chegam ao analista no mesmo lugar em que são mantidos, e os caminhos de README, LEIA-ME e testes continuam valendo.
- **Atualização por versão.** Quando o motor ou o cofre mudam, o analista atualiza com um comando.
- **O texto para o Fiscal não varia.** Mesma execução, mesmo arquivo, e nenhuma pergunta que o motor não levantou.

## Alternativas consideradas

| Alternativa | Por que não |
| --- | --- |
| Skill dentro deste repositório (`.claude/skills/`) | Só funciona nesta pasta. Os dados de cliente ficariam dentro do repositório da ferramenta, protegidos só pelo `.gitignore`, e o analista teria de lidar com o projeto inteiro. |
| Pasta da skill copiada à mão para `~/.claude/skills` | Cada analista com uma versão, sem atualização. |
| Subpasta `plugins/...` do catálogo, com cópia do motor e do cofre | Criaria duas fontes da verdade. |
| Servidor MCP primeiro | Continua previsto como segunda porta. Pede hospedagem, canal de envio de arquivos e controle de acesso, e a skill entrega valor sem nada disso. |

## Consequência

- O analista precisa de acesso ao repositório privado e de credencial de git que funcione sem pergunta (`gh auth login` e `gh auth setup-git`, ou chave SSH sem senha). A atualização automática vem desligada por padrão em catálogo de terceiros: o analista atualiza à mão (`claude plugin update configurador-tributos@configurador-tributos-protheus`, ou `/plugin` > Installed > Update now) ou a liga em `/plugin`. Ver "Instalar a skill" no `README.md`.
- O Claude Code copia a pasta do plugin para um cache cujo caminho muda a cada versão, e só substitui `${CLAUDE_PLUGIN_ROOT}` no `SKILL.md` e nas regras de `allowed-tools`. As referências da skill usam o marcador `<plugin>`, que o assistente troca pelo caminho. A especificação foi ajustada nesse ponto em 19/12/2026.
- Vão ao cache cerca de 3 MB a mais (testes, diário, especificações), sem dado de cliente: `clientes/` não é versionado.
- A skill depende de Python 3.10 ou superior na máquina do analista.
- Outros assistentes (claude.ai, ChatGPT), o servidor MCP e o n8n continuam para depois. O motor e o cofre seguem independentes da porta, então nada disso fica mais difícil.
- A skill não atende lote com notas de mais de uma filial, e o motor tem dois outros limites achados ao construí-la. Ver [[roteiro]], etapa 8.

## A validar

- Instalação a partir do GitHub, numa segunda máquina ou conta, se possível em Windows nativo, e um ciclo de atualização: subir a `version`, atualizar e conferir a versão em `/plugin`.
- Rodada com o lote do piloto, com o Sergio olhando o `pendencias-para-o-fiscal.md`.
- Textos das perguntas ao Fiscal em `motor/dados/perguntas.json`, ainda sem a revisão do Sergio.

## Fontes

- `docs/especificacoes/2026-12-19-skill-portatil.md`.
- Documentação do Claude Code, em 19/12/2026 (ver o cabeçalho).
- [[2026-12-17-arquitetura-da-ferramenta]], [[2026-12-17-dados-de-cliente-fora-do-git]] e [[2026-12-17-motor-em-python-com-biblioteca-padrao]].

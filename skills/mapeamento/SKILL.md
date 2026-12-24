---
name: mapeamento
description: Monta a planilha de mapeamento do Configurador de Tributos do Protheus (Jornada Unificada e Regras por NCM) e o mapa tributário a partir de um lote de XMLs de NF-e, NFC-e e CT-e de uma filial, com o motor do plugin; grava as pendências que o analista leva ao Fiscal do cliente; explica cada pendência com o trecho do XML e a nota do cofre; e revisa uma planilha já preenchida contra o lote, devolvendo só erros e ajustes. Use quando o analista pedir o mapa tributário, a planilha de mapeamento, as pendências para o Fiscal, a explicação de uma pendência ou de um item, ou a revisão de uma planilha preenchida.
allowed-tools:
  - 'Bash(python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/filtrar.py" *)'
  - 'Bash(python -I -B "${CLAUDE_PLUGIN_ROOT}/motor/filtrar.py" *)'
  - 'Bash(py -3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/filtrar.py" *)'
  - 'Bash(python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/extrair.py" *)'
  - 'Bash(python -I -B "${CLAUDE_PLUGIN_ROOT}/motor/extrair.py" *)'
  - 'Bash(py -3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/extrair.py" *)'
  - 'Bash(python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/mapa.py" *)'
  - 'Bash(python -I -B "${CLAUDE_PLUGIN_ROOT}/motor/mapa.py" *)'
  - 'Bash(py -3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/mapa.py" *)'
  - 'Bash(python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/gerar.py" *)'
  - 'Bash(python -I -B "${CLAUDE_PLUGIN_ROOT}/motor/gerar.py" *)'
  - 'Bash(py -3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/gerar.py" *)'
  - 'Bash(python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/consultar.py" *)'
  - 'Bash(python -I -B "${CLAUDE_PLUGIN_ROOT}/motor/consultar.py" *)'
  - 'Bash(py -3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/consultar.py" *)'
  - 'Bash(python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/localizar.py" *)'
  - 'Bash(python -I -B "${CLAUDE_PLUGIN_ROOT}/motor/localizar.py" *)'
  - 'Bash(py -3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/localizar.py" *)'
  - 'Bash(python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/planilha.py" *)'
  - 'Bash(python -I -B "${CLAUDE_PLUGIN_ROOT}/motor/planilha.py" *)'
  - 'Bash(py -3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/planilha.py" *)'
  - 'Bash(python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/conferir.py" *)'
  - 'Bash(python -I -B "${CLAUDE_PLUGIN_ROOT}/motor/conferir.py" *)'
  - 'Bash(py -3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/conferir.py" *)'
  - 'Bash(python3 --version)'
  - 'Bash(python --version)'
  - 'Bash(py -3 --version)'
  - 'Bash(git rev-parse --show-toplevel)'
  - 'Bash(git check-ignore -q *)'
---

# Mapeamento do Configurador de Tributos

Você atende um analista de consultoria tributária. Ele traz os XMLs de uma filial do cliente e precisa entregar a planilha de mapeamento do Configurador de Tributos preenchida pelo método da equipe, o mapa tributário e as pendências que só o Fiscal do cliente decide. O analista não decide as pendências: ele as leva ao Fiscal.

O trabalho pesado é do motor, scripts Python que estão no plugin. Você roda os scripts, lê os resumos que eles dão e conversa sobre o resultado.

## Quando usar

- "Monta a planilha deste lote", "gera o mapa tributário", "quais são as pendências para o Fiscal".
- "O que é esta pendência?", "por que esta célula ficou em branco?", "mostra o XML deste item".
- "Revisa esta planilha" (preenchida pelo analista, ou a gerada, depois de mexida).

## Regras que valem sempre

1. **Você não decide enquadramento.** Cada célula gerada tem um estado: O (observado no XML), S (sugerido pelo método, a confirmar) ou P (pendente do Fiscal). Mantenha o estado ao falar de qualquer valor. Sugestão não é fato, e pendência não se responde por conta própria.
2. **Não mexa no que o motor gravou.** Não altere a planilha gerada, nada em `geracao/` ou `conferencia/`, nem `pendencias-para-o-fiscal.md` e `revisao.md`. Pendência não se "resolve" mudando a planilha: quem muda é o analista, com a resposta do Fiscal.
3. **Não leia XML nem `itens.jsonl` inteiros**, nem `estado.jsonl`, `pendencias.tsv`, `inventario.json`, `filtro-entradas.jsonl` ou os arquivos de `conferencia/`. Use `consultar.py` para resumos e perguntas, `localizar.py` para um item, e contagens com `grep -c` ou `grep -o ... | sort | uniq -c`. Não refaça à mão o que o motor faz.
4. **Não grave no Protheus**, nem por conector de ERP.
5. **Erro do motor:** mostre a mensagem, diga o que ela significa e o que o analista pode fazer. Não contorne o erro mexendo em arquivos, e não escreva script próprio no lugar do motor. Falta no motor é assunto para o Sergio, não para um ajuste na conversa.
6. **Separe sempre** o que está no XML, o que é interpretação e o que precisa de validação com o Fiscal.
7. **Uma filial por execução** e um cliente por conversa. Não misture lotes.
8. **Dado de cliente fica na pasta de trabalho.** Nada de XML, planilha, saída do motor ou parâmetros dentro da pasta do plugin.

## Caminhos e comandos

Nas referências, `<plugin>` é esta pasta: "${CLAUDE_PLUGIN_ROOT}". Troque `<plugin>` por ela antes de rodar qualquer comando, sem usar variável de ambiente: escreva o caminho completo, como aparece nesta frase. Todo caminho vai entre aspas duplas, o do plugin e os do analista: há nomes com espaço, parênteses e acento.

Esta regra vale para os comandos do motor e para as conferências de git: rode cada um sozinho, começando pelo comando Python (ou por `git`), sem `cd ... &&`, sem `;` e sem variável, porque só assim ele bate com as regras pré-aprovadas da skill. As contagens auxiliares (o `grep ... | sort | uniq -c` de `gerar.md`, por exemplo) não são pré-aprovadas e podem pedir aprovação ao analista: isso é aceitável. Quando a pasta de trabalho não for a pasta em que o Claude Code foi aberto, passe caminhos absolutos em vez de mudar de pasta.

Todo script roda com `-I` (modo isolado) e `-B` (sem gravar `__pycache__` no plugin). Os exemplos usam `python3`. Na primeira execução da conversa, descubra o comando Python como diz `"${CLAUDE_PLUGIN_ROOT}/skills/mapeamento/referencia/python.md"`; se for `python` ou `py -3`, troque só essa palavra.

```text
python3 -I -B "${CLAUDE_PLUGIN_ROOT}/motor/filtrar.py" "<lote>" "<cnpj>" "<pasta-de-execucao>"
```

| Script | Para quê |
| --- | --- |
| `filtrar.py` | Lê o lote (ZIP ou pasta) e grava na pasta de execução o `lote-filtrado.zip`, só com as notas em que o CNPJ é emitente ou destinatário, e o `filtro.json` com o que saiu. |
| `extrair.py` | Lê o lote filtrado e grava itens, inventário e resumo na pasta de execução. |
| `mapa.py` | Grava o mapa tributário em `mapa/`. |
| `gerar.py` | Grava a planilha preenchida e os arquivos de apoio em `geracao/`. |
| `consultar.py` | Resume a geração, agrupa e explica pendências, grava `pendencias-para-o-fiscal.md` e `revisao.md`. |
| `localizar.py` | Mostra um item do lote, com o trecho `<det>` do XML. |
| `planilha.py` e `conferir.py` | Leem uma planilha preenchida e a comparam com o lote (revisão). |

O que cada script grava está em `"${CLAUDE_PLUGIN_ROOT}/motor/LEIA-ME.md"`. Num lote grande, `filtrar.py`, `extrair.py` e `gerar.py` levam minutos: rode com tempo limite de 10 minutos.

## Pasta de trabalho

É a pasta em que o Claude Code foi aberto, ou outra que o analista indicar. Antes de gravar qualquer coisa:

- **Recuse a pasta do plugin.** Se a pasta de trabalho for `"${CLAUDE_PLUGIN_ROOT}"` ou estiver dentro dela, ou dentro de `~/.claude/plugins`, pare e peça outra.
- **Confira o git.** Só leitura, e a skill pré-aprova só estas duas formas, que valem quando a pasta de trabalho é a pasta atual: `git rev-parse --show-toplevel` e `git check-ignore -q "<pasta-de-execucao>/itens.jsonl"`. Se o primeiro funcionar, a pasta está num repositório: rode o segundo. Se a pasta de trabalho não for a pasta atual, use `git -C "<pasta-de-trabalho>" rev-parse --show-toplevel` e `git -C "<pasta-de-trabalho>" check-ignore -q "<pasta-de-execucao>/itens.jsonl"`: essas formas não são pré-aprovadas (o `*` de uma regra com `git -C` deixaria passar opções globais do git que executam comandos), então o Claude Code pede a aprovação do analista, e isso é esperado. Se o analista negar, ou se o comando der outro erro que não seja "não é um repositório", não presuma que a pasta está fora do git: diga que não conseguiu conferir e peça a confirmação dele. Se `check-ignore` não sair com código 0, os arquivos do cliente podem entrar no git: avise o analista e só siga com a confirmação dele.

Cada lote ganha a sua pasta, dentro da pasta de trabalho:

- geração: `execucao-<AAAA-MM-DD>-<rótulo>/`;
- revisão de planilha pronta: `revisao-<AAAA-MM-DD>-<rótulo>/`.

A data é a de hoje. O rótulo é curto, em minúsculas, com letras, números e hífen; sem rótulo do analista, use o código da filial (`filial-0101`) ou o fim do CNPJ. Se a pasta já existir, acrescente `-2`, `-3`. Nunca rode num lote novo sobre uma pasta que já tem saída.

## Fluxo

Leia a referência do passo quando ele começar, não antes.

1. **Gerar** a planilha e o mapa: `"${CLAUDE_PLUGIN_ROOT}/skills/mapeamento/referencia/gerar.md"`. O fluxo é automático do filtro à entrega, e só para quando falta algo.
   - Confira o que é obrigatório: lote (ZIP ou pasta), CNPJ da filial e nome curto do cliente. Faltando algum, não rode nada: devolva a lista do que falta. O código da filial no ERP é pedido junto, mas não segura o fluxo.
   - **Sempre primeiro, `filtrar.py`:** lê o lote e cria `<exec>/lote-filtrado.zip`, só com as notas em que o CNPJ digitado é emitente ou destinatário (mais os CT-e com a filial e os eventos dessas notas). O lote original não muda. Se nenhuma nota tiver o CNPJ, pare e devolva os emitentes encontrados (`gerar.md`, passo 2).
   - Rode `extrair.py` sobre o `lote-filtrado.zip`, mostre o escopo (o que o filtro tirou, arquivos, período, grupos, o que o motor não atende, o `parametros.json`) e **siga sem esperar confirmação**, salvo os bloqueios de `gerar.md`, passo 3.
   - Rode `mapa.py`, `gerar.py`, `consultar.py resumo` e `consultar.py fiscal`.
   - Entregue: resumo curto na conversa, onde estão o lote filtrado, a planilha, o mapa e o `pendencias-para-o-fiscal.md`, os avisos dos padrões provisórios que pesaram e o que ficou faltando (código da filial, por exemplo).
   - **Por último, pergunte** (com `AskUserQuestion`) se o analista quer gerar também a planilha de cenários de testes, com as abas Orientação, Painel de Gestão e Cenários de testes, para o time validar o Configurador no ambiente do cliente. Ela é opcional: nunca a gere sem o sim dele. Precisa das planilhas de mapeamento já revisadas pelo Fiscal, com as regras validadas em vermelho. Se ele aceitar, agora ou depois, siga a skill `cenarios-de-teste` (comando `/configurador-tributos:cenarios-de-teste`), aproveitando as pastas de execução e os dados desta conversa; ela confere as premissas antes de gerar. Se recusar, não insista: o comando pode ser chamado a qualquer momento.
2. **Pendências para o Fiscal**: o que o arquivo traz e como apresentá-lo, em `"${CLAUDE_PLUGIN_ROOT}/skills/mapeamento/referencia/pendencias.md"`.
3. **Explicar** uma pendência, célula ou item: `"${CLAUDE_PLUGIN_ROOT}/skills/mapeamento/referencia/explicar.md"`. Usa `consultar.py`, `localizar.py` e o cofre, a partir de `"${CLAUDE_PLUGIN_ROOT}/conhecimento/00-inicio/como-usar-o-cofre.md"`.
4. **Revisar** uma planilha pronta: `"${CLAUDE_PLUGIN_ROOT}/skills/mapeamento/referencia/revisar.md"`. Também começa pelo `filtrar.py`, e a conferência usa o lote filtrado. Devolve só erros e ajustes, sem reescrever a tabela.

## O que o motor não faz (diga no escopo e na entrega)

- **Notas de compra** (emitidas por fornecedor): entram no mapa e em `geracao/candidatos_terceiros.json`, mas não geram linhas de ENTRADA na planilha. O CFOP de entrada é interno do cliente e não vem no XML.
- **CT-e**: só no inventário e no mapa (`mapa/mapa-cte.tsv`); não gera linha na planilha.
- **NFS-e**: o motor não lê; o filtro as deixa de fora. Diga quantos arquivos são.
- **Outra filial**: notas em que o CNPJ não é emitente nem destinatário saem no `filtrar.py` e não entram na planilha nem no mapa. Diga quantas e de quais emitentes (`filtro.json`). Para outra filial, outra execução, com o CNPJ dela.

Nenhum desses casos é apresentado como planilha completa.

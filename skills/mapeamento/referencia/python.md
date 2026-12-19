# Python: descobrir o comando

`<plugin>` é a pasta do plugin indicada no SKILL.md. Troque o marcador por ela antes de rodar qualquer comando, mantendo as aspas.

O motor precisa de Python 3.10 ou mais novo, só com a biblioteca padrão. Nada para instalar além do próprio Python. O nome do comando muda de máquina para máquina: `python3`, `python` ou `py -3`.

## Descoberta, uma vez por conversa

Tente nesta ordem e pare no primeiro que responder com `Python 3.x.y`:

```text
python3 --version
python --version
py -3 --version
```

- Vale o primeiro com versão 3.10 ou maior (3.10, 3.11, 3.12...). Guarde o comando e use o mesmo em toda a conversa.
- `Python 2.x`, ou `3.9` e anteriores: não serve. Tente o próximo da lista.
- No Windows, `python3` e `python` podem ser o atalho da Microsoft Store: não imprimem versão, abrem a loja ou falam da Store, ou saem com código 9009. Trate como ausente e tente o próximo.
- Comando não encontrado (`command not found`, código 127): tente o próximo.

Diga ao analista qual comando e versão vai usar, numa linha.

## Como cada comando fica

Troque só a primeira palavra. Opções e caminho do script não mudam:

```text
python3 -I -B "<plugin>/motor/consultar.py" resumo "<pasta-de-execucao>"
python -I -B "<plugin>/motor/consultar.py" resumo "<pasta-de-execucao>"
py -3 -I -B "<plugin>/motor/consultar.py" resumo "<pasta-de-execucao>"
```

- `-I` é o modo isolado: o Python ignora variáveis de ambiente `PYTHON*` e pacotes do usuário. O motor exige, porque lê arquivos recebidos de terceiros.
- `-B` evita gravar `__pycache__` dentro da pasta do plugin.
- A skill pré-aprova os scripts do motor nessas três formas, sempre com `-I -B` e o caminho completo entre aspas. Outro formato pede aprovação ao analista, e o modo automático ainda pode barrar.

## Quando não há Python que sirva

Não instale nada por conta própria e não tente outro interpretador. Diga ao analista o que achou e o que fazer:

- **Windows:** instalar o Python 3.12 de python.org, marcando "Add python.exe to PATH", ou `winget install Python.Python.3.12`. Depois, fechar e abrir o Claude Code de novo.
- **macOS:** `brew install python@3.12`, ou o instalador de python.org.
- **Linux e WSL:** pelo gerenciador de pacotes (`sudo apt install python3`, por exemplo). Se a distribuição só tiver versão antiga, falar com o suporte da equipe.

Sem Python, a skill não roda o motor. Não faça a análise lendo os XMLs no lugar dele.

## Problemas comuns

- **`UnicodeEncodeError` no Windows:** o terminal não aceita algum caractere da saída. Rode o mesmo comando com `-X utf8` logo depois de `-B` (vai pedir aprovação, porque muda a forma pré-aprovada).
- **Caminho com espaço ou parênteses quebrado:** falta aspas. Todo caminho vai entre aspas duplas, inclusive o do plugin.
- **`No such file or directory` no script, ou caminho começando por `/motor/`:** o `<plugin>` não foi trocado pelo caminho da pasta do plugin que o SKILL.md dá, ou foi trocado por uma variável. Escreva o caminho inteiro. Ele muda a cada versão do plugin.
- **Comando que pede aprovação mesmo sendo do motor:** confira que ele roda sozinho (sem `cd ... &&`, sem `;`), começa pelo comando Python com `-I -B` e traz o caminho do plugin inteiro, entre aspas.

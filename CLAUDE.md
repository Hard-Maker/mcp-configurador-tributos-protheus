# Instruções para o Claude neste repositório

## Git

- Comandos git (status, diff, log, add, commit, push, branch e os demais) são delegados a um subagente com o modelo Haiku. A sessão principal não roda git diretamente: ela diz ao subagente o que fazer e confere o retorno.
- Nenhum commit ou push sem o OK do Sergio.
- `clientes/` nunca entra no git. Antes de um commit, o subagente confere que nada dessa pasta está preparado.

## Onde está o resto

- Regras do projeto e estrutura: `README.md`.
- Como rodar o motor: `motor/LEIA-ME.md`.
- Memória do projeto, roteiro e decisões: `conhecimento/60-projeto/`.

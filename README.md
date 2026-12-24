# mcp-configurador-tributos-protheus

Base de conhecimento e motor de análise para apoiar a parametrização do **Configurador de Tributos (FISA170) do TOTVS Protheus** a partir de documentos fiscais. O objetivo é uma ferramenta que qualquer assistente de IA possa usar: o analista envia os XMLs e recebe o mapa tributário e a planilha de mapeamento preenchida segundo o método da equipe.

Release de referência: 12.1.2510.

## O que há no repositório

| Pasta | Conteúdo |
| --- | --- |
| `conhecimento/` | Cofre do Obsidian: conceitos do TDN, FAQs da Central TOTVS, leitura dos fontes da release, dicionário da planilha modelo, método de análise e memória do projeto. Comece por `conhecimento/00-inicio/inicio.md`. |
| `motor/` | Scripts em Python, só biblioteca padrão, com testes. Ver `motor/LEIA-ME.md`. |
| `skills/` e `.claude-plugin/` | As skills `mapeamento`, `cenarios-de-teste` e `consultas-erp` e o catálogo do plugin do Claude Code. Ver "Instalar a skill". |
| `docs/` | Planilhas modelo (mapeamento e cenários de testes) e especificações (`docs/especificacoes/`). |
| `clientes/` | **Fora do git.** Insumos, execuções e relatórios de cada cliente. |

## Como usar

Abrir `conhecimento/` como cofre no Obsidian, ou ler as notas como Markdown.

Gerar o mapa tributário de um lote de XMLs:

```text
python3 -I motor/extrair.py <zip-ou-pasta-de-xml> <cnpj-da-filial> clientes/<cliente>/execucao
python3 -I motor/mapa.py clientes/<cliente>/execucao
```

Gerar a planilha de mapeamento preenchida (pede `clientes/<cliente>/execucao/parametros.json` com o nome do cliente e o código da filial):

```text
python3 -I motor/gerar.py clientes/<cliente>/execucao
```

A planilha sai em `clientes/<cliente>/execucao/geracao/`, junto com o estado de cada célula (observado, sugerido ou pendente) e a lista de pendências para o Fiscal. Comparar o lote com uma planilha já preenchida: ver `motor/LEIA-ME.md`.

## Instalar a skill

A skill `mapeamento` roda o motor dentro do Claude Code, em qualquer pasta da sua máquina: você aponta os XMLs de uma filial e ela monta a planilha de mapeamento, o mapa tributário e o arquivo de pendências para levar ao Fiscal do cliente. Ela vem num plugin do Claude Code, e este repositório é o catálogo.

**O que precisa ter:** Claude Code, Python 3.10 ou superior (`python3`, `python` ou `py -3`) e acesso ao repositório privado no GitHub.

**1. Credencial do GitHub.** O Claude Code baixa o plugin com o git da sua máquina, e o git tem de conseguir clonar o repositório sem fazer pergunta. Use uma destas:

- `gh auth login`, e depois `gh auth setup-git`;
- chave SSH cadastrada no GitHub, sem senha ou carregada no ssh-agent (para o git não pedir a senha), com o `github.com` já nos hosts conhecidos: rode `ssh -T git@github.com` uma vez e aceite a pergunta.

**2. Instalar, uma vez.** No Claude Code:

```text
/plugin marketplace add Hard-Maker/mcp-configurador-tributos-protheus
/plugin install configurador-tributos@configurador-tributos-protheus
```

Esta instalação pelo GitHub ainda não foi exercitada de ponta a ponta: a skill foi provada com um lote fictício, a partir de uma pasta local do plugin. Se algo falhar, avise o Sergio.

**3. Usar.** Abra o Claude Code numa pasta de trabalho do cliente, **fora deste repositório**, e peça o que precisa, por exemplo "monta a planilha deste lote" ou `/configurador-tributos:mapeamento`. A skill pede o lote (ZIP ou pasta de XMLs), o CNPJ da filial, o nome curto do cliente e o código da filial, mostra o escopo e espera a sua confirmação antes de rodar. Tudo o que ela grava fica na pasta de trabalho: a geração em `execucao-AAAA-MM-DD-<rótulo>/` (a planilha, o mapa e o `pendencias-para-o-fiscal.md`) e a revisão de uma planilha já preenchida em `revisao-AAAA-MM-DD-<rótulo>/` (o `revisao.md`, só com erros e ajustes). Ela também explica uma pendência com o trecho do XML. Se a pasta de trabalho estiver dentro de um repositório git em que não está ignorada, ela avisa e pede confirmação, para dado de cliente não ir parar no git.

**Cenários de testes (opcional).** Ao fim da geração, a skill pergunta se deve montar também a planilha de cenários de testes, e só monta com o seu sim; o comando `/configurador-tributos:cenarios-de-teste` faz o mesmo a qualquer momento. Antes de gerar, ela confere as premissas (planilhas de mapeamento legíveis e com regra a testar, XMLs extraídos, dados do projeto) e diz o que falta. Com as planilhas de mapeamento validadas pelo Fiscal (regras já validadas em vermelho) e o lote, ela grava a planilha com as abas Orientação, Painel de Gestão e Cenários de testes: para cada cenário, como incluir o pedido de venda, o resultado esperado na Planilha Financeira, a NF-e de referência e quem testa. A consultoria vai até a inclusão do pedido, sem faturar; o que depende de faturamento, transmissão ou entrada fica com o cliente. Tudo fica em `cenarios-AAAA-MM-DD-<rótulo>/`, na pasta de trabalho, e a planilha vai também para o destino que você escolher: pasta local, Google Drive ou SharePoint. Numa planilha que o time já usa, ela só acrescenta: linhas novas no fim, ou uma coluna que você pedir, e confere que o resto do arquivo não mudou.

**Consultas do ERP.** O comando `/configurador-tributos:consultas-erp` grava um `.sql` só de leitura, já filtrado pelos CNPJs e produtos dos cenários. Você roda no ambiente do cliente, exporta cada resultado para CSV e diz em que pasta ficaram; cada cenário passa a trazer os registros reais: filial, cliente ou fornecedor, produto, TES (sugerida, para confirmar), preço, condição e NF de origem. O pré-voo marca como bloqueado o que não dá para testar ainda: cadastro bloqueado, tributo sem regra, regra em teste ou fora da vigência. O `conferir-ncm` compara a regra por NCM cadastrada com a planilha. Se um teste sair errado, conte o sintoma: a skill diz o que conferir, em que ordem e com que grau de confiança. O plugin não acessa nem grava no ERP.

**Atualizar.** A atualização automática vem desligada por padrão em catálogos de terceiros, como este. Para atualizar o plugin instalado à mão, use uma destas:

- no terminal: `claude plugin update configurador-tributos@configurador-tributos-protheus`;
- no Claude Code, `/plugin`, aba Installed, Update now;
- no Claude Code, `/plugin`, aba Marketplaces, Update marketplace (atualiza também os plugins instalados).

Depois rode `/reload-plugins` e confira a versão em `/plugin`. O comando `/plugin marketplace update configurador-tributos-protheus`, sozinho, só renova a lista do catálogo: não atualiza o plugin instalado.

Para ligar a atualização automática, abra `/plugin`, vá em Marketplaces e ative-a para `configurador-tributos-protheus`.

**Para quem mantém o repositório.** Aumente `version` em `.claude-plugin/plugin.json` a cada mudança que precise chegar aos analistas: sem isso, quem já instalou não recebe a mudança. Depois de subir a versão, atualize como acima e confira que `/plugin` mostra a nova. Para conferir o plugin antes de publicar, rode `claude plugin validate .` na raiz do repositório.

## Regras do projeto

1. **Dado de cliente não entra no git.** Razão social, CNPJ, chaves, códigos de produto e valores reais ficam só em `clientes/`. Os testes usam dados fictícios.
2. **Fontes da TOTVS são descritos, não copiados.** As notas citam arquivo e função e explicam o comportamento.
3. **Toda afirmação sobre o ERP diz de onde veio**: `[código]`, `[TDN]`, `[FAQ]` ou `[inferência]`.
4. **A ferramenta não grava no Protheus.** Ela observa, sugere e pergunta. O Fiscal decide o enquadramento.

## Situação

Em 19/12/2026: base de conhecimento escrita e em rascunho; motor de leitura, conferência, mapa e gerador prontos; reanálise do piloto feita; skill portátil (plugin do Claude Code) construída e provada com um lote fictício. Falta instalar a partir do GitHub, rodar o lote do piloto e o Sergio revisar os textos das perguntas ao Fiscal. Ver `conhecimento/60-projeto/roteiro.md`.

---
titulo: A ferramenta é um motor em Python com servidor MCP e skill; o n8n é porta de entrada opcional
tipo: decisao
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
situacao: aprovada
aprovado_por: Sergio Artero (18/12/2026)
fontes:
  - "Leitura dos fontes: [[importacao-em-massa]], [[simulador-rotas-rest]], [[simulador-como-validador]], [[api-rest-perfis]]"
  - "Resultado da reanálise do piloto de ICMS (dezembro de 2026)"
tags: [decisao, arquitetura, mcp, n8n, skill]
---

# A ferramenta é um motor em Python com servidor MCP e skill; o n8n é porta de entrada opcional

## Contexto

O objetivo é uma ferramenta que qualquer assistente de IA possa usar para apoiar a configuração do Configurador de Tributos: o analista envia os XMLs e recebe a planilha modelo preenchida segundo o método da equipe. A ideia inicial era publicar um MCP pelo n8n.

O que já se sabe e pesa na escolha:

- **O trabalho pesado é determinístico.** Ler 2.900 XMLs, separar cenários e comparar com a planilha dá sempre o mesmo resultado para a mesma entrada. Não deve depender do modelo de IA nem ser refeito por ele a cada conversa.
- **Os dados são de cliente.** Nada do lote pode ir para o repositório nem misturar com outro cliente.
- **MCP não transporta arquivo.** Uma ferramenta MCP recebe e devolve JSON. Um ZIP de XMLs não cabe numa chamada; é preciso um canal de envio à parte e a ferramenta recebe só a referência.
- **O ERP não importa regras nem perfis por arquivo.** Não há rotina padrão que leia planilha; há API REST para perfis de participante e de produto, e tanto a carga padrão de CBS e IBS quanto a integração do Classificador Tributário gravam regras pelos modelos das telas. Ver [[importacao-em-massa]].
- **O simulador do ERP tem rotas REST** e aceita regras em teste, mas só valida regra já cadastrada. Ver [[simulador-como-validador]].

## Decisão

Três camadas, cada uma substituível sem mexer nas outras.

| Camada | O que é | Onde fica |
| --- | --- | --- |
| Motor | Scripts em Python, só biblioteca padrão, com testes. Extrai, confere, monta cenários e, na próxima etapa, gera a planilha. | `motor/` |
| Conhecimento | Este cofre: o que o ERP aceita, o método, o dicionário da planilha. | `conhecimento/` |
| Portas | Formas de um assistente chegar ao motor e ao conhecimento. | a construir |

As portas, em ordem de construção:

1. **Skill portátil** (um `SKILL.md` com o método e o [[prompt-analista-fiscal]], mais os scripts do motor). Serve a qualquer assistente que execute código e receba arquivos: o analista anexa o ZIP na conversa, o assistente roda o motor no próprio ambiente e trabalha sobre os resultados. Não exige servidor. É o caminho mais curto até o objetivo.
2. **Servidor MCP próprio**, fino, sobre o mesmo motor. Para assistentes que não executam código e para uso em equipe com execuções guardadas. Ferramentas previstas:

   | Ferramenta | Entrada | Saída |
   | --- | --- | --- |
   | `buscar_conhecimento` | texto, pasta, tipo de nota | trechos de notas com o caminho e a marca de origem |
   | `ler_nota` | caminho | a nota inteira |
   | `consultar_campo` | aba e coluna da planilha | significado, campo do ERP, valores aceitos, cuidados |
   | `analisar_lote` | referência do lote enviado e CNPJ da filial | identificador da execução e resumo do inventário |
   | `consultar_cenarios` | execução e filtros (tipo, CFOP, tributo) | cenários com contagens, NCMs, referências e pontos a validar |
   | `consultar_evidencia` | execução e referência do item | o item como está no XML |
   | `comparar_planilha` | execução e planilha preenchida | linhas com e sem evidência, itens sem linha, divergências |
   | `gerar_planilha` | execução | planilha modelo preenchida, com o estado de cada campo |

3. **n8n, se a equipe quiser**, como porta de entrada: recebe o arquivo (formulário, e-mail, mensageria), guarda na pasta do cliente, chama o motor e expõe o servidor MCP com autenticação. A lógica não fica em nós do n8n.

Limites que valem para todas as portas:

- A ferramenta **não grava no Protheus**. Entrega planilha, mapa e perguntas.
- Cada execução pertence a um cliente e fica em pasta própria; nenhuma ferramenta cruza execuções de clientes diferentes.
- Todo campo entregue leva o estado: observado, sugerido ou pendente do Fiscal. Ver [[estados-da-evidencia]].

## Motivo

- **Mesma resposta para a mesma entrada.** O motor tem saída determinística e testes; a reanálise do piloto reproduziu os números do levantamento original com scripts reescritos do zero. Lógica em nós visuais não se testa nem se compara assim.
- **Volume.** Um lote do piloto gera cerca de 27 MB de itens. Processar isso dentro de um fluxo de automação esbarra em memória e tempo de execução; num processo próprio leva segundos.
- **Qualquer IA.** MCP atende os assistentes que falam MCP; a skill atende os que executam código. Com o motor separado, as duas portas custam pouco.
- **Menos peças para começar.** A skill entrega valor sem servidor, sem credencial e sem hospedagem.

## Alternativas consideradas

| Alternativa | Por que não |
| --- | --- |
| Tudo no n8n (MCP Server Trigger e nós de código) | Lógica difícil de testar e versionar; limites de memória e tempo com lotes grandes; o envio de arquivos continua precisando de outro canal. |
| Só o prompt, com o assistente lendo os XMLs | Não escala além de amostras, não é reproduzível e consome contexto com dado bruto. É como a equipe trabalha hoje. |
| Só a base de conhecimento com busca | Responde dúvidas, mas não analisa o lote nem gera a planilha. |
| Gravar regras direto no ERP | Fora do escopo por decisão: o Fiscal aprova, e o padrão não oferece importação de regras. |

## Consequência

- Próxima etapa de construção: o gerador da planilha (`gerar_planilha`), a partir dos cenários, seguindo [[cuidados-para-gerar-a-planilha]]. A decisão sobre biblioteca para gravar `.xlsx` fica para essa etapa.
- O servidor MCP precisa de um canal de envio de arquivos e de controle de acesso por cliente. Definir junto com a hospedagem.
- Etapa posterior, opcional: uma ferramenta de leitura que chama o simulador do ERP para testar regras cadastradas em teste contra notas reais. A rota de cálculo só consulta; a de comparação com nota escriturada executa pontos de entrada do reprocessamento, então precisa de avaliação no ambiente do cliente antes de ser usada. Ver [[simulador-rotas-rest]].
- Para levar a planilha ao cadastro continuam existindo só as telas, o facilitador de perfis, a API de perfis e programa próprio. Ver [[da-planilha-ao-cadastro]].

## A validar

- Onde o servidor MCP será hospedado e como os analistas se autenticam.
- Se a equipe já tem um conector MCP de ERP em uso, avaliar publicar estas ferramentas nele em vez de abrir outro servidor.
- Quais assistentes a equipe usa de fato, para escolher entre skill e MCP na primeira entrega.

## Fontes

- Achados de leitura de código citados acima.
- [[2026-12-17-motor-em-python-com-biblioteca-padrao]] e [[2026-12-17-dados-de-cliente-fora-do-git]].

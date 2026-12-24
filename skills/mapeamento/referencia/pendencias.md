# Pendências para o Fiscal

`<plugin>` é a pasta do plugin indicada no SKILL.md. Troque o marcador por ela antes de rodar qualquer comando, mantendo as aspas.

O analista não decide as pendências: ele as leva ao Fiscal do cliente. O arquivo que ele repassa é `<exec>/pendencias-para-o-fiscal.md`, gravado pelo motor:

```text
python3 -I -B "<plugin>/motor/consultar.py" fiscal "<exec>"
```

Troque `python3` pelo comando descoberto (`python.md`). O arquivo sai do script, não de você: mesma geração, mesmo texto, e nenhuma pergunta que o motor não levantou.

## O que o arquivo traz

- **Escopo:** cliente, CNPJ, UF e código da filial, período, XMLs, itens, DIFAL e FCPCMP, linhas por aba.
- **Como ler:** os estados O, S e P, e o aviso de que a planilha `.xlsx` e o `pendencias.tsv` são os arquivos oficiais.
- **Resumo:** uma tabela com cada assunto, o tipo no `pendencias.tsv` e a quantidade; e quais tipos não apareceram no lote.
- **Uma seção por assunto:** a pergunta em linguagem do Fiscal, o que a resposta muda na planilha, a quantidade, uma tabela por tributo e coluna com os CFOPs (Jornada Unificada) ou as NCMs (Regras por NCM) das linhas, até 20 por célula, e com exemplos (documento e item, produto, NCM) e, quando cada caso tem a sua pergunta (operação, NCM, UF, produtos), a lista das perguntas do motor, até 20 por tipo.

As perguntas vêm de `"<plugin>/motor/dados/perguntas.json"`, revisada pelo Sergio. As somas de itens e documentos são por pendência: o mesmo item pode contar mais de uma vez, então não são o total do lote.

## Quando o script recusa

Sai com código 2 e não grava nada quando:

- a geração parou na verificação (código 4 do `gerar.py`): não há planilha, então não há pendências para levar. Veja `gerar.md`, passo 4;
- falta `itens.jsonl` ou um arquivo de `geracao/`: a mensagem diz qual e qual script o produz;
- o lote tem um tipo de pendência que a tabela de perguntas não cobre: mostre a mensagem e diga que é assunto para o Sergio.

Lote sem pendência de algum tipo, ou sem pendência nenhuma, não é erro: o arquivo sai e diz que não há.

## Como apresentar ao analista

Não cole o arquivo na conversa. Diga, em poucas linhas:

- quantas pendências e em quantos assuntos;
- os três ou quatro assuntos maiores, cada um com a pergunta numa frase e o que a resposta muda na planilha;
- os assuntos que pedem decisão de desenho do Fiscal, não só um código: `PERFIL_INSEPARAVEL` (como separar produtos com dois tratamentos), `TERCEIROS_CFOP_INTERNO` (CFOP de entrada das notas de compra), `VIGENCIA`;
- `PONTO_DO_LOTE`: casos do XML que costumam ser erro de emissão ou exceção (CST de saída em entrada, crédito com alíquota cumulativa, CST 00 com ICMS menor, inscrição estadual como não contribuinte, suspensão citada com ICMS cheio, falta do grupo de IBS e CBS). Não mudam célula: a resposta diz se a linha gerada vale;
- o caminho do arquivo, pronto para repassar.

Se o analista quiser entender um assunto antes de levá-lo, siga `explicar.md`.

## O que não fazer

- **Não edite o arquivo à mão**, nem para "melhorar" uma pergunta. Se o analista achar uma pergunta confusa, anote a sugestão para o Sergio; o texto muda em `perguntas.json`, numa versão nova do plugin.
- Não responda as perguntas pelo Fiscal, nem com uma sugestão do motor apresentada como resposta.
- Não acrescente pergunta que o motor não levantou. Uma dúvida sua sobre o lote vai na conversa, separada do arquivo e dita como sua.
- Quando o Fiscal responder, quem leva a resposta à planilha é o analista. Depois, a revisão (`revisar.md`) confere a planilha mexida contra o lote.

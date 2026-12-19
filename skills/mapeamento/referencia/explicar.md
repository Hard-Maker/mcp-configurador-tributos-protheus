# Explicar uma pendência, uma célula ou um item

`<plugin>` é a pasta do plugin indicada no SKILL.md. Troque o marcador por ela antes de rodar qualquer comando, mantendo as aspas.

O analista pergunta sobre o resultado: "o que é esta pendência?", "por que a coluna K ficou em branco?", "mostra o XML deste item". Você responde com o que o motor gravou e com o trecho do XML, sem abrir arquivos inteiros. Os comandos usam `python3`; troque pelo comando descoberto (`python.md`). `<exec>` é a pasta de execução da geração.

## Achar a pendência

```text
python3 -I -B "<plugin>/motor/consultar.py" pendencias "<exec>"
python3 -I -B "<plugin>/motor/consultar.py" pendencias "<exec>" --tipo CAMPO_FISCAL --coluna AG
python3 -I -B "<plugin>/motor/consultar.py" pendencias "<exec>" --tributo ICMS --cfop 5102 --limite 0
```

Mostra as pendências agrupadas por tipo, coluna e tributo, com quantidade, exemplos, a pergunta do motor e os ids. Sem filtro, aparecem só os 20 primeiros grupos, na ordem tipo, tributo e coluna (não são os maiores: o resto fica de fora, e a primeira linha diz quantos grupos há). Para ver tudo, use `--limite 0`; para ver um tipo, `--tipo <TIPO>` (e `--limite 0` se ele tiver mais de 20 grupos). O tributo e o CFOP vêm da linha citada pela pendência: pendência de operação (`PERFIL_INSEPARAVEL`) ou do lote inteiro (`VIGENCIA`, `ISS_RETENCOES`) não tem linha, então filtre por `--tipo`. `--json` dá o mesmo conteúdo em JSON.

## Uma célula ou uma linha da planilha

```text
python3 -I -B "<plugin>/motor/consultar.py" estado "<exec>" --celula 'jornada!K12'
python3 -I -B "<plugin>/motor/consultar.py" estado "<exec>" --linha <id-da-linha>
```

A célula se escreve `<aba>!<célula>`, com a aba `jornada` ou `regras_ncm`, entre aspas simples por causa do `!`. Sai o estado (O, S ou P), o valor, a origem e a regra do método, a justificativa, a pergunta, a sugestão e a evidência (itens, documentos e exemplos). O id da linha aparece nessa saída e na de `itens`.

## Os itens de uma pendência e o XML

```text
python3 -I -B "<plugin>/motor/consultar.py" itens "<exec>" --pendencia <id>
```

Lista os itens de exemplo e, para cada um, um comando do `localizar.py` escrito com `python3 -I` e com `<zip-ou-pasta-de-xml>` no lugar do lote. Antes de rodar, troque:

- `python3 -I` pelo comando descoberto com `-I -B`;
- `<zip-ou-pasta-de-xml>` pelo lote que o `extrair.py` leu, entre aspas: na geração, `"<exec>/lote-filtrado.zip"`, nunca o lote original (as posições `Z0004` são do lote filtrado); na revisão, `"<rev>/lote-filtrado.zip"`.

Fica assim:

```text
python3 -I -B "<plugin>/motor/localizar.py" "<lote>" "Z0004 / 1" --inventario "<exec>/inventario.json" --xml
```

Com `--xml` sai só o trecho `<det>` do item; sem ele, o item em JSON, como o motor o leu, com o tratamento do inventário. Código 1: o item não está no lote; código 3: o inventário não é deste lote (lote trocado ou recompactado depois da extração). Nunca abra o arquivo XML inteiro.

## Quando a dúvida é de conceito: o cofre

O cofre de conhecimento vai junto com o plugin. Comece por `"<plugin>/conhecimento/00-inicio/como-usar-o-cofre.md"` e siga a ordem de confiança que ele dá. Leia nota a nota, só a que trata do assunto, nunca a pasta inteira. Cada pasta tem um `_indice.md`. Os links `[[nome]]` apontam para `nome.md` em alguma pasta de `conhecimento/`.

| Assunto | Nota |
| --- | --- |
| Estados O, S e P | `"<plugin>/conhecimento/50-metodo/estados-da-evidencia.md"` |
| Colunas da Jornada Unificada (`CAMPO_FISCAL`, `CST_DEVOLUCAO`...) | `"<plugin>/conhecimento/40-planilha-modelo/dicionario-jornada-unificada.md"` |
| Colunas de Regras por NCM | `"<plugin>/conhecimento/40-planilha-modelo/dicionario-regras-por-ncm.md"` |
| Perfis de produto, participante e UF (`PERFIL_INSEPARAVEL`, `PERFIL_UF`) | `"<plugin>/conhecimento/10-conceitos-tdn/perfis-tributarios.md"` |
| Alíquota (`ALIQUOTA_AUSENTE`, `ALIQUOTA_UNIDADE`) | `"<plugin>/conhecimento/10-conceitos-tdn/regra-de-aliquota.md"` |
| Memória de cálculo (`MEMORIA_MISTA`, `DIFERIMENTO`) | `"<plugin>/conhecimento/50-metodo/memoria-de-calculo.md"` |
| Código da escrituração (`CADASTRO`, coluna AE) | `"<plugin>/conhecimento/10-conceitos-tdn/regra-de-escrituracao.md"` |
| Devolução (`DEVOLUCAO`, `CST_DEVOLUCAO`) | `"<plugin>/conhecimento/10-conceitos-tdn/devolucao-e-documento-referenciado.md"` |
| IBS, CBS e IS | `"<plugin>/conhecimento/10-conceitos-tdn/reforma-tributaria-ibs-cbs-is.md"` |
| Leitura do XML (o que o motor lê, ausência não é zero) | `"<plugin>/conhecimento/50-metodo/leitura-do-xml.md"` |

Ao citar uma nota, diga qual é, a marca de origem do trecho (`[código]`, `[TDN]`, `[FAQ]` ou `[inferência]`) e se a nota é `rascunho` ou `revisado`. Se o cofre não sustenta a resposta, diga que falta sustentação.

## Como responder

Toda explicação separa três partes:

- **No XML:** o que o trecho mostra, com as tags como vieram (CFOP, CST, alíquota, NCM...). Tag ausente é ausente, não zero.
- **Interpretação:** o que o método fez com isso e por quê (a regra e a justificativa do `estado`, ou a nota do cofre).
- **A validar com o Fiscal:** a pergunta que continua em aberto. Se for pendência, ela está em `pendencias-para-o-fiscal.md`.

Não escolha a resposta pelo Fiscal e não proponha alterar a planilha gerada. Se o analista já tem a resposta do Fiscal, quem a põe na planilha é ele; depois, a revisão (`revisar.md`) confere a planilha contra o lote.

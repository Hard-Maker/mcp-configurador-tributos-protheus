# Destinos: gravar, incluir e enviar

`<plugin>` é a pasta do plugin indicada no SKILL.md. Troque o marcador por ela antes de rodar qualquer comando, mantendo as aspas.

A versão pronta fica sempre também na pasta de trabalho, em `cenarios-<AAAA-MM-DD>-<rótulo>/`. Publique no Drive ou no SharePoint só com o destino que o analista escolheu. Conector ausente ou desligado: diga qual e pergunte.

| Destino | Planilha nova | Incluir na existente |
| --- | --- | --- |
| Local | `gerar` no caminho informado. Não sobrescreve sem `--substituir`. | `acrescentar` sobre o arquivo, gravando em arquivo novo. Trocar o original pelo novo só com o OK do analista. |
| SharePoint | `gerar` e enviar à pasta informada. | Baixar a versão atual (`read_resource`, com `?as=file`), `acrescentar`, enviar com `sharepoint_update_file` e `ifVersion`, e conferir baixando de novo. |
| Google Drive | `gerar` e enviar com conversão para Planilhas. Confira fórmulas, listas e cores depois. `[não testado]` | Planilha do Google: escreva só as linhas novas pelo conector do Sheets, com a chave de 44 dígitos como texto. `[não testado com a saída do motor]` |

## Acrescentar numa planilha em uso

```text
python3 -I -B "<plugin>/motor/cenarios.py" acrescentar "<atual.xlsx>" "<pasta>/cenarios-erp.json" "<pasta>/<nova>.xlsx"
python3 -I -B "<plugin>/motor/cenarios.py" acrescentar "<atual.xlsx>" "<valores.json>" "<pasta>/<nova>.xlsx" --coluna E
```

Baixe a versão atual logo antes de acrescentar. O `cenarios.json` leva **só os cenários novos**, com o `id` em branco: o motor continua do maior ID da planilha.

O motor para com código 2, sem gravar nada, e diz o motivo quando:

- a planilha não tem as três abas e as 15 colunas do modelo;
- o ID já existe ou não continua a numeração;
- a empresa ou o responsável não está na lista suspensa ou não tem linha no Painel, ou as linhas novas passariam da 400;
- a linha de destino tem valor, fórmula, imagem ou célula mesclada.

Lista e Painel são do time: mostre o que falta e pergunte quem ajusta. Depois do ajuste, baixe de novo e repita.

**`--coluna`** preenche uma coluna, só quando o analista pedir aquela coluna. O `valores.json` é `{"CT-001": "texto final da célula"}`; também aceita o `cenarios-erp.json` que gerou a planilha. O texto novo precisa começar pelo que já está na célula. Se o time editou o texto, o motor lista os IDs e não grava: leia o texto atual daquelas células e monte o `valores.json` com ele mais o acréscimo. `--trocar-texto` substitui o que existe, e só com o OK do analista. IDs não encontrados são listados.

Os avisos da saída (filtro ativo, título que não cita a empresa nova, arquivo acima de 10 MB) vão para a entrega.

## SharePoint: o que o primeiro uso mostrou `[observado]`

- **Conflito** (alguém salvou no meio): baixe a versão nova e refaça sobre ela.
- **423, arquivo bloqueado** (alguém com ele aberto): não force. Guarde a versão pronta, avise e pergunte se tenta depois ou salva como cópia. Nunca crie cópia sem OK.
- **Tamanho:** o envio por referência de arquivo vai até 10 MB, e as evidências em imagem passam disso depressa. Acima do limite, entregue o arquivo local e peça o envio manual.
- Copie o identificador do arquivo do retorno do conector; não o redigite.

## Planilha do Google

O `acrescentar` lê `.xlsx`, não a planilha do Google. Ao escrever pelo conector, faça à mão as mesmas conferências: colunas iguais às do modelo, IDs a partir do maior, empresa e responsável nas listas e no Painel, linhas de destino vazias. Escreva só as linhas novas e leia de volta para conferir.

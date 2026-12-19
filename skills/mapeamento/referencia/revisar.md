# Revisar uma planilha já preenchida

`<plugin>` é a pasta do plugin indicada no SKILL.md. Troque o marcador por ela antes de rodar qualquer comando, mantendo as aspas.

O analista traz uma planilha de mapeamento preenchida (feita por ele, ou a gerada, depois de mexida) e o lote que ela deve cobrir. Você confere a planilha contra o lote e devolve só os erros e os ajustes, sem reescrever a tabela. Os comandos usam `python3`; troque pelo comando descoberto (`python.md`).

## Pasta da revisão

A revisão tem a sua pasta, `revisao-<AAAA-MM-DD>-<rótulo>/`, dentro da pasta de trabalho (regras da pasta no SKILL.md). Nunca use uma pasta `execucao-...`: o `conferir.py` sobrescreve `conferencia/`. Chamamos essa pasta de `<rev>`.

Peça o que faltar: a planilha `.xlsx`, o lote (ZIP ou pasta) e o CNPJ da filial. Mostre o que vai rodar e espere a confirmação.

## Comandos

```text
python3 -I -B "<plugin>/motor/filtrar.py" "<lote>" "<cnpj>" "<rev>"
python3 -I -B "<plugin>/motor/extrair.py" "<rev>/lote-filtrado.zip" "<cnpj>" "<rev>"
python3 -I -B "<plugin>/motor/planilha.py" "<planilha.xlsx>" "<rev>/planilha"
python3 -I -B "<plugin>/motor/conferir.py" "<rev>"
python3 -I -B "<plugin>/motor/consultar.py" revisao "<rev>"
```

- `filtrar.py` roda primeiro, como na geração (`gerar.md`, passo 2): grava `<rev>/lote-filtrado.zip` só com as notas em que o CNPJ é emitente ou destinatário, e `<rev>/filtro.json` com o que saiu. Código 3: nenhum documento com esse CNPJ; pare e devolva os emitentes de `cnpjs_fora`. Sem o filtro, as notas de outra filial entrariam na conferência como itens sem linha.
- `extrair.py` lê o lote filtrado, nunca o original. Os avisos de escopo (o que o filtro tirou, compras, CT-e, NFS-e) valem aqui também.
- `planilha.py` só lê a planilha; não a altera. Código 1: arquivo que não abre como `.xlsx` ou fora do modelo; mostre a mensagem. Aba que ele não reconhece sai como aviso.
- `conferir.py` grava `<rev>/conferencia/`.
- `consultar.py revisao` lê `conferencia/comparacao.json`, grava `<rev>/revisao.md` e mostra um resumo curto. Código 2: falta um arquivo; a mensagem diz qual script o produz.

## O que voltar ao analista

Na conversa: os erros e os ajustes a verificar, por código, com quantidade e exemplos, e o que não foi conferido. O detalhe completo fica em `<rev>/revisao.md`, que não se edita à mão. Não reescreva a tabela e não proponha valores: diga o que não bate e onde olhar.

**Erros** (corrigir na planilha):

| Código | O que é |
| --- | --- |
| `SEM_LINHA` | Item de emissão própria com o tributo que não cabe em nenhuma linha da Jornada Unificada. |
| `MAIS_DE_UMA_LINHA` | Item que cabe em mais de uma linha: as linhas se sobrepõem. |
| `ALIQUOTA_DIVERGENTE` | Linha cuja alíquota difere da dos itens que cabem nela. |
| `NCM_CONFLITO` | Chave de Regras por NCM com mais de uma alíquota de ICMS. |
| `NCM_REPETIDA` | Linha de Regras por NCM repetida (mesma chave e mesma alíquota). |
| `NCM_FALTANDO` | Combinação de NCM, UFs, origem e alíquota que o lote traz e Regras por NCM não tem. |

**Ajustes a verificar** (podem estar certos; confirmar):

| Código | O que é |
| --- | --- |
| `LINHA_SEM_ITEM` | Linha da Jornada sem nenhum item do lote que caiba nela: operação que o lote não cobre, ou linha a mais. |
| `LINHA_COM_VALIDAR` | Linha com a palavra VALIDAR em alguma coluna. |
| `NCM_SEM_EVIDENCIA` | Linha de Regras por NCM sem item do lote com a mesma chave e alíquota. |
| `NCM_SO_FORA_DO_RECORTE` | Linha de Regras por NCM que o lote só traz fora do recorte (NFC-e, NCM zerada, devolução própria). |

**Não conferido** (a revisão não olhou; não conclua que está certo):

| Código | O que é |
| --- | --- |
| `SEM_LEITURA` | Tributo que o XML não permite ler; as linhas dele não foram conferidas. |
| `ENTRADA_CFOP_INTERNO` | Linha de ENTRADA cujo CFOP só existe em nota de fornecedor; o CFOP de entrada é interno do cliente. Confirmar com o Fiscal. |
| `CST_PENDENTE` | Linha com CST que não é número (em branco, VALIDAR...). Definir o CST e rodar a revisão de novo. |
| `NCM_SO_ICMS` | Regras por NCM só é conferida para o ICMS. |
| `NFCE_FORA_DO_UNIVERSO` | NFC-e e notas de fornecedor não entram na conferência dos itens. |

## Onde está o detalhe de cada código

O fim do `revisao.md` tem a tabela "Como achar o detalhe", com o arquivo de `conferencia/` e o campo a olhar para cada código que apareceu. Em resumo:

| Código | ICMS | Outros tributos |
| --- | --- | --- |
| `SEM_LINHA`, `MAIS_DE_UMA_LINHA` | `sem_linha.json` | `vinculos_tributos.jsonl` |
| `ALIQUOTA_DIVERGENTE`, `LINHA_SEM_ITEM`, `LINHA_COM_VALIDAR`, `ENTRADA_CFOP_INTERNO`, `CST_PENDENTE` | `jornada.json` | `tributos.json`, na chave do tributo |
| `NCM_CONFLITO`, `NCM_REPETIDA`, `NCM_SEM_EVIDENCIA`, `NCM_SO_FORA_DO_RECORTE` | `ncm.json` | - |
| `NCM_FALTANDO` | `extras.json` | - |
| `SEM_LEITURA`, `NCM_SO_ICMS`, `NFCE_FORA_DO_UNIVERSO` | `comparacao.json` | `comparacao.json` |

Esses arquivos podem ser grandes e são JSON com recuo (`indent=1`): um registro ocupa várias linhas, e o `grep` devolve só a linha que casou, não o registro. Ache o registro pedido com `grep -n` (pelo `ref` do item ou pelo número da linha) para saber em que linha do arquivo ele está, e leia só o trecho em volta dela com a ferramenta Read, usando `offset` e `limit`. Não leia o arquivo inteiro. Para ver o item no XML, use `localizar.py` como em `explicar.md`, com o lote `"<rev>/lote-filtrado.zip"` e `"<rev>/inventario.json"`.

## Planilha que o próprio motor gerou

Na revisão de uma planilha gerada pelo `gerar.py`, alguns achados são esperados. Diga isso ao analista:

- `LINHA_SEM_ITEM` em linhas de NFC-e: a conferência não olha NFC-e, então toda linha de NFC-e cai aqui.
- `SEM_LINHA` de itens que ficaram em `PERFIL_INSEPARAVEL`: o gerador não faz linha para eles até o Fiscal definir o separador (padrões D2 e D7 em `gerar.md`). Confira com `consultar.py pendencias "<exec>" --tipo PERFIL_INSEPARAVEL` na pasta da geração.

O resto merece atenção, principalmente o que o analista mudou à mão.

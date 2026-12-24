# Especificação de motor/gerar.py, ferramenta gerar_planilha, versão 3

- **Versão:** 3.
- **Data:** 21/12/2026.
- **Situação:** implementada em motor/gerar.py e motor/xlsx.py; falta a abertura no Excel.
- **Base:** versão 2 (18/12/2026), mais a regra de levantamento por NCM aprovada pelo Sergio em 21/12/2026 e a tabela de CFOP do CONFAZ. Onde o texto e o código divergem, vale o código.

Convenções deste texto:
- O, S e P são os estados Observado, Sugerido e Pendente Fiscal.
- "Item próprio" é item de PROPRIA_SAIDA, NFCE_SAIDA ou PROPRIA_ENTRADA.
- "Tributo ativo" é cada tributo da Jornada, menos DIFAL e FCPCMP com `--sem-difal`.
- Os três FCP são tributos distintos no cadastro `[código: fisa168]`: FECPIC é o FCP do ICMS próprio (`pFCP`), FCPST o da substituição (`pFCPST`) e FCPCMP o do diferencial de alíquotas (`pFCPUFDest`).
- Tudo é só biblioteca padrão, rodando com `python3 -I`.
- Nada de float: toda conta usa Decimal.
- Nenhuma data ou hora do relógio entra nas saídas.
- "Piloto" é o primeiro lote real. Os dados dele ficam fora do git.

## 0. Mudanças desde a versão 1

| # | Mudança | Onde |
|---|---|---|
| 1 | UF da filial: emit.UF de todos os itens próprios da filial; mais de uma UF, ou nenhuma havendo item próprio, dá código 2. | §2 |
| 2 | Novas recusas com código 2: saída que é ou contém a execução, saída com os parâmetros dentro, saída que não é geração anterior, itens.jsonl ruim ou vazio, descrição acima do limite da célula. | §2 |
| 3 | Pasta temporária criada com `tempfile.mkdtemp` ao lado da saída, e não mais `<saida>.tmp`. | §2 |
| 4 | Falha de verificação (código 4) grava os 6 arquivos paralelos, sem o .xlsx. | §2 |
| 5 | Tratamento SEM_TRIBUTO: o item próprio sem o tributo entra em P[c], nunca gera linha e impede o ALL. | §4.3 |
| 6 | Separadores informativos novos na PERFIL_INSEPARAVEL: par de UF e grupo da nota. | §4.3 |
| 7 | Autoconferência por tributo ativo: item sem o tributo em linha reprova (`sem_tributo_enquadrado`). | §6.2 |
| 8 | Autoconferência acusa também item com linha e em pendência (`com_linha_e_pendente`). | §6.2 |
| 9 | Pendência NCM_SEM_REGRA: item em linha ALQ001 sem a chave na aba NCM (informativa). | §6.2, §6.4 |
| 10 | Pauta (vAliqProd, vUnid): T leva `UNIDADE:<valor>`; K fica vazio e P (ALIQUOTA_UNIDADE), sem ALQ007. | §4.2, §5 |
| 11 | Pendência DEVOLUCAO por linha com itens de finNFe 4; AR e K em O passam a S. | §5 |
| 12 | `escapar`, passo 1, com lookahead: cada sublinhado que abre `_xHHHH` é escapado sem consumir o padrão. | §1 |
| 13 | Limite de 32.767 caracteres por célula, contado em unidades UTF-16. | §1, §6.3 |
| 14 | `ErroGravacao(ErroModelo)`: conferência do arquivo gravado antes do `os.replace`. | §1, §8 |
| 15 | `xlsx.nome_da_aba` é a regra única do nome da aba; ValueError vira código 2. Recusa também `_xHHHH_`. | §1, §8 |
| 16 | O .xlsx e a pasta de saída seguem a umask. | §1, §2 |
| 17 | gerar.py lê itens.jsonl com o seu próprio `ler_itens`, que dá código 2 com o número da linha. | §1, §2 |
| 18 | Métricas do piloto atualizadas: Jornada 215, DUPLICIDADE_CIU 40, autoconferência, conferência estrita e cobertura. | §10 |
| 19 | Decisões do dono marcadas como padrões provisórios; duas decisões novas (perfil de UF em IBS/CBS e NF-e/NFC-e no IPI). | §11.2 |

### 0.1 Mudanças da versão 3 (21/12/2026)

A regra de levantamento por NCM vale só para a aba Regras por NCM. O mapeamento da Jornada só muda no nome do tributo do FCP do diferencial e na descrição do CFOP.

| # | Mudança | Onde |
|---|---|---|
| 20 | O FCP do diferencial (`pFCPUFDest`) sai como FCPCMP, na Jornada e na aba NCM. Antes saía como FECPIC, que no cadastro é o FCP do ICMS próprio. | §3, §4, D5 |
| 21 | Aba NCM com oito tributos: ICMS, ICMSST, FECPIC (`pFCP`), FCPST (`pFCPST`), IPI, II, DIFAL e FCPCMP. | §3 |
| 22 | Chave da linha da aba NCM ganha MVA e pauta: uma linha por variação de alíquota, MVA ou pauta. | §3 |
| 23 | Coluna B da aba NCM: "Regra Criada, Pendente Validação". A Jornada continua com o padrão D3. | §3, D3 |
| 24 | Coluna D da aba NCM: descrição do produto na nota (`xProd`), com as marcas VALIDAR no fim quando falta informação ou há conflito. | §3 |
| 25 | II: linha sem alíquota (o XML só traz `vBC` e `vII`), F vazio e P, com `vII ÷ vBC` como sugestão. | §3 |
| 26 | Coluna H (PAUTA) preenchida com o `vUnid` do IPI, quando positivo. | §3 |
| 27 | Coluna G da Jornada preenchida pela tabela de CFOP do CONFAZ (`motor/dados/cfop.json`, gerada por `motor/cfop.py`). | §5, §11.1 |
| 28 | `verificar_celulas`: as colunas de descrição (G da Jornada e D da aba NCM) são texto de fora e não entram nas proibições de "VALIDAR" e "EXCETO". | §6 |
| 29 | `DUPLICIDADE_CIU` e `CONFLITO_CIU` comparam alíquota, MVA e pauta. Aviso novo `NCM_SEM_REGRA_NA_JORNADA`. | §3, §6 |
| 30 | `versao_gerador` = "gerar/2". linhas.json da aba NCM ganha `mva`, `pauta`, `validar` e, na evidência, `descricoes` e `observados` (sai `evidencia.mva`). | §2 |
| 31 | Métricas do piloto medidas de novo. | §10 |

## 1. Módulos e funções

### motor/xlsx.py (genérico, sem lógica fiscal)
- Exceções:
  - `ErroModelo`: o modelo, ou o pacote gravado, não tem a estrutura esperada;
  - `ErroGravacao(ErroModelo)`: o arquivo gravado não passou na conferência depois da gravação.
- `escapar(texto) -> str`, em quatro passos e nesta ordem:
  1. cada `_` que abre `_xHHHH` vira `_x005F_`. O padrão usa lookahead e não consome o texto: `_(?=x[0-9A-Fa-f]{4}(?:_|[controles]))`. O terminador é `_` ou um controle que o passo 2 vai escapar. Assim, em `_x0041_x0042_` os dois começos ficam protegidos, e em `_x0041\x01` também;
  2. controles \x00-\x08, \x0B, \x0C, \x0E-\x1F, U+FFFE e U+FFFF → `_x%04X_`;
  3. `&`, `<`, `>` → entidades;
  4. `\r` → `&#13;`.
- `lexema(d: Decimal|int) -> str`: usa `comum.num(d)` ("0.0165", "0", "81.4634"); "-0" vira "0". Recusa float e bool (TypeError) e número não finito (ValueError).
- `LIMITE_CELULA = 32767` e `unidades_utf16(texto)`: o Excel conta o tamanho em unidades UTF-16 (caractere fora do BMP vale 2).
- Células:
  - `celula_texto(ref, s, txt)` → `<c r s t="inlineStr"><is><t xml:space="preserve">…</t></is></c>`; acima do limite, ValueError;
  - `celula_numero(ref, s, d)` → `<c r s><v>…</v></c>`;
  - `celula_vazia(ref, s)` → `<c r s/>`;
  - `celula_formula(ref, s, f, cache)`: com cache texto ou None, `t="str"` e `<v>escapado</v>` (`<v/>` se vazio), com o mesmo limite; com cache `Decimal`, sem `t`.
- `trocar_sheet_data(xml, linhas_novas: dict[int, list[str]], col_min, col_max) -> str`:
  - separa `<sheetData>…</sheetData>` e lê as linhas com `re.compile(r'<row\b[^>]*?(?:/>|>.*?</row>)', re.S)`, aceitando `<row …/>` (caso da linha 98);
  - exige que os elementos cubram o texto inteiro (conteúdo solto entre linhas é ErroModelo) e recusa linha repetida;
  - para cada r em `linhas_novas`, monta `<row r="r">` com as células novas e mais as células existentes de colunas fora de col_min..col_max (M na sheet2), em ordem de coluna, e fecha `</row>`;
  - não grava spans, ht, customHeight, s nem customFormat;
  - linhas que não existem são inseridas em ordem crescente; as demais ficam byte a byte.
- `ajustar_atributo(xml, padrao_exato, novo)`: substituição exata que exige exatamente 1 ocorrência, senão `ErroModelo`.
- `ajustar_validacoes(xml, trocas: dict[str, str])`: atua só dentro de `<dataValidations …>…</dataValidations>` e troca cada `sqref="<antigo>"` pelo novo. Exige que cada chave apareça uma vez. Nunca mexe em `<selection … sqref>`.
- `gravar_pacote(itens_zip, destino, conferir=None)`:
  - `[Content_Types].xml` primeiro, depois a ordem do modelo;
  - `ZipInfo` copiado (filename, date_time, external_attr, create_system), `compress_type=ZIP_DEFLATED`;
  - grava com `mkstemp` na mesma pasta, aplica a umask (`os.chmod`), roda `conferir(temporario)` se houver e só então faz `os.replace`. Qualquer erro apaga o temporário.
- `validar_pacote(caminho)`:
  - `testzip() is None`, sem partes repetidas e sem entrada de diretório;
  - `[Content_Types].xml` é a primeira parte;
  - todo .xml/.rels analisado com ElementTree, recusando DTD e entidade;
  - todo Override aponta para parte existente, e toda relação interna também;
  - em cada aba, linhas em ordem estritamente crescente e células em ordem dentro da linha, sem repetição.
- `assinatura_do_modelo(bruto)`: confere os trechos que a gravação conhece, a calcChain e a sua relação, os estilos da linha 6 da Jornada e da linha 5 de Regras por NCM e as fórmulas de AN6 e AO6. Diverge: ErroModelo.
- `nome_da_aba(nome_cliente)`: devolve `<cliente> - Jornada Unificada`. ValueError se o nome for vazio, passar de 31 caracteres, tiver `[]:*?/\`, controle, CR, LF ou tab, começar com apóstrofo ou tiver `_xHHHH_`.
- `gravar_modelo(caminho_modelo, destino, jornada, ncm, nome_cliente=None, autor=...)`: a gravação inteira (§8). Recusa destino igual ao modelo. Confere o sha256 do modelo antes e depois (ErroModelo se mudar).
- `conferir_gravacao(...)`: passo 11 da §8, rodado sobre o temporário. Falha: ErroGravacao.

### motor/gerar.py (lógica fiscal)
- `carregar_modelo(caminho)`:
  - lê os bytes, o sha256 e `planilha.montar_saidas` (listas, csts, cabeçalhos e validações);
  - confere a assinatura por `xlsx.assinatura_do_modelo` e exige as 12 listas usadas; modelo ilegível ou divergente dá código 5.
- `ler_parametros(caminho|None)`: chaves `cliente`, `filiais {cnpj: codigo}`, `status_inicial`, `descricoes_cfop`, `descricoes_ncm`. Todas são opcionais. Chave desconhecida vira aviso. Arquivo ilegível, tipo errado ou descrição acima de 32.767 caracteres dá código 2.
- `validar_uso(...)` e `validar_cliente(cliente)`: recusas de uso (§2), antes de ler o lote.
- `ler_itens(pasta)`: streaming de itens.jsonl. JSON inválido, linha que não é objeto e texto fora de UTF-8 dão código 2, com o número da linha.
- `acumular(itens, cnpj_filial, sem_difal) -> Acumulado` (o `passe1`): uma leitura que alimenta:
  - o acumulador NCM (seção 3);
  - o acumulador da Jornada `jornada[(tributo, sentido, CFOP)][cProd][T] -> Grupo`;
  - os ausentes `ausentes[(sentido, CFOP)][cProd][tributos que o item não traz] -> Grupo`, um grupo por conjunto, para não multiplicar a memória;
  - os candidatos de terceiros;
  - o escopo e as UFs da filial.
- `uf_da_filial(acc, cnpj_filial)` (§2).
- `Grupo`: `conferir.Evidencia` (itens, documentos, datas, 3 exemplos), mais:
  - por grupo de nota, um Counter;
  - participantes: set de CNPJ/CPF/idEstrangeiro, ou "SEM_DEST";
  - pares de UF, um Counter, e os itens de NFC-e sem UF de destino (`inferir`);
  - `orig`, NCM, natOp (`chave_texto`), cBenef e indIEDest/indFinal, um Counter cada;
  - testes de base (memória do ICMS e base de PIS/COF/IPI);
  - vIPI > 0 (sim ou não);
  - itens com finNFe 4 (`devolucao`);
  - documentos, chave → (nDup, tPag), para a duplicata.
- `tratamento(item, tributo, cfg) -> tuple` (seção 4.2).
- `produtos_da_operacao(acc, op)`: cProd → T → Grupo, já com SEM_TRIBUTO (seção 4.3).
- `montar_ncm(acc, ctx) -> (linhas, pendencias, avisos)`.
- `montar_jornada(acc, modelo, params, ctx) -> (linhas, pendencias, perfis)`.
- `propor_celulas(linha, ctx) -> dict[col, Proposta]`. Uma Proposta tem: valor, tipo, estado, origem, regra, justificativa, pergunta, sugestão, pendência, observados e alerta.
- `verificar_sobreposicao(linhas)`: levanta `ErroSobreposicao`.
- `autoconferir(pasta, linhas, pendencias, ctx, itens=None, linhas_ncm=None)`: segundo passe em streaming (seção 6.2).
- `verificar_celulas` e `verificar_ncm` (seções 6.3 e 6.4).
- `pendencias_ncm_sem_regra`, `pendencias_devolucao`, `pendencias_globais`, `pendencias_de_celulas`.
- `processar(pasta, modelo, params, sem_difal)`: os dois passes e as verificações, sem gravar.
- `gravar_xlsx(modelo, destino, jornada, ncm, params)`: chama `xlsx.gravar_modelo` e `validar_pacote` e relê com `planilha.montar_saidas`. Devolve as divergências.
- `main(argv)` e `executar(args)`.

**Reaproveitado sem alteração**
- `comum`: `dec`, `num`, `arredondar`, `tributo`, `chave_texto`, `situacao_aliquota`, `ler_json`, `gravar_json`, `gravar_jsonl`. O `comum.ler_itens` não é mais usado.
- `conferir`: `TRIBUTOS`, `UFS`, `MAX_EXEMPLOS`, `cst_do_item`, `tem_tributo`, `aliquota_do_item`, `chave_ncm`, `contexto_do_item`, `Evidencia`, `memoria_de_calculo`, `analisar_perfil_uf` e a função privada `_uf_casa`.
- `mapa`: `SEM_PAGAMENTO`.
- `planilha`: `montar_saidas`, `numero_para_coluna`, `coluna_para_numero`, `separar_ref`.

Nenhum módulo antigo foi alterado. `conferir.py` fica para depois (§12).

## 2. CLI, entradas e saídas

```
python3 -I motor/gerar.py <pasta_execucao>
  [--modelo "docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx"]
  [--parametros <arq>]        # padrão: <pasta_execucao>/parametros.json, se existir
  [--saida <dir>]             # padrão: <pasta_execucao>/geracao
  [--substituir] [--sem-difal]
```

**Lê**
- `itens.jsonl`, em dois passes de streaming.
- `inventario.json` (`cnpj_filial`) e `resumo.json` (`arquivos.xml`; `cnpj_filial` se o inventário não tiver), se existirem. O período sai das datas dos itens.
- O modelo, só para leitura.

**UF da filial**
- É o `emit.UF` de todos os itens próprios (PROPRIA_SAIDA, NFCE_SAIDA e PROPRIA_ENTRADA) com `emit.CNPJ == cnpj_filial`. Sem `cnpj_filial`, valem todos os itens próprios.
- Mais de uma UF: código 2.
- Nenhuma UF, havendo item próprio: código 2 ("UF da filial não determinada"; por exemplo, inventário de outra filial).
- Lote sem item próprio: a UF fica vazia, sem erro.

**Recusa e sai com código 2, antes de ler o lote, quando:**
- itens.jsonl não existe ou não é arquivo;
- o modelo não existe;
- a saída é o modelo, fica dentro dele ou de `docs/`, ou contém o modelo;
- a saída é a pasta de execução ou a contém;
- a saída contém o arquivo de parâmetros;
- a saída já existe sem `--substituir`;
- a saída existe e não é geração anterior;
- o caminho que receberia a saída existe e não é pasta.

**Geração anterior** é uma pasta real (não link) só com os 6 arquivos conhecidos e no máximo um `* - Mapeamento Configurador de Tributos.xlsx`, todos arquivos comuns, e um resumo.json com `versao_gerador` começando por "gerar/". Só ela pode ser apagada.

**Também dão código 2:**
- parâmetros ilegíveis, de tipo errado ou com descrição acima de 32.767 caracteres;
- nome de cliente que `xlsx.nome_da_aba` recusa;
- status inicial fora de tbListaStatus, ou "Regra Aprovada Fiscalmente";
- itens.jsonl com linha inválida (JSON, objeto ou UTF-8), com o número da linha;
- itens.jsonl sem nenhum item;
- UF da filial (acima);
- a saída deixou de ser geração anterior durante a geração.

Lote com itens, mas sem item próprio, não é recusado: sai com o aviso `SEM_ITEM_PROPRIO`, porque a aba NCM ainda sai dos itens de terceiros.

**Gravação**
- A pasta-mãe da saída é criada se faltar.
- Tudo vai para uma pasta temporária criada com `tempfile.mkdtemp` ao lado da saída: oculta (`.<nome>.<aleatório>.tmp`) e com permissão pela umask.
- No fim, confere de novo que a saída antiga é geração anterior, remove-a e renomeia a temporária com `os.replace`.
- A temporária é sempre removida no `finally`. Um `<saida>.tmp` de terceiros nunca é tocado.
- O sha256 do modelo é conferido antes e depois; se mudar, código 3, e a saída antiga fica.

**Códigos de saída:** 0 ok; 2 uso; 3 modelo alterado; 4 sobreposição, autoconferência, células, chave NCM ou releitura falhou; 5 modelo com assinatura inesperada.

Com código 4, o .xlsx não é gravado. Os outros 6 arquivos são gravados, com `verificacoes.ok = false` no resumo.

**Arquivos em `<saida>/`**
1. `<cliente ou "(Cliente)"> - Mapeamento Configurador de Tributos.xlsx`, com permissão pela umask.
2. `linhas.json`: uma entrada por linha da Jornada e da aba NCM, com os campos:
   - `id`, `aba`, `linha_planilha`, `tributo`, `sentido`, `cfop`;
   - `tratamento`;
   - `produtos` ("ALL" ou a lista) e `participantes`;
   - `pares_uf`, `pares_uf_inferidos`;
   - `evidencia`: itens, documentos, primeira e última data, meses, exemplos, por_grupo, ncms (n), orig, natOp (3 mais frequentes), cBenef, memória, duplicata, participantes (n);
   - `evidencia_unica`;
   - só na aba NCM: `ncm`, `uf_origem`, `uf_destino`, `orig`, `aliquota`, `mva`, `pauta` (texto canônico ou null), `validar` (a coluna D leva marca VALIDAR) e, na evidência, `terceiros`, `descricoes` (quantas descrições distintas) e `observados` (o que o lote mostra do campo sem valor: `modBCST=<n>`, a conta `vII ÷ vBC` ou `uTrib=<unidade>`).
3. `estado.jsonl` (seção 7).
4. `pendencias.tsv`: colunas `id, aba, escopo, linha_id, tipo, pergunta, itens, documentos, exemplos, sugestao`, com cabeçalho e ordenado por id.
5. `perfis.json`: por linha com lista, os campos:
   - `linha_planilha`, `tributo`, `sentido`, `cfop`;
   - `perfil_sugerido` (descrição);
   - `produtos`, `origens_observadas`, `ncms`;
   - `criterio_inclusao` ("cProd com tratamento T em <sentido> <CFOP> no lote <período>");
   - `criterio_remocao`;
   - `alerta`: "lista estática; produto novo não entra (vai pela TES)";
   - `pergunta` e `texto_excede_celula`.
6. `candidatos_terceiros.json`: itens de TERCEIROS e NFCE_TERCEIROS agrupados por (tributo, CFOP do emitente, CST), com contagens, NCMs (n) e exemplos.
7. `resumo.json`:
   - escopo: cnpj, uf, código da filial, período, meses, XMLs, itens, documentos e itens por grupo, `sem_difal`;
   - sha256 do modelo e `versao_gerador` = "gerar/2" (era "gerar/1" até a versão 2 desta especificação);
   - parâmetros usados (chaves);
   - critérios de separação (texto fixo da seção 4, com o SEM_TRIBUTO);
   - contagens: linhas por aba, tributo e sentido; células por coluna e por estado; pendências por tipo;
   - verificações: ok, falhas, sobreposição, autoconferência (com `ncm_sem_regra`) e células;
   - avisos: DUPLICIDADE_CIU, ALQ001_SEM_LINHA_NCM, NCM_SEM_REGRA_NA_JORNADA, CPROD_FORA_DO_PADRAO, AU_ACIMA_DO_LIMITE, PARAMETRO, SEM_ITEM_PROPRIO;
   - `perfis_inseparaveis`, `sugestao_perfil_operacao` e `xmls_chave` (exemplos das pendências específicas).

## 3. Aba Regras por NCM

Esta seção segue a regra de levantamento por NCM (21/12/2026). Ela vale só para esta aba e não muda o mapeamento da Jornada.

**Recorte**
- O universo são todos os itens, inclusive de terceiros.
- O item entra se `conferir.contexto_do_item(item) == "NO_RECORTE"` e nenhuma parte de `conferir.chave_ncm(item)` é None.
- Tributos, na ordem da aba, com o grupo e a tag do XML:

| Tributo (tbListaTributo) | Grupo | Tag | Quando o item gera linha |
|---|---|---|---|
| ICMS | ICMS | `pICMS` | alíquota positiva |
| ICMSST | ICMS | `pICMSST` | alíquota positiva |
| FECPIC (FCP do ICMS próprio) | ICMS | `pFCP` | alíquota positiva |
| FCPST (FCP da substituição) | ICMS | `pFCPST` | alíquota positiva |
| IPI | IPI | `pIPI` | alíquota positiva; ou, sem ela, `vUnid` positivo (linha de pauta) |
| II | II | — | `vII` positivo |
| DIFAL | ICMSUFDest | `pICMSUFDest` | alíquota positiva |
| FCPCMP (FCP do diferencial) | ICMSUFDest | `pFCPUFDest` | alíquota positiva |

- "Alíquota positiva" é `comum.situacao_aliquota(item, grupo, tag) == "positivo"`. Zero e ausente não geram linha.
- Com `--sem-difal`, DIFAL e FCPCMP ficam fora.
- PIS, COFINS, IBS e CBS não entram nesta aba.

**Chave da linha:** (chave_ncm, tributo, alíquota, MVA, pauta). `chave_ncm` é (sentido, NCM, UF de origem, UF de destino, orig). Cada parte da variação é texto canônico (`comum.num`) ou None:
- alíquota: `num(tag)`; None no II e na linha de pauta;
- MVA: só no ICMSST, `num(pMVAST)` quando a tag existe (zero inclusive); None quando o XML não traz a tag;
- pauta: só no IPI sem `pIPI` positivo, `num(vUnid)`.

Cada linha acumula Evidencia, a parcela de terceiros, um Counter de `xProd` (com os espaços normalizados) e um Counter do que o item mostra sobre o campo sem valor (`observados`): `modBCST=<n>` no ICMSST sem MVA, a conta `vII ÷ vBC` em pontos, com duas casas, no II, e `uTrib=<unidade>` na pauta.

O `id` da linha é o sha1 de (aba, tributo, sentido, NCM, UFs, orig, alíquota), com MVA e pauta acrescentadas só quando existem. Linha que já existia na versão 2 sem MVA mantém o id.

**Colunas** (estilos da linha 5)
| Col. | Valor | Tipo | Estado |
|---|---|---|---|
| A | "ENTRADA" ou "SAÍDA" | texto | O |
| B | "Regra Criada, Pendente Validação"; ou o `status_inicial` dos parâmetros, se houver | texto | S |
| C | NCM, oito dígitos | texto | O |
| D | descrição (abaixo) | texto | O, ou S quando leva marca ou vem dos parâmetros |
| E | o código do tributo, item exato de tbListaTributo | texto | O |
| F | `Decimal(alíquota)`, em pontos (18) | número | O; no II, vazio e P; na linha de pauta, sem célula |
| G | só ICMSST: `Decimal(MVA)` | número | O; sem `pMVAST` no XML, vazio e P |
| H | só na linha de pauta: `Decimal(vUnid)` | número | O; nas demais, P global |
| I | vazio | — | P global |
| J, K | UF de origem e de destino | texto | O |
| L | `ICMS.orig` | texto | O |

**Coluna D (DESCRIÇÃO)**
- Com `descricoes_ncm` nos parâmetros (ou `motor/dados/ncm.json`, se existir), vale a descrição informada para a NCM, estado S.
- Sem ela, o `xProd` mais frequente entre os itens da linha (empate: ordem alfabética), estado O. Havendo outras descrições, o texto ganha " (e mais N descrições)".
- Marcas, acrescentadas no fim e separadas por " | ". Com marca, a célula fica em estado S e o `alerta` do estado repete a marca:
  - `VALIDAR REGRA POR NCM E CONDIÇÕES DA OPERAÇÃO.` quando o XML não informa um campo da linha: a alíquota do II, a MVA do ICMSST ou a própria descrição;
  - `VALIDAR: MESMO CENÁRIO COM ALÍQUOTA, MVA OU PAUTA DIFERENTE.` quando a mesma (chave_ncm, tributo) tem mais de uma linha.
- Toda marca tem uma pendência: a da célula vazia (F ou G) ou a `CONFLITO_ALIQUOTA_NCM`.

**Perguntas das células vazias**
- F do II: o XML só traz `vBC` e `vII`. A pendência leva como sugestão a conta `vII ÷ vBC` observada no lote, com a contagem de itens. A conta não vai para a célula: é resultado, não a alíquota nominal.
- G do ICMSST: a pergunta cita a modalidade da base (`modBCST`) observada. Pauta de ICMS-ST não tem valor unitário no XML, por isso H não é preenchida no ST.
- I (MAJORACAO): não há tag no XML. Fica em branco em todas as linhas.

**Conflitos**
- Mesma (chave_ncm, tributo) com duas ou mais variações de alíquota, MVA ou pauta: todas as linhas ficam, cada uma com a marca de conflito em D. Gera a pendência `CONFLITO_ALIQUOTA_NCM`, com as variações, as contagens e os exemplos.
- Mesma (NCM, tributo, UFs, orig) nos dois sentidos, com a mesma variação: aviso `DUPLICIDADE_CIU` ("cadastrar uma vez"), um por variação comum. Com variações diferentes entre os sentidos: pendência `CONFLITO_CIU`. A CIU guarda alíquota, margem e pauta, por isso a comparação olha os três.
- Tributo com linha nesta aba e sem nenhuma linha na Jornada: aviso `NCM_SEM_REGRA_NA_JORNADA`. Acontece com FECPIC e FCPST, que o gerador não monta na Jornada, e com tributo que só aparece em nota de terceiros.
- Linha cuja evidência é um único item: marca `evidencia_unica` em linhas.json.

**Ordem:** sentido (ENTRADA, SAÍDA), NCM, tributo (ICMS, ICMSST, FECPIC, FCPST, IPI, II, DIFAL, FCPCMP), UF de origem, UF de destino, orig e a variação (alíquota, MVA, pauta; o que é None vem antes).

## 4. Aba Jornada Unificada

### 4.1 Universo
- Itens próprios. Entra o tributo para o qual `conferir.tem_tributo(item, cfg)` é verdadeiro e, quando `cfg["cst"]` existe, `cst_do_item` não é None. Isso inclui o ICMS, que tem `universo` "todos".
- `--sem-difal` tira DIFAL e FCPCMP.
- FECPIC (`pFCP`) e FCPST (`pFCPST`) não geram linha na Jornada: só entram na aba NCM (seção 3).
- O item próprio que não traz um tributo ativo conta, naquela operação, como o tratamento SEM_TRIBUTO (seção 4.3).
- Itens TERCEIROS e NFCE_TERCEIROS não geram linha. Vão para candidatos_terceiros.json e para a pendência global `TERCEIROS_CFOP_INTERNO`.
- ISS e retenções viram só a pergunta global `ISS_RETENCOES`. A vigência vira a pergunta global `VIGENCIA`.

### 4.2 Tratamento T por tributo
`modo(v)` vale POSITIVO, ZERO ou AUSENTE.

| Tributo | Como se forma T |
|---|---|
| ICMS | (CST, modo(pICMS), num(pRedBC), num(pDif)) |
| ICMS SIMP.NAC | (CSOSN, modo(pCredSN)) |
| ICMSST | (CST ou CSOSN, modo(pICMSST), num(pRedBCST)) |
| IPI | (CST, modo(pIPI)); com pIPI ausente e vUnid presente, (CST, "UNIDADE:<vUnid>") |
| PIS e COF | (CST, `aliquota_do_item`); com alíquota ausente e vAliqProd presente, (CST, "UNIDADE:<vAliqProd>") |
| CBSFED, IBSEST, IBSMUN | (CST, cClassTrib, `aliquota_do_item`, num de `gCBS`/`gIBSUF`/`gIBSMun.gRed.pRedAliq`, num do `….gDif.pDif` do mesmo grupo) |
| CBSREG, IBSERG, IBSMRG | (CSTReg, cClassTribReg, `aliquota_do_item`) |
| II | () |
| DIFAL e FCPCMP | (modo da tag de alíquota) |
| qualquer, item sem o tributo | `("SEM_TRIBUTO",)` |

O que fica fora de T e vai só para a evidência: cBenef, hipótese de base, indFinal e indIEDest, percurso, grupo da nota.

### 4.3 Agrupamento sem sobreposição
A operação é O = (tributo, sentido, CFOP). Só existe operação se algum item próprio traz o tributo nela. Para cada O:
1. `P[c]` = conjunto de T do cProd c em O. Inclui SEM_TRIBUTO quando algum item próprio de c no mesmo (sentido, CFOP) não traz o tributo. `Ts` = união dos `P[c]`.
2. Se `len(Ts) == 1`: uma linha com `produtos = "ALL"` e `participantes = "ALL"`. Com SEM_TRIBUTO em Ts isso nunca acontece: o ALL só sai quando todos os itens da operação trazem o tributo.
3. Senão:
   - `exclusivos[T] = sorted(c for c in P if P[c] == {T})`;
   - `conflito = {c: P[c] for c in P if len(P[c]) > 1}`;
   - para cada T ≠ SEM_TRIBUTO com `exclusivos[T]` não vazio: uma linha com `produtos = exclusivos[T]` e `participantes = "ALL"`;
   - SEM_TRIBUTO nunca gera linha. Produto só com SEM_TRIBUTO fica fora de qualquer linha do tributo, como no ERP deveria ficar;
   - para cada grupo de conflito (mesmo O e mesmo conjunto de T): uma pendência `PERFIL_INSEPARAVEL` com os cProd e, por T, itens, documentos, exemplos e participantes (n). Com SEM_TRIBUTO no conjunto, a pergunta diz: "N item(ns) não trazem X no XML: no ERP a regra da operação os enquadra e calcula o tributo". Leva também o teste de separadores, só informativo:
     - (a) participante por par;
     - (b) participante por operação, listas disjuntas por T e sem "SEM_DEST";
     - (c) indIEDest/indFinal;
     - (d) cBenef;
     - (e) orig;
     - (f) par de UF (perfil AR), com a NFC-e sem destino contada como (UF da filial, UF da filial);
     - (g) grupo da nota (NF-e ou NFC-e).
   - A sugestão da pendência lista os separadores possíveis no XML, ou "nenhum separador no XML".
   - T sem produto exclusivo não tem linha. Ele fica coberto pela pendência.
4. Nunca se fundem T diferentes. Linhas iguais em tudo menos E, F, G e AT vão para o resumo como `sugestao_perfil_operacao` (perfil OP agrupado) e não são fundidas.
5. Disjunção por construção: dentro de O, as listas são disjuntas e ALL só existe quando há um T. Entre operações, o CFOP difere e AT = CFOP.

**Por que SEM_TRIBUTO.** No ERP a regra enquadra pelo CFOP, pela UF, pelo participante e pelo produto, traga o XML o tributo ou não. Uma linha ALL de IPI no 5102 enquadra também a venda do mesmo produto por NFC-e, que não traz o grupo IPI, e o ERP calcularia um IPI que o XML não mostra. O caso típico no piloto é esse: o mesmo produto vendido por NF-e e por NFC-e.

### 4.4 Perfis
- **AT:** o CFOP como texto, estado S. Um perfil de operação por CFOP.
- **AR:**
  - Pares da linha: (uf_origem, uf_destino) dos itens. Na NFC-e (mod 65) sem `uf_destino`, usa (UF da filial, UF da filial) e conta em `pares_uf_inferidos`.
  - Se a UF da filial não aparece em nenhum rótulo de tbListaOrigemDestino: vazio e P (`PERFIL_UF`), porque os códigos 000001 a 000004 dependem de MV_ESTADO (C9).
  - Para cada item de tbListaOrigemDestino, lido do modelo, `p = conferir.analisar_perfil_uf(item)` vê se cobre todos os pares (mesma lógica de `_uf_casa`). EX só é coberto por TODAS sem exceção (R7).
  - Preferência: LISTA/LISTA, depois um lado TODAS, depois TODAS/TODAS; empate pela ordem da lista. Vale o primeiro que cobre.
  - Estado:
    - O, se a escolha é LISTA/LISTA, o conjunto de pares é exatamente o do rótulo, sem inferência de NFC-e e sem EX;
    - S nos demais casos;
    - S com pergunta se algum par tem "EX";
    - vazio e P (`PERFIL_UF`) se nenhum rótulo cobre.
  - Com inferência de NFC-e, vai uma justificativa.
  - Em linha de devolução, O passa a S (seção 5).
  - IBS/CBS segue a mesma regra de cobertura. A equipe usa 000002 nessas linhas: ver D6 (§11.2).
- **AS:** o item de tbListaPerfilParticipante que começa com "ALL -", estado S.
- **AU:**
  - Com `produtos == "ALL"`: o item de tbListaPerfilProduto ("ALL - Todos os produtos"), estado S.
  - Com lista: "PRODUTOS: " + ", ".join(cProd ordenados por (len, texto)), estado S. A pergunta da lista estática vai para perfis.json e o alerta, para estado.jsonl.
  - Sem NCM, ORIGEM, EXCETO ou critério dentro da célula.
  - Se o texto passar de 32.000 unidades UTF-16: vazio, P (`LISTA_PRODUTOS_LONGA`), `perfis.json[id].texto_excede_celula` e aviso AU_ACIMA_DO_LIMITE.
  - Se algum cProd não for só dígitos ou tiver 8 dígitos: aviso CPROD_FORA_DO_PADRAO no resumo (a conferência não lê).

## 5. Jornada, coluna a coluna (estilos da linha 6)

| Col. | Regra (id `COL.nome.v1`) | Tipo | Estado |
|---|---|---|---|
| B | `filiais[cnpj_filial]` | texto | S (origem parâmetro); sem ele, vazio e P (CADASTRO) |
| C | vazio | — | P global |
| D | status inicial (D3, §11.2) | texto | S |
| E | "ENTRADA" ou "SAÍDA" | texto | O |
| F | `int(CFOP)` | número | O; CFOP não numérico, vazio e P |
| G | `descricoes_cfop` dos parâmetros ou `motor/dados/cfop.json` (tabela do CONFAZ, §11.1 item 15), sem espaços nas pontas; nunca natOp | texto | S; CFOP fora da tabela, vazio e P |
| H | código do tributo | texto | O |
| I | ver abaixo | texto | S ou P |
| J | ICMS: pRedBC/100; ICMSST: pRedBCST/100; tag ausente fica vazia; outros tributos, sem célula | número | O |
| K | ver abaixo | — | — |
| L | CBS/IBS: pRedAliq/100 se presente, senão vazio | número | O |
| M | vazio | — | P global |
| N | "(Base * Alíquota)"; com pDif > 0 (ICMS ou gDif), vazio e P (DIFERIMENTO, R17) | texto | S |
| O–AD | vazio | — | P global |
| AE | ver abaixo | texto | S ou P |
| AF | vazio | — | P global (regime) |
| AG | ver abaixo | texto | S ou P |
| AH | ver abaixo | texto | S ou P |
| AI | ICMS e CBS/IBS: pDif/100 (ICMS pDif; CBS/IBS gDif); tag ausente fica vazia | número | O |
| AJ, AP | vazio; com J > 0, P (PARCELA_REDUZIDA) com pergunta R18 e sugestão "1-…" só no estado | — | P |
| AK | cClassTrib ou cClassTribReg | texto | O |
| AL | CST ou CSOSN (II, DIFAL e FCPCMP ficam vazios) | texto | O |
| AM | vazio, com sugestão "= AL (<CST>)" e pergunta R20 | — | P (CST_DEVOLUCAO) |
| AN | fórmula da linha n e cache (seção 8) | fórmula | — |
| AO | fórmula estruturada; cache = texto de AG, ou 0 numérico se AG vazio | fórmula | — |
| AQ | vazio | — | P global |
| AR–AU | seção 4.4 | — | — |

**K (alíquota)**
- ICMS, ICMSST, IPI, DIFAL e FCPCMP com modo POSITIVO: o item exato "ALQ001 - REGRA NCM" de tbListaRegraAliquota, estado S.
- Tag presente e igual a zero: número 0, estado O.
- Tag ausente: vazio e P (`ALIQUOTA_AUSENTE`), com a sugestão "ALQ007 - Alíquota Zero" e a pergunta G2.
- Pauta (T com "UNIDADE:", no IPI, PIS e COF): vazio e P (`ALIQUOTA_UNIDADE`), com a pergunta de alíquota por unidade (CIU tipo 2) e **sem** sugestão. Pauta não é alíquota zero.
- PIS, COF, CBS, IBS e REG com valor: Decimal/100 (1,65 vira 0.0165), estado O. Sem valor: como a tag ausente.
- ICMS SIMP.NAC e II: vazio e P.
- Em linha de devolução, O passa a S (abaixo).

**I (memória)**
- Os textos BC000x vêm de tbListaBaseCalculo, lida do modelo.
- As constantes do gerador são:
  - `ICMS_COM_IPI = "(MERCADORIA + FRETE + SEGURO + DESPESAS + VAL:IPI ) - ( DESCONTO )"`;
  - `ST_COM_IPI = "((MERCADORIA + FRETE + SEGURO + DESPESAS + VAL:IPI) - DESCONTO) * I:MVA"`;
  - `ST_SEM_IPI = "((MERCADORIA + FRETE + SEGURO + DESPESAS) - DESCONTO) * I:MVA"`;
  - `IBSCBS` = a fórmula longa com `O:` usada pela equipe.
- O subtotal é calculado como em `memoria_de_calculo`. Todas as comparações são feitas em centavos.

| Tributo | Situação | I | Estado |
|---|---|---|---|
| ICMS | POSITIVO, SO_COM_IPI e SO_SEM_IPI > 0 ao mesmo tempo | vazio, com contagens por indFinal/indIEDest | P (MEMORIA_MISTA) |
| ICMS | POSITIVO, algum item NENHUMA ou sem memória | vazio | P |
| ICMS | POSITIVO, SO_COM_IPI (com ou sem AMBAS) | ICMS_COM_IPI, com pergunta C1 (D4) | S |
| ICMS | POSITIVO, SO_SEM_IPI e/ou AMBAS | BC0001 | S |
| ICMS | ZERO ou AUSENTE, CST 40, 41 ou 50, vBC ausente ou 0 em todos os itens | BC0003, com alerta R13 | S |
| ICMS | ZERO ou AUSENTE, outro caso | vazio | P |
| ICMSST | POSITIVO, todos os itens com vIPI ausente ou 0 | ST_SEM_IPI | S |
| ICMSST | POSITIVO, algum item com vIPI | ST_COM_IPI, com pergunta C1 | S |
| IPI | POSITIVO, `IPI.vBC` == subtotal em todos | BC0001 | S |
| IPI | POSITIVO, outro caso | vazio | P |
| IPI | não POSITIVO, CST 02, 03, 04, 05, 52, 53, 54 ou 55, vBC ausente ou 0 | BC0003, com alerta R13 | S |
| IPI | não POSITIVO, outro caso | vazio | P |
| PIS/COF | valor > 0, algum item sem hipótese, ou itens só BC0001 e itens só BC0002 | vazio | P |
| PIS/COF | valor > 0, há itens só BC0001 (e os demais fecham nas duas) | BC0001 | S |
| PIS/COF | valor > 0, há itens só BC0002 (e os demais fecham nas duas) | BC0002 | S |
| PIS/COF | valor > 0, todos fecham nas duas (ICMS zero) | BC0002 | S |
| PIS/COF | 0, ausente ou pauta, CST 04 a 09, vBC ausente ou 0 | BC0003, com alerta R13 | S |
| PIS/COF | 0, ausente ou pauta, outro caso | vazio | P |
| CBS/IBS | alíquota > 0 | IBSCBS, com justificativa "hipótese não testada" | S |
| CBS/IBS | outro caso | vazio, com sugestão BC0003 | P |
| ICMSST não POSITIVO, REG, II, DIFAL, FCPCMP, SIMP.NAC | — | vazio | P |

O cBenef nunca vai para I nem para J: fica só na evidência.

**AG**
- Só na SAÍDA, e o estado é S:
  - ICMS com CST 00, 10, 20 ou 70 e modo POSITIVO → "1-Tributado";
  - ICMS 40 ou 41 → "2-Isento";
  - IPI 50 POSITIVO → "1-Tributado"; IPI 52 → "2-Isento";
  - PIS/COF 01 ou 02 com valor > 0 → "1-Tributado";
  - CBS/IBS CST 000 com alíquota > 0 → "1-Tributado".
- Qualquer outro caso, e toda ENTRADA: vazio e P.

**AH**
- IPI e ICMSST com modo POSITIVO, conforme os documentos da linha:
  - todos com nDup > 0 → "6-Soma NF e Duplicata";
  - todos sem duplicata e com tPag == {"90"} → "5-Soma Total NF";
  - senão vazio e P.
- IPI e ICMSST sem modo POSITIVO: vazio e P.
- ICMS, ICMS SIMP.NAC, PIS, COF, CBS/IBS, DIFAL e FCPCMP → "1-Sem Ação", estado S.
- REG e II: vazio e P.

**AE**
- Cada item de tbListaRegraEscrituracao é lido com `^([A-Z]{2})\d{4}\s*-\s*\S+\s*\|\s*(CST|CSOSN)\s*(\d+)\s*$`.
- Mapa de prefixo para candidato: IC é ICMS (CST) ou ICMS SIMP.NAC (CSOSN); PI é PIS; CF é COF; IP é IPI. ICMSST e II nunca têm candidato.
- Se existe exatamente um item para (tributo, código), ele é o candidato.
- Linhas com o mesmo candidato e a mesma configuração (AG, AH, AJ) recebem o item, estado S, com pergunta "confirmar que a regra cadastrada tem esta escrituração".
- Se a configuração diverge, ou se não há candidato: vazio e P (CADASTRO). No estado vai a sugestão `XXccss` no padrão da equipe (CST com 2 dígitos e sequência de 2 por configuração distinta; CSOSN com 3 + 1), que nunca é escrita na célula.

**Devolução**
- Toda linha cujo grupo tem itens com finNFe 4 gera a pendência `DEVOLUCAO` (escopo linha).
- A pergunta: a regra só atua em devolução lançada sem item de origem. Com vínculo à nota original, o motor usa os tributos da nota original e a linha é desnecessária. Nota original anterior à reforma exige a regra IBS/CBS 410/410031. A devolução é lançada com vínculo?
- AR e K com estado O passam a S, com a justificativa "linha de devolução: a regra só atua em devolução sem item de origem".

**Ordem das linhas:** ENTRADA, depois SAÍDA; `int(CFOP)`; tributo na ordem ICMS, ICMS SIMP.NAC, ICMSST, IPI, PIS, COF, CBSFED, IBSEST, IBSMUN, CBSREG, IBSERG, IBSMRG, II, DIFAL, FCPCMP; linha ALL antes; depois mais itens primeiro; por fim `repr(T)`. Sem linhas em branco entre os blocos.

**Id da linha:** "L" + os 10 primeiros caracteres hexadecimais do sha1 de `json.dumps([aba, tributo, sentido, cfop, T, produtos], sort_keys=True)`.

**ISS, Listas e csts:** não mudam (a ISS fica com N = 0).

## 6. Verificações que bloqueiam a gravação (código 4)

1. **`verificar_sobreposicao`.** Para cada tributo e cada par de linhas, há interseção se as cinco dimensões coincidem ao mesmo tempo:
   - CFOP igual;
   - pares de UF cobertos pelos rótulos (AR vazio conta como tudo);
   - participantes (ALL cruza com tudo);
   - produtos (ALL cruza com tudo);
   - origens (todas, na versão 2).

   Qualquer interseção bloqueia. Linhas idênticas também.
2. **`autoconferir`, segundo passe em streaming.** Para cada item próprio e **cada tributo ativo**, enquadra pela semântica do ERP, sem olhar o CST:
   - mesmo tributo, sentido e CFOP;
   - par de UF normalizado coberto por AR;
   - participante em AS;
   - cProd em AU.

   O item que não traz o tributo também é enquadrado, porque no ERP a regra não olha o XML. O resultado tem de cumprir:
   - (a) nenhum item com o tributo em 2 ou mais linhas (`itens_em_mais_de_uma_linha`);
   - (b) item com o tributo em 0 linhas se e somente se o par (O, cProd) estiver numa pendência `PERFIL_INSEPARAVEL`. As duas direções são conferidas: `sem_linha_fora_de_pendencia` e `com_linha_e_pendente`;
   - (c) o T do item é igual ao T da linha que o enquadra (`tratamento_divergente` = 0);
   - (d) a soma dos itens sem linha por tributo é igual à soma dos itens das pendências daquele tributo (`soma_divergente` vazio). O item sem o tributo que está em pendência conta em sem linha, para a soma fechar;
   - (e) nenhum item sem o tributo cai numa linha dele (`sem_tributo_enquadrado` = 0).

   No mesmo passe, cada item com o tributo enquadrado numa linha com K = ALQ001 (ICMS, ICMSST, IPI, DIFAL e FCPCMP) é conferido contra a aba NCM. A aba precisa ter (NCM, tributo, UF de origem, UF de destino, orig) com a alíquota do XML. Não se olha o sentido. Na NFC-e sem destino vale o par inferido. A falta vira a pendência `NCM_SEM_REGRA` e não bloqueia (seção 6.4).
3. **Consistência das células:**
   - K = 0 com I preenchido exige que I seja BC0003;
   - J > 0 exige um registro P em AJ;
   - nenhuma célula contém "VALIDAR";
   - "EXCETO" só aparece em AR da Jornada (rótulos 000003 e 000004);
   - as duas proibições acima não valem para as colunas de descrição, G da Jornada e D da aba NCM (`TEXTO_LIVRE`): o texto delas vem de fora (tabela do CFOP, `xProd`) e a D leva a marca VALIDAR da seção 3;
   - nenhum número em B, C, AK, AL, AM ou AT;
   - toda célula com estado P está vazia;
   - todo valor de coluna com validação é exatamente um item da lista;
   - nenhum texto passa de 32.767 unidades UTF-16.
4. **Aba NCM:**
   - nenhuma chave completa (com alíquota, MVA e pauta) repetida: falha;
   - tributo com linha na aba NCM e sem linha na Jornada: aviso NCM_SEM_REGRA_NA_JORNADA;
   - toda linha da Jornada de ICMS, IPI, ICMSST, DIFAL ou FCPCMP com K = ALQ001 tem pelo menos uma linha na aba NCM com o mesmo tributo e sentido. A falta vira o aviso ALQ001_SEM_LINHA_NCM;
   - `NCM_SEM_REGRA` (do passe 2): uma pendência por chave da CIU que falta, com itens, exemplos, as alíquotas que a aba tem para a chave e uma nota quando os itens são de NFC-e (fora do recorte da aba). Fica também em `resumo.verificacoes.autoconferencia.ncm_sem_regra`. Não bloqueia: incluir a linha ou separar a regra é decisão do Fiscal.
5. **Releitura.** Depois de gravar, cada célula relida tem de ter o valor e o tipo pretendidos (seção 8, passo 11). Divergência: código 4 e o .xlsx é apagado.

## 7. Estado e evidência: estado.jsonl

Um registro por célula escrita ou pendente de uma linha, ordenado por (aba, linha, índice da coluna). Campos:
- `modelo_sha256`, `gerador`;
- `aba`, `celula`, `linha_id`, `coluna`, `cabecalho`;
- `valor_modelo` (null), `valor`, `tipo` (texto, número, fórmula ou vazio);
- `estado` (O, S ou P) e `origem` (xml, método, parâmetro, lista, modelo ou fórmula);
- `regra`, `justificativa`, `alerta`;
- `evidencia`: `{"linha_id", "itens", "documentos", "exemplos"[≤3], "valores_observados"}`;
- `pergunta`, `sugestao`, `pendencia` (só com estado P);
- `responsavel` (null) e `data_decisao` (null).

Colunas vazias por desenho em todas as linhas (C, M, O–AD, AF, AQ; H e I da aba NCM) têm um único registro global, com `celula` = intervalo (por exemplo "C6:C223"). Na aba NCM, a linha de pauta tem além disso o registro da sua célula H, em O.

Cada P gera uma linha em pendencias.tsv, com o tipo `CAMPO_FISCAL` ou o tipo específico.

**Tipos de pendência**
- Por célula: CADASTRO, PERFIL_UF, DIFERIMENTO, PARCELA_REDUZIDA, CST_DEVOLUCAO, MEMORIA_MISTA, ALIQUOTA_AUSENTE, ALIQUOTA_UNIDADE, LISTA_PRODUTOS_LONGA e CAMPO_FISCAL.
- Por linha ou grupo de linhas: DEVOLUCAO, CONFLITO_ALIQUOTA_NCM, CONFLITO_CIU e NCM_SEM_REGRA.
- Por operação: PERFIL_INSEPARAVEL.
- Globais: TERCEIROS_CFOP_INTERNO, ISS_RETENCOES, VIGENCIA e PONTO_DO_LOTE.

PONTO_DO_LOTE (24/12/2026) sai só de itens de emissão própria, uma pendência por ponto de `PONTOS_DO_LOTE`; na COFINS da importação, uma por NCM. Não muda célula nem linha: leva ao Fiscal o que se repetiu nos mapas do primeiro projeto.

## 8. Gravação do .xlsx, passo a passo

Seja u = 6 + max(N, 1) − 1 na Jornada e v = 5 + max(M, 1) − 1 na aba NCM.

1. Ler o pacote: lista de (ZipInfo, bytes) na ordem do modelo. Conferir a assinatura e o nome da aba antes de mexer.
2. **xl/worksheets/sheet1.xml**
   - Estilos de B..AU tirados da linha 6: B31, C39, D32, E30, F34, G46, H34, I46, J–N43, O–P46, Q–R45, S–T46, U–V45, W46, X45, Y–AA46, AB45, AC47, AD–AE45, AF–AH34, AI43, AJ34, AK38, AL–AM44, AN46, AO34, AP–AR34, AS38, AT39, AU48.
   - `trocar_sheet_data` nas linhas 6..u, colunas B..AU. Isso reescreve as linhas 14 (o "." de AU14), 20, 46–53 e as que têm altura fixa, e cria a 7 e as demais que faltam.
   - Com N = 0, a linha 6 fica como no modelo.
   - `<dimension ref="B3:AU425"/>` → `B3:AU{max(425, u)}`.
   - `ajustar_validacoes`:
     - cada uma de AO6, AE6, AS6, AQ6, AJ6, AH6, AG6, AF6, AP6, AD6, AB6, X6, V6, U6, R6, Q6, P6, O6, AR6, E6, H6 e D6 vira `X6:X{u}` (só se u > 6);
     - `AE1:AE5 AE7:AE1048576` → `AE1:AE5 AE{u+1}:AE1048576`;
     - `count`, `xr:uid` e `<selection sqref="B6:AI6">` ficam como estão.
3. **AN e AO, na linha n**
   - AN: `_xlfn.IFNA(VLOOKUP(CONCATENATE(AM{n},H{n}),csts!C:D,2,0),_xlfn.IFNA(VLOOKUP(CONCATENATE(AM{n},H{n}," SIMPLES"),csts!C:D,2,0),""))`, com `t="str"`.
   - Cache de AN: procurar (sem diferenciar maiúsculas) a chave AM+H na coluna C de csts.json; senão AM+H+" SIMPLES"; senão "". É a primeira ocorrência, e a coluna D é a descrição.
   - AO: `Tabela146711[[#This Row],[* Livro (Incidência)]]`.
   - Nas duas, o `&`, o `<` e o `>` do texto da fórmula são escapados.
4. **xl/tables/table1.xml:** no elemento `<table`, `ref="B5:AU6"` → `ref="B5:AU{u}"`. O sortState e a calculatedColumnFormula não mudam, e não se acrescenta autoFilter.
5. **sheet2.xml**
   - Estilos de A..L tirados da linha 5: A27, B28, C36, D37, E28, F35, G35, H–L27.
   - `trocar_sheet_data` nas linhas 5..v, colunas A..L, preservando `<c r="Mn" s="5"/>`.
   - Dimension `A1:M{max(603, v)}`.
   - Validações A5, B5 e E5 viram `X5:X{v}`. `<selection sqref="G5:I5">` não muda.
   - table2: `ref="A4:L{v}"`.
6. **sheet3 e table3:** sem mudança.
7. **xl/workbook.xml**
   - `<calcPr calcId="191029"/>` → `<calcPr calcId="191029" fullCalcOnLoad="1"/>`.
   - Se houver `cliente`, `name="(Cliente) - Jornada Unificada"` → `name="<nome_da_aba(cliente)>"`, escapado para atributo. As regras do nome são as de `xlsx.nome_da_aba` (§1). O gerar.py aplica a mesma regra antes de ler o lote e recusa com código 2.
   - activeTab continua 3.
8. **calcChain**
   - Retirar a parte `xl/calcChain.xml`.
   - Em `xl/_rels/workbook.xml.rels`, retirar a `<Relationship …>` cujo Type termina em `/calcChain` (hoje rId10).
   - Em `[Content_Types].xml`, retirar `<Override PartName="/xl/calcChain.xml" …/>`.
9. **docProps**
   - core.xml: o conteúdo de `dc:creator` e de `cp:lastModifiedBy` vira "motor/gerar.py"; as datas ficam.
   - app.xml: o primeiro `<vt:lpstr>` de TitlesOfParts recebe o nome novo, se houve renomeação.
   - custom.xml, webextension, docMark, customXml, persons e printerSettings ficam byte a byte.
10. **Gravar:** `gravar_pacote` com os ZipInfo do modelo, o que garante bytes iguais entre execuções. O arquivo segue a umask.
11. **Conferir, no temporário, antes do `os.replace`** (`conferir_gravacao`; falha é `ErroGravacao`):
    - `validar_pacote`;
    - `planilha` relê o arquivo; o layout só pode diferir do modelo em: refs das tabelas, sqref das validações, contagem de fórmulas, dimensão, linhas de dados e, se houve renomeação, o nome da aba;
    - a aba da Jornada tem o nome novo;
    - cada célula gravada tem o valor, o tipo e a fórmula pretendidos.
12. **Conferir depois de gravar** (gerar.py):
    - `validar_pacote` de novo e releitura por `planilha.montar_saidas`, comparando valor e tipo com as propostas;
    - sha256 do modelo inalterado (`xlsx.gravar_modelo` confere; `executar` confere de novo e dá código 3).
    - ErroModelo, ErroGravacao e ValueError da gravação viram divergência: código 4, sem .xlsx.

## 9. Testes unitários (motor/testes/test_xlsx.py e test_gerar.py, unittest)

Usam o modelo real de docs/, que não tem dado de cliente, e itens fictícios (`item(**campos)` como em test_conferir), com CNPJs fictícios, cProd "101"/"102"/"103" e NCM "01012100". Em 18/12/2026: test_xlsx 30 testes e test_gerar 48, todos OK.

**xlsx**
- X1. `escapar` em ida e volta: "00", espaços nas pontas, `&<>`, `\x0b`, `\r`, "_x000D_" literal; os quatro passos em ordem.
- X1b. Sublinhado compartilhado: `_x0041_x0042_` e `_x0041\x01`, inclusive em ida e volta por `planilha.montar_saidas` em N e no cache de AN.
- X2. `lexema(Decimal("1.65")/100)` dá "0.0165"; 0 dá "0"; 81.4634 dá "81.4634".
- X3. Gravar N ∈ {0, 1, 9, 48, 93, 230, 500} na Jornada e M ∈ {0, 1, 700} na NCM, conferindo:
  - testzip;
  - todas as partes bem formadas;
  - nenhum `<c r>` duplicado;
  - linhas e colunas em ordem;
  - ref das tabelas;
  - sqref das validações;
  - selection inalterada;
  - AE com u + 1;
  - dimension;
  - ausência da calcChain, da rel e do Override;
  - fullCalcOnLoad;
  - sem "." em AU14 com N ≥ 9;
  - sem ht na 98 com N ≥ 93;
  - sem s=3/4 nas linhas 46–53.
- X4. Releitura com `planilha.montar_saidas`: valores e tipos iguais e diferenças do layout só nas chaves permitidas.
- X5. AN com as referências da linha e cache vindo de csts (AM = "00" e H = "ICMS" dá "Tributada Integralmente"); AO com cache texto ou 0.
- X6. Duas gravações com bytes idênticos; sha256 do modelo igual.
- X7. Renomeação da aba em workbook.xml e app.xml; nome com 32 caracteres e nome com `_xHHHH_` recusados.
- X8. Limite de 32.767 unidades UTF-16 em `celula_texto` e no cache de fórmula (AU de emoji com 16.390 caracteres e 32.770 unidades).
- X9. Permissão do arquivo pela umask.
- X10. Travas: `validar_pacote` acusa relação ausente e DTD; a conferência acusa layout alterado e célula gravada errada; modelo alterado durante a gravação; destino igual ao modelo.

**gerar**
- G1. T de cada tributo, incluindo pRedBCST no ST e gRed/gDif no IBS/CBS; universo do tributo.
- G2. Agrupamento:
  - 1 tratamento dá ALL;
  - 2 tratamentos com produtos disjuntos dão 2 listas;
  - cProd em conflito fica fora das listas e gera 1 pendência;
  - T só com produtos em conflito não gera linha.
- G3. `verificar_sobreposicao` levanta erro com linhas ALL e lista no mesmo CFOP, e com duas listas que se cruzam.
- G4. `autoconferir`:
  - NFC-e sem uf_destino enquadra em 000001;
  - item em duas linhas e T divergente fazem falhar;
  - a pendência cobre os itens sem linha.
- G5. AR:
  - origem e destino na mesma UF dos rótulos dão 000001 (O);
  - interestadual dá 000003 (S);
  - EX dá 000002 (S, com pergunta);
  - pares que nenhum rótulo cobre e filial de UF fora dos rótulos dão vazio e P.
- G6. K: ausente dá vazio e P; zero dá 0; PIS 1,65 dá 0.0165; positivo por NCM dá "ALQ001 - REGRA NCM".
- G7. I: os casos SO_COM/SO_SEM/AMBAS/mistura, BC0002 e BC0003 só com CST sem incidência e vBC zerado.
- G8. AG, AH (duplicata SIM, NÃO e mista) e AE (candidato único dá S; reuso com configuração diferente dá P).
- G9. NCM:
  - conflito de alíquota dá duas linhas, uma pendência e a marca de conflito em D;
  - ICMSST e FCPCMP com os nomes da lista;
  - MVA exata; uma linha por MVA, com pendência; ICMS-ST sem `pMVAST` dá G vazio e P com a marca em D;
  - B com "Regra Criada, Pendente Validação"; D com o `xProd` mais frequente, e a descrição dos parâmetros na frente dele;
  - FECPIC por `pFCP`, FCPST por `pFCPST`; II sem alíquota, com a conta `vII ÷ vBC` na sugestão;
  - pauta do IPI por `vUnid`;
  - exclusões aplicadas: mod 65, NCM 00000000, finNFe 4 em entrada própria, UF ausente, zero, ausente;
  - terceiros entram;
  - aviso de CIU.
- G10. Estado: toda célula P vazia e registrada; toda célula escrita registrada; sem VALIDAR fora das colunas de descrição; "EXCETO" só em AR.
- G11. Determinismo de todas as saídas; recusa sem `--substituir`; recusa de saída igual ao modelo; nome de aba recusado dá código 2; `--sem-difal`.
- G12. SEM_TRIBUTO: item sem o tributo impede o ALL; a autoconferência reprova item sem o tributo em linha.
- G13. Revisão fiscal: NCM_SEM_REGRA para item em linha ALQ001; DEVOLUCAO vira pendência e tira o O de AR e K; pauta não sugere alíquota zero.
- G14. Travas: a autoconferência acusa cada regra (com a soma (d) compensada); `verificar_celulas` acusa cada regra; chave NCM repetida; sobreposição por participante e em `processar`; UF da filial (lote só com NFC-e e entrada própria, CNPJ divergente, duas UFs); limites de texto.
- G15. Uso: a saída nunca apaga o que não é geração (pasta de execução, pasta que a contém, pasta alheia, arquivo, link, parâmetros dentro); temporária alheia intacta; entradas ruins dão código 2 com a linha; duas UFs dão código 2; modelo fora de docs/ e assinatura alterada; falha de verificação não grava o .xlsx e a saída é aceita depois como geração anterior; modelo alterado durante a geração dá código 3; releitura acusa célula diferente.
- G16. Regra por NCM de ponta a ponta: FCP próprio, FCP-ST, MVA em conflito, pauta do IPI e II passam por `processar` e pela planilha gravada e relida; cada marca VALIDAR tem a sua pendência; descrição que começa com "=" é gravada como texto; G da Jornada sai da tabela de CFOP.

`motor/testes/test_cfop.py` cobre o conversor da tabela de CFOP (códigos lidos, redação anterior descartada, código repetido recusado, arquivo determinístico) e a tabela do repositório.

Os testes conferem a mensagem de cada trava, e não só o código, para que uma trava redundante não mascare a outra.

## 10. Aceitação no piloto (local; nada sai da máquina)

Os caminhos ficam numa pasta de rascunho R, fora do repositório. A execução do piloto fica em `clientes/<piloto>/execucao`, fora do git:
1. `python3 -I motor/gerar.py clientes/<piloto>/execucao --saida R/geracao --substituir`, com parametros.json local dando a filial e o cliente. Repetir em `R/geracao_b`.
2. `python3 -I motor/planilha.py "R/geracao/<arq>.xlsx" R/lida`.
3. Montar `R/exec` com um link simbólico (ou cópia) de itens.jsonl. Rodar `python3 -I motor/conferir.py R/exec --planilha R/lida`. Isso não toca em `clientes/<piloto>/execucao/conferencia`.
4. Rodar um script de comparação no rascunho contra `clientes/<piloto>/execucao/planilha/*.json`, normalizando "ICMS ST" para ICMSST, "FCP" para FCPCMP e "ORIGEM TODAS UFS | DESTINO TODAS UFS" para o item 000002.

Antes de rodar, apagar `R/lida` e `R/exec/conferencia`.

**Métricas esperadas** (medidas no aceite de 18/12/2026; as linhas da aba NCM, as pendências, os avisos e as proibições foram medidas de novo em 21/12/2026, com a versão 3). Diferença exige explicação antes de liberar.

| Métrica | Esperado |
|---|---|
| Modelo | sha256 9290ad88…87a7 inalterado; duas execuções com os 7 arquivos byte a byte iguais; arquivos 0644 e pasta 0755 com umask 022 |
| NCM, linhas | 601: ICMS 341, ICMSST 79, IPI 79, II 3, DIFAL 95, FCPCMP 4; ENTRADA 242, SAÍDA 359. Sem FECPIC, FCPST nem pauta: o lote não traz `pFCP`, `pFCPST` nem `vUnid` positivo |
| NCM contra o analista | as 598 linhas da versão 2 continuam, com as mesmas chaves e F; G igual em 74 linhas (Decimal em 4 casas) e vazio nos dois lados em 5. As 3 linhas de II são novas (entrada do exterior, CFOP 3102) |
| NCM, células | B "Regra Criada, Pendente Validação" em 601; D em O 589 e em S 12 (as que levam marca VALIDAR: 3 de II, 5 de ICMS-ST sem `pMVAST`, 4 de conflito de alíquota); D com " (e mais N descrições)" em 292; F vazio e P em 3 (II, com `vII ÷ vBC` de 12,6, 12,6 e 20); G em O 74 e P 5 (todas `modBCST=6`) |
| NCM na conferência | 341/341 com evidência; `recorte_igual_a_planilha` = true; extras 25 |
| NCM, conflitos | 2 `CONFLITO_ALIQUOTA_NCM`; 39 avisos `DUPLICIDADE_CIU` (ICMS 30, ICMSST 6, IPI 3); 1 `CONFLITO_CIU` (ICMSST de uma NCM, SP>SP: entrada com MVA 79 e saída com MVA 78, a mesma alíquota); 0 avisos `NCM_SEM_REGRA_NA_JORNADA` |
| NCM_SEM_REGRA | 1 pendência, 3 itens de NFC-e de ICMS, numa NCM vendida só por NFC-e. Informativa: não bloqueia |
| Jornada, linhas | 215 (ENTRADA 41, SAÍDA 174). ICMS 44, IPI 37, PIS 25, COF 25, CBSFED/IBSEST/IBSMUN 24 cada, ICMSST 9, II 1, DIFAL 1, FCPCMP 1, trio REG 0. G preenchida nas 215 (S), pela tabela do CONFAZ: os 36 CFOPs do lote estão nela |
| Verificador de sobreposição | 0 pares |
| Autoconferência | ok; 0 itens em 2 ou mais linhas; 0 divergências de T; 0 sem linha fora de pendência; 0 com linha e pendente; 0 itens sem o tributo enquadrados. Itens sem linha = itens em pendências: ICMS 476, PIS 1.476, COF 1.476, IPI 4.163, CBSFED/IBSEST/IBSMUN 2 cada, CBSREG/IBSERG/IBSMRG 2 cada, DIFAL 13, FCPCMP 11 |
| Conferência, leitura estrita | `itens_com_mais_de_uma_linha` = 0 em todos os tributos; `itens_sem_linha` = ICMS 466, PIS 1.468, COF 1.468, IPI 3.934, CBSFED/IBSEST/IBSMUN 2 cada, ICMSST 2 (efeito do pRedBC usado pela conferência), DIFAL 9, FCPCMP 3, demais 0 |
| Conferência, leitura ampla | só informativa: não bloqueia (ICMS 15 e ICMSST 3 em 2 linhas) |
| Cobertura da saída | 168 dos 175 pares (CFOP, tributo, CST) de saída do analista com itens no lote. Os 7 que faltam são do 6102, 1 item cada, todos em PERFIL_INSEPARAVEL: IPI 52, CBSFED/IBSEST/IBSMUN 200 e CBSREG/IBSERG/IBSMRG 000. Outros 10 pares do analista (6110) não têm nota no lote e ficam fora da conta |
| ICMS de entrada | 7 de 32 pares do analista. Dos 25 restantes, 24 têm o CST em candidatos_terceiros.json e 10 casam por CFOP espelho e CST |
| PERFIL_INSEPARAVEL | 34 pendências |
| Pendências por tipo | 895 no total (eram 1.704: saem as 598 descrições de NCM e as 215 de CFOP; entram 3 de II e 1 CONFLITO_CIU). ALIQUOTA_AUSENTE 64, CADASTRO 204, CAMPO_FISCAL 287, CONFLITO_ALIQUOTA_NCM 2, CONFLITO_CIU 1, CST_DEVOLUCAO 215, DEVOLUCAO 44, ISS_RETENCOES 1, MEMORIA_MISTA 4, NCM_SEM_REGRA 1, PARCELA_REDUZIDA 36, PERFIL_INSEPARAVEL 34, TERCEIROS_CFOP_INTERNO 1, VIGENCIA 1 |
| AR (estado.jsonl) | 000001 O 104; 000001 S 50 (14 por inferência de NFC-e, 36 de devolução); 000003 S 51; 000002 S 10 (importação com EX) |
| Concordância nas linhas casadas por (sentido, CFOP, tributo, CST, J) | 208 casadas. E, F e H 208/208; AL 205/205; AK 72/72; AR 139/208. As 69 divergências de AR são todas IBS/CBS (analista 000002; gerador 000001 em 54 e 000003 em 15): ver D6. Fora de IBS/CBS, AR é 100% |
| K numérico | 67/74; divergem as mesmas 7 linhas do analista já conhecidas, onde vale o XML |
| Proibições | "VALIDAR" só na coluna D da aba NCM (12 células); "EXCETO" só em AR; 0 números em AL, AK, AT; 0 linhas idênticas; 0 AE reaproveitado com configuração diferente (5 itens de AE em 11 células); AM vazio em todas |
| Tempo e memória | menos de 10 s e menos de 400 MB no piloto (medido em 18/12: 7,9 a 8,9 s; 212 MB. Em 21/12, 6,1 s; a memória não foi medida de novo) |

**Diferenças já explicadas contra a versão 1**
- DUPLICIDADE_CIU: a versão 1 esperava 30, só o ICMS. O certo é 40, que soma ICMSST e IPI, igual à planilha do analista.
- Jornada 218 → 215: as 3 linhas REG do 6102 (ALL) enquadravam 124 itens sem gTribRegular e viraram PERFIL_INSEPARAVEL (SEM_TRIBUTO).
- IPI 5102/5405/6108, DIFAL e FCPCMP 6108 mantêm o número de linhas, mas agora são listas sem os produtos que aparecem também sem o tributo.
- Autoconferência e conferência estrita: a conferência exclui a NFC-e e só conta itens com o tributo. Por isso IPI 4.163 − 229 itens SEM_TRIBUTO = 3.934; DIFAL 13 − 4 = 9; FCPCMP 11 − 8 = 3.
- DUPLICIDADE_CIU 40 → 39 e CONFLITO_CIU 0 → 1 (versão 3): uma chave de ICMSST tem a mesma alíquota nos dois sentidos e MVA diferente (79 na entrada, 78 na saída). A versão 2 só comparava a alíquota e dava duplicidade; a CIU guarda a margem, então é conflito.
- Planilha da equipe com FECPIC no lugar do FCP do diferencial: `conferir.py` passa a ler FECPIC pelo `pFCP`. No piloto, a linha FECPIC do 6108 da planilha da equipe fica sem itens (0 com candidatos; eram 6 itens pelo `pFCPUFDest`). É o que a revisão deve apontar: no cadastro, o FCP do diferencial é FCPCMP.
- Cobertura: a versão 1 dizia que faltava só o 6110. Ela se contradiz: produto em PERFIL_INSEPARAVEL não tem linha por construção (§4.3).
- ICMS de entrada: a versão 1 dizia que os 25 estavam em candidatos_terceiros. A afirmação era frouxa; os números certos estão na tabela.
- AR em IBS/CBS: a versão 1 esperava 100%, o que contradiz a regra de cobertura da §4.4. A diferença é a prática da equipe (D6).

**Excel, uma vez e manual, antes de liberar:** passar pelas 9 dúvidas do leitor "modelo". Continua em aberto.
- O arquivo abre sem pedido de reparo?
- Como fica a altura das linhas?
- AN recalcula com fullCalcOnLoad?
- As setas das listas aparecem nas linhas novas?
- A tabela cresce ao digitar abaixo da última linha?
- Aparece aviso de coluna calculada?
- Aparecem triângulos verdes?
- As faixas de estilo da tabela se aplicam às linhas novas?
- A planilha relida depois de salvar no Excel continua igual?

## 11. Decisões

### 11.1 Decisões de desenho (com motivo)

1. **Base "rastreavel":** é o mais aderente ao método e ao ERP (ver a avaliação).
2. **A operação não inclui o percurso.** O CFOP já define o percurso no lote; AR sai pela cobertura dos pares. Isso evita linhas 000001 duplicadas entre NFC-e e NF-e.
3. **Hipótese de base, cBenef e indicadores ficam fora de T** e vão para a evidência e para a pergunta. Abrir linhas por eles cria conflitos que nenhum perfil separa.
4. **Caso sem separador:** não gera linha, só pendência. Linha com perfil em branco casa com tudo na conferência e, depois de preenchida, sobrepõe.
5. **Onde há lista no modelo, o valor é o item exato** (AR com "000002 - ", AS e AU "ALL - …", K "ALQ001 - REGRA NCM", I com BC000x). Fora disso, usa o texto da equipe. O modelo é o contrato, e a conferência lê os dois.
6. **AE nunca recebe código criado** (G1). O padrão da equipe vai só como sugestão no estado.
7. **AM, AF e AJ ficam vazios e P.** campos.json, R18 e R20 mandam assim.
8. **F é número**, como a lista e o piloto. **AT é texto.**
9. **Terceiros não geram linha.** O método proíbe trocar o primeiro dígito do CFOP e não há de-para.
10. **Autoconferência própria, em streaming, pela semântica do ERP.** A conferência casa por CST e exclui a NFC-e.
11. **Métricas só na leitura estrita.**
12. **J do ICMSST = pRedBCST:** é a redução da base do ST [I].
13. **Ordem PIS e COF em blocos**, sem intercalar variantes. É mais simples e não afeta o ERP.
14. **activeTab e autoFilter não mudam; custom.xml e webextension ficam como estão.** Mudam o mínimo possível no modelo; só a autoria do core.xml é limpa.
15. **parametros.json fica fora do git**, junto da execução. `motor/dados/cfop.json` está no git: é a tabela de CFOP do Anexo II do Convênio s/nº de 1970, na redação do Ajuste SINIEF 03/24 (efeitos a partir de 01.06.24), com o código 7.667 na redação do Ajuste SINIEF 39/25, lida da página do CONFAZ em 21/12/2026 e convertida por `motor/cfop.py` (619 códigos; títulos de grupo e redação anterior ficam de fora; a chave `_fonte` guarda a origem). Para atualizar: salvar a página do anexo vigente e rodar `python3 -I motor/cfop.py <pagina.html>`. `descricoes_cfop` nos parâmetros tem precedência, CFOP a CFOP. `ncm.json` continua opcional e lido se existir.
16. **SEM_TRIBUTO é um tratamento.** O ERP enquadra pela operação, não pelo XML. Ignorar o item sem o tributo deixaria a regra calcular onde a nota não calculou.
17. **--substituir só apaga geração anterior.** Uma saída mal apontada nunca pode apagar o lote, os parâmetros ou uma pasta alheia.
18. **A descrição da aba NCM é o `xProd`.** A regra de 21/12/2026 pede a descrição do XML. O dicionário dizia para não usar o `xProd`; a decisão do Sergio prevalece, e a descrição oficial da NCM continua possível por `descricoes_ncm`.
19. **Marca VALIDAR só na descrição da aba NCM.** As outras células continuam sem texto de alerta: o que falta fica vazio e P.
20. **A conta `vII ÷ vBC` não vai para a célula.** É alíquota efetiva do item, não a nominal da NCM. Vai como sugestão na pendência.
21. **FECPIC e FCPST só na aba NCM.** A regra de 21/12/2026 não altera o mapeamento geral. A Jornada não ganha linha desses tributos; o aviso NCM_SEM_REGRA_NA_JORNADA mostra a lacuna.

### 11.2 Decisões do dono: padrões provisórios, aguardando decisão do Sergio

O código segue estes padrões hoje. Cada um pode mudar com a decisão do Sergio.

| # | Padrão provisório | Alternativa | Onde |
|---|---|---|---|
| D1 | O estado de cada célula fica só em arquivos ao lado (estado.jsonl, pendencias.tsv). O .xlsx não ganha aba Revisão nem cores. | Aba "Revisão" e cores, a partir de estado.jsonl (muda o modelo). | §2, §7 |
| D2 | Produto em conflito na operação vira pendência PERFIL_INSEPARAVEL e não entra em linha. | `--separar-por-participante`: linhas por partição de produtos × participantes, com o alerta R5. | §4.3 |
| D3 | Status inicial de toda linha gerada da Jornada: "Aguardando Validação Fiscal". "Regra Aprovada Fiscalmente" é recusado (código 2). Na aba NCM o status inicial é "Regra Criada, Pendente Validação" (decidido em 21/12/2026). | Outro item de tbListaStatus, por `status_inicial` nos parâmetros (vale para as duas abas). | §3, §5 |
| D4 | IPI na base do ICMS: memória com "+ VAL:IPI" (ICMS_COM_IPI e ST_COM_IPI), estado S, com a pergunta C1 sobre o operando e o perfil. | Deixar I vazio e P sempre que o IPI entra na base. | §5, I |
| D5 | DIFAL e FCPCMP entram por padrão, na Jornada e na aba NCM. `--sem-difal` tira os dois. O nome FCPCMP para o FCP do diferencial foi decidido em 21/12/2026. | Tirar por padrão e incluir por opção. | §2, §3, §4.1 |
| D6 | **Perfil de UF em IBS/CBS.** O gerador aplica a regra de cobertura (o rótulo mais restrito que cobre os pares). A equipe usa 000002 (todas as UFs) nas linhas de IBS/CBS. No piloto, 69 das 208 linhas casadas divergem só por isso. | Parâmetro `perfil_uf_ibscbs` (por exemplo, o item 000002) para CBSFED, IBSEST e IBSMUN, estado S, com justificativa "prática da equipe". A sobreposição continua conferida, porque dentro da operação as listas de produtos já são disjuntas. Não implementado: hoje a chave vira aviso de parâmetro desconhecido. | §4.4, §10 |
| D7 | **NF-e e NFC-e no IPI 5102/5405.** O mesmo produto vendido por NF-e (com o grupo IPI) e por NFC-e (sem ele) vira PERFIL_INSEPARAVEL. No piloto são 3.437 itens só no 5405. O separador natural é o grupo da nota. | `--separar-por-modelo`: separar a operação pelo modelo da nota. Exige um perfil de operação próprio para a NFC-e, porque AT deixa de ser só o CFOP; a sobreposição e a autoconferência passam a olhar o modelo. Não implementado. | §4.3, §10 |

## 12. Depois (fora da versão 2)

- Excel, manual: as 9 perguntas da §10.
- As decisões D1 a D7, conforme o Sergio decidir.
- `--depara` de CFOP e produto de terceiros, para gerar linhas de ENTRADA.
- `motor/dados/ncm.json` público no git (o `cfop.json` entrou na versão 3).
- Linhas de FECPIC e FCPST na Jornada, se o Sergio decidir.
- Pauta de ICMS-ST e de PIS/COFINS na aba NCM.
- Ajustes no conferir:
  - `--destino`;
  - regras NCM de todos os tributos;
  - ICMSST com pRedBCST;
  - CPF;
  - cProd alfanumérico;
  - NFC-e no universo;
  - leitura de "ALQ00x";
  - ler itens.jsonl com o número da linha no erro, como o gerar.py (o mesmo vale para o extrair.py);
  - tornar pública a função `_uf_casa`, que o gerador usa.
- ISS e retenções (NFS-e). Teste de hipótese da base do ST, do IBS/CBS e do DIFAL.
- Regerar sobre uma planilha já preenchida (G8: propor diferenças sem sobrescrever).
- Vigência (P6), ignoredErrors, activeTab, limpeza de custom.xml e webextension.
- `versao_gerador` "gerar/2", se a saída mudar de formato.
- Ferramenta MCP `gerar_planilha` sobre `main`.

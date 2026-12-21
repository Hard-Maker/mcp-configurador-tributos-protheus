---
titulo: Dicionário da aba Jornada Unificada
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-21
fontes:
  - "Planilha: docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx, lida com motor/planilha.py (layout.json e listas.json)"
tags: [planilha-modelo, dicionario, jornada-unificada]
---

# Dicionário da aba Jornada Unificada

As 46 colunas (B a AU) da aba de regras da planilha modelo, uma por linha. O cabeçalho fica na linha 5 e os grupos nas linhas 3 e 4; a estrutura completa está em [[estrutura-da-planilha-modelo]]. Cada linha da aba descreve uma regra: uma combinação de filial, operação (CFOP) e tributo, com o cálculo, a escrituração e os perfis em que a regra vale.

Letras, cabeçalhos, grupos, formatos e listas foram lidos no arquivo do modelo. A interpretação de cada coluna (de onde vem o valor e o cuidado) é critério de trabalho do projeto `[inferência]`: foi deduzida do cabeçalho, da lista ligada à coluna e do método de análise dos XMLs, e ainda não foi conferida com o fonte do ERP.

## Como ler a tabela

- **Tipo**: `texto`, `numero`, `lista` (validação de dados ligada a uma tabela da aba Listas) ou `formula` (coluna calculada). Entre parênteses, o formato numérico da primeira linha de dados do modelo, quando não é Geral.
- **Lista de domínio**: tabela da aba Listas. Os valores estão em [[listas-de-dominio]].
- **De onde vem o valor**: `XML` (lido do documento fiscal), `Cadastro` (depende de cadastro do Protheus), `Fiscal` (decisão ou aceite da área fiscal), `Fórmula` (calculado pela planilha) ou `Fora do piloto` (não é preenchido automaticamente).
- O mesmo conteúdo, legível por máquina, está em `motor/dados/campos.json`.

## Definição da regra (B a H)

| Col. | Cabeçalho | Grupo | Tipo | Lista de domínio | De onde vem o valor | Cuidado ao preencher |
| --- | --- | --- | --- | --- | --- | --- |
| B | `FILIAL` | DEFINIÇÃO DA REGRA | texto (`@`) | — | **Cadastro.** Código da filial no Protheus, obtido pelo vínculo entre o CNPJ do estabelecimento e o cadastro de filiais. | Coluna formatada como texto: gravar como texto para manter zeros à esquerda. |
| C | `REGRA` | DEFINIÇÃO DA REGRA | texto (`@`) | — | **Cadastro.** Código da regra no Configurador de Tributos. Só preencher com código que exista no cadastro; se a regra ainda não foi criada, deixar vazio. | Não inventar nem derivar código. Coluna formatada como texto. |
| D | `STATUS` | DEFINIÇÃO DA REGRA | lista (`@`) | `tbListaStatus` | **Fiscal.** Situação da regra no fluxo de validação. O aceite vem do Fiscal, com registro de quem aprovou e da vigência. | Gravar o item exatamente como está na lista (um dos itens termina com espaço). Um gerador nunca marca aprovação por conta própria. |
| E | `E/S` | DEFINIÇÃO DA REGRA | lista | `tbListaEntradaSaida` | **XML.** ENTRADA ou SAÍDA do ponto de vista da filial: combinar o tipo da nota (tpNF) com o papel da filial no documento (emitente ou destinatário). | Nota de terceiros com tpNF de saída é entrada para a filial. Gravar com acento, como na lista. |
| F | `CFOP` | DEFINIÇÃO DA REGRA | numero | — | **XML.** CFOP da operação. Em emissão própria, o CFOP do item do XML serve de evidência. Em nota de terceiros vale o CFOP interno de entrada, que não está no XML do fornecedor. | Célula em formato Geral: o valor digitado vira número. Manter um único tipo na coluna inteira e comparar como texto com a coluna AT. |
| G | `DESC_OP` | DEFINIÇÃO DA REGRA | texto | — | **Fiscal.** Descrição da operação aprovada para o CFOP. O gerador sugere a descrição oficial do CFOP, da tabela do CONFAZ (Anexo II do Convênio s/nº de 1970) em `motor/dados/cfop.json`. | Não copiar a natureza da operação da nota (natOp): ela pode abranger itens de CFOPs diferentes. |
| H | `TRIBUTO` | DEFINIÇÃO DA REGRA | lista | `tbListaTributo` | **XML.** Tributo da regra, pelo código da lista. O grupo de imposto do item no XML indica o tributo; ICMS próprio, ICMS ST e crédito do Simples Nacional são linhas separadas. | Comparar pelo texto exato: `ICMS`, `ICMSST` e `ICMS SIMP.NAC` são itens diferentes. A fórmula da coluna AN usa este texto. |

## Regras de cálculo: base e alíquota (I a N)

| Col. | Cabeçalho | Grupo | Tipo | Lista de domínio | De onde vem o valor | Cuidado ao preencher |
| --- | --- | --- | --- | --- | --- | --- |
| I | `BASE DE CALCULO (MEMORIA)` | BASE DE CÁLCULO | texto | `tbListaBaseCalculo` (apoio, sem validação) | **Fiscal.** Composição da base de cálculo, em texto (parcelas somadas e deduzidas). Conferir componentes, descontos e inclusão de IPI com a memória de cálculo por item do XML. | A lista de bases existe na aba Listas, mas o modelo não valida esta coluna: o texto é livre. Não escolher a base só pelo XML, sem confirmação fiscal. |
| J | `REDUCAO BC` | BASE DE CÁLCULO | numero (`0.00%`) | — | **XML.** Percentual de redução da base. Ler pRedBC e cBenef do item e confirmar o fundamento legal. | Tag ausente no XML não significa zero. Formato `0.00%`: o número é fração (0,3333 aparece como 33,33%). |
| K | `ALIQUOTA` | ALÍQUOTA | texto (`0.00%`) | `tbListaRegraAliquota` (apoio, sem validação) | **Fiscal.** Modo de determinar a alíquota: remeter à aba Regras por NCM, alíquota zero ou percentual fixo. Quando remete à regra por NCM, o percentual fica na coluna F daquela aba. | Alíquota zero é um modo expresso do mapeamento; tag ausente no XML não basta para escolhê-lo. Formato `0.00%`: percentual fixo entra como fração (0,18 é 18%). O modelo não valida a coluna contra a lista de apoio. |
| L | `REDUCAO ALQ` | ALÍQUOTA | numero (`0.00%`) | — | **Fiscal.** Redução aplicada à alíquota. Exige critério próprio aprovado. | Não deduzir da redução de base (coluna J). Formato `0.00%`. |
| M | `MAJORACAO` | ALÍQUOTA | numero (`0.00%`) | — | **Fiscal.** Percentual de majoração da alíquota, conforme a regra de majoração e sua vigência. | Não derivar da alíquota destacada no item. Formato `0.00%`. |
| N | `Memória Cálculo (Fórmula)` | ALÍQUOTA | texto (`0.00%`) | — | **Fiscal.** Texto que descreve a fórmula de cálculo do tributo (por exemplo, base vezes alíquota). Serve para conferir a aritmética com os valores do XML. | É texto, embora a célula esteja formatada como percentual. O cabeçalho tem hiperlink externo: preservar. |

## Regras de cálculo: financeiro, vencimento, título e retenção (O a AD)

Colunas com asterisco no cabeçalho. Ficam fora do piloto de ICMS: o gerador não as preenche e preserva o que existir.

| Col. | Cabeçalho | Grupo | Tipo | Lista de domínio | De onde vem o valor | Cuidado ao preencher |
| --- | --- | --- | --- | --- | --- | --- |
| O | `* Fato Gerador` | REGRA FINANCEIRA | lista | `tbListaFatoGerador` | **Fora do piloto.** Fato gerador da regra financeira (competência/emissão ou caixa/pagamento). | Fora do piloto: não preencher automaticamente; preservar o que já existir na célula. |
| P | `* Carteira` | REGRA FINANCEIRA | lista | `tbListaAplicaCarteira` | **Fora do piloto.** Carteira a que a regra financeira se aplica (pagar ou receber). | Fora do piloto: não preencher automaticamente; preservar o que já existir na célula. |
| Q | `* Vlr.Título` | REGRA FINANCEIRA | lista (`0.00%`) | `tbListaValorTitulo` | **Fora do piloto.** Efeito do tributo no valor do título (subtrair, somar ou sem ação). | Fora do piloto: não preencher automaticamente; preservar o que já existir na célula. |
| R | `* Parcelamento` | REGRA FINANCEIRA | lista (`0.00%`) | `tbListaParcelamento` | **Fora do piloto.** Como a retenção se distribui nas parcelas ou baixas. | Fora do piloto: não preencher automaticamente; preservar o que já existir na célula. |
| S | `* Dia Vcto` | REGRA DE VENCIMENTO | numero | — | **Fora do piloto.** Dia de vencimento do título do tributo (regra de vencimento). | Fora do piloto: não preencher automaticamente; preservar o que já existir na célula. |
| T | `* Base Vcto` | REGRA DE VENCIMENTO | texto | — | **Fora do piloto.** Base para contar o vencimento (regra de vencimento). | Fora do piloto: não preencher automaticamente; preservar o que já existir na célula. |
| U | `* Tipo Movimento` | Regra de título (Informações levadas para o Ctas a Pagar/Receber) | lista (`0.00%`) | `tbListaTipoMovimento` | **Fora do piloto.** Tipo de movimento do título gerado (abatimento ou impostos). | Fora do piloto: não preencher automaticamente; preservar o que já existir na célula. |
| V | `* Participante` | Regra de título (Informações levadas para o Ctas a Pagar/Receber) | lista (`0.00%`) | `tbListaParticipanteTitulo` | **Fora do piloto.** Participante do título gerado (fornecedor ou cliente). | Fora do piloto: não preencher automaticamente; preservar o que já existir na célula. Os itens da lista têm espaço depois do hífen. |
| W | `* For/Cli + LOJA` | Regra de título (Informações levadas para o Ctas a Pagar/Receber) | texto | — | **Fora do piloto.** Código e loja do fornecedor ou cliente do título do tributo. | Fora do piloto: não preencher automaticamente; preservar o que já existir na célula. |
| X | `* Carteira2` | Regra de título (Informações levadas para o Ctas a Pagar/Receber) | lista (`0.00%`) | `tbListaCarteiraTitulo` | **Fora do piloto.** Carteira do título gerado (pagar ou receber). | Fora do piloto: não preencher automaticamente; preservar o que já existir na célula. Os itens da lista têm espaço depois do hífen. |
| Y | `* Natureza` | Regra de título (Informações levadas para o Ctas a Pagar/Receber) | texto | — | **Fora do piloto.** Natureza financeira do título. | Fora do piloto: não preencher automaticamente; preservar o que já existir na célula. |
| Z | `* TIPO` | Regra de título (Informações levadas para o Ctas a Pagar/Receber) | texto | — | **Fora do piloto.** Tipo do título. | Fora do piloto: não preencher automaticamente; preservar o que já existir na célula. |
| AA | `* Prefixo` | Regra de título (Informações levadas para o Ctas a Pagar/Receber) | texto | — | **Fora do piloto.** Prefixo do título. | Fora do piloto: não preencher automaticamente; preservar o que já existir na célula. |
| AB | `* Cumulatividade` | Regra de Retenção (SERVIÇOS) | lista (`0.00%`) | `tbListaCumulatividade` | **Fora do piloto.** Forma de acumular valores para a retenção. | Fora do piloto: não preencher automaticamente; preservar o que já existir na célula. |
| AC | `* Vlr.Min.Ret` | Regra de Retenção (SERVIÇOS) | numero (`0.00`) | — | **Fora do piloto.** Valor mínimo para reter. | Fora do piloto: não preencher automaticamente; preservar o que já existir na célula. Formato `0.00`. |
| AD | `* Periodo Cumulatividade` | Regra de Retenção (SERVIÇOS) | lista (`0.00%`) | `tbListaPeriodoCum` | **Fora do piloto.** Período de acumulação da retenção. | Fora do piloto: não preencher automaticamente; preservar o que já existir na célula. |

## Escrituração (AE a AQ)

| Col. | Cabeçalho | Grupo | Tipo | Lista de domínio | De onde vem o valor | Cuidado ao preencher |
| --- | --- | --- | --- | --- | --- | --- |
| AE | `Código da Escrituração` | Escrituração (SERVIÇOS/PRODUTOS) | lista (`0.00%`) | `tbListaRegraEscrituracao` | **Cadastro.** Código da regra de escrituração (tributo e CST) usada pela filial. Conferir no cadastro de regras de escrituração. | Só usar código cadastrado. A lista só está ligada à primeira linha de dados; nas demais o modelo traz uma validação do tipo qualquer valor. |
| AF | `* Regra de Apuração` | Escrituração (SERVIÇOS/PRODUTOS) | lista | `tbListaRegraApuracao` | **Fiscal.** Regra de apuração aprovada para a competência (tributo cumulativo ou não cumulativo). | O cabeçalho da lista tem parêntese sem fechar; a validação depende desse texto exato. |
| AG | `* Livro (Incidência)` | Escrituração (SERVIÇOS/PRODUTOS) | lista | `tbListaIncidencia` | **Fiscal.** Tratamento no livro fiscal (tributado, isento, outros e combinações). | O CST sozinho não decide o livro. A coluna AO copia este valor por fórmula. |
| AH | `* Total NF/Dupl (Informar umas das opções de 1 a 8)` | Escrituração (SERVIÇOS/PRODUTOS) | lista | `tbListaTotalNota` | **Fiscal.** Efeito do tributo no total da nota e na duplicata, pela opção da lista. | O cabeçalho fala em opções de 1 a 8, mas a lista tem nove itens. Validar o reflexo nos totais. |
| AI | `%Diferimento` | Escrituração (SERVIÇOS/PRODUTOS) | numero (`0.00%`) | — | **XML.** Percentual de diferimento. Ler pDif do item quando houver e confirmar que se aplica à regra. | Formato `0.00%`: o número é fração. |
| AJ | `Incidência Parc. Red.` | Escrituração (SERVIÇOS/PRODUTOS) | lista | `tbListaIncParcRed` | **Fiscal.** Como escriturar a parcela reduzida da base (isento ou outros). | Não deduzir do percentual de redução de base; confirmar a incidência. |
| AK | `* Class trib (cClassTrib)` | Escrituração (SERVIÇOS/PRODUTOS) | texto | — | **Fora do piloto.** Classificação tributária da reforma (cClassTrib). | Fora do piloto: preservar o valor existente. Código de seis dígitos: gravar como texto. |
| AL | `* CST` | Escrituração (SERVIÇOS/PRODUTOS) | texto (`@`) | — | **XML.** CST do tributo na regra. Para o ICMS, CST de dois dígitos ou CSOSN de três, conforme a tag do XML; na entrada, conferir o enquadramento interno. | Coluna formatada como texto: gravar como texto para manter zeros à esquerda. Não misturar número e texto. |
| AM | `CST (Devolução)` | Escrituração (SERVIÇOS/PRODUTOS) | texto (`@`) | — | **Fiscal.** CST a usar na devolução da operação. | Exige a regra de devolução; não copiar automaticamente o CST original. Texto, com zeros à esquerda. Alimenta a fórmula da coluna AN. |
| AN | `Descr CST (Devolução)` | Escrituração (SERVIÇOS/PRODUTOS) | formula | — | **Fórmula.** Descrição do CST de devolução, buscada na aba csts pela chave CST de devolução (AM) mais tributo (H); se não achar, tenta a mesma chave com o sufixo ` SIMPLES`. | Coluna calculada da tabela: preservar a fórmula. Texto fixo só como exceção registrada. O resultado em cache só muda quando o Excel recalcula. |
| AO | `Incidência Dev (Livro Devolução)` | Escrituração (SERVIÇOS/PRODUTOS) | formula | `tbListaIncidencia` | **Fórmula.** Livro da devolução. No modelo é coluna calculada que repete a coluna AG; a célula também aceita um item da lista quando a devolução tem tratamento diferente. | Coluna que pode misturar fórmula e valor fixo: preservar o que existir em cada célula. Em linha nova, manter a fórmula. |
| AP | `Incidência Parc. Red. (DEVOLUÇÃO)` | Escrituração (SERVIÇOS/PRODUTOS) | lista | `tbListaIncParcRed` | **Fiscal.** Incidência da parcela reduzida na devolução. | Confirmar o reflexo da devolução em separado da operação original. |
| AQ | `Indicador Operação` | Escrituração (SERVIÇOS/PRODUTOS) | lista | `tbListaIndicador` | **Fora do piloto.** Indicador de operação da reforma tributária (local de incidência). | Fora do piloto: preservar o valor do modelo. |

## Perfis (AR a AU)

Os quatro perfis valem em conjunto: a regra só se aplica quando origem e destino, participante, operação e produto combinam.

| Col. | Cabeçalho | Grupo | Tipo | Lista de domínio | De onde vem o valor | Cuidado ao preencher |
| --- | --- | --- | --- | --- | --- | --- |
| AR | `ORIGEM_DESTINO(UF)` | PERFIS (SERVIÇOS/PRODUTOS) | lista | `tbListaOrigemDestino` | **XML.** Perfil de UF de origem e destino. Derivar do tipo da nota (tpNF) e dos endereços de emitente e destinatário. | Atenção a entrada própria e a local de retirada ou de entrega diferente do endereço do participante. Gravar o item completo da lista, com o código. |
| AS | `PARTICIPANTE` | PERFIS (SERVIÇOS/PRODUTOS) | lista | `tbListaPerfilParticipante` | **Cadastro.** Perfil de participante da regra. Confrontar cadastro, regime tributário (CRT), indIEDest, indFinal e exceções aprovadas. | O perfil precisa existir no cadastro de perfis. A lista do modelo tem um item repetido. |
| AT | `OPERACAO` | PERFIS (SERVIÇOS/PRODUTOS) | texto (`@`) | `tbListaPerfilOperacao` (apoio, sem validação) | **Cadastro.** Perfil de operação da regra, conciliando o CFOP interno com o perfil cadastrado para a filial. | Coluna formatada como texto, mas a lista de apoio guarda CFOPs como número: comparar como texto. Sem validação no modelo. |
| AU | `PRODUTO` | PERFIS (SERVIÇOS/PRODUTOS) | texto | `tbListaPerfilProduto` (apoio, sem validação) | **Cadastro.** Perfil de produto da regra. Conferir código do produto, NCM, origem, benefício, exceções e a correspondência com o código do fornecedor. | Sem validação no modelo. Testar AR, AS, AT e AU em conjunto e registrar um item que deva ficar fora da regra. |

## A validar

- Correspondência de cada coluna com o campo do Configurador de Tributos (tabelas e campos das rotinas de regra de base, alíquota, escrituração, financeira e de perfis). As notas de rotina do cofre devem trazer essa ligação na seção "Relação com a planilha modelo".
- Se a coluna F (CFOP) deve ser gravada como número ou como texto. O modelo deixa a célula em formato Geral e a coluna AT, de mesmo assunto, em formato de texto.
- Se as colunas I e K devem receber o item completo das listas de apoio (código e descrição) ou texto livre. O modelo não valida nenhuma das duas.
- Significado exato das colunas T, W, Y, Z e AA para a regra de título; a descrição aqui vem só do cabeçalho.
- Se o asterisco no cabeçalho indica obrigatoriedade no ERP ou apenas o agrupamento das colunas complementares.

## Fontes

- Planilha: docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx, lida com motor/planilha.py (layout.json e listas.json).
- `motor/dados/campos.json`: mesma tabela em formato legível por máquina.

---
titulo: FISA160D — Alíquotas por Código de Serviço (ISS) (CIX, CIT, CIY)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: ModelDef (linha ~59)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: ViewDef (linha ~123)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: VldPosModel (linha ~234)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: FSA160DEST (linha ~352)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: VldCodISS (linha ~388)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: ISSCodeValidateStrategy (linha ~468)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: AjustCIY (linha ~502)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: AltF3CodISS (linha ~573)"
tags: [configurador-tributos, fisa160d, iss, codigo-de-servico, cix, ciy]
---

# FISA160D — Alíquotas por Código de Serviço (ISS) (CIX, CIT, CIY)

## Para que serve

- Cadastra, por código de prestação de serviço e por tributo, uma alíquota padrão e, opcionalmente, alíquotas específicas por município. `[código]`
- O título do modelo é "Alíquotas por Código de Serviço". `[código]`

## Como acessar

- [[fisa170]] → Regras Fiscais → Cadastros → "ISS" (nó 006), que chama `FISA160D()`. O nó só existe quando o ambiente tem a tabela `CIN` e a função `FisExecNPI`. `[código]`

## Tabelas e campos

| Tabela | Campo | Significado | Observação |
|--------|-------|-------------|------------|
| `CIX` | `CIX_CODISS` | Código de prestação de serviço | Chave; só editável na inclusão `[código]` |
| `CIX` | `CIX_ID` | Identificador único | `[código]` |
| `CIT` | `CIT_TRIB` | Tributo | Não pode repetir dentro do mesmo código de serviço `[código]` |
| `CIT` | `CIT_ALIQ` | Alíquota Padrão | Obrigatório `[código]` |
| `CIT` | `CIT_TIPO` | Tipo do registro | `2` nesta rotina; `1` é usado por [[fisa160b]] `[código]` |
| `CIT` | `CIT_CODISS` | Código de serviço | Preenchido pela rotina com `CIX_CODISS` `[código]` |
| `CIT` | `CIT_ID`, `CIT_IDNCM` | Identificador e vínculo | `CIT_IDNCM` recebe `CIX_ID` `[código]` |
| `CIY` | `CIY_ITEM` | Item | Obrigatório; numeração automática `[código]` |
| `CIY` | `CIY_UF` | Estado | `[código]` |
| `CIY` | `CIY_CODMUN`, `CIY_DESMUN` | Código Município e descrição | UF + município não podem repetir `[código]` |
| `CIY` | `CIY_ALIQ` | Alíquota Específica | `[código]` |
| `CIY` | `CIY_CODISS`, `CIY_TRIB` | Código de serviço e tributo | Preenchidos pela rotina `[código]` |
| `CIY` | `CIY_ID`, `CIY_IDISS` | Identificador e vínculo | `CIY_IDISS` recebe `CIT_ID` `[código]` |

A tabela `CIT` é compartilhada com as Regras por NCM; o campo `CIT_TIPO` separa os dois usos. `[código]`

## Regras e validações

- **Código já cadastrado:** bloqueia com "Código de prestação de serviço já cadastrado." quando o código já existe na `CIX`. `[código]`
- **Código válido:** o código precisa existir na tabela de códigos de serviço. A rotina lê a consulta padrão configurada no campo: se for `CCQ`, valida na `CCQ`; caso contrário, valida na tabela genérica `60` do `SX5`. Se não existir: "Código de Prestação de Serviço não Cadastrado". `[código]`
- **Grid de município opcional:** só a alíquota padrão por tributo é exigida. `[código]`
- **Sem vigência e sem versão:** a rotina não tem campos de vigência nem histórico. `[código]`
- **Exclusão:** não foi encontrada verificação de uso antes de excluir. `[código]`
- **Ajuste automático (`AjustCIY`):** chamado pela carga do [[fisa170]] quando `AltF3CodISS()` é verdadeiro; preenche `CIY_CODISS` em branco com o código do cabeçalho relacionado. `[código]`

## Relação com a planilha modelo

- A planilha modelo não tem aba para alíquota por código de serviço. A aba "Regras por NCM" cobre apenas o cadastro de [[fisa160b]]. `[inferência]` — deduzido da lista de colunas da planilha.

## Pontos de atenção

- A pós-validação gera um novo `CIX_ID` tanto na inclusão quanto na alteração, enquanto os identificadores da `CIT` só são gerados na inclusão. `[código]`
- A alíquota por município não tem vigência: mudar o valor altera o cálculo de documentos novos sem guardar o valor anterior. `[inferência]` — deduzido da ausência de campos de vigência e de histórico.

## A validar

- Qual operando faz o motor ler `CIT_ALIQ` e `CIY_ALIQ`. Não há opção específica em `F28_VALORI`; a lista de índices do fonte de fórmulas tem o índice `ALQ_SERVICO` ("Alíquota da operação de Serviço"), mas a ligação com este cadastro não foi vista. Ver [[aliquota-ncm-mva-pauta-majoracao]] e [[fiscompfor]].
- Qual município o motor usa para escolher a linha da `CIY` (prestador, tomador ou local da prestação).
- Efeito de regenerar `CIX_ID` na alteração sobre os registros filhos.
- Se `CIT_TRIB` recebe o código do tributo (`F2E_TRIB`) ou o código da regra.

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: ModelDef (linha ~59)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: ViewDef (linha ~123)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: VldPosModel (linha ~234)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: FSA160DEST (linha ~352)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: VldCodISS (linha ~388)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: ISSCodeValidateStrategy (linha ~468)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: AjustCIY (linha ~502)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160D.PRW :: AltF3CodISS (linha ~573)

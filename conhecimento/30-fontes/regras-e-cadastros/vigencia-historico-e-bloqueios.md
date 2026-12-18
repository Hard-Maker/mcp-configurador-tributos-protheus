---
titulo: Vigência, histórico e bloqueios nas regras e cadastros
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: VigIniFIm (linha ~1085)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: VldCodigo (linha ~1171)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FSA160Grava (linha ~1226)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: GravaF2B (linha ~1440)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: FSA161Grava (linha ~497)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: FSA162Grava (linha ~540)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: FSA160JGrv (linha ~821)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: RemCJ2Hist (linha ~1097)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW :: FSA160CGrv (linha ~149)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160H.prw :: FSA16XHist (linha ~113)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: VigIniFIm (linha ~231)"
tags: [configurador-tributos, vigencia, historico, versao, exclusao, bloqueio]
---

# Vigência, histórico e bloqueios nas regras e cadastros

## Resumo

O configurador usa três mecanismos diferentes para controlar mudanças no tempo: vigência (datas inicial e final no próprio registro), versão (o registro antigo vira histórico e nasce outro com novo identificador) e bloqueio de exclusão por uso. Cada rotina adota uma combinação própria, e várias não adotam nenhuma. Saber qual mecanismo vale em cada cadastro evita perder histórico ou alterar o cálculo de documentos já emitidos.

## Como funciona

### Os três mecanismos

- **Vigência:** datas inicial e final no registro. O mesmo código pode repetir, desde que os períodos não se sobreponham. Data final vazia significa vigência em aberto. `[código]`
- **Versão:** campos `*_ALTERA`, `*_DTALT` e `*_HRALT`. A versão ativa tem `*_ALTERA` = `2`; ao alterar, ela passa a `1` com data e hora, e um novo registro é incluído com novo identificador (`*_ID`). O browse de cada rotina mostra só as ativas. `[código]`
- **Bloqueio por uso:** a rotina consulta a `F2D`, tabela dos tributos calculados por documento, pelo identificador da regra. `[código]`

As regras tributárias guardam as outras regras pelo **código** (por exemplo `F2B_RBASE`), não pelo identificador. Por isso, uma nova versão da regra de base ou de alíquota passa a valer para a regra tributária sem que esta precise ser alterada. `[código]`

### O que cada rotina faz

| Rotina | Tabela | Vigência | Versão ao alterar | Exclusão |
|--------|--------|----------|-------------------|----------|
| [[fisa160]] regra tributária | `F2B` | Sim, por código | Só se a regra já foi usada em documento e a mudança não é só de descrição | Apaga a regra e todo o histórico; sem verificação de uso |
| [[fisa161]] regra de base | `F27` | Não | Sempre | Bloqueada se o identificador consta na `F2D` |
| [[fisa162]] regra de alíquota | `F28` | Não | Sempre | Bloqueada se o identificador consta na `F2D` |
| [[fisa160j]] regra de escrituração | `CJ2` | Não | Sempre | Apaga a regra e todo o histórico; sem verificação de uso |
| [[fisa160c]] dependentes | `CIV` | Não | Sempre | Sem verificação de uso |
| [[fisa160a]] tabela progressiva | `CIQ`, `CIR` | Não | Não | Sem verificação de uso |
| [[fisa160b]] regras por NCM | `CIS`, `CIT`, `CIU` | Sim, por linha de valor | Não | Sem verificação de uso |
| [[fisa160d]] alíquota por código de serviço | `CIX`, `CIT`, `CIY` | Não | Não | Sem verificação de uso |
| [[fisa160i]] CST | `CJ0`, `CJ1` | Sim, no cabeçalho | Não | Sem verificação de uso |
| [[fisa160l]] guia | `CJ4` | Não | Não | Sem verificação de uso |
| [[fisa160m]] código da receita | `CJ5`, `CJ6`, `CJ7` | Não | Não | Sem verificação de uso |
| [[fisa167]] URF | `F29`, `F2A` | Valor por mês e ano | Não | Sem verificação de uso |
| [[fisa168]] tributos | `F2E` | Não | Não | Sem verificação de uso |
| [[taxclassification]], [[taxindop]], [[presumedcredit]] | `CKB`, `CI1`, `CJN` | Data inicial faz parte da chave | Não | Sem verificação de uso |

Todas as células acima descrevem o que foi lido nos fontes das rotinas. `[código]`

### Regra de sobreposição de vigência

Usada na regra tributária e no cadastro de CST. Entre os registros ativos da mesma filial e do mesmo código, a gravação é bloqueada quando: `[código]`

- a data inicial informada cai dentro de uma vigência fechada, ou depois do início de uma vigência em aberto;
- a data final informada cai dentro de uma vigência existente;
- a data final está vazia e já existe outro registro com data final vazia.

Para trocar uma regra a partir de uma data, é preciso primeiro encerrar a vigência da regra atual e depois incluir a nova com o mesmo código. `[código]`

### Versão da regra tributária

- Mudar só a descrição nunca gera versão. `[código]`
- Para qualquer outra mudança, a rotina verifica se o `F2B_ID` já aparece na `F2D`. Se aparece, cria nova versão; se não, sobrescreve o registro e não fica histórico. `[código]`

### Restrições de código

| Restrição | Onde vale |
|-----------|-----------|
| Sem `*`, `/`, `-`, `+`, `(`, `)` e sem espaço no meio | `F2B`, `F27`, `F28`, `CIV`, `CIQ`, `F29`, `CJ0`, `CJ4` `[código]` |
| Só a proibição de espaço | `CJ5` `[código]` |
| Sem validação de caracteres | `CJ2` `[código]` |
| Lista de códigos de três letras do cálculo legado recusada | Só `F2B_REGRA` (lista em [[fisa160]]) `[código]` |
| Código não pode ser alterado depois da inclusão | Todas as rotinas da tabela acima, exceto a `CJ2`, em que o código é só marcado como campo-chave do modelo, sem condição de edição no fonte `[código]` |

Os caracteres são proibidos porque o código vira operando de fórmula (por exemplo `B:` + código). `[inferência]` — deduzido de os caracteres recusados serem os operadores e parênteses usados nas fórmulas da `CIN`.

## O que pode, o que deve e o que não pode

- **Pode:** repetir o código de uma regra tributária em períodos diferentes. `[código]`
- **Pode:** alterar regra de base, de alíquota ou de escrituração a qualquer momento; a versão anterior fica no histórico (ver [[fisa160h]]). `[código]`
- **Deve:** encerrar a vigência da regra tributária atual antes de incluir outra com o mesmo código. `[código]`
- **Deve:** usar a vigência da linha, nas regras por NCM, para mudar alíquota, MVA, pauta ou majoração; a rotina não guarda histórico. `[código]`
- **Não pode:** ter duas regras tributárias ativas com o mesmo código e períodos sobrepostos. `[código]`
- **Não pode:** excluir regra de base ou de alíquota cuja versão ativa já calculou documento. `[código]`
- **Cuidado:** excluir regra tributária ou regra de escrituração apaga o histórico sem checar uso. `[código]`
- **Cuidado:** cadastros sem vigência e sem versão (tabela progressiva, alíquota por código de serviço, guia, código da receita, tributos) mudam o cálculo de documentos novos sem deixar registro do valor anterior. `[inferência]` — deduzido da ausência dos dois mecanismos nessas rotinas.

## Relação com a planilha modelo

- A aba "Jornada Unificada" não tem colunas de vigência. Para carregar uma regra tributária é preciso definir `F2B_VIGINI` (e, se for o caso, `F2B_VIGFIM`) fora da planilha. `[inferência]` — deduzido da lista de colunas da planilha.
- A aba "Regras por NCM" também não tem colunas de vigência, mas cada linha de valor da `CIU` tem `CIU_VIGINI` e `CIU_VIGFIM`. `[código]`
- A coluna REGRA precisa respeitar as restrições de código de `F2B_REGRA`. `[código]`

## A validar

- Obrigatoriedade de `F2B_VIGINI` e de `CIU_VIGINI` (dicionário).
- Se o motor de cálculo ou outra rotina impede excluir regra tributária já usada em documento.
- A tabela "O que cada rotina faz" cobre só as rotinas desta pasta. Fora dela há outros bloqueios de exclusão por uso: o cadastro de código de lançamento ([[fisa178]]) consulta `CDA` e `CDV` antes de excluir, e a API REST de perfis recusa excluir perfil de participante citado em `F2B_PERFPA` ([[api-rest-perfis]]). `[código]` — conferido em `FISA178.PRW`; o caso da API foi lido só na nota.
- Se a exclusão de regra de base ou de alíquota considera versões históricas usadas em documento (a verificação lida usa só o identificador da versão posicionada).
- Comportamento do motor quando a regra tributária aponta para um código de regra de base, alíquota ou escrituração que foi excluído.

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: VigIniFIm (linha ~1085)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: VldCodigo (linha ~1171)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: FSA160Grava (linha ~1226)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160.PRW :: GravaF2B (linha ~1440)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA161.PRW :: FSA161Grava (linha ~497)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA162.PRW :: FSA162Grava (linha ~540)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: FSA160JGrv (linha ~821)
- Fonte: Livros Fiscais/Configurador de Tributos/Regras de Calculos/FISA160J.PRW :: RemCJ2Hist (linha ~1097)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160C.PRW :: FSA160CGrv (linha ~149)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160H.prw :: FSA16XHist (linha ~113)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: VigIniFIm (linha ~231)
- Notas de rotina desta pasta, onde cada comportamento está citado com função e linha: [[fisa160]], [[fisa161]], [[fisa162]], [[fisa160j]], [[fisa160a]], [[fisa160b]], [[fisa160c]], [[fisa160d]], [[fisa160i]], [[fisa160l]], [[fisa160m]], [[fisa167]], [[fisa168]]

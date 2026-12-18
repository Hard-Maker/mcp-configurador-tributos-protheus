---
titulo: FISA160L — Regra para geração da Guia de Escrituração (CJ4)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160L.prw :: ModelDef (linha ~59)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160L.prw :: ViewDef (linha ~115)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160L.prw :: Fsa160LCpo (linha ~195)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160L.prw :: VldCod (linha ~256)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160L.prw :: Validacao (linha ~299)"
tags: [configurador-tributos, fisa160l, guia, gnre, cj4]
---

# FISA160L — Regra para geração da Guia de Escrituração (CJ4)

## Para que serve

- Cadastra a regra que define se e como uma guia de recolhimento (GNRE) é gerada para o tributo: modo de geração, critérios, vencimento e informações complementares. `[código]`
- A regra é usada pela regra tributária no campo `F2B_RGGUIA` (ver [[fisa160]]). `[inferência]` — deduzido do comentário do campo na gravação da `F2B` ("Regra para geração da guia de recolhimento") e do título desta rotina; a consulta do campo está no dicionário.

## Como acessar

- [[fisa170]] → Regras Fiscais → Cadastros → "Guia de Escrituração" (nó 008), que chama `FISA160L()`. O nó só existe quando o ambiente tem a tabela `CIN` e a função `FisExecNPI`. `[código]`

## Tabelas e campos

Tabela `CJ4`, com os campos agrupados na tela assim: `[código]`

| Grupo na tela | Campo | Título ou significado | Quando fica habilitado |
|---------------|-------|-----------------------|------------------------|
| Definição da Regra | `CJ4_CODIGO` | Código da regra | Só na inclusão |
| Definição da Regra | `CJ4_DESCR` | Descrição | Sempre |
| Modo para geração da Guia | `CJ4_MODO` | Modo para Geração da Guia de Escrituração | Sempre |
| Modo para geração da Guia | `CJ4_VTELA` | Visualiza Guia no Momento da Geração da Nota | Sempre |
| Modo para geração da Guia | `CJ4_MAJSEP` | Guia de Majoração | `CJ4_MODO` = `1` |
| Critérios para geração da Guia | `CJ4_ORIDES` | UF de Origem e Destino | `CJ4_MODO` = `1` |
| Critérios para geração da Guia | `CJ4_IMPEXP` | Importação ou Exportação | `CJ4_MODO` = `1` |
| Critérios para geração da Guia | `CJ4_IE` | Inscrição Estadual na UF de Destino | `CJ4_MODO` = `1` |
| Vencimento da GNRE | `CJ4_CFVENC` | Configuração do vencimento | Sempre |
| Vencimento da GNRE | `CJ4_QTDDIA` | Quantidade de Dias a Somar | `CJ4_CFVENC` = `1` |
| Vencimento da GNRE | `CJ4_DTFIXA` | Data do Dia Fixo | `CJ4_CFVENC` = `2`, `3` ou `4` |
| Vencimento da GNRE | `CJ4_MESFIX` | Quantidade de Meses | `CJ4_CFVENC` = `4`; só se o campo existir |
| Informações Complementares da GNRE | `CJ4_CNPJ`, `CJ4_IEGUIA`, `CJ4_UF`, `CJ4_INFCOM`, `CJ4_DESINF` | Dados complementares da guia | `CJ4_MODO` = `1` |

## Regras e validações

- **Código duplicado:** "Código já cadastrado!" quando o código já existe na `CJ4`. `[código]`
- **Caracteres do código:** não aceita `*`, `/`, `-`, `+`, `(`, `)` nem espaço no meio. `[código]`
- **Modo obrigatório quando há critério:** com `CJ4_MODO` vazio, preencher `CJ4_ORIDES`, `CJ4_IMPEXP` ou `CJ4_IE` bloqueia a gravação por falta do modo. `[código]`
- **Troca de modo limpa campos:** ao escolher um modo diferente de `1`, a rotina limpa os campos de critérios, de vencimento e de informações complementares. `[código]`
- **Vencimento por dias:** com `CJ4_CFVENC` = `1`, `CJ4_QTDDIA` precisa estar entre 1 e 31. `[código]`
- **Vencimento por dia fixo:** com `CJ4_CFVENC` = `2` ou `3`, `CJ4_DTFIXA` não pode ser zero; com `4`, nem `CJ4_DTFIXA` nem `CJ4_MESFIX` podem ser zero. `[código]`
- **Sem vigência e sem versão.** `[código]`
- **Exclusão:** não foi encontrada verificação de uso antes de excluir. `[código]`

## Relação com a planilha modelo

- A planilha modelo não tem coluna para regra de guia. `[inferência]` — deduzido da lista de colunas da planilha.

## A validar

- Opções e rótulos dos combos `CJ4_MODO`, `CJ4_CFVENC`, `CJ4_VTELA`, `CJ4_MAJSEP`, `CJ4_ORIDES`, `CJ4_IMPEXP` e `CJ4_IE`: estão no dicionário. O fonte só revela que `CJ4_MODO` = `1` habilita os critérios e que `CJ4_CFVENC` aceita ao menos `1`, `2`, `3` e `4`.
- Diferença entre as opções `2`, `3` e `4` de `CJ4_CFVENC`.
- Relação desta regra com o cadastro de código da receita ([[fisa160m]]).

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160L.prw :: ModelDef (linha ~59)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160L.prw :: ViewDef (linha ~115)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160L.prw :: Fsa160LCpo (linha ~195)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160L.prw :: VldCod (linha ~256)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160L.prw :: Validacao (linha ~299)

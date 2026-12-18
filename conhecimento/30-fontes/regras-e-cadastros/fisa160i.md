---
titulo: FISA160I — Código de Situação Tributária (CJ0, CJ1)
tipo: rotina
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: ModelDef (linha ~58)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: ViewDef (linha ~119)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: VALIDACAO (linha ~191)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: VigIniFIm (linha ~231)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: VldCodigo (linha ~327)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: FSA160ICJ0 (linha ~361)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: FIS160Inci (linha ~462)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: LoadCJ0CJ1 (linha ~555)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: PosProces (linha ~626)"
  - "Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: compTable (linha ~664)"
tags: [configurador-tributos, fisa160i, cst, cj0, cj1, incidencia]
---

# FISA160I — Código de Situação Tributária (CJ0, CJ1)

## Para que serve

- Cadastra tabelas de CST: um cabeçalho (`CJ0`) com código, descrição, tributo e vigência, e uma lista de CST (`CJ1`). `[código]`
- A regra de escrituração escolhe uma dessas tabelas em `CJ2_CSTCAB` e um CST dela em `CJ2_CST` e `CJ2_CSTDEV` (ver [[fisa160j]]). `[código]`

## Como acessar

- [[fisa170]] → Regras Fiscais → Cadastros → "CST" (nó 007), que chama `FISA160I()`. O nó só existe quando o ambiente tem a tabela `CIN` e a função `FisExecNPI`. `[código]`
- A rotina exige as tabelas `CJ0` e `CJ1` no dicionário. `[código]`

## Tabelas e campos

| Tabela | Campo | Significado | Observação |
|--------|-------|-------------|------------|
| `CJ0` | `CJ0_CODIGO` | Código da tabela de CST | Só editável na inclusão `[código]` |
| `CJ0` | `CJ0_DESCR` | Descrição | `[código]` |
| `CJ0` | `CJ0_IDTRIB`, `CJ0_DESCTR` | ID TOTVS do tributo e "Descrição do Tributo" | ID da `F2C` ([[fisa168]]) `[código]` |
| `CJ0` | `CJ0_VIGINI`, `CJ0_VIGFIM` | Vigência | `[código]` |
| `CJ0` | `CJ0_ID` | Identificador único | Gerado na inclusão `[código]` |
| `CJ1` | `CJ1_CST` | Código do CST | Não pode repetir dentro da tabela `[código]` |
| `CJ1` | `CJ1_DESCR` | Descrição do CST | `[código]` |
| `CJ1` | `CJ1_ID`, `CJ1_ID_CAB`, `CJ1_CODCAB` | Identificador e vínculos com o cabeçalho | `[código]` |

## Regras e validações

- **Código:** não aceita `*`, `/`, `-`, `+`, `(`, `)` nem espaço no meio. `[código]`
- **Vigência:** o mesmo `CJ0_CODIGO` pode existir mais de uma vez desde que as vigências não se sobreponham. A regra de sobreposição é a mesma da regra tributária (ver [[vigencia-historico-e-bloqueios]]); a mensagem é "Regra já cadastrada para a vigência informada". `[código]`
- **Grid obrigatório:** a tabela precisa ter ao menos um CST; o limite é de 9.999 linhas. `[código]`
- **Sem versão:** a alteração grava direto no mesmo registro. `[código]`

### Carga inicial (`FSA160ICJ0`)

Chamada pela carga do [[fisa170]]. Se a `CJ0` estiver vazia na filial, cria seis tabelas a partir das tabelas genéricas do `SX5`, todas com vigência inicial em 01/01/1990: `[código]`

| `CJ0_CODIGO` | Descrição | ID TOTVS do tributo | Tabela do `SX5` |
|--------------|-----------|---------------------|-----------------|
| `000001` | CST do ICMS | `000021` | `S2` |
| `000002` | CSOSN do ICMS no Simples Nacional | `000021` | `SG` |
| `000003` | CST do IPI | `000022` | `S3` |
| `000004` | CST do ISS | `000020` | `S9` |
| `000005` | CST do PIS | `000015` | `SX` |
| `000006` | CST do COFINS | `000016` | `SX` |

Se a `CJ0` já tiver registros, a carga apenas compara a tabela `S2` do `SX5` com a tabela `000001` e inclui os CST de ICMS que estiverem faltando. `[código]`

## Valores de domínio

A função `FIS160Inci` converte CST em incidência (`1` tributado, `2` isento, `3` outros) conforme o ID TOTVS do tributo: `[código]`

| Tributo | CST com incidência `1` | CST com incidência `2` | CST com incidência `3` |
|---------|------------------------|------------------------|------------------------|
| ICMS (`000021`) | 00, 10, 20, 70, 101, 102, 201, 202, 500 | 30, 40, 41, 103, 203, 300, 400 | 50, 51, 60, 90, 900 |
| IPI (`000022`) | 00, 01, 50, 51 | 02, 03, 04, 52, 53, 54 | 05, 49, 55, 99 |
| ISS (`000020`) | 00 a 05 | 06, 07, 08 | 09, 10 |
| PIS (`000015`) e COFINS (`000016`) | 01 a 06 | 07, 08 | 09, 49 a 56, 60 a 67, 70 a 75, 98, 99 |
| IBS, CBS e IS (`000060` a `000064`, `000066`) | 000 a 399 | 400 | demais |

## Relação com a planilha modelo

| Coluna da planilha | Campo | Valores aceitos |
|--------------------|-------|-----------------|
| CST | `CJ1_CST`, escolhido na regra de escrituração junto com a tabela `CJ0_CODIGO` | CST existente na tabela indicada `[código]` |
| CST de devolução | `CJ1_CST` da mesma tabela | Idem `[código]` |

Para preencher o CST na planilha é preciso saber também o código da tabela: `000001` para CST de ICMS, `000002` para CSOSN, `000003` para IPI, `000004` para ISS, `000005` para PIS e `000006` para COFINS, quando a carga de fábrica foi mantida. `[código]`

## Pontos de atenção

- A carga de fábrica não cria tabela de CST para IBS, CBS ou IS. `[código]`
- Para IBS e CBS, a escrituração tende a usar o cClassTrib no lugar da tabela de CST (ver [[taxclassification]]). `[inferência]` — deduzido de a regra de escrituração ter um grupo próprio de classificação tributária IBS/CBS, excludente com o grupo de CST.
- A atualização automática só completa CST de ICMS (tabela `000001`); novos CST de IPI, ISS, PIS ou COFINS incluídos no `SX5` depois da carga não são replicados. `[código]`
- Os identificadores das linhas (`CJ1_ID`) só são gerados na inclusão do cadastro. `[código]`

## A validar

- Onde o motor chama `FIS160Inci` e se a incidência derivada do CST prevalece sobre `CJ2_INCIDE`.
- O ID `000065` (IBS municipal regular) não está na lista de tributos tratados por `FIS160Inci`; confirmar se é intencional.
- Obrigatoriedade dos campos do cabeçalho (dicionário).

## Fontes

- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: ModelDef (linha ~58)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: ViewDef (linha ~119)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: VALIDACAO (linha ~191)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: VigIniFIm (linha ~231)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: VldCodigo (linha ~327)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: FSA160ICJ0 (linha ~361)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: FIS160Inci (linha ~462)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: LoadCJ0CJ1 (linha ~555)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: PosProces (linha ~626)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: compTable (linha ~664)
- Fonte: Livros Fiscais/Configurador de Tributos/Cadastros/FISA160I.PRW :: updtCJ1 (linha ~717)

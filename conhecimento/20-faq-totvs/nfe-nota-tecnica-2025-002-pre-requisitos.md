---
titulo: NF-e com IBS e CBS — pré-requisitos da Nota Técnica 2025.002 (pacotes, TSS e parâmetros)
tipo: faq
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "FAQ: artigo 56862755059475 — Reforma Tributária: Nota Técnica 2025.002 no Protheus — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56862755059475 (atualizado em 2026-12-09, acesso em 2026-12-17)"
tags: [configurador-tributos, faq, reforma-tributaria, nfe, nota-tecnica, tss, parametros]
---

# NF-e com IBS e CBS — pré-requisitos da Nota Técnica 2025.002 (pacotes, TSS e parâmetros)

## Pergunta

O que precisa estar aplicado e parametrizado, fora do Configurador, para a NF-e sair com os grupos de IBS e CBS?

## Resposta curta

Pacotes do Protheus e do TSS para a NT 2025.002 e a criação de parâmetros: `MV_CSTGXML` e `MV_RTC55` no Protheus; `MV_NT25002` e `MV_RTC130` no TSS; `MV_2500240` e `MV_250024D` para as regras de validação com data `[FAQ]`. O Configurador calcula e grava; a geração das tags depende dessa camada `[FAQ]`.

## Detalhes

### Pacotes e releases

| Item | Situação descrita |
|---|---|
| Protheus 12.1.2510 | Atendido por pacote `[FAQ]` |
| Protheus 12.1.2310 e 12.1.2410 | Somente com Garantia Estendida `[FAQ]` |
| Patch do fonte `nfesefaz` | Também para a 12.1.2610 `[FAQ]` |
| Patch fiscal de expedição | Necessário para a versão 1.40 da nota técnica `[FAQ]` |
| TSS | Atualização dos schemas e do RPO; TSS 2410 sem garantia deve migrar para 2510 `[FAQ]` |

Ver [[versoes-e-releases-suportadas]].

### Cronograma citado

| Marco | Data |
|---|---|
| Ambiente de homologação | 08/09/2025 `[FAQ]` |
| Produção, uso facultativo | 10/11/2025 `[FAQ]` |
| Produção, uso obrigatório | 03/08/2026 `[FAQ]` |

### Parâmetros

| Parâmetro | Onde | Conteúdo e efeito |
|---|---|---|
| `MV_CSTGXML` | Protheus | CST de IBS e CBS levados ao XML; padrão 000/200/210/220/510/550/830 `[FAQ]` |
| `MV_RTC55` | Protheus | Deve ser criado; o artigo remete ao TDN `[FAQ]` |
| `MV_NT25002` | TSS (SPED000) | 10/11/2025; habilita a tag `vItem` em produção facultativa antes de 05/01/2026 `[FAQ]` |
| `MV_RTC130` | TSS (SPED000) | 01/01/2025 `[FAQ]` |
| `MV_2500240` | Protheus | Data, padrão 03/08/2026; controla regras de validação novas e alteradas `[FAQ]` |
| `MV_250024D` | Protheus | Data, padrão 01/09/2026; devolução referenciada apenas no grupo DFeReferenciado (regra VC02-14) `[FAQ]` |

- Regras ligadas a `MV_2500240`: I08-141 (incluída) e I08-140, I08-144, VC02-07, VC02-10, UB18-10, UB37-10, UB56-10 e B25-80 (alteradas) `[FAQ]`.
- Novo tipo de nota de crédito 06: retorno por recusa parcial na entrega `[FAQ]`.

### Pontos em aberto declarados pelo artigo

- Orientações para CRT 1, CRT 2 e CRT 4 (MEI) e para tributação monofásica virão em nota técnica futura `[FAQ]`. Ver [[simples-nacional-o-que-a-central-diz]].
- O DANFE com os novos tributos estava em estudo `[FAQ]`.
- O artigo indica o validador da SEFAZ para conferir o XML `[FAQ]`.

### Para a ferramenta

- Divergência entre o XML e o cálculo esperado pode vir desta camada (parâmetro ausente, CST fora de `MV_CSTGXML`, pacote não aplicado) e não da regra do Configurador `[inferência]` — deduzido da separação entre cálculo e geração de tags.
- Em caso de rejeição da SEFAZ, o artigo de redução de alíquota de IBS e CBS orienta acionar o time responsável pelo XML `[FAQ]`.

## Quando não se aplica

- As datas e os pacotes são os do artigo em 2026-12-09; a nota técnica tem versões sucessivas, e o artigo remete ao TDN (pageIds 1011566715, 1013641031, 1098677942, 1122647776, 956646956, 995199956 e 1012517982), que não foi lido.
- Não há neste artigo nada sobre NFS-e, CT-e ou NFC-e.
- O conteúdo de `MV_RTC55` não está no artigo.

## Fontes

- Central de Atendimento TOTVS, artigo 56862755059475 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56862755059475 — atualizado em 2026-12-09, acesso em 2026-12-17.
- Central de Atendimento TOTVS, artigo 56891908151315 — https://centraldeatendimento.totvs.com/hc/pt-br/articles/56891908151315 — atualizado em 2026-12-09, acesso em 2026-12-17 (encaminhamento de rejeição ao time do XML).

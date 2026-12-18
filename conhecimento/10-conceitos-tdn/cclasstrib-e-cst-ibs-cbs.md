---
titulo: cClassTrib e CST de IBS, CBS e IS no Configurador
tipo: conceito
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "TDN: CFGTRIB - Adequação do Configurador de Tributos aos Códigos de Classificação Tributária do IBS, CBS e IS — https://tdn.totvs.com/pages/releaseview.action?pageId=962623217 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: DT - Cadastro MVC para tabela cClassTrib-IBS/CBS — https://tdn.totvs.com/pages/releaseview.action?pageId=953004307 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: DT - Criação e Persistência do Campo CJ3_CCT na CJ3 — https://tdn.totvs.com/pages/releaseview.action?pageId=960033383 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: RTC - Transmissão de documentos eletrônicos — https://tdn.totvs.com/pages/releaseview.action?pageId=995199956 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Recebimento de Importação (EICDI154 - SIGAEIC) — https://tdn.totvs.com/pages/releaseview.action?pageId=312158347 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Pacotes de Atualização - Fiscal — https://tdn.totvs.com/pages/releaseview.action?pageId=525823851 (acesso em 2026-12-17, via trechos de busca)"
  - "TDN: Fiscal - Inovação 12.1.2510 - Outubro/2025 — https://tdn.totvs.com/pages/releaseview.action?pageId=887729364 (acesso em 2026-12-17, via trechos de busca)"
tags: [configurador-tributos, reforma-tributaria, cclasstrib, cst, ibs, cbs]
---

# cClassTrib e CST de IBS, CBS e IS no Configurador

## Resumo

O Código de Classificação Tributária (cClassTrib) e o CST de IBS, CBS e IS são mantidos numa tabela própria do Configurador (`CKB`), carregada por importação, e aplicados às operações pela Regra de Escrituração. Quando o documento fiscal é lançado, o CST e o cClassTrib da regra são gravados no livro do Configurador, nos campos `CJ3_CST` e `CJ3_CCT`. O recurso foi publicado em pacote de 08/07/2025 e consta da inovação fiscal da 12.1.2510.

> Limitação de coleta: em 2026-12-17 o TDN respondeu HTTP 403 à leitura direta das páginas. O que está marcado `[TDN]` vem dos trechos que o buscador devolveu para as páginas listadas em Fontes; nenhuma página foi lida inteira. Confirme na página original antes de usar em cliente.

## Como funciona

### Tabela cClassTrib - IBS/CBS

- Foi adicionada à estrutura de cadastros do Configurador a funcionalidade "Tabela cClassTrib - IBS/CBS", com tela MVC própria. `[TDN]`
- Há rotina que importa os dados da tabela de CST/cClassTrib do IBS e da CBS. `[TDN]`
- Campos citados da tabela `CKB`: `CKB_CST`, `CKB_CCT` e `CKB_DESCST`. `[TDN]`
- A descrição do CST de IBS/CBS passou a vir da `CKB`; foi retirado o inicializador padrão do campo de descrição do CST, e o caminho pela `CJ1` foi mantido para as operações legadas. `[TDN]`

### Regra de escrituração

- Os códigos cClassTrib foram integrados ao Configurador por meio da rotina Regra de Escrituração, onde se informam o cClassTrib e o CST de IBS, CBS e IS. `[TDN]`
- Os campos Class Trib (`CJ2_CSTCCT`) e Tabela CST (`CJ2_CSTCAB`) determinam quais seções são usadas na regra de escrituração. `[TDN]`
- Com a classificação de IBS/CBS, os campos CST (`CJ2_CST`) e CST Devol ficam habilitados para edição. `[TDN]`
- Ver [[regra-de-escrituracao]].

### Gravação no documento

- Ao lançar o documento fiscal, os campos `CJ3_CST` e `CJ3_CCT` são preenchidos automaticamente, compondo o código do cClassTrib. `[TDN]`

### Importação (SIGAEIC)

- Para usar CBS e IBS no documento de entrada de importação, é preciso criar as regras no Configurador com esses códigos; a página remete a um "Guia Prático - Configurador de Tributos para Importação". `[TDN]`
- No recebimento de importação, o campo `WN_CSTCCT` ("Class Trib") vem do atributo do item nos processos de DUIMP e do regime do pedido (`W3_CODREG`) nos processos de DI; o atributo é multivalorado na DUIMP, mas só o primeiro código é considerado na nota. `[TDN]`

### Linha do tempo

- DT principal DSERFIS4-2243, publicada em 08/07/2025. `[TDN]`
- Itens "códigos de classificação IBS/CBS/IS" e "tabela cClassTrib" na inovação fiscal da 12.1.2510 (outubro/2025). `[TDN]`

## O que pode, o que deve e o que não pode

- Deve: carregar a tabela cClassTrib pelo menu Cadastros antes de classificar as regras de escrituração. `[TDN]`
- Deve: validar CST e cClassTrib com a SEFAZ, pois há atualizações periódicas das tabelas. `[TDN]`
- Deve: informar cClassTrib e CST na regra de escrituração de cada regra de cálculo de IBS, CBS ou IS. `[TDN]`
- Não pode: esperar que o cadastro do produto ou a NBS definam o cClassTrib; nos trechos lidos, ele vem da regra de escrituração. `[inferência]` — deduzido de o TDN localizar o código na regra de escrituração; a negativa explícita aparece só em material de terceiros.

## Relação com a planilha modelo

| Coluna (Jornada Unificada) | Campo no ERP | Valores aceitos |
|---|---|---|
| cClassTrib | `CJ2_CSTCCT` (regra de escrituração); gravado em `CJ3_CCT` `[TDN]` | Código existente na `CKB` (`CKB_CCT`) `[TDN]` |
| CST | `CJ2_CST`; gravado em `CJ3_CST` `[TDN]` | CST da `CKB` (`CKB_CST`) para IBS/CBS; tabela `CJ0`/`CJ1` para os demais `[TDN]` |
| CST de devolução | "CST Devol." `[TDN]` | CST |

- Como o cClassTrib fica na regra de escrituração, duas operações do mesmo tributo com cClassTrib diferentes exigem regras de escrituração diferentes e, portanto, linhas diferentes na planilha. `[inferência]` — deduzido de o código ser atributo da regra de escrituração.

## A validar

- Layout e origem do arquivo de importação da tabela cClassTrib e periodicidade de atualização.
- Se o cClassTrib informado precisa ser compatível com o CST escolhido (validação cruzada na `CKB`).
- Tratamento do cClassTrib do IS (a página cita IS, mas a tabela se chama "IBS/CBS").
- Estrutura completa da `CKB` e significado de `CJ2_CSTCAB`.
- Conteúdo do "Guia Prático - Configurador de Tributos para Importação".

## Fontes

- TDN: CFGTRIB - Adequação do Configurador de Tributos aos Códigos de Classificação Tributária do IBS, CBS e IS — https://tdn.totvs.com/pages/releaseview.action?pageId=962623217 (acesso em 2026-12-17, via trechos de busca)
- TDN: DT - Cadastro MVC para tabela cClassTrib-IBS/CBS — https://tdn.totvs.com/pages/releaseview.action?pageId=953004307 (acesso em 2026-12-17, via trechos de busca)
- TDN: DT - Criação e Persistência do Campo CJ3_CCT na CJ3 — https://tdn.totvs.com/pages/releaseview.action?pageId=960033383 (acesso em 2026-12-17, via trechos de busca)
- TDN: RTC - Transmissão de documentos eletrônicos — https://tdn.totvs.com/pages/releaseview.action?pageId=995199956 (acesso em 2026-12-17, via trechos de busca)
- TDN: Recebimento de Importação (EICDI154 - SIGAEIC) — https://tdn.totvs.com/pages/releaseview.action?pageId=312158347 (acesso em 2026-12-17, via trechos de busca)
- TDN: Pacotes de Atualização - Fiscal — https://tdn.totvs.com/pages/releaseview.action?pageId=525823851 (acesso em 2026-12-17, via trechos de busca)
- TDN: Fiscal - Inovação 12.1.2510 - Outubro/2025 — https://tdn.totvs.com/pages/releaseview.action?pageId=887729364 (acesso em 2026-12-17, via trechos de busca)

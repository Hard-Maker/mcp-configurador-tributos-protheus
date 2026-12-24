---
titulo: Lições da parametrização e dos testes
tipo: metodo
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-24
fontes:
  - "docs/especificacoes/2026-12-24-regras-aprendidas-nos-testes.md"
  - "Rastreabilidade das regras, documento interno guardado fora do repositório"
tags: [metodo, testes, cadastro, configurador-tributos]
---

# Lições da parametrização e dos testes

## Resumo

O que a equipe aprendeu ao cadastrar e testar o Configurador no primeiro projeto, com três empresas. São convenções de trabalho e pontos a conferir, não regras do ERP nem regra legal. Cada linha leva a confiança: `[confirmado]` por teste no projeto, `[informado]` pela equipe sem teste registrado, `[observado]` no resultado sem causa registrada.

## Convenções de cadastro

- Um cadastro por tributo. `[informado]`
- Ordem: NCM, perfil de origem e destino, perfil de operação, alíquota, base de cálculo, escrituração. `[informado]`
- **Um perfil de operação por CFOP.** O ERP aceita vários CFOPs num perfil ([[fisa165]]); a convenção evita que duas regras se cruzem. A equipe viu imposto duplicado com perfis que juntavam a devolução interna e a interestadual. `[informado]` O motor de cálculo aplica todas as regras que enquadram o item, sem prioridade `[código]` ([[enquadramento-de-regras]]).
- Reaproveitar a fórmula de base que já existe, inclusive entre tributos com a mesma fórmula. `[informado]`
- Sem cadastro que represente o perfil de produto pedido, usar "TODOS". `[informado]` Antes, conferir se isso não cruza com outra regra do mesmo tributo.
- Tributo que aparece no sistema e não está na planilha de mapeamento não é cadastrado. `[informado]`
- Empresas do mesmo grupo têm cadastros e testes próprios, mesmo com tabelas compartilhadas. `[informado]`
- Alíquota errada vinda da regra por NCM se corrige na linha da NCM, não fixando o percentual na regra de alíquota. `[confirmado]`

## Onde os testes tropeçaram

Quantidade de cenários da planilha de testes em que cada assunto apareceu. Um cenário pode contar em mais de uma linha.

| Assunto | Cenários | O que o plugin faz |
| --- | --- | --- |
| Diagnóstico de alíquota, CST e tributo ausente | 8 | Skill `cenarios-de-teste`, `referencia/diagnostico.md` |
| Duas linhas do mesmo tributo | 7 | Alerta do `registros` com a Q17 e a Q18 |
| Cadastro que impede o cálculo ou o pedido | 4 | Bloqueio no `registros` |
| Pontos fiscais a validar | 4 | Pendência `PONTO_DO_LOTE` do `gerar.py` |
| Status e vigência das regras | 3 | Bloqueio no `registros` |
| Tributo sem regra (importações) | 3 | Bloqueio no `registros` e pré-requisito no cenário |
| TES diferente da sugerida | 3 | TES já usada (Q08) e "TES sugerida, confirmar" |
| Tributo zerado que precisa aparecer | 1 | Resultado esperado lista todos os tributos |
| CST que mudou no tempo | 1 | `cst_superados` no `referencias` |
| Regra por NCM diferente da planilha | 1 | `conferir-ncm` |

Cinco cenários aparecem em mais de um assunto: achar uma causa não encerra a conferência. A contagem é de um projeto só e serve para ordenar a conferência, não como estatística.

## Lote de XMLs

Pedir de saída as notas de compra de fornecedor e os CT-e: sem eles as entradas não são mapeadas. Apontar as canceladas da pasta. `[observado]`

## O que não virou regra

Os temas sem resposta estão em [[perguntas-em-aberto]], na tabela "Vindas dos testes do primeiro projeto".

## Fontes

- `docs/especificacoes/2026-12-24-regras-aprendidas-nos-testes.md`: chat da equipe, ata de capacitação, resumos de reunião e observações dos testadores. As transcrições das reuniões não foram lidas.
- Rastreabilidade das regras, documento interno da equipe: usada só para a contagem por assunto.

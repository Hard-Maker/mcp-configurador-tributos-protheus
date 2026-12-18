---
titulo: Índice — leitura dos fontes
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes: []
tags: [indice, fontes]
---


# Índice — leitura dos fontes

O que o código da release 12.1.2510 faz, aceita e bloqueia. Cada nota cita arquivo e função e descreve o comportamento; não reproduz código. Tudo aqui vem de leitura estática: nada foi executado em base. As notas estão em `rascunho` até a revisão independente.

| Trilha | Índice | Cobre |
| --- | --- | --- |
| Regras e cadastros | [[30-fontes/regras-e-cadastros/_indice\|índice]] | Painel, regra tributária, base, alíquota, escrituração, Regras por NCM, tributos, CST, cClassTrib, indicador de operação, vigência e aprovação. |
| Perfis e facilitadores | [[30-fontes/perfis-e-facilitadores/_indice\|índice]] | Os quatro perfis, facilitador em lote, API de perfis, carga de CBS e IBS, importações, relatórios. |
| Motor de cálculo | [[30-fontes/motor-de-calculo/_indice\|índice]] | Enquadramento, fórmulas e operandos, base, alíquota, arredondamento, escrituração, devolução, convivência com a TES. |
| Escrituração, apuração e integrações | [[30-fontes/escrituracao-apuracao-integracoes/_indice\|índice]] | Apuração, ajuste de lançamento, simulador, importação de XML, integração do XML de IBS e CBS. |

## Cinco comportamentos que mudam como se preenche a planilha

1. Toda regra vigente cujos quatro perfis contêm o item é calculada. Não há prioridade. Ver [[enquadramento-de-regras]].
2. O perfil de produto casa por código de produto; o NCM não participa do enquadramento. Ver [[fisa166]].
3. Não existe "exceto" em perfil; CFOP e UF não têm curinga. Ver [[excecoes-em-perfis]].
4. Operandos `VAL:`, `BAS:` e `ALQ:` leem outra regra no mesmo item e valem zero se ela não estiver enquadrada. Ver [[operandos-de-formula]].
5. Regra em teste não é calculada nas rotinas; o simulador aceita incluí-las. Ver [[status-e-aprovacao-de-regras]] e [[simulador-como-validador]].

## Fontes

- Notas das quatro trilhas.

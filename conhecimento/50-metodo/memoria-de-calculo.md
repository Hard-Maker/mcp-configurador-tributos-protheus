---
titulo: Memória de cálculo e participação do IPI na base
tipo: metodo
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-17
fontes:
  - "Método da equipe — levantamento do piloto de ICMS (dezembro de 2026)"
  - "Implementação: motor/conferir.py"
tags: [metodo, icms, base-de-calculo, ipi]
---

# Memória de cálculo e participação do IPI na base

## Resumo

Para itens tributados (CST 00 e 20), a conferência recalcula a base do ICMS sob duas hipóteses — com e sem o IPI — e compara com a base declarada. Também confere se o imposto declarado fecha com base e alíquota. O teste mostra qual hipótese cada item sustenta; a regra fiscal que explica a diferença depende de confirmação.

## Contas

```text
Subtotal       = vProd + vFrete + vSeg + vOutro − vDesc
Fator          = 1 − pRedBC / 100
Base sem IPI   = arredondar(Subtotal × Fator, 2)
Base com IPI   = arredondar((Subtotal + vIPI) × Fator, 2)
ICMS calculado = arredondar(vBC × pICMS / 100, 2)
```

- Arredondamento decimal, meio para cima.
- Parcela opcional ausente tem efeito neutro na conta, mas o registro bruto continua sem a tag.
- No CST 20, a redução usada na conta precisa estar documentada na linha da Jornada.

## Leitura do resultado

| O que coincidiu com `vBC` | Leitura |
| --- | --- |
| Só a base com IPI | O IPI compôs a base naquele item. |
| Só a base sem IPI | O IPI ficou fora da base. |
| As duas | Item sem IPI, ou com IPI que não altera o arredondamento: não distingue as hipóteses. |
| Nenhuma | Outra composição de base. Listar para revisão. |

Só os itens que distinguem as hipóteses servem de evidência. Para eles, registre os indicadores do documento — consumidor final (`indFinal`) e inscrição estadual do destinatário (`indIEDest`) — porque costumam acompanhar o resultado.

## O que isso tem a ver com a planilha

A coluna de base de cálculo da Jornada traz a memória da regra, com operandos como `VAL:IPI`. Antes de interpretar esse operando como "o IPI sempre entra na base", confirme a condição aplicável e teste contraexemplos: um item que deveria somar o IPI e um que não deveria. O significado do operando no ERP está em [[operandos-de-formula]].

## Limites

- Itens isentos ou não tributados ficam fora do teste aritmético.
- A coincidência de valores reproduz a nota; não prova que a nota estava certa.
- A regra fiscal e sua vigência dependem do Fiscal.

## Fontes

- Método consolidado pela equipe, sem dados de cliente.

---
titulo: Critérios para separar cenários
tipo: metodo
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Prompt de analista fiscal da equipe, ver [[prompt-analista-fiscal]]"
  - "Implementação: motor/mapa.py"
tags: [metodo, cenario, mapa-tributario]
---

# Critérios para separar cenários

## Resumo

Um cenário é uma combinação de campos de parametrização. Dois itens ficam no mesmo cenário só quando todos esses campos são iguais. Qualquer diferença abre uma linha nova no mapa tributário.

## A regra

Agrupar apenas quando todos os campos de parametrização forem iguais. Criar nova linha quando houver diferença de:

- CFOP;
- CST ou CSOSN;
- alíquota;
- redução de base;
- NCM, quando ele for determinante para a regra;
- IPI (CST, enquadramento e alíquota);
- PIS e COFINS (CST e alíquotas);
- IBS e CBS (CST, `cClassTrib`, alíquotas, redução e diferimento);
- tipo de destinatário (contribuinte, não contribuinte, Simples Nacional);
- UF de origem ou de destino;
- finalidade da nota;
- direito a crédito.

## Campos que formam a chave

| Dimensão | Campos do XML |
| --- | --- |
| Documento | Sentido, modelo, emissão própria ou de terceiros, `finNFe`. |
| Operação | CFOP do item e percurso: interna, interestadual ou exterior. Opcionalmente, o par de UFs. |
| Participante | `indIEDest`, `indFinal` e `CRT` do emitente. |
| ICMS | CST ou CSOSN, `pICMS`, `pRedBC`, diferimento, `cBenef`, alíquota de ST, ST retido anteriormente, presença de DIFAL e de FCP de destino. |
| IPI | CST, `cEnq` e `pIPI`. |
| PIS e COFINS | CST e alíquotas de cada um. |
| IBS e CBS | CST, `cClassTrib`, alíquotas por ente, redução, diferimento e presença de tributação regular. |

## UF: percurso ou par de UFs

Por padrão a chave leva o percurso, não o par de UFs. O que muda por UF de destino dentro de uma mesma operação costuma ser a alíquota interestadual, que já está na chave, e a alíquota interna do destino no DIFAL, que vai para a observação. As UFs de cada cenário ficam listadas. Quando o cliente tem tratamento próprio por UF (benefício, protocolo de ST), gere o mapa com o par de UFs na chave.

## Quando o NCM é determinante

O NCM não entra na chave por padrão; cada cenário guarda a lista dos seus NCMs. Ele passa a ser determinante quando, na mesma operação (mesmo CFOP, percurso, participante e finalidade), NCMs diferentes recebem tratamentos diferentes. Nesse caso os NCMs vão para a observação da linha, porque é por eles que a regra precisa ser separada no perfil de produto.

Quando o **mesmo** NCM aparece em dois cenários da mesma operação, o NCM não explica a diferença. Isso é pendência: falta descobrir a condição anterior ao cálculo (produto, participante, benefício, vigência).

## O que o XML não informa

Estoque, poder de terceiros e direito a crédito não estão no XML; a geração de duplicata tem só indícios (grupo de cobrança e forma de pagamento). Esses campos são interpretação ou validação, nunca observação. Ver [[estados-da-evidencia]].

Em nota de terceiros, o CFOP do XML é o do fornecedor. O cenário guarda o CFOP de origem, e o CFOP de entrada fica para ser confirmado no ERP. Ver [[leitura-do-xml]].

## O que cada cenário leva consigo

- quantidade de itens e de documentos, e o período em que ocorreu;
- lista de NCMs;
- documentos-chave que o sustentam, por referência;
- marcas de VALIDAR, com o motivo.

## Fontes

- Regra definida no prompt de analista fiscal da equipe. Ver também [[mapa-tributario-por-cenario]].

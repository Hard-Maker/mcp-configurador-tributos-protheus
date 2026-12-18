---
titulo: Início
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes: []
tags: [cofre, inicio]
---

# Configurador de Tributos Protheus — base de conhecimento

Este cofre reúne o que a equipe e os assistentes de IA precisam para parametrizar o Configurador de Tributos (FISA170) do TOTVS Protheus a partir de documentos fiscais. Ele serve a dois usos: consulta por pessoas no Obsidian e leitura por ferramentas, que tratam cada nota como um arquivo Markdown com metadados.

## Por onde começar

| Se você vai… | Comece por |
| --- | --- |
| Analisar XMLs de um cliente | [[metodo-de-analise]], [[prompt-analista-fiscal]] e [[mapa-tributario-por-cenario]] |
| Preencher a planilha de mapeamento | [[estrutura-da-planilha-modelo]], [[dicionario-jornada-unificada]] e [[dicionario-regras-por-ncm]] |
| Entender o que uma rotina aceita ou bloqueia | [[fisa170]], [[fisa160]] e os índices de `30-fontes` |
| Entender como o imposto é calculado | [[30-fontes/motor-de-calculo/_indice\|Motor de cálculo]] |
| Resolver uma dúvida de uso ou um erro | [[20-faq-totvs/_indice\|FAQs da Central TOTVS]] |
| Retomar o projeto | [[memoria-do-projeto]] e [[roteiro]] |
| Atuar como assistente de IA | [[como-usar-o-cofre]] |

## Mapa do cofre

| Pasta | Conteúdo | De onde vem |
| --- | --- | --- |
| `00-inicio` | Entrada, instruções de uso e glossário | Equipe do projeto |
| `10-conceitos-tdn` | Conceitos e passo a passo do Configurador | Documentação oficial no TDN |
| `20-faq-totvs` | Perguntas, diagnósticos e erros conhecidos | Central de Atendimento TOTVS |
| `30-fontes` | O que o código da release faz, aceita e bloqueia | Fontes AdvPL/TLPP da release 12.1.2510 |
| `40-planilha-modelo` | Estrutura e dicionário da planilha de mapeamento | Modelo em branco |
| `50-metodo` | Como ler XMLs, separar cenários e propor valores | Método da equipe |
| `60-projeto` | Decisões, diário e perguntas em aberto | Equipe do projeto |
| `90-modelos` | Convenção e modelos de nota | Equipe do projeto |

Índices por pasta: [[10-conceitos-tdn/_indice|conceitos]], [[20-faq-totvs/_indice|FAQs]], [[30-fontes/regras-e-cadastros/_indice|regras e cadastros]], [[30-fontes/perfis-e-facilitadores/_indice|perfis e facilitadores]], [[30-fontes/motor-de-calculo/_indice|motor de cálculo]], [[30-fontes/escrituracao-apuracao-integracoes/_indice|escrituração, apuração e integrações]], [[40-planilha-modelo/_indice|planilha modelo]], [[50-metodo/_indice|método]], [[60-projeto/_indice|projeto]]. Visão das quatro trilhas de código: [[30-fontes/_indice|leitura dos fontes]].

## Três regras que valem para tudo

1. **Nenhum dado de cliente entra aqui.** Material de cliente fica em `clientes/`, fora do cofre e fora do git.
2. **Toda afirmação sobre o ERP diz de onde veio**: `[código]`, `[TDN]`, `[FAQ]` ou `[inferência]`. Veja [[convencao-de-notas]].
3. **O Fiscal decide o enquadramento.** A base e as ferramentas observam, sugerem e perguntam; não aprovam regra.

## Fontes

- Estrutura definida na abertura do projeto, em 17/12/2026. Ver [[memoria-do-projeto]].

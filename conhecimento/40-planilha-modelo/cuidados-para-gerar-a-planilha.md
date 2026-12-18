---
titulo: Cuidados para gerar a planilha de mapeamento
tipo: referencia
escopo: geral
release: "12.1.2510"
estado: rascunho
revisao: 2026-12-18
fontes:
  - "Planilha: docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx, lida com motor/planilha.py (layout.json, listas.json e csts.json)"
  - "Fonte do projeto: motor/planilha.py e motor/testes/test_planilha.py"
tags: [planilha-modelo, gerador, excel, armadilhas]
---

# Cuidados para gerar a planilha de mapeamento

O que um gerador automático precisa preservar ao escrever na planilha modelo, e as armadilhas encontradas ao ler o arquivo. A estrutura está em [[estrutura-da-planilha-modelo]]; as colunas, em [[dicionario-jornada-unificada]] e [[dicionario-regras-por-ncm]]; as listas, em [[listas-de-dominio]].

Os fatos sobre o arquivo foram lidos com `motor/planilha.py`. As recomendações são critério do projeto `[inferência]`: decorrem da estrutura do arquivo e do funcionamento do Excel, não de documentação da TOTVS.

## Regra geral

Gerar a partir de uma cópia do modelo e alterar só as células de dados. Não recriar a pasta do zero: tabelas, validações, colunas calculadas, mesclas, estilos e o hiperlink do cabeçalho vivem em partes do arquivo que uma biblioteca de escrita simples não reproduz. O arquivo de origem nunca é alterado.

## O que preservar

### Tabelas do Excel

- As três abas de dados guardam as linhas em tabela (`Tabela146711`, `Tabela412`, `Tabela2313`). No modelo cada tabela tem uma linha de dados.
- Ao acrescentar linhas, o intervalo da tabela (`ref`) precisa crescer junto. Linha gravada abaixo do intervalo fica fora da tabela: não recebe fórmula nem validação, e o leitor a trata como célula avulsa.
- A dimensão declarada da aba não é confiável (a Jornada do modelo declara 425 linhas e tem uma linha de dados). Usar o intervalo da tabela.
- Os nomes das colunas da tabela são os cabeçalhos da linha 5 (ou 4, ou 3). Alterar um cabeçalho quebra a referência estruturada da coluna AO e a correspondência com `motor/dados/campos.json`.

### Fórmulas e colunas calculadas

- AN e AO da Jornada são colunas calculadas. Em linha nova, gravar a fórmula com as referências da própria linha (`AM7`, `H7`…), como o Excel faria.
- AO pode misturar fórmula e valor fixo: a célula aceita um item de `tbListaIncidencia` quando a devolução tem tratamento diferente da operação. Preservar célula a célula; não trocar fórmula por valor nem o contrário.
- Em AN, texto fixo só como exceção registrada. Ao reescrever uma planilha existente, manter o que cada célula tem.
- O valor em cache de uma fórmula só muda quando o Excel recalcula. Um gerador que altera AM ou H deixa o cache de AN desatualizado; quem lê sem abrir no Excel vê o valor antigo. Marcar a pasta para recálculo ao abrir ou não confiar no cache.
- A fórmula de AN usa a função `IFNA`, gravada como `_xlfn.IFNA`. Manter o prefixo.
- A coluna C da aba csts é fórmula compartilhada: só a primeira célula de cada bloco traz o texto. Quem lê precisa reescrever as referências das demais; quem grava não deve mexer na aba.
- A busca de AN só encontra descrição para os tributos que existem em csts (`PIS`, `COF`, `ICMS`, `IPI`, `ISS` e `ICMS SIMP.NAC`). Vazio em AN não é erro para os demais tributos.

### Validações e listas

- As validações são `INDIRECT("tabela[cabeçalho]")`. Dependem do nome da tabela e do texto exato do cabeçalho na aba Listas, inclusive os que têm parêntese sem fechar.
- No modelo, cada validação cobre só a primeira linha de dados. Ao acrescentar linhas, estender o intervalo (`sqref`) de cada validação em bloco contínuo. Estender célula a célula fragmenta as regras e facilita deixar linhas sem validação ou com a lista errada.
- Gravar o item exatamente como está na lista: acentos, maiúsculas, espaços internos e finais. Valor fora da lista não é barrado quando gravado por programa; o Excel só valida a digitação.
- A coluna AE tem ainda uma validação sem restrição para o resto da coluna. Ao estender a lista de AE, reduzir esse intervalo para não sobrepor.
- I, K, AT e AU não têm validação no modelo. Se o projeto quiser validá-las, isso é mudança de modelo, a decidir antes de gerar.

### Zeros à esquerda e tipo da célula

- Códigos são texto: filial (B), regra (C), CST (AL, AM), perfil de operação (AT), classificação tributária (AK); em Regras por NCM, NCM (C), UF (J, K) e origem do produto (L); em ISS, código de serviço e código de município; em csts, o CST.
- Gravar esses valores como texto (texto compartilhado ou embutido), nunca como número. Um CST `00` gravado como número vira `0`.
- A coluna C de Regras por NCM está formatada como número de oito dígitos (`00000000`). O formato mostra os zeros, mas não os guarda: um NCM iniciado por zero gravado como número perde o zero no valor. Gravar como texto.
- Não misturar número e texto na mesma coluna. A comparação `"5102" = 5102` é falsa no Excel, e a busca de AN concatena CST e tributo como texto.
- O CFOP (F) está em célula de formato Geral e a lista `tbListaPerfilOperacao` guarda CFOPs como número, enquanto a coluna AT é texto. Escolher um tipo por coluna e comparar sempre como texto.

### Percentuais

- Jornada J, K, L, M e AI têm formato `0.00%`: o valor guardado é fração (0,18 aparece como 18,00%). Gravar 18 mostraria 1800,00%.
- Regras por NCM F e G têm formato `0.00`: o valor guardado é em pontos percentuais (18 é 18%).
- As duas convenções convivem na mesma pasta. Converter ao cruzar a Jornada com Regras por NCM.
- A coluna K também recebe texto (o modo de determinar a alíquota). O leitor devolve o tipo de cada célula; não presumir número.
- Em ISS, a coluna de alíquota está formatada como texto.

### Células mescladas, títulos e hiperlink

- As mesclas das linhas 3 e 4 da Jornada e o título mesclado da aba de ISS não são dados. Não gravar por cima.
- O valor de um grupo está só na célula do canto superior esquerdo da mescla.
- O cabeçalho N5 tem hiperlink externo; preservar a relação ao regravar a aba.

### Proteção

- O modelo não tem aba protegida, proteção de pasta nem células desbloqueadas. Nada impede a gravação em cabeçalhos, fórmulas ou listas: o cuidado é do gerador.
- Se uma versão futura vier protegida, o leitor informa a proteção da aba e a quantidade de células desbloqueadas em `layout.json`. Gravar só nas desbloqueadas.

## Armadilhas encontradas

1. **Nome da primeira aba.** Começa com o nome do cliente e muda a cada projeto. Localizar pelo cabeçalho.
2. **Linha de dados do modelo com textos vazios.** A linha 6 da Jornada e a linha 5 de Regras por NCM trazem células de texto vazio. Linha sem valor digitado não é registro, mesmo que tenha fórmula.
3. **Valor solto fora da tabela.** Há um `.` em AU14 da Jornada. Não é dado e pode confundir quem procura a última linha usada.
4. **Nome definido quebrado.** `lstBcCalculo` aponta para `#REF!`. Não usar e não tentar corrigir por conta própria.
5. **Cabeçalho que não bate com a lista.** O cabeçalho de AH fala em opções de 1 a 8; a lista tem nove itens.
6. **Itens parecidos nas listas.** Um status termina com espaço; um perfil de participante aparece duas vezes; a grafia do separador dos itens numerados varia (`1-`, `1- `, `1 - `).
7. **Segunda tentativa da fórmula de AN.** A busca com o sufixo ` SIMPLES` não encontra chave na aba csts do modelo.
8. **Formato percentual em colunas de texto.** Várias colunas de lista da Jornada estão com formato `0.00%`. Não deduzir o tipo da coluna pelo formato.
9. **Linhas vazias no meio.** Uma planilha preenchida pode ter linhas sem registro entre linhas preenchidas. O leitor as marca com `"vazia": true`; o gerador não deve compactar as linhas, para não mudar a numeração usada como referência.
10. **Validações dentro da aba Listas.** Há validações de dados sobre células das próprias listas. Ao acrescentar item a uma lista, conferir se a célula nova não herdou validação.
11. **Texto com quebra de linha ou espaço nas pontas.** Células de texto livre podem ter quebras de linha e espaços finais. Preservar o texto como está e comparar com cuidado.
12. **Propriedades do arquivo.** As propriedades do documento e o caminho gravado em `xl/workbook.xml` podem guardar nome de pessoa, de pasta e de cliente. Limpar antes de distribuir uma planilha gerada.

## Como o leitor do projeto ajuda

`python3 -I motor/planilha.py <arquivo.xlsx> <pasta-saida>` grava seis arquivos JSON determinísticos:

- `layout.json`: abas, dimensão, linha de cabeçalho, colunas com grupo, formato e lista, contagem de fórmulas por coluna, validações com a origem da lista, mesclas, nomes definidos, proteção e células com valor fora da área de dados.
- `jornada.json`, `regras_ncm.json`, `iss.json` e `csts.json`: um registro por linha, com valor, tipo, valor bruto dos números, formato e texto da fórmula.
- `listas.json`: as tabelas da aba Listas com os valores.

Antes de gerar, rodar o leitor no modelo; depois de gerar, rodar no resultado e comparar os dois `layout.json`. Cabeçalhos, grupos, mesclas, tabelas, listas e nomes definidos devem continuar iguais; só mudam as linhas de dados, o intervalo das tabelas e o das validações.

## A validar

- Qual biblioteca ou técnica de escrita preserva tabelas, colunas calculadas e validações deste modelo. Ainda não há gerador; a recomendação de partir de uma cópia não foi testada.
- Se o Excel aceita sem reparo um arquivo com o intervalo das tabelas e das validações alterado por programa.
- Se a planilha é importada por alguma rotina do ERP ou apenas lida por pessoas; disso depende o rigor exigido em tipos e formatos.
- Se as colunas I, K, AT e AU devem ganhar validação no modelo.

## Fontes

- Planilha: `docs/(Cliente) - Mapeamento Configurador de Tributos.xlsx`, lida com `motor/planilha.py`.
- `motor/planilha.py` e `motor/testes/test_planilha.py`: leitor e testes com planilha sintética.
- `motor/dados/campos.json`: dicionário das 58 colunas.

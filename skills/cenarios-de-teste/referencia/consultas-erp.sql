-- =====================================================================
-- Modelo das consultas do Protheus: registros dos cenários de testes
-- Só leitura. Escritas para SQL Server; ROW_NUMBER também roda em Oracle e PostgreSQL.
--
-- Não edite nem rode este arquivo: o "cenarios.py consultas" troca os marcadores <...> pelos
-- valores dos cenários e o sufixo 010 pelo da empresa, omite a consulta que ficaria sem filtro
-- e escreve no cabeçalho como exportar.
--
-- Origem das observações [observado]: Q12 a Q14 devolveram dados no primeiro projeto (dez/2026);
-- a Q15 ainda não foi executada.
-- =====================================================================

-- Q00_filiais : códigos de empresa e filial. Rode primeiro. (Se a tabela não existir, monte o
-- CSV à mão, com estas colunas.)
SELECT M0_CODIGO, M0_CODFIL, M0_FILIAL, M0_NOMECOM, M0_CGC, M0_ESTENT
FROM SYS_COMPANY
WHERE D_E_L_E_T_ = ' ';

-- Q01_clientes : clientes das NF de referência e filiais do grupo cadastradas como cliente
SELECT A1_FILIAL, A1_COD, A1_LOJA, A1_NOME, A1_CGC, A1_EST, A1_MUN,
       A1_PESSOA, A1_TIPO, A1_CONTRIB, A1_INSCR, A1_SUFRAMA, A1_GRPTRIB,
       A1_TABELA, A1_COND, A1_MSBLQL
FROM SA1010
WHERE D_E_L_E_T_ = ' '
  AND A1_CGC IN (<CNPJS_CLIENTES>);

-- Q02_clientes_pf : pessoas físicas não contribuintes das UFs dos cenários. Até 5 por UF.
-- Sem CPF, de propósito.
SELECT * FROM (
  SELECT A1_FILIAL, A1_COD, A1_LOJA, A1_NOME, A1_EST, A1_MUN,
         A1_PESSOA, A1_TIPO, A1_CONTRIB, A1_INSCR, A1_GRPTRIB, A1_TABELA, A1_COND,
         ROW_NUMBER() OVER (PARTITION BY A1_EST ORDER BY A1_COD) AS N
  FROM SA1010
  WHERE D_E_L_E_T_ = ' '
    AND A1_EST IN (<UFS_PF>)
    AND A1_PESSOA = 'F'
    AND A1_CONTRIB IN ('2', ' ')
    AND A1_MSBLQL <> '1'
) X WHERE N <= 5;

-- Q03_clientes_contrib_fora_uf : contribuintes PJ de outras UFs, para cenário preventivo
-- sem NF de referência. Até 5 por UF.
SELECT * FROM (
  SELECT A1_FILIAL, A1_COD, A1_LOJA, A1_NOME, A1_CGC, A1_EST, A1_MUN,
         A1_PESSOA, A1_TIPO, A1_CONTRIB, A1_INSCR, A1_GRPTRIB, A1_TABELA, A1_COND,
         ROW_NUMBER() OVER (PARTITION BY A1_EST ORDER BY A1_COD) AS N
  FROM SA1010
  WHERE D_E_L_E_T_ = ' '
    AND A1_EST IN (<UFS_CONTRIBUINTES>)
    AND A1_PESSOA = 'J'
    AND A1_CONTRIB = '1'
    AND A1_INSCR NOT IN (' ', 'ISENTO')
    AND A1_MSBLQL <> '1'
) X WHERE N <= 5;

-- Q04_fornecedores : pedidos tipo D (devolução de compras) e B (utiliza fornecedor), entradas
-- e filiais do grupo cadastradas como fornecedor
SELECT A2_FILIAL, A2_COD, A2_LOJA, A2_NOME, A2_CGC, A2_EST, A2_MUN,
       A2_TIPO, A2_INSCR, A2_GRPTRIB, A2_MSBLQL
FROM SA2010
WHERE D_E_L_E_T_ = ' '
  AND A2_CGC IN (<CNPJS_FORNECEDORES>);

-- Q05_produtos : produtos das NF de referência
SELECT B1_FILIAL, B1_COD, B1_DESC, B1_TIPO, B1_UM, B1_LOCPAD,
       B1_POSIPI, B1_ORIGEM, B1_GRTRIB, B1_IPI, B1_TS, B1_MSBLQL
FROM SB1010
WHERE D_E_L_E_T_ = ' '
  AND B1_COD IN (<PRODUTOS>);

-- Q06_precos : preço desses produtos nas tabelas ativas
SELECT DA0.DA0_FILIAL, DA0.DA0_CODTAB, DA0.DA0_DESCRI, DA0.DA0_DATDE,
       DA0.DA0_DATATE, DA1.DA1_CODPRO, DA1.DA1_PRCVEN, DA1.DA1_ATIVO
FROM DA1010 DA1
JOIN DA0010 DA0 ON DA0.DA0_FILIAL = DA1.DA1_FILIAL
               AND DA0.DA0_CODTAB = DA1.DA1_CODTAB
               AND DA0.D_E_L_E_T_ = ' '
WHERE DA1.D_E_L_E_T_ = ' '
  AND DA0.DA0_ATIVO = '1'
  AND DA1.DA1_CODPRO IN (<PRODUTOS>);

-- Q07_tes_saida : TES de saída. A TES guarda o CFOP interno (5xxx); o pedido troca para
-- 6xxx pela UF do destinatário.
SELECT F4_FILIAL, F4_CODIGO, F4_TEXTO, F4_CF, F4_ICM, F4_IPI, F4_PISCOF,
       F4_DUPLIC, F4_ESTOQUE, F4_PODER3, F4_SITTRIB, F4_MSBLQL
FROM SF4010
WHERE D_E_L_E_T_ = ' '
  AND F4_CODIGO >= '500'
ORDER BY F4_CODIGO;

-- Q08_tes_usada : TES e CFOP que já saíram em pedidos e notas
SELECT 'PEDIDO' AS ORIGEM, C6_FILIAL AS FILIAL, C6_TES AS TES, C6_CF AS CFOP,
       COUNT(*) AS ITENS, MAX(C6_NUM) AS ULTIMO_DOC
FROM SC6010 WHERE D_E_L_E_T_ = ' '
GROUP BY C6_FILIAL, C6_TES, C6_CF
UNION ALL
SELECT 'NOTA', D2_FILIAL, D2_TES, D2_CF, COUNT(*), MAX(D2_DOC)
FROM SD2010 WHERE D_E_L_E_T_ = ' '
GROUP BY D2_FILIAL, D2_TES, D2_CF
ORDER BY 4, 3;

-- Q09_cond_pagamento : condições de pagamento
SELECT E4_FILIAL, E4_CODIGO, E4_DESCRI, E4_COND, E4_MSBLQL
FROM SE4010
WHERE D_E_L_E_T_ = ' ';

-- Q10_nf_origem : NF de entrada para os pedidos de devolução (tipo D). Até 5 por
-- fornecedor e produto. D1_QTDEDEV mostra o que já foi devolvido.
SELECT * FROM (
  SELECT D1.D1_FILIAL, D1.D1_DOC, D1.D1_SERIE, D1.D1_ITEM, D1.D1_DTDIGIT,
         D1.D1_FORNECE, D1.D1_LOJA, A2.A2_CGC, D1.D1_COD, D1.D1_QUANT,
         D1.D1_QTDEDEV, D1.D1_VUNIT, D1.D1_TES, D1.D1_CF,
         ROW_NUMBER() OVER (PARTITION BY A2.A2_CGC, D1.D1_COD
                            ORDER BY D1.D1_DTDIGIT DESC) AS N
  FROM SD1010 D1
  JOIN SA2010 A2 ON A2.A2_COD = D1.D1_FORNECE AND A2.A2_LOJA = D1.D1_LOJA
                AND A2.D_E_L_E_T_ = ' '
  WHERE D1.D_E_L_E_T_ = ' '
    AND (<PARES_NF_ORIGEM>)
) X WHERE N <= 5;

-- Q11_tes_inteligente (opcional) : só se o cliente usa TES inteligente
SELECT * FROM SFM010 WHERE D_E_L_E_T_ = ' ';

-- Q12_tes_entrada : TES de entrada. O CFOP do cadastro é o interno (1xxx).
SELECT F4_FILIAL, F4_CODIGO, F4_TEXTO, F4_CF, F4_ICM, F4_IPI, F4_PISCOF, F4_DUPLIC,
       F4_ESTOQUE, F4_PODER3, F4_SITTRIB, F4_MSBLQL
FROM SF4010
WHERE D_E_L_E_T_ = ' ' AND F4_CODIGO < '500'
ORDER BY F4_CODIGO;

-- Q13_nf_saida_origem : NF de saída para devolução de venda e transferência. Até 5 por
-- cliente e produto. D2_QTDEDEV mostra o que já foi devolvido.
SELECT * FROM (
  SELECT D2.D2_FILIAL, D2.D2_DOC, D2.D2_SERIE, D2.D2_ITEM, D2.D2_EMISSAO, D2.D2_CLIENTE,
         D2.D2_LOJA, A1.A1_CGC, D2.D2_COD, D2.D2_QUANT, D2.D2_QTDEDEV, D2.D2_PRCVEN,
         D2.D2_TES, D2.D2_CF,
         ROW_NUMBER() OVER (PARTITION BY A1.A1_CGC, D2.D2_COD ORDER BY D2.D2_EMISSAO DESC) AS N
  FROM SD2010 D2
  JOIN SA1010 A1 ON A1.A1_COD = D2.D2_CLIENTE AND A1.A1_LOJA = D2.D2_LOJA AND A1.D_E_L_E_T_ = ' '
  WHERE D2.D_E_L_E_T_ = ' ' AND (<PARES_NF_SAIDA>)
) X WHERE N <= 5;

-- Q14_entradas_por_produto : últimas entradas do produto, com o fornecedor (inclusive do
-- exterior), a TES e o CFOP. Até 5 por filial e produto.
SELECT * FROM (
  SELECT D1.D1_FILIAL, D1.D1_DOC, D1.D1_SERIE, D1.D1_ITEM, D1.D1_DTDIGIT, D1.D1_FORNECE,
         D1.D1_LOJA, A2.A2_NOME, A2.A2_EST, A2.A2_CGC, D1.D1_COD, D1.D1_QUANT, D1.D1_VUNIT,
         D1.D1_TES, D1.D1_CF,
         ROW_NUMBER() OVER (PARTITION BY D1.D1_FILIAL, D1.D1_COD ORDER BY D1.D1_DTDIGIT DESC) AS N
  FROM SD1010 D1
  JOIN SA2010 A2 ON A2.A2_COD = D1.D1_FORNECE AND A2.A2_LOJA = D1.D1_LOJA AND A2.D_E_L_E_T_ = ' '
  WHERE D1.D_E_L_E_T_ = ' ' AND D1.D1_COD IN (<PRODUTOS>)
) X WHERE N <= 5;

-- Q15_alternativas_produto : produtos liberados de mesmo NCM e origem. Só quando pedirem
-- outro produto.
SELECT * FROM (
  SELECT B1_COD, B1_DESC, B1_POSIPI, B1_ORIGEM, B1_GRTRIB, B1_IPI, B1_TS, B1_MSBLQL,
         ROW_NUMBER() OVER (PARTITION BY B1_POSIPI, B1_ORIGEM ORDER BY B1_COD) AS N
  FROM SB1010
  WHERE D_E_L_E_T_ = ' ' AND B1_MSBLQL <> '1' AND (<PARES_NCM_ORIGEM>)
) X WHERE N <= 5;

-- Q16_regra_ncm : alíquotas da regra por NCM já cadastradas (CIU), para comparar com a aba
-- Regras por NCM da planilha de mapeamento.
SELECT CIU_FILIAL, CIU_TRIB, CIU_NCM, CIU_UFORI, CIU_UFDEST, CIU_ORIGEM, CIU_ALIQTR,
       CIU_VIGINI, CIU_VIGFIM
FROM CIU010
WHERE D_E_L_E_T_ = ' ' AND CIU_TIPO = '4' AND CIU_NCM IN (<NCMS>)
ORDER BY CIU_TRIB, CIU_NCM, CIU_UFORI, CIU_UFDEST;

-- Q17_regras : status, vigência e perfis das regras de cálculo. F2B_STATUS 1 é em teste; 2 ou
-- vazio, aprovada. F2B_ALTERA 1 é versão antiga, que o cálculo não lê.
SELECT F2B_FILIAL, F2B_REGRA, F2B_DESC, F2B_TRIB, F2B_STATUS, F2B_VIGINI, F2B_VIGFIM,
       F2B_PERFOP, F2B_PERFPR, F2B_PEROD, F2B_PERFPA
FROM F2B010
WHERE D_E_L_E_T_ = ' ' AND F2B_ALTERA <> '1'
ORDER BY F2B_TRIB, F2B_PERFOP, F2B_REGRA;

-- Q18_cfop_do_perfil : CFOPs de cada perfil de operação, para ligar a regra (F2B_PERFOP) ao CFOP
-- do cenário.
SELECT F23_FILIAL, F23_CODIGO, F23_CFOP
FROM F23010
WHERE D_E_L_E_T_ = ' '
ORDER BY F23_CODIGO, F23_CFOP;

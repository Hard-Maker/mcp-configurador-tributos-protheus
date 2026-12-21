-- =====================================================================
-- Consultas para exportar do Protheus: registros dos cenários de testes
-- Só leitura. Escritas para SQL Server; ROW_NUMBER também roda em Oracle e PostgreSQL.
--
-- COMO USAR
-- 1. Troque os marcadores <...> pelos valores dos cenários (registros-do-erp.md, seção 1).
-- 2. Troque o sufixo 010 pelo da empresa (SA1010 -> SA1020) e rode uma vez por empresa.
-- 3. Exporte cada resultado para CSV com o nome indicado (Q01_clientes.csv...) numa pasta
--    dentro da pasta de trabalho.
-- =====================================================================

-- Q00_filiais : códigos de empresa e filial (se a tabela não existir, informe à mão:
-- código, nome, CNPJ e UF de cada filial)
SELECT M0_CODIGO, M0_CODFIL, M0_FILIAL, M0_NOMECOM, M0_CGC, M0_ESTENT
FROM SYS_COMPANY
WHERE D_E_L_E_T_ = ' ';

-- Q01_clientes : clientes das NF de referência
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
-- sem NF de referência. Até 5 por UF. Troque 'SP' pela UF da filial.
SELECT * FROM (
  SELECT A1_FILIAL, A1_COD, A1_LOJA, A1_NOME, A1_CGC, A1_EST, A1_MUN,
         A1_PESSOA, A1_TIPO, A1_CONTRIB, A1_INSCR, A1_GRPTRIB, A1_TABELA, A1_COND,
         ROW_NUMBER() OVER (PARTITION BY A1_EST ORDER BY A1_COD) AS N
  FROM SA1010
  WHERE D_E_L_E_T_ = ' '
    AND A1_EST NOT IN ('SP', 'EX')
    AND A1_PESSOA = 'J'
    AND A1_CONTRIB = '1'
    AND A1_INSCR NOT IN (' ', 'ISENTO')
    AND A1_MSBLQL <> '1'
) X WHERE N <= 5;

-- Q04_fornecedores : pedidos tipo D (devolução de compras) e B (utiliza fornecedor)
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

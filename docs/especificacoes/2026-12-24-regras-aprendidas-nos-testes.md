# Especificação: regras aprendidas na parametrização e nos testes do primeiro projeto

Escrita em 24/12/2026. É o roteiro para um agente enriquecer o plugin com o que a equipe perguntou e resolveu ao cadastrar e testar o Configurador de Tributos num projeto com três empresas. Complementa a [especificação 0.4.0](2026-12-24-cenarios-de-teste.md). Nenhum dado de cliente está aqui, e nenhum pode entrar na implementação.

## 0. Como ler

**Fontes usadas:** o chat interno da equipe do projeto (19/10 a 24/12/2026), uma ata de capacitação publicada nele, trechos de resumos de reunião e as observações que os testadores anotaram na planilha de cenários.

**Não usado:** as transcrições das reuniões (acesso bloqueado pelo administrador), as imagens coladas no chat e os anexos. Várias respostas foram dadas por ligação, então há regras que podem estar incompletas.

**Confiança de cada regra:**

| Marca | Significado |
| --- | --- |
| `[confirmado]` | Resolvido e confirmado por teste no projeto. |
| `[informado]` | Solução ou combinado declarado pela equipe, sem teste registrado. |
| `[observado]` | Visto nos resultados de teste; a causa pode não ter sido dita. |
| `[FAQ]`, `[TDN]`, `[código]` | Já está no cofre (`conhecimento/`). |
| `[hipótese]` | Ligação proposta aqui, ainda não verificada. Não vira afirmação no plugin. |

Ao implementar, siga o `CLAUDE.md`: git por subagente Haiku, sem commit nem push sem o OK do Sergio.

## 1. Antes de testar (pré-voo)

O que mais custou retrabalho foi descobrir durante o teste o que dava para conferir antes. A skill de cenários ganha uma etapa de pré-voo, que marca cada cenário como **pronto** ou **bloqueado**, com o motivo.

### R01. Status e vigência das regras

- **Regra:** antes de pedir que o time teste por pedido de venda, conferir se as regras estão aprovadas e vigentes. Regra em teste só calcula no Simulador; o documento cai no cálculo legado, da TES. `[FAQ]` `[código]`: `F2B_STATUS` `1` é em teste; `2` ou vazio, aprovada.
- **Avisar:** a aprovação não tem volta `[FAQ]` e, em produção, passa a valer no faturamento. Regra sem vigência final continua valendo. `[informado]`
- **No projeto:** na véspera dos testes a maioria das regras de saída estava em teste `[informado]`; depois vieram testes com tributo puxado da TES `[observado]`. A relação entre os dois não foi confirmada `[hipótese]`.
- **Implementar:** pergunta "as regras já estão aprovadas?"; consulta Q17; a orientação da planilha diz o que fazer em cada caso (Simulador ou pedido).

### R02. Uma linha por tributo, um CFOP por cadastro

- **Regra:** em cada cenário, cada tributo aparece **uma vez** na Planilha Financeira. Duas linhas do mesmo tributo reprovam o teste, e a observação leva os dois códigos de regra. `[observado]`
- **Cadastro:** um perfil de operação por CFOP. A equipe viu imposto duplicado com perfis que juntavam dois CFOPs (devolução interna e interestadual) e passou a separar `[informado]`. O produto **permite** vários CFOPs num perfil `[TDN]`: é convenção para evitar sobreposição, não limitação.
- **Onde apareceu:** ICMS em transferência entre filiais; PIS e COFINS em remessa em garantia; ICMS e PIS em entrada de transferência. A equipe notou que a maioria era entre regras de CST diferente `[informado]`. Uma vez foi resolvido excluindo uma das regras `[informado]`.
- **Implementar:** o `gerar.py` já cria um perfil por CFOP; falta o pré-voo apontar, pela Q17, regras aprovadas do mesmo tributo no mesmo perfil de operação, e o texto do resultado esperado dizer "uma linha por tributo".

### R03. Todo tributo esperado precisa ter regra

- **Regra:** cenário cujo resultado esperado cita um tributo sem regra cadastrada sai como bloqueado: "falta a regra de X".
- **No projeto:** as importações ficaram reprovadas por falta das regras aduaneiras (ICMS, IPI e PIS aduaneiros), e a fórmula de base "valor aduaneiro (DUIMP)" não foi localizada entre as fórmulas. `[observado]`, em aberto.
- **Implementar:** para CFOP de importação (`3xxx`), listar os tributos aduaneiros como pré-requisito.

### R04. Cadastros que impedem o cálculo ou o pedido

| Situação | Efeito | Confiança |
| --- | --- | --- |
| Cliente sem a indicação de contribuinte (`A1_CONTRIB` vazio) | DIFAL e FCP não aparecem. | `[informado]`: a equipe atribuiu ao cadastro, sem novo teste. |
| Cliente, fornecedor ou produto bloqueado | Não dá para incluir o documento. | `[observado]` |
| Transferência sem a filial de destino cadastrada como cliente (saída) ou fornecedor (entrada) | Não dá para incluir o documento. | `[observado]` |

- **Implementar:** em cenário com DIFAL ou FCP, escolher cliente com `A1_CONTRIB` preenchido e coerente com o cenário; se não houver, o cenário sai bloqueado. Vai para o cenário "Cadastros pré-requisito".

### R05. TES

- **Regra:** o CFOP da TES precisa casar com o perfil de operação `[FAQ]`. Para operação interestadual, use a TES do CFOP `5xxx`: o ERP converte para `6xxx` pela UF do cliente `[confirmado]`.
- **Regra:** a TES sugerida deve ser a **usada de verdade** naquela operação (Q08). Testadores tiveram de informar "a TES correta é outra" em alguns cenários `[observado]`.
- **Implementar:** sem Q08, escrever "TES sugerida, confirmar". TES citada na planilha de mapeamento que não existe no ERP, ou que destaca outros impostos, vira ponto de atenção `[observado]`.

### R06. Cenário executável

- **Regra:** todo cenário diz o tipo do pedido, cliente ou fornecedor, produto, TES e preço. Cenário sem informação para montar o pedido fica sem validação. `[observado]`
- Destinatário fornecedor num pedido de venda: tipo **Devolução** ou **Utiliza fornecedor**. `[informado]`
- Quando a regra é restrita por tipo de operação, o pedido tem de informá-lo: só assim o CFOP e a redução esperados apareceram. `[confirmado]`
- O preço pode não vir sozinho: digitar um valor unitário, que basta para conferir os percentuais. `[observado]`

## 2. Conferência do resultado

### R07. Tributo zerado também aparece

O resultado esperado lista **todos** os tributos, inclusive os de alíquota zero e CST sem débito (41, 53, 99, 08, 49). Linha ausente reprova; cada tributo na sua linha. `[informado]`

### R08. Diagnóstico: do sintoma à conferência

Nova referência da skill (`referencia/diagnostico.md`), usada quando o testador traz um resultado errado.

| Sintoma | Conferir, nesta ordem | Confiança |
| --- | --- | --- |
| Tributo com código do legado (veio da TES) | Status e vigência; os quatro perfis; CFOP da TES | `[FAQ]` |
| Alíquota diferente, vinda da regra por NCM | A linha da regra por NCM (NCM, UFs, origem). Corrigir nela, não fixar na regra de alíquota | `[confirmado]` |
| Alíquota zerada onde se espera a do NCM | Existe linha na `CIU` para NCM, UFs, origem e vigência? | `[código]` `[observado]` |
| DIFAL ou FCP ausente ou zerado | `A1_CONTRIB` do cliente; regra própria de cada tributo; FCP criado antes do DIFAL | `[informado]` `[FAQ]` |
| Duas linhas do mesmo tributo | R02 | `[observado]` |
| CST diferente do esperado | Regra de escrituração do tributo | `[observado]` |
| IBS e CBS ausentes, demais certos | Status e vigência das regras de IBS e CBS (a carga nasce em teste, com vigência de 2026) | `[FAQ]` |
| Preço em branco | Digitar o preço | `[observado]` |

Para saber a origem do cálculo: código e descrição do imposto na Planilha Financeira, ou `D2_IDTRIB` preenchido. `[FAQ]`

## 3. O que o motor e a skill devem apontar antes do cadastro

### R09. O CST que vale é o mais recente

Quando a mesma operação (cliente, produto, CFOP) aparece nos XMLs com CST diferente ao longo do tempo, o cenário usa o **mais recente**; o anterior vira ponto a validar, não um cenário. No projeto, um cenário foi cancelado porque o CST previsto só tinha sido usado num mês e depois a mesma venda saiu com outro. `[informado]`: conclusão de quem analisou os XMLs.

- **Implementar:** em `cenarios.py referencias`, guardar a primeira e a última data de cada grupo e marcar `superado_por`.

### R10. Regra por NCM no ambiente igual à planilha

Comparar a `CIU` cadastrada com a aba Regras por NCM antes de liberar os testes. Uma alíquota errada no cadastro só foi achada no teste. `[confirmado]`

- **Implementar:** consulta Q16 e um comparativo no motor (`cenarios.py conferir-ncm <csv> <planilha> <saida>`): falta, sobra e valor diferente.

### R11. Duas alíquotas para a mesma chave

Mesmo NCM, UF de origem, UF de destino e origem da mercadoria com duas alíquotas (por exemplo, kit e item avulso): a regra por NCM aceita uma só `[informado]`. O motor já abre `CONFLITO_ALIQUOTA_NCM`. **Falta:** os cenários desses NCMs levarem a observação e os produtos de cada lado.

### R12. Pontos fiscais que se repetiram

Conferir quais já geram pendência e criar os que faltarem. `[observado nos mapas; aguardando o Fiscal]`

- CST de saída em nota de entrada.
- PIS/COFINS com CST de crédito e alíquota cumulativa.
- CST 00 com alíquota efetiva menor, sem redução de base.
- Duas alíquotas de COFINS-Importação para o mesmo NCM.
- Destinatário com inscrição estadual marcado como não contribuinte.
- Suspensão citada nas informações complementares, com o ICMS cheio no XML.
- Nota sem o grupo de IBS/CBS.

## 4. Convenções de cadastro e de trabalho

### R13. Cadastro `[informado]`

- Um cadastro por tributo.
- Ordem usada: NCM, perfil de origem/destino, perfil de operação, alíquota, base de cálculo, escrituração.
- Reaproveitar a fórmula de base que já existe, inclusive entre tributos com a mesma fórmula.
- Sem cadastro que represente o perfil de produto pedido (ex.: só um código de enquadramento do IPI), usar "TODOS".
- Tributo que aparece no sistema mas não está na planilha de mapeamento não é cadastrado.
- Empresas do mesmo grupo têm cadastros e testes próprios, mesmo com tabelas compartilhadas.

### R14. Execução dos testes `[informado]`

- Testar só por pedido de venda: não faturar nem transmitir. Excluir os pedidos depois.
- Preencher "Quem?" antes de começar, para dois não testarem o mesmo.
- Evidência: imagem da Planilha Financeira dentro da célula.
- Reprovado e Aguardando Fiscal sempre com o motivo em Observações.
- Guardar o pedido reprovado para o reteste.
- Mostrar à equipe antes de publicar qualquer coisa ao cliente.

### R15. Lote de XMLs `[observado]`

Pedir de saída as notas de compra de fornecedor e os CT-e: sem eles as entradas não são mapeadas. Apontar notas canceladas na pasta. Exportar serviços depende do ambiente estar apto.

### R16. Segredos

Senhas já circularam em chat e documentos do projeto. A skill nunca copia senha, token ou CPF para planilha, especificação ou pasta de trabalho, e avisa quando encontrar.

## 5. Em aberto: não vira regra ainda

Registrar no cofre (`conhecimento/60-projeto/pendencias-de-verificacao.md`, se couber) e revisar quando houver resposta.

| Tema | Situação |
| --- | --- |
| Cadastro recusado com "já existe a regra", sem achar a regra | Sem resposta. |
| Mesma CST com operação diferente pede outro cadastro? | Respondido por ligação, não registrado. |
| Parte dos tributos vinda da TES e IBS/CBS do Configurador | Causa não registrada. Ver R01. |
| IBS e CBS ausentes com os demais certos | Causa não registrada. |
| Escrituração de IPI na entrada; COFINS de entrada | Sem desfecho. |
| Excluir o IPI da base de IBS e CBS | Pedido do cliente, com chamado na TOTVS. |
| Incluir IBS e CBS na base do ICMS e zerar o IPI a partir de 2027 | Pedidos do cliente, em validação. Não afirmar como regra legal. |
| DIFAL | Ponto a confirmar com a contabilidade do cliente. |
| Existe parâmetro que corrige vários cadastros de uma vez? | Sem resposta. |
| O cliente consegue testar e ajustar sozinho? | Pediu capacitação; prever material de apoio. |

## 6. Consultas novas

`[código]` para os nomes de tabela e campo; as duas **não foram executadas**. Confirmar no dicionário do ambiente antes de entregar.

```sql
-- Q16_regra_ncm : alíquotas por NCM cadastradas
SELECT CIU_FILIAL, CIU_TRIB, CIU_NCM, CIU_UFORI, CIU_UFDEST, CIU_ORIGEM, CIU_ALIQTR,
       CIU_VIGINI, CIU_VIGFIM
FROM CIU010
WHERE D_E_L_E_T_ = ' ' AND CIU_TIPO = '4' AND CIU_NCM IN (<NCMS>)
ORDER BY CIU_TRIB, CIU_NCM, CIU_UFORI, CIU_UFDEST;

-- Q17_regras : status, vigência e perfis das regras vigentes
SELECT F2B_FILIAL, F2B_REGRA, F2B_DESC, F2B_TRIB, F2B_STATUS, F2B_VIGINI, F2B_VIGFIM,
       F2B_PERFOP, F2B_PERFPR, F2B_PEROD, F2B_PERFPA
FROM F2B010
WHERE D_E_L_E_T_ = ' ' AND F2B_ALTERA = '2'
ORDER BY F2B_TRIB, F2B_PERFOP, F2B_REGRA;
```

`F2B_ALTERA = '2'` é a versão vigente; a vazia também existe e aparece na árvore do Configurador, mas não na lista do simulador `[código]`. Se a consulta vier incompleta, incluir as vazias.

## 7. Onde mudar

| Arquivo | Regras |
| --- | --- |
| `skills/cenarios-de-teste/SKILL.md` | R01, R06, R07, R14, R16; etapa de pré-voo |
| `skills/cenarios-de-teste/referencia/montar.md` | R02, R03, R06, R07, R09, R11 |
| `skills/cenarios-de-teste/referencia/registros-do-erp.md` | R04, R05 |
| `skills/cenarios-de-teste/referencia/diagnostico.md` (novo) | R08 |
| `skills/cenarios-de-teste/referencia/consultas-erp.sql` | Q16, Q17 |
| `motor/cenarios.py` e testes | R09, R10; campo `bloqueio` no cenário |
| `motor/dados/perguntas.json`, `motor/gerar.py` | R12 |
| `skills/mapeamento/` e `conhecimento/50-metodo/` | R13, R15 |

Sugestão de ordem: R01, R02, R04 e R08 primeiro (são de texto e de consulta, e evitam o retrabalho maior); depois R09 e R10, que pedem código. Versão `0.5.0`, ou dentro da `0.4.0` se as duas forem implementadas juntas.

## 8. Critérios de aceite

- [ ] O pré-voo marca como bloqueado um cenário com regra em teste, tributo sem regra, cliente sem contribuinte em DIFAL ou cadastro bloqueado.
- [ ] O resultado esperado diz "uma linha por tributo" e lista os zerados.
- [ ] `referencias` marca o CST superado, com teste.
- [ ] `conferir-ncm` acha falta, sobra e alíquota diferente em dados fictícios.
- [ ] `diagnostico.md` cobre os sintomas de R08 e cada linha leva a marca de confiança.
- [ ] Nada em aberto (seção 5) aparece como regra.
- [ ] Nenhum dado de cliente, nome de pessoa ou credencial no repositório.

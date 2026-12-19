# Lote fictício de XMLs para experimentar o motor e a skill. Rodar na raiz do repositório:
#
#   python3 -I motor/testes/lote_ficticio.py <destino.zip> [--so-uma-filial]
#
# Grava um ZIP com NF-e e NFC-e inventadas aqui mesmo, com CNPJs e chaves fictícios (os mesmos de
# test_extrair.py). Nenhum dado de cliente. A filial do lote é FILIAL (CNPJ 11.111.111/0001-91, SP).
#
# O ZIP completo traz o que a skill precisa mostrar no escopo:
#   - 4 NF-e de saída da filial (ICMS, IPI, PIS, COFINS e IBS/CBS; CFOP 5102, 6102 e 6108);
#   - 1 NFC-e de saída;
#   - 1 nota de compra, emitida por um fornecedor (terceiro);
#   - 1 nota própria de OUTRO CNPJ (outra filial), em que a filial não é emitente nem destinatária.
# O filtrar.py tira a nota de outro CNPJ antes da extração, e o lote completo chega à planilha. Sem o filtro,
# o gerar.py sai com código 4 por causa dela; com --so-uma-filial a nota já fica de fora do ZIP.

import os
import sys

TESTES = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, TESTES)  # com python -I a pasta do script não entra sozinha

import test_extrair as base  # noqa: E402

OUTRA_FILIAL = "44444444000191"

ICMS_12 = base.ICMS00.replace("18.00", "12.00")
# Intraestadual não leva DIFAL: o bloco ICMSUFDest só entra na venda para outra UF.
SEM_DIFAL = base.OUTROS_TRIBUTOS.replace(
    base.OUTROS_TRIBUTOS[base.OUTROS_TRIBUTOS.index("<ICMSUFDest>"):
                         base.OUTROS_TRIBUTOS.index("</ICMSUFDest>") + len("</ICMSUFDest>")], "")


def entradas(so_uma_filial=False):
    """Entradas do ZIP, na forma que base.montar_zip espera: lista de (nome, bytes)."""
    lista = [
        ("lote/saidas/venda-sp-5102.xml",
         base.nfe(2, base.FILIAL, base.CLIENTE, uf_dest="SP",
                  dets=[base.det(1, "5102", outros=SEM_DIFAL),
                        base.det(2, "5102", outros=SEM_DIFAL, qcom="0003.0000")])),
        ("lote/saidas/venda-ba-6108.xml",
         base.nfe(3, base.FILIAL, base.CLIENTE, uf_dest="BA", extra=base.COBRANCA,
                  dets=[base.det(1, "6108", outros=base.OUTROS_TRIBUTOS)])),
        ("lote/saidas/venda-rj-6102.xml",
         base.nfe(4, base.FILIAL, base.CLIENTE, uf_dest="RJ",
                  dets=[base.det(1, "6102", icms=ICMS_12, outros=SEM_DIFAL)])),
        ("lote/saidas/venda-sp-5102-b.xml",
         base.nfe(5, base.FILIAL, base.CLIENTE, uf_dest="SP",
                  dets=[base.det(1, "5102", outros=SEM_DIFAL)])),
        ("lote/saidas/cupom-nfce.xml",
         base.nfe(6, base.FILIAL, None, mod="65", dets=[base.det(1, "5102")])),
        ("lote/compras/compra-fornecedor.xml",
         base.nfe(1, base.TERCEIRO, base.FILIAL, uf_emit="MG", crt="1",
                  dets=[base.det(1, "6102", icms=base.ICMSSN102)])),
    ]
    if not so_uma_filial:
        lista.append(("lote/saidas/outra-filial.xml",
                      base.nfe(7, OUTRA_FILIAL, base.CLIENTE, uf_dest="SP",
                               dets=[base.det(1, "5102", outros=SEM_DIFAL)])))
    return lista


def gravar(destino, so_uma_filial=False):
    pasta = os.path.dirname(os.path.abspath(destino))
    os.makedirs(pasta, exist_ok=True)
    base.montar_zip(destino, entradas(so_uma_filial))


def main(argumentos):
    so_uma_filial = "--so-uma-filial" in argumentos
    posicionais = [a for a in argumentos if not a.startswith("--")]
    desconhecidas = [a for a in argumentos if a.startswith("--") and a != "--so-uma-filial"]
    if len(posicionais) != 1 or desconhecidas:
        print("uso: python3 -I motor/testes/lote_ficticio.py <destino.zip> [--so-uma-filial]", file=sys.stderr)
        return 2
    destino = posicionais[0]
    if os.path.exists(destino):
        print(f"já existe: {destino}. Apague ou escolha outro nome.", file=sys.stderr)
        return 2
    gravar(destino, so_uma_filial)
    print(f"gravado: {destino}")
    print(f"filial: {base.FILIAL}; notas: {len(entradas(so_uma_filial))}"
          + ("" if so_uma_filial else f"; inclui uma nota própria do CNPJ {OUTRA_FILIAL}"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

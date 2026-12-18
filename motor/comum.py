"""Funções compartilhadas pelas conferências do motor (conferir, retrospectiva e mapa).

Só biblioteca padrão. Nenhum dado de cliente neste arquivo.
"""

import json
import os
import re
import unicodedata
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

CENTAVO = Decimal("0.01")


# ---------------------------------------------------------------- números

def dec(valor):
    """Converte texto ou número em Decimal. Devolve None quando não há valor."""
    if valor is None or isinstance(valor, bool):
        return None
    if isinstance(valor, Decimal):
        return valor
    if isinstance(valor, int):
        return Decimal(valor)
    if isinstance(valor, float):
        return Decimal(str(round(valor, 10)))
    texto = str(valor).strip()
    if not texto:
        return None
    try:
        return Decimal(texto)
    except InvalidOperation:
        return None


def arredondar(valor, casas=CENTAVO):
    """Arredondamento decimal, meio para cima."""
    return valor.quantize(casas, rounding=ROUND_HALF_UP)


def num(valor):
    """Texto canônico de um número: '18.0000' e 18 viram '18'. None continua None."""
    d = dec(valor)
    if d is None:
        return None
    if d == d.to_integral_value():
        return str(d.quantize(Decimal(1)))
    return format(d.normalize(), "f")


# ------------------------------------------------------------------ texto

def sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def chave_texto(texto):
    """Maiúsculas, sem acento e com espaços simples: base para comparar textos livres."""
    return re.sub(r"\s+", " ", sem_acento(str(texto or "")).upper()).strip()


def cabecalho_canonico(texto):
    """Nome de coluna comparável: sem asterisco, sem acento, maiúsculas."""
    return chave_texto(str(texto or "").replace("*", " "))


def sentido_canonico(texto):
    t = chave_texto(texto)
    if t.startswith("ENT"):
        return "ENTRADA"
    if t.startswith("SAI"):
        return "SAIDA"
    return t


# --------------------------------------------------------------- arquivos

def ler_json(caminho):
    with open(caminho, encoding="utf-8") as arq:
        return json.load(arq)


def ler_itens(pasta_execucao):
    """Gera os itens de itens.jsonl, na ordem do lote."""
    with open(os.path.join(pasta_execucao, "itens.jsonl"), encoding="utf-8") as arq:
        for linha in arq:
            if linha.strip():
                yield json.loads(linha)


def gravar_json(caminho, objeto):
    os.makedirs(os.path.dirname(caminho) or ".", exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="\n") as arq:
        json.dump(objeto, arq, ensure_ascii=False, sort_keys=True, indent=1)
        arq.write("\n")


def gravar_jsonl(caminho, linhas):
    os.makedirs(os.path.dirname(caminho) or ".", exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="\n") as arq:
        for linha in linhas:
            arq.write(json.dumps(linha, ensure_ascii=False, sort_keys=True))
            arq.write("\n")


# --------------------------------------------------------------- planilha

class Registro:
    """Uma linha lida por planilha.py, acessível pelo nome canônico da coluna."""

    def __init__(self, bruto):
        self.linha = bruto["linha"]
        self.vazia = bool(bruto.get("vazia"))
        self.por_letra = bruto.get("colunas", {})
        self.por_nome = {}
        for letra in sorted(self.por_letra, key=lambda x: (len(x), x)):
            celula = self.por_letra[letra]
            nome = cabecalho_canonico(celula.get("cabecalho"))
            if nome:
                self.por_nome.setdefault(nome, []).append((letra, celula))

    def _achar(self, nome, ocorrencia=0):
        """Coluna pelo nome. Há nomes repetidos na Jornada: ocorrencia -1 pega a última (a dos perfis)."""
        achadas = self.por_nome.get(cabecalho_canonico(nome))
        if not achadas:
            return (None, {})
        try:
            return achadas[ocorrencia]
        except IndexError:
            return (None, {})

    def celula(self, nome, ocorrencia=0):
        return self._achar(nome, ocorrencia)[1]

    def letra(self, nome, ocorrencia=0):
        return self._achar(nome, ocorrencia)[0]

    def valor(self, nome, ocorrencia=0):
        return self.celula(nome, ocorrencia).get("valor")

    def texto(self, nome, ocorrencia=0):
        """Texto da célula. Número sai como está no arquivo (preserva 1102, 0, 18)."""
        celula = self.celula(nome, ocorrencia)
        valor = celula.get("valor")
        if valor is None:
            return ""
        if celula.get("tipo") == "numero" and celula.get("bruto") is not None:
            return str(celula["bruto"]).strip()
        return str(valor).strip()

    def numero(self, nome, ocorrencia=0):
        """Decimal da célula; célula com formato de percentual é devolvida em pontos percentuais."""
        celula = self.celula(nome, ocorrencia)
        if celula.get("tipo") != "numero":
            return None
        d = dec(celula.get("bruto")) if celula.get("bruto") is not None else dec(celula.get("valor"))
        if d is not None and "%" in str(celula.get("formato") or ""):
            d = d * 100
        return d

    def colunas_com(self, termo):
        """Letras das colunas cujo texto contém o termo (comparação sem acento e sem caixa)."""
        alvo = chave_texto(termo)
        achadas = []
        for letra, celula in self.por_letra.items():
            valor = celula.get("valor")
            if isinstance(valor, str) and alvo in chave_texto(valor):
                achadas.append(letra)
        return sorted(achadas, key=lambda x: (len(x), x))


def ler_registros(pasta_planilha, arquivo):
    """Registros preenchidos de jornada.json ou regras_ncm.json."""
    dados = ler_json(os.path.join(pasta_planilha, arquivo))
    return [r for r in (Registro(b) for b in dados.get("registros", [])) if not r.vazia]


# ------------------------------------------------------------------ itens

def referencia(item):
    return item.get("ref")


def tributo(item, nome):
    return item.get(nome) or {}


def situacao_aliquota(item, grupo="ICMS", tag="pICMS"):
    """'positivo', 'zero' ou 'ausente', conforme a presença e o valor da tag."""
    bruto = tributo(item, grupo).get(tag)
    if bruto is None:
        return "ausente"
    d = dec(bruto)
    if d is None:
        return "invalido"
    return "positivo" if d > 0 else "zero"

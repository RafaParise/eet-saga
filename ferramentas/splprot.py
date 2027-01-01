"""splprot.py - a linha da SPLPROT pelo NOME: o numero dela muda a cada montagem (01/01/2027: UV_INCHADA e a 225 na leva 21 e a 224 na montagem do zero)"""
import re


def linhas(l):
    """{nome sem o numero da frente: numero da linha}"""
    t = (l.ler("splprot", "2da") or b"").decode("latin-1")
    return {m[2].upper(): int(m[1]) for x in t.splitlines()[3:] if (m := re.match(r"(\d+)_(\S+)", x))}


def linha(l, nome):
    """o numero da linha; -1 = este jogo nao a tem (nenhum efeito aponta para -1)"""
    return linhas(l).get(nome.upper(), -1)

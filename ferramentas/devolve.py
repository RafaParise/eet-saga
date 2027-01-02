"""devolve.py: a prova que mexe num arquivo do jogo devolve o conteudo E a data. A impressao digital da copia conta a data: arquivo igual com data nova fazia a copia parecer mudada, e as leituras rodavam de novo (02/01/2027).

    original = lembra(menu)      # bytes como os outros, que lembram a data
    ...
    devolve(menu, original)    # None = o arquivo nao existia: some
"""
import os


class Levado(bytes):
    datas = None


def lembra(p):
    """o conteudo de p, com a data junto; None se p nao existe"""
    if not p.exists():
        return None
    s, b = p.stat(), Levado(p.read_bytes())
    b.datas = s.st_atime_ns, s.st_mtime_ns
    return b


def devolve(p, b):
    if b is None:
        p.unlink(missing_ok=True)
        return
    p.write_bytes(b)
    os.utime(p, ns=b.datas)

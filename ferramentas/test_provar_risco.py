"""python3 -m pytest -q test_provar_risco.py"""
import struct

import provar_risco as r


def magia(*efs):
    """SPL minima: uma habilidade e os efeitos (op, p1, p2, recurso)"""
    b = bytearray(0x72 + 40)
    struct.pack_into("<IH", b, 0x64, 0x72, 1)
    struct.pack_into("<I", b, 0x6A, 0x72 + 40)
    b[0x72 + 0xC] = 4
    struct.pack_into("<HH", b, 0x72 + 0x1E, len(efs), 0)
    for op, p1, p2, rec in efs:
        e = bytearray(48)
        struct.pack_into("<H", e, 0, op)
        struct.pack_into("<iI", e, 4, p1, p2)
        e[0x12], e[0x14:0x1C] = 100, rec.encode().ljust(8, b"\0")
        b += e
    return bytes(b)


class X:
    """o jogo de mentira: so as magias dadas"""
    def __init__(self, m):
        self.m, self.k = m, self

    def tem(self, n, t):
        return t == r.a.SPL and n in self.m

    def pega(self, n, t):
        return self.m[n]

    def do_jogador(self):
        return {n for n in self.m if not n.endswith("B")}


def test_so_de_vitima_morta_fica_fora_com_qualquer_nome_de_arquivo():
    x = X({"UVW628": magia((12, 0, 0, ""), (326, 3, 103, "TRAZB")), "TRAZB": magia((67, 0, 0, "CAVEIRA"))})
    casos, fora = r.casos(x)
    assert casos == {} and "vitima morrer" in fora["UVW628"]


def test_outra_condicao_ou_criatura_direta_continua_na_prova():
    x = X({"UVA": magia((326, 1, 103, "TRAZB")), "UVC": magia((67, 0, 0, "LOBO"), (326, 3, 103, "TRAZB")), "TRAZB": magia((67, 0, 0, "CAVEIRA"))})
    casos, fora = r.casos(x)
    assert sorted(sum(casos.values(), [])) == ["UVA", "UVC"] and not fora

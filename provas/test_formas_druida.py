#!/usr/bin/env python3
"""Teste do formas_druida.py: sem jogo, com leitor falso."""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import formas_druida as f  # noqa: E402


class Falso:
    """como o Leitor de verdade: a override so aparece em minusculas"""
    def __init__(self, d):
        self.d = d

    def ler(self, n, ext):
        return self.d.get((n, ext), b"velho" if n != n.lower() else b"")


TAB = b"2DA V1.0\n****\n 1 2 3\nABILITY1 GA_NOVA **** GA_nova\nABILITY2 **** AP_OUTRA ****\n"
FORCA = {("strmod", "2da"): b"2DA V1.0\n0\n TO_HIT DAMAGE\n18 1 2 20\n19 3 7 50\n", ("strmodex", "2da"): b"2DA V1.0\n0\n TO_HIT DAMAGE\n76 1 2 15\n"}


def linha(ataques=3, forca=19, ex=0, efeitos=(), veste=(), res=None):
    return {"ficha": {"ataques": ataques, "forca": forca, "forca18": ex, "resistencias": res or {}}, "arma": {"golpes": [{"dado": (1, 8, 1), "acerto": 1, "soma_forca": True, "efeitos": list(efeitos)}], "veste": list(veste)}}


def ef(op, p1=0, p2=0, o="x", chance=100, seg=0, teste=0, aj=0, rec=""):
    return {"op": op, "o_que": o, "p1": p1, "p2": p2, "segundos": seg, "recurso": rec, "chance": chance, "teste": teste, "ajuste": aj}


class T(unittest.TestCase):
    def test_ataques(self):
        self.assertEqual([f.ataques(b) for b in (1, 5, 6, 7, 10)], [1, 5, .5, 1.5, 4.5])

    def test_tabela_da_override_mesmo_pedida_em_maiusculas(self):
        self.assertEqual(f.poderes(Falso({("clabdr04", "2da"): TAB}), "CLABDR04"), {"nova": [1, 3]})

    def test_forca(self):
        l = Falso(FORCA)
        self.assertEqual((f.forca(l, 19, 0), f.forca(l, 18, 76), f.forca(l, 18, 0)), ((3, 7), (2, 4), (1, 2)))
        with self.assertRaises(LookupError):
            f.forca(l, 25, 0)

    def test_conta_soma_forca_e_fogo(self):
        x = f.conta(Falso(FORCA), linha(efeitos=[ef(12, p2=8 << 16, o="dano 2d4")]))
        self.assertEqual((x["golpe"], x["acerto_forca"], x["medio"], x["por_rodada"]), ("1d8+8", 4, 17.5, 52.5))

    def test_resistencia_soma_ou_fixa(self):
        x = f.conta(Falso(FORCA), linha(res={"fogo": 50}, veste=[ef(30, 25), ef(28, 100, 1), ef(98, 2, 3, "regeneração")]))
        self.assertEqual(x["resistencias"], {"fogo": 75, "frio": 100})
        self.assertEqual([e["op"] for e in x["outros"]], [98])

    def test_textos(self):
        self.assertEqual(f.mostra(ef(25, 5, 2, "veneno", seg=20, teste=4, aj=-4)), "veneno 5 por segundo, 20 s, teste 0x4 com -4")
        self.assertEqual(f.mostra(ef(98, 2, 3, "regeneração")), "regeneração 1 a cada 2 s")
        self.assertEqual(f.resumo([ef(101, p2=16), ef(101, p2=5), ef(101, p2=999)]), "imune a: aceleração, efeito 999, encanto")
        self.assertEqual(f.resumo([]), "nada")

    def test_ficha_e_arma_que_faltam(self):
        for q in (f.ficha, f.arma, f.efeitos_da_magia):
            with self.assertRaises(LookupError):
                q(Falso({}), "nada")

    def test_ficha_le_ca_e_arma_na_mao(self):
        d = bytearray(0x400)
        d[:8] = b"CRE V1.0"
        struct.pack_into("<h", d, 0x48, -6)
        struct.pack_into("<4h", d, 0x4A, 0, -4, 0, 0)
        d[0x53], d[0x238] = 7, 19
        struct.pack_into("<b", d, 0x59, -25)
        struct.pack_into("<I", d, 0x2B8, 0x330)
        struct.pack_into("<II", d, 0x2BC, 0x300, 2)
        d[0x300:0x306], d[0x314:0x319] = b"ANEL01", b"GARRA"
        struct.pack_into("<40h", d, 0x330, *[-1] * 40)
        struct.pack_into("<h", d, 0x330 + 8, 0)
        struct.pack_into("<h", d, 0x330 + 18, 1)
        l = Falso({("lobo", "cre"): bytes(d)})
        l.txt = lambda i: "Lobo"
        x = f.ficha(l, "lobo")
        self.assertEqual((x["ca"], x["ca_contra"], x["ataques"], x["resistencias"], x["arma"], x["vestidos"]), (-6, {"projétil": -4}, 1.5, {"fogo": -25}, "garra", ["anel01"]))


if __name__ == "__main__":
    unittest.main()

import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as c  # noqa: E402
import editar_personagem as E  # noqa: E402


def ficha():
    f = bytearray(0x2D4)
    f[:8], f[0x33], f[0x238:0x23F] = b"CRE V1.0", 1, bytes([10, 0, 10, 10, 10, 10, 10])
    vagas = len(f)
    f += struct.pack("<h", -1) * 38 + bytes(4)
    struct.pack_into("<I", f, 0x2B8, vagas)
    sabe = len(f)
    f += struct.pack("<8sHH", b"SPWI112", 0, 1)
    struct.pack_into("<II", f, 0x2A0, sabe, 1)
    for p in (0x2B0, 0x2BC, 0x2C4):
        struct.pack_into("<II", f, p, len(f), 0)
    return bytes(f)


def gam(nome=b"Lia"):
    g = bytearray(0x100)
    f = ficha()
    struct.pack_into("<II", g, 0x20, len(g), 1)
    r = bytearray(352)
    struct.pack_into("<II", r, 4, len(g) + 352, len(f))
    r[0xC0:0xC0 + len(nome)] = nome
    return bytes(g + r + f)


class Testes(unittest.TestCase):
    def ler(self, g):
        _, _, co, ct = E.pessoas(g)[0]
        return c.ler_cre(g[co:co + ct]), g[co:co + ct]

    def test_so_muda_o_pedido(self):
        g = E.aplicar(gam(), "lia", ouro=77, atributos=[("forca", 18)], xp=5000, aprende=["spwi304"], itens=[("potn08", 5)])
        (a, _), (d, f) = self.ler(gam()), self.ler(g)
        self.assertEqual(struct.unpack_from("<I", g, 0x18)[0], 77)
        self.assertEqual((d["xp"], d["atributos"][0]), (5000, 18))
        self.assertEqual(dict(d["sabe"] - a["sabe"]), {"SPWI304": 1})
        self.assertEqual(len(c.diferencas(a, d)), 2)
        vagas, = struct.unpack_from("<I", f, 0x2B8)
        self.assertEqual(struct.unpack_from("<h", f, vagas + 2 * 21)[0], 0)
        self.assertEqual(E.linhas(f, 0x2BC, 20)[0][:6], b"POTN08")

    def test_repetir_nao_duplica_magia_e_esquecer_tira(self):
        g = E.aplicar(E.aplicar(gam(), "Lia", aprende=["SPWI304"]), "Lia", aprende=["SPWI304"], esquece=["SPWI112"])
        self.assertEqual(dict(self.ler(g)[0]["sabe"]), {"SPWI304": 1})

    def test_recusa(self):
        for kw in ({"atributos": [("forca", 40)]}, {"atributos": [("nivel", 9)]}, {"aprende": ["SPCL101"]}, {"esquece": ["SPWI999"]},
                   {"itens": [("potn08", 1)] * 17}, {"vida": 0}):
            with self.assertRaises(ValueError):
                E.aplicar(gam(), "Lia", **kw)
        with self.assertRaises(ValueError):
            E.aplicar(gam(), "Outra", xp=1)


if __name__ == "__main__":
    unittest.main()

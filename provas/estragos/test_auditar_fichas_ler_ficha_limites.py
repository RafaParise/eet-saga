import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_fichas as af  # noqa: E402


def itm(cat, nao=0, icone="i", ataque=1, desenho="H1"):
    d = bytearray(0x72 + 0x38)
    d[:8] = b"ITM V1  "
    struct.pack_into("<HI", d, 0x1C, cat, nao)
    d[0x22:0x24] = desenho.encode()
    d[0x3A:0x3A + len(icone)] = icone.encode()
    struct.pack_into("<IH", d, 0x64, 0x72, 1)
    d[0x72] = ataque
    return af.ler_item(bytes(d))


def bruto(classe, pos=None, magias=0, raca=1, tend=0x11, nivel=5, anim=0x6100):
    pos = pos or {}
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    struct.pack_into("<I", d, 0x28, anim)
    d[0x234], d[0x272], d[0x273], d[0x27B] = nivel, raca, classe, tend
    struct.pack_into("<I", d, 0x2A4, magias)
    nomes = list(pos.values())
    struct.pack_into("<3I", d, 0x2B8, 0x2D4, 0x2D4 + 80, len(nomes))
    slots = [-1] * 40
    for k, p in enumerate(pos):
        slots[af.POSICOES.index(p)] = k
    d += struct.pack("<40h", *slots)
    for n in nomes:
        d += n.encode().ljust(8, b"\0") + bytes(12)
    return bytes(d)


def cre(*a, **k):
    return af.ler_ficha(bruto(*a, **k))


ITENS = {"espada": itm(0x14, 1 << 18), "elmo": itm(0x07), "arco": itm(0x0F, ataque=4), "arcomag": itm(0x0F, ataque=2), "flecha": itm(0x05),
         "garra": itm(0x14, 0xFFFFFFFF, icone=""), "santo": itm(0x14, 1 << 1), "anao": itm(0x07, 1 << 27)}


class TesteNivelEstragado1(unittest.TestCase):
    """Prova que o slice max(d[0x234:568]) estraga o nivel: byte 0x237 > nivel muda o max."""
    def test_nivel_usa_slice_correto(self):
        # nivel 5 em 0x234-0x236, mas byte 0x237 = 10
        d = bytearray(bruto(1, magias=1))
        d[0x237] = 10
        f = af.ler_ficha(bytes(d))
        self.assertEqual(f["nivel"], 5)


class TesteNiveisEstragado2(unittest.TestCase):
    """Prova que o slice list(d[565:0x237]) estraga o niveis."""
    def test_niveis_lista_correta(self):
        f = cre(1, magias=1)
        self.assertEqual(f["niveis"], [5, 0, 0])


class TesteMagiasEstragado3(unittest.TestCase):
    """Prova que a subtracao de magias estraga o resultado."""
    def test_magias_soma_correta(self):
        d = bytearray(bruto(1, magias=1))
        struct.pack_into("<I", d, 0x2B4, 1)
        f = af.ler_ficha(bytes(d))
        self.assertEqual(f["magias"], 2)


if __name__ == "__main__":
    unittest.main()

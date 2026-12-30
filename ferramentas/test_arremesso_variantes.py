import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arremesso_variantes as av  # noqa: E402


def itm(cat, enc, ataque, efeitos=(), vestido=()):
    """ITM com um ataque; efeitos = [(op, p1, p2)] do ataque; vestido = idem, enquanto equipado"""
    d = bytearray(0x72 + 0x38)
    d[:8] = b"ITM V1  "
    struct.pack_into("<H", d, 0x1C, cat)
    struct.pack_into("<IIHIHH", d, 0x60, enc, 0x72, 1, 0x72 + 0x38, 0, len(vestido))
    d[0x72] = ataque
    struct.pack_into("<HH", d, 0x72 + 0x1E, len(efeitos), len(vestido))
    for op, p1, p2 in (*vestido, *efeitos):
        e = bytearray(48)
        struct.pack_into("<H2xiI", e, 0, op, p1, p2)
        d += e
    return bytes(d)


class T(unittest.TestCase):
    def test_variante(self):
        self.assertEqual(av.variante(itm(0x19, 2, 2, [(12, 0, 8 << 16)])), ("machado", 2, ("fogo",)))
        self.assertEqual(av.variante(itm(0x0E, 0, 2)), ("bala", 0, ()))
        self.assertIsNone(av.variante(itm(0x19, 2, 1)))  # machado que so bate de perto
        self.assertIsNone(av.variante(itm(0x14, 1, 2)))  # espada

    def test_jogo_da_area(self):
        for a, j in (("bg0100", "BG1"), ("bd0120", "Dragonspear"), ("ar0406", "BG2"), ("ar5000", "Trono de Bhaal"), ("id1001", "Icewind Dale 1"),
                     ("iw5004", "Icewind Dale 2"), ("oh8100", "Black Pits 2"), ("oh9310", "Black Pits 2"), ("oh2000", "BG1"), ("oh6460", "BG2"), ("bp0001", "Black Pits 1"), ("zz", None)):
            self.assertEqual(av.jogo_da_area(a), j)

    def test_exige(self):
        d = bytearray(0x2D4 + 48)
        struct.pack_into("<II", d, 0x2C4, 0x2D4, 1)
        struct.pack_into("<I", d, 0x2B8, len(d))  # sem lugares de item
        struct.pack_into("<H2xiI", d, 0x2D4, 120, 2, 0)  # imune ate +2
        self.assertEqual(av.exige(None, bytes(d), None), 3)
        struct.pack_into("<H2xiI", d, 0x2D4, 120, 0, 2)  # imune a arma sem magia
        self.assertEqual(av.exige(None, bytes(d), None), 1)

    def test_falta(self):
        itens = {"a": ("machado", 0, ()), "b": ("machado", 1, ()), "c": ("machado", 1, ("fogo",))}
        f = av.falta(itens, {"BG1": {"a": {"l": False}, "b": {"l": True}, "c": {"l": True}}})
        self.assertIn(("BG1", "machado", "comum"), f)  # acaba
        self.assertNotIn(("BG1", "machado", "+1"), f)
        self.assertNotIn(("BG1", "machado", "+1 fogo"), f)
        self.assertIn(("BG1", "machado", "+1 frio"), f)
        self.assertNotIn(("BG1", "machado", "+2"), f)  # a tabela para no +1

    def test_falta_estoque_que_acaba(self):
        itens = {"a": ("adaga", 4, ())}
        self.assertNotIn(("BG2", "adaga", "+4"), av.falta(itens, {"BG2": {"a": {"l": False}}}))
        self.assertIn(("BG2", "adaga", "+4"), av.falta(itens, {}))

    def test_nao_fere(self):
        itens = {"a": ("adaga", 2, ())}
        r = [x for x in av.nao_fere(itens, {"BG1": {"a": {"l": True}}}, {"BG1": {2: {"x"}, 3: {"y"}, 99: {"z"}}}) if x[1] == "adaga"]
        self.assertEqual(r, [("BG1", "adaga", 3), ("BG1", "adaga", 99)])


if __name__ == "__main__":
    unittest.main()

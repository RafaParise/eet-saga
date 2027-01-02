import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nomes_nos_saves as m


def sav(*arqs):
    out = b"SAV V1.0"
    for n, d in arqs:
        z = zlib.compress(d)
        out += struct.pack("<I", len(n) + 1) + n.encode() + b"\0" + struct.pack("<II", len(d), len(z)) + z
    return out


class TestNomesNosSavesMutantes(unittest.TestCase):
    def test_estrago_linha86_get_um_mais_um(self):
        # conta.get(n, 1) + 1: um nome visto uma vez vira 2 em vez de 1
        with tempfile.TemporaryDirectory() as td:
            raiz = Path(td)
            s = raiz / "jogo/save/000000001-Prova"
            s.mkdir(parents=True)
            (s / "BALDUR.gam").write_bytes(b"x")
            (s / "BALDUR.SAV").write_bytes(sav(("ar0602.are", b"\0\0FEITI\0\0\0\0\0")))
            conta, _, _ = m.ler([raiz])
            self.assertEqual(conta["feiti"], 1)

    def test_estrago_linha86_get_zero_menos_um(self):
        # conta.get(n, 0) - 1: um nome visto uma vez vira -1 em vez de 1
        with tempfile.TemporaryDirectory() as td:
            raiz = Path(td)
            s = raiz / "jogo/save/000000002-Prova"
            s.mkdir(parents=True)
            (s / "BALDUR.gam").write_bytes(b"x")
            (s / "BALDUR.SAV").write_bytes(sav(("ar0602.are", b"\0\0ITEM\0\0\0\0\0")))
            conta, _, _ = m.ler([raiz])
            self.assertEqual(conta["item"], 1)


if __name__ == "__main__":
    unittest.main()

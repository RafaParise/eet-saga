import unittest
import tempfile
import struct
import zlib
from pathlib import Path
import nomes_nos_saves as m


class TestNomesNosSaves(unittest.TestCase):
    def test_nome_tot_nao_entra_no_resultado(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            s = root / "jogo" / "save" / "x"
            s.mkdir(parents=True)
            (s / "baldur.gam").write_bytes(b"1")
            z = zlib.compress(b"xyztot\0")
            data = b"SAV V1.0"
            data += struct.pack("<I", 5) + b".tot" + b"\0" + struct.pack("<II", 8, len(z)) + z
            (s / "baldur.sav").write_bytes(data)
            nomes = m.do_save(str(s))
            self.assertNotIn("xyztot", nomes)

    def test_tamanho_dados_passa_do_fim(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            s = root / "jogo" / "save" / "x"
            s.mkdir(parents=True)
            (s / "baldur.gam").write_bytes(b"1")
            data = b"SAV V1.0"
            data += struct.pack("<I", 5) + b"abcd" + b"\0" + struct.pack("<II", 0, 1000)
            (s / "baldur.sav").write_bytes(data)
            with self.assertRaises(ValueError):
                m.do_save(str(s))


if __name__ == "__main__":
    unittest.main()

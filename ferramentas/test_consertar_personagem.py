import contextlib
import io
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as C  # noqa: E402
import consertar_personagem as K  # noqa: E402
from test_comparar_personagem import gam  # noqa: E402


def cre(grupos, vida=79, nivel=8):
    """ficha com um grupo de memorizacao por lista e um rabo que nao pode mudar"""
    b = bytearray(0x2D4)
    b[:8], b[0x33], b[0x234] = b"CRE V1.0", 1, nivel
    struct.pack_into("<HH", b, 0x24, vida - 5, vida)
    todos = [m for g in grupos for m in g]
    struct.pack_into("<IIII", b, 0x2A8, 0x2D4, len(grupos), 0x2D4 + 16 * len(grupos), len(todos))
    pos = 0
    for g in grupos:
        b += struct.pack("<HHHHII", 0, 9, 9, 2, pos, len(g))
        pos += len(g)
    return bytes(b) + b"".join(m.encode().ljust(8, b"\0") + struct.pack("<I", 1) for m in todos) + b"RABO"


BOM = [["SPWI112"], ["SPCL321", "SPIN101", "SPCL321"], ["SPPR101"]]
RUIM = [["SPWI112"], ["SPCL321", "SPIN101", "SPCL321", "SPCL321", "SPCL731", "SPIN102"], ["SPPR101"]]


class Testes(unittest.TestCase):
    def test_ficha(self):
        ruim = cre(RUIM, 78)
        d = K.defeitos(C.ler_cre(ruim), [C.ler_cre(cre(BOM))])
        self.assertEqual(d, ({"SPCL321": 1, "SPCL731": 1}, 1))  # SPIN102 e da historia: fica
        novo = K.consertar(ruim, *d)
        f = C.ler_cre(novo)
        self.assertEqual((len(novo), novo[-4:], f["vida"], f["vida max"]), (len(ruim), b"RABO", 74, 79))
        self.assertEqual(f["memo"], C.ler_cre(cre([BOM[0], BOM[1] + ["SPIN102"], BOM[2]]))["memo"])
        o = struct.unpack_from("<I", novo, 0x2A8)[0]
        self.assertEqual([struct.unpack_from("<II", novo, o + 16 * i + 8) for i in range(3)], [(0, 1), (1, 4), (5, 1)])

    def test_outro_nivel_nao_serve_de_modelo(self):
        self.assertIsNone(K.defeitos(C.ler_cre(cre(RUIM)), [C.ler_cre(cre(BOM, nivel=7))]))

    def test_recriado_com_o_mesmo_nome_nao_serve_de_modelo(self):
        self.assertIsNone(K.defeitos(C.ler_cre(cre(BOM, 45)), [C.ler_cre(cre(BOM, 64))]))  # a Astrid de 45 e a de 64 dos saves dele

    def test_save_original_intacto_e_copia_consertada(self):
        with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()):
            t = Path(t)
            for n, c in (("bom", cre(BOM)), ("ruim", cre(RUIM, 78))):
                (t / n).mkdir()
                (t / n / "BALDUR.gam").write_bytes(gam("Fulana", c))
            self.assertEqual(K.procurar(t), (2, [(Path("ruim"), "Fulana", {"SPCL321": 1, "SPCL731": 1}, 1)]))
            self.assertEqual(K.main([str(t)]), 0)
            self.assertEqual(K.main([str(t), "--aplicar", str(t / "novo")]), 2)
            antes = (t / "ruim/BALDUR.gam").read_bytes()
            self.assertEqual(K.main([str(t / "ruim"), str(t)]), 3)
            self.assertEqual(K.main([str(t / "ruim"), str(t), "--aplicar", str(t / "novo")]), 0)
            self.assertEqual((t / "ruim/BALDUR.gam").read_bytes(), antes)
            self.assertEqual(K.main([str(t / "novo"), str(t)]), 0)  # nada mais a consertar
            self.assertEqual(K.main([str(t / "ruim"), str(t), "--aplicar", str(t / "novo")]), 2)


if __name__ == "__main__":
    unittest.main()

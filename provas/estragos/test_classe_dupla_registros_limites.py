import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classe_dupla as D
from test_comparar_personagem import cre, gam  # noqa: E402


def ficha(classe, marca, niveis, xp=1000, pericias=()):
    b = bytearray(cre([]))
    struct.pack_into("<I", b, 0x10, 0x8800 | marca)
    struct.pack_into("<I", b, 0x18, xp)
    b[0x234:0x236], b[0x273] = bytes(niveis), classe
    struct.pack_into("<II", b, 0x2C4, len(b), len(pericias))
    for v in pericias:
        e = bytearray(264)
        struct.pack_into("<I", e, 8, 233)
        struct.pack_into("<I", e, 0x14, v)
        b += e
    return bytes(b)


class TestesEstragos(unittest.TestCase):
    """Testes que reprovam com estragos e aprovam com código certo."""

    def test_estrago_off_equipe_linha_63_32_33(self):
        """Mudança de 0x20 (32) para 33 no off-equipe causa leitura deslocada."""
        with tempfile.TemporaryDirectory() as t:
            s = Path(t) / "save"
            s.mkdir()
            original = gam("Teste", ficha(7, D.GUERREIRO, (8, 9)))
            (s / "BALDUR.gam").write_bytes(original)

            registros = list(D.registros(original, so_equipe=False))
            self.assertEqual(len(registros), 1)
            self.assertEqual(registros[0][0], "Teste")

    def test_estrago_offset_nome_linha_68_0x280_641(self):
        """Mudança de 0x280 (640) para 641 lê o nome do CRE deslocado uma posição."""
        with tempfile.TemporaryDirectory() as t:
            s = Path(t) / "save"
            s.mkdir()
            nome_teste = "GuerreiroTeste"
            original = self._save_com_nome_apenas_no_cre(s, nome_teste)
            (s / "BALDUR.gam").write_bytes(original)

            registros = list(D.registros(original, so_equipe=False))
            self.assertEqual(len(registros), 1)
            self.assertEqual(registros[0][0], nome_teste)

    def _save_com_nome_apenas_no_cre(self, s, nome_teste):
        """Save onde o nome está apenas no CRE (offset 0x280), não no registro."""
        b = bytearray(0x40 + 352 + 0x400)
        struct.pack_into("<II", b, 0x20, 0x40, 1)          # o=0x40, n=1
        struct.pack_into("<II", b, 0x44, 0x1A0, 0x400)    # co=0x1A0, ct=0x400
        b[0x1A0:0x1A8] = b"CRE V1.0"                        # CRE header em co
        b[0x1A0 + 0x280:0x1A0 + 0x280 + len(nome_teste)] = nome_teste.encode("latin-1")  # nome no CRE
        return bytes(b)


if __name__ == "__main__":
    unittest.main()

import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itens_iwd as M
from test_itens_iwd import LeitorFalso, original


def monta_tlk(falas):
    """Cria bytes de TLK com falas nos indices 0,1,2,3 (index 0 = total)."""
    ent, txt = b"", b""
    for i, f in enumerate(falas):
        ent += struct.pack("<H8sIIII", 3, b"", 0, 0, len(txt), len(f.encode()))
        txt += f.encode()
    total = len(falas)
    return b"TLK V1  \0\0" + struct.pack("<II", total, 18 + len(ent)) + ent + txt


class TestTra(unittest.TestCase):
    """Testa a funcao tra.

    Dois estragos foram detectados:
    - Linha 89: condicao lingua == "pt_BR" inverteu para !=
    - Linha 92: condicao b != a inverteu para ==
    """

    def _plano(self):
        return M.planejar(LeitorFalso(original()))

    def _cria_iwd(self, base, a, b):
        (base / "lang" / "pt_BR").mkdir(parents=True)
        (base / "lang" / "en_US").mkdir(parents=True)
        (base / "lang" / "pt_BR" / "dialog.tlk").write_bytes(monta_tlk(a))
        (base / "lang" / "pt_BR" / "dialogf.tlk").write_bytes(monta_tlk(b))
        (base / "lang" / "en_US" / "dialog.tlk").write_bytes(monta_tlk(a))
        (base / "lang" / "en_US" / "dialogf.tlk").write_bytes(monta_tlk(b))
        return base

    def test_pt_BR_deve_ter_texto_portugues(self):
        """Com lingua='pt_BR', o texto inicial (@1) deve ser em portugues.
        O estrago inverte a condicao e pt_BR passa a usar texto ingles."""
        plano = self._plano()
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            p = self._cria_iwd(base,
                ["texto pt", "outro pt", "mais pt", "extra pt"],
                ["texto en", "outro en", "mais en", "extra en"],
            )
            tra = M.tra(plano, p, "pt_BR")
            self.assertIn("Itens que a conversao do Icewind Dale perdeu", tra)
            self.assertNotIn("Items lost in the Icewind Dale conversion", tra)

    def test_textos_diferentes_original_inclui_b(self):
        """Quando dialog.tlk e dialogf.tlk diferem, original inclui ~~~~~{b}~~~~~.
        O estrago (b == a) nao inclui."""
        plano = self._plano()
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            p = self._cria_iwd(base,
                ["texto pt", "A", "mais pt", "extra pt"],
                ["texto pt", "B", "mais pt", "extra pt"],  # b != a no strref 1
            )
            tra = M.tra(plano, p, "pt_BR")
            self.assertIn("~~~~~B~~~~~", tra)


if __name__ == "__main__":
    unittest.main()

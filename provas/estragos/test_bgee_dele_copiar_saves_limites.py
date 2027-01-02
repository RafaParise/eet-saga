import tempfile
import unittest
from pathlib import Path

import bgee_dele as B


class TestCopiarSavesEstragos(unittest.TestCase):
    def test_baldur_lua_vai_para_Baldur_maiusculo_e_nao_cria_baldur_minusculo(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            de = base / "de"
            para = base / "para"
            de.mkdir()
            (de / "baldur.lua").write_text("save do rafael", encoding="utf-8")
            n = B.copiar_saves(de, para)
            self.assertEqual(n, 1)
            self.assertEqual((para / "Baldur.lua").read_text(encoding="utf-8"), "save do rafael")
            self.assertFalse((para / "baldur.lua").exists())


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
import tempfile
import unittest
from pathlib import Path

import interface_classica as i


class ArquivosEstragos(unittest.TestCase):
    def test_bgee_lua_entra_no_resultado(self):
        with tempfile.TemporaryDirectory() as t:
            j = Path(t) / "jogo"
            (j / "override").mkdir(parents=True)
            (j / "override" / "bgee.lua").write_text("x")
            self.assertIn("override/bgee.lua", i.arquivos(j))

    def test_bam_fora_da_lista_nao_entra(self):
        with tempfile.TemporaryDirectory() as t:
            j = Path(t) / "jogo"
            (j / "override").mkdir(parents=True)
            (j / "override" / "qualquer.bam").write_text("x")
            self.assertNotIn("override/qualquer.bam", i.arquivos(j))

    def test_fonts_dentro_de_lang_entra(self):
        with tempfile.TemporaryDirectory() as t:
            j = Path(t) / "jogo"
            (j / "lang" / "pt_BR" / "fonts").mkdir(parents=True)
            (j / "lang" / "pt_BR" / "fonts" / "x.lua").write_text("x")
            self.assertIn("lang/pt_BR/fonts/x.lua", i.arquivos(j))

    def test_mappings_fora_de_mod_nao_inclui_arquivo(self):
        with tempfile.TemporaryDirectory() as t:
            j = Path(t) / "jogo"
            (j / "lang").mkdir(parents=True)
            (j / "lang" / "x.lua").write_text("x")
            (j / "MAPPINGS.0").write_text("lang/x.lua TB# algo\n")
            self.assertNotIn("lang/x.lua", i.arquivos(j))


if __name__ == "__main__":
    unittest.main()

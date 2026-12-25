#!/usr/bin/env python3
import tempfile
import unittest
from pathlib import Path

import interface_classica as i


class Volta(unittest.TestCase):
    def test_guardar_mudar_voltar(self):
        with tempfile.TemporaryDirectory() as t:
            j, casa = Path(t) / "jogo", Path(t) / "x/_interface-classica"
            (j / "override").mkdir(parents=True)
            (j / "LeUI-BG1EE/backup/0").mkdir(parents=True)
            for n, x in (("ui.menu", "a"), ("Botao.bam", "b"), ("espada.itm", "c")):
                (j / "override" / n).write_text(x)
            (j / "LeUI-BG1EE/backup/0/UNINSTALL.0").write_text("override/botao.bam\noverride/espada.itm\n")
            (j / "override/fundo.mos").write_text("d")
            (j / "LeUI-BG1EE/backup/0/MAPPINGS.0").write_text('override/FUNDO.MOS TB#"SPACE" LeUI-BG1EE/backup/0/FUNDO.MOS\noverride/ui.menuTB#"SPACE"x\n')
            self.assertEqual(i.arquivos(j), ["override/Botao.bam", "override/fundo.mos", "override/ui.menu"])
            self.assertEqual(i.guardar(j, casa, False), 0)
            (j / "override/ui.menu").write_text("nova")
            self.assertEqual(len(i.diferentes(j, casa)[0]), 1)
            i.voltar(j, casa, False)
            self.assertEqual((j / "override/ui.menu").read_text(), "nova")
            self.assertEqual(i.voltar(j, casa, True), 0)
            self.assertEqual((j / "override/ui.menu").read_text(), "a")


if __name__ == "__main__":
    unittest.main()

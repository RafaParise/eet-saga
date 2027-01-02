#!/usr/bin/env python3
import tempfile
import unittest
from pathlib import Path

import interface_classica as i


class VoltaEstragos(unittest.TestCase):
    def test_voltar_simulacao_retorna_zero_quando_ha_diferencas(self):
        with tempfile.TemporaryDirectory() as t:
            j, casa = Path(t) / "jogo", Path(t) / "x/_interface-classica"
            (j / "override").mkdir(parents=True)
            (j / "LeUI-BG1EE/backup/0").mkdir(parents=True)
            (j / "override" / "ui.menu").write_text("a")
            (j / "LeUI-BG1EE/backup/0/UNINSTALL.0").write_text("override/ui.menu\n")
            self.assertEqual(i.guardar(j, casa, False), 0)
            (j / "override" / "ui.menu").write_text("nova")
            self.assertEqual(len(i.diferentes(j, casa)[0]), 1)
            self.assertEqual(i.voltar(j, casa, False), 0)


if __name__ == "__main__":
    unittest.main()

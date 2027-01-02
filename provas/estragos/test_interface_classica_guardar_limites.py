#!/usr/bin/env python3
import tempfile
import unittest
from pathlib import Path

import interface_classica as i


class GuardaJaExistente(unittest.TestCase):
    """Linha 44: return 0 vs 1 quando MANIFESTO.json ja existe e refazer=False."""

    def test_guardar_ja_existente_retorna_zero(self):
        with tempfile.TemporaryDirectory() as t:
            j, casa = Path(t) / "jogo", Path(t) / "x/_interface-classica"
            (j / "override").mkdir(parents=True)
            (j / "override/ui.menu").write_text("menu")
            # Primeira guarda: cria o MANIFESTO
            self.assertEqual(i.guardar(j, casa, False), 0)
            # Segunda guarda sem --refazer: deve retornar 0 (ja guardada)
            self.assertEqual(i.guardar(j, casa, False), 0)


class SemUiMenu(unittest.TestCase):
    """Linha 48: return 1 vs 2 quando nao ha ui.menu no jogo."""

    def test_guardar_sem_ui_menu_retorna_um(self):
        with tempfile.TemporaryDirectory() as t:
            j, casa = Path(t) / "jogo", Path(t) / "x/_interface-classica"
            (j / "override").mkdir(parents=True)
            (j / "override/outro.txt").write_text("x")
            # Sem ui.menu: deve retornar 1
            self.assertEqual(i.guardar(j, casa, False), 1)


if __name__ == "__main__":
    unittest.main()

import unittest

from inventario_weidu import ler_log, tabela_md


class TesteTabelaMd(unittest.TestCase):
    def test_tabela_md_exemplos_apenas_dois_primeiros_componentes(self):
        """A coluna Exemplos mostra só os 2 primeiros componentes, não 3."""
        log = """~MODTEST/SETUP-MODTEST.TP2~ #0 #0 // Primeiro: v1
~MODTEST/SETUP-MODTEST.TP2~ #0 #1 // Segundo: v1
~MODTEST/SETUP-MODTEST.TP2~ #0 #2 // Terceiro: v1
~MODTEST/SETUP-MODTEST.TP2~ #0 #3 // Quarto: v1
"""
        mods = ler_log(log)
        t = tabela_md(mods)

        # A linha do mod deve ter exatamente "Primeiro; Segundo" na coluna Exemplos
        self.assertIn("| 1 | MODTEST | v1 | 4 | Primeiro; Segundo |", t)
        # Não deve ter o terceiro componente
        self.assertNotIn("Terceiro", t)


if __name__ == "__main__":
    unittest.main()

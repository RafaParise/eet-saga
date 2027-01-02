import unittest

from inventario_weidu import ler_log


class TesteMutanteLerLog(unittest.TestCase):
    def test_versao_primeiro_componente_nao_e_sobrescrita_por_segundo(self):
        """Mod com dois componentes: primeiro tem versão 'v10', segundo tem 'v20'.
        O correto mantém 'v10' (primeira versão vista). O estragado (or) sobrescreve para 'v20'."""
        log = """~MEUMOD/SETUP-MEUMOD.TP2~ #0 #0 // Componente A: v10
~MEUMOD/SETUP-MEUMOD.TP2~ #0 #1 // Componente B: v20
"""
        mods = ler_log(log)
        self.assertEqual(mods["MEUMOD"]["versao"], "v10")
        self.assertEqual(len(mods["MEUMOD"]["componentes"]), 2)


if __name__ == "__main__":
    unittest.main()

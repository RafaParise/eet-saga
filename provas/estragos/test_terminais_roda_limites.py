import unittest

import terminais as t


class TestRodas(unittest.TestCase):
    def test_roda_nao_remove_variaveis_de_ambiente_exceto_tmux(self):
        """O filtro remove apenas TMUX; HOME deve continuar disponível ao comando."""
        resultado = t.roda(["sh", "-c", "echo $HOME"])
        self.assertIsNotNone(resultado)
        self.assertTrue(resultado.strip())


if __name__ == "__main__":
    unittest.main()

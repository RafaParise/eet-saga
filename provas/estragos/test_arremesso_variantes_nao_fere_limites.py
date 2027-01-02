import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arremesso_variantes as av


class T(unittest.TestCase):
    def test_nao_fere_sem_venda_e_exigencia_menos_um_retorna_vazio(self):
        # sem venda do tipo (tem vazio) e exigencia -1:
        # certo: max(vazio, default=-1) = -1; -1 < -1 é False -> nao reporta
        # estragado (default=-2): -2 < -1 é True -> reporta (estrago)
        itens = {}
        vende = {}
        pede = {"BG1": {-1: {"x"}}}
        self.assertEqual(av.nao_fere(itens, vende, pede), [])


if __name__ == "__main__":
    unittest.main()

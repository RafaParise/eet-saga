import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_arma_proibida as p


class Teste(unittest.TestCase):
    def test_itens_vao_e_voltam(self):
        for itens in p.ITENS:
            self.assertEqual(p.ler_itens(p.com_itens(bytes(0x2D4), itens)), itens)

    def test_conferir(self):
        antes = [dict(x) for x in p.ITENS]
        certo = [{p.CORPO: p.PLACAS, p.ARMA: p.BASTARDA, p.MOCHILA: p.LONGA, p.ARMA + 2: p.ADAGA}, {p.ARMA + 1: p.LONGA}]
        self.assertEqual(p.conferir(antes, antes, certo), [])
        entrou = [{p.CORPO: p.PLACAS, p.ARMA: p.BASTARDA, p.ARMA + 1: p.LONGA, p.ARMA + 2: p.ADAGA}, certo[1]]
        self.assertIn("proibida entrou", p.conferir(antes, antes, entrou)[0])
        self.assertEqual(len(p.conferir(antes, antes, antes)), 2)  # mouse que nada fez nao prova nada
        self.assertIn("->", p.conferir(antes, [antes[0], {}], certo)[0])  # item que some

    def test_passos_esperam_fases_que_existem(self):
        n = len(p.fases())
        for x in p.passos():
            if x.startswith("log:UVREF.fase."):
                self.assertLessEqual(int(x.split(".")[2].split("[")[0]), n)


if __name__ == "__main__":
    unittest.main()

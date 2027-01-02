import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dois_sentidos as D  # noqa: E402


class Testes(unittest.TestCase):
    def test_acha_o_sentido_errado(self):
        self.assertEqual(D.suspeitos(["", "Your cell door"], ["", "A porta do seu celular"]), [(1, "cell", "celular")])
        self.assertEqual(len(D.suspeitos(["Lone chest"], ["Peito solitário"])), 1)

    def test_nao_acusa_o_certo(self):
        for en, pt in (("Your cell door", "A porta da sua cela"), ("the heart from his chest", "o coração do peito dele"),
                       ("He called", "O celular"), ("celular", "celular"), ("It fell", "Caiu no outono")):
            self.assertEqual(D.suspeitos([en], [pt]), [], en)


if __name__ == "__main__":
    unittest.main()

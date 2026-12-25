import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_iwd as c  # noqa: E402


class Falso:
    def __init__(self, nome, linhas=None, apelido=None):
        self.nome, self.linhas, self.apelido = nome, linhas or {}, apelido or {}

    ver = c.Lado.ver


class Casar(unittest.TestCase):
    def test_arquivo_nome_e_sorteio(self):
        orig = Falso({"misc07": "Moeda de Ouro", "espada": "Presa", "elmo1": "Elmo", "some": "Quost"}, {"rndtre11": {"x"}}, {"rndtre11": "de5tres"})
        eet = Falso({"misc07": "Peça de Ouro", "outra": "Presa", "a_mais": "Adaga"}, {"de5tres": {"x"}})
        self.assertEqual(c.casar(orig, ["misc07", "espada", "some", "rndtre11"], eet, ["a_mais", "misc07", "outra", "de5tres"]), (["some"], ["a_mais"]))

    def test_repetido_conta(self):
        orig, eet = Falso({"g": "Gema"}), Falso({"g": "Gema"})
        self.assertEqual(c.casar(orig, ["g", "g"], eet, ["g"]), (["g"], []))


if __name__ == "__main__":
    unittest.main()

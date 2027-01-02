import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_iwd as c  # noqa: E402


class Falso:
    def __init__(self, nome, linhas=None, apelido=None):
        self.nome, self.linhas, self.apelido = nome, linhas or {}, apelido or {}

    ver = c.Lado.ver


class CasarSorteioApelido(unittest.TestCase):
    """Linha de sorteio deve casar pelo apelido (nome EET), não pelo nome original."""

    def test_sorteio_casa_pelo_apelido(self):
        # orig tem sorteio "rndtre11" cujo apelido no EET é "de5tres"
        # eet tem o item "de5tres" so em nome (nao em linhas), com nome na tela diferente
        # Código certo: usa apelido "de5tres" para comparar -> casa, falta=[], sobra=[]
        # Código estragado: usa nome original "rndtre11" para comparar -> nao casa;
        #   segunda chave compara nomes na tela ("sorteio de5tres" vs "Sorteio EET") -> nao casa
        orig = Falso(
            {},
            {"rndtre11": {"item1"}},
            {"rndtre11": "de5tres"}
        )
        eet = Falso(
            {"de5tres": "Sorteio EET"},
            {},
            {}
        )
        falta, sobra = c.casar(orig, ["rndtre11"], eet, ["de5tres"])
        self.assertEqual(falta, [])
        self.assertEqual(sobra, [])


if __name__ == "__main__":
    unittest.main()

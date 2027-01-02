import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lojas_itens as li  # noqa: E402


def loja(tipo, *v):
    return {"tipo": tipo, "nome": "x", "itens": [(i, 1, False) for i in v]}


FALTAM = ["adaga", "machado", "martelo", "lanca"]


class SemArremessoMutantes(unittest.TestCase):
    def test_categoria_0x0f_continua_sendo_arma(self):
        # estrago linha 121: 0x0F virou 16; cat 15 deixa de ser arma
        itens = {"x": {"cat": 0x0F}}
        lojas = {"t": loja(2, "x")}
        self.assertEqual(
            li.sem_arremesso(itens, lojas, lambda n: True),
            [("t", "x", FALTAM)],
        )

    def test_categoria_0x45_continua_sendo_arma(self):
        # estrago linha 121: 0x45 virou 70; cat 69 deixa de ser arma
        itens = {"x": {"cat": 0x45}}
        lojas = {"t": loja(2, "x")}
        self.assertEqual(
            li.sem_arremesso(itens, lojas, lambda n: True),
            [("t", "x", FALTAM)],
        )

    def test_categoria_31_nao_e_arma(self):
        # estrago linha 121: limite virou 31; cat 31 passa a ser arma
        itens = {"x": {"cat": 31}}
        lojas = {"t": loja(2, "x")}
        self.assertEqual(li.sem_arremesso(itens, lojas, lambda n: True), [])

    def test_taverna_tipo_1_ainda_eh_checada(self):
        # estrago linha 125: (1, 2) virou (2, 2); taverna tipo 1 deixa de ser checada
        itens = {"sw1h01": {"cat": 0x14}}
        lojas = {"t": loja(1, "sw1h01")}
        self.assertEqual(
            li.sem_arremesso(itens, lojas, lambda n: True),
            [("t", "x", FALTAM)],
        )


if __name__ == "__main__":
    unittest.main()

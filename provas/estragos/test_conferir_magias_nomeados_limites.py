import json
import tempfile
import unittest
from pathlib import Path

import conferir_magias as c

CABECA = "2DA V1.0\n0\n IS_HIDDEN IS_FINAL IS_REMOVED\n"


class Jogo:
    def __init__(self, tabela):
        self.tabela = tabela

    def ler(self, n, tipo):
        return self.tabela.encode() if (n, tipo) == ("hidespl", "2da") else b""


class TestNomeados(unittest.TestCase):
    def test_nomeado_linha_de_duas_colunas_esta_escondida(self):
        # estrago na linha 29: len(x) > 1 virou len(x) > 2
        # uma linha com exatamente 2 colunas (nome + IS_HIDDEN=1) deve contar como escondida
        l = Jogo(CABECA + "SPWI944 1\n")
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "univo_eet/poderes"
            p.mkdir(parents=True)
            (p / "textos.json").write_text(
                json.dumps({"spwi944": {"muda": ["nome"]}}), encoding="utf-8"
            )
            self.assertEqual(c.nomeados(l, Path(td)), {"spwi944"})


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""testes do toques_conta.py, sem jogo"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import toques_conta as tc


class Conta(unittest.TestCase):
    def test_nivel(self):
        t = {"0": "0", "1": "0", "2": "2000", "3": "4000", "41": "10"}
        self.assertEqual([tc.nivel_de(t, x) for x in (0, 1999, 2000, 9e9)], [1, 1, 2, 3])

    def test_tira_so_as_linhas_pedidas(self):
        t = {"ABILITY1": 1, "UVLBAC": 2, "UVLIVRO3": 3, "UVLIMPA": 4}
        self.assertEqual(sorted(tc.sem_linhas(t, ("UVLBAC", "UVLIVRO"))), ["ABILITY1", "UVLIMPA"])

    def test_toques_pequenos_existem_nos_titulos(self):
        import json
        d = json.loads((Path(tc.__file__).resolve().parent.parent / "docs/titulos/titulos.json").read_text(encoding="utf-8"))["recrutaveis"]
        for nome in tc.PEQUENOS:
            self.assertTrue(d[nome]["toque"], nome)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""test_fechar_na_troca.py - pedido so fecha na versao final, e a prova citada existe"""
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import fechar_na_troca as f  # noqa: E402


class Teste(unittest.TestCase):
    def test_recusa_fechar_em_copia(self):
        with mock.patch.dict(os.environ, {"JOGO": "/x"}), mock.patch.object(subprocess, "run") as r:
            self.assertEqual(f.main(["--aplicar"]), 2)
            r.assert_not_called()

    def test_provas_existem(self):
        t = (AQUI / "provar_final.sh").read_text(encoding="utf-8") + (AQUI / "provar_extras.sh").read_text(encoding="utf-8")
        for p, (provas, _) in f.PEDIDOS.items():
            for n in provas:
                if n == "recrutas-bg1":  # provar_estresse_recrutas.py --jogos bg1, posto no placar a mao
                    continue
                if ":" in n:  # de outra sessao: quem responde e o vale_na_final
                    self.assertIn(n.split(":")[0], ("tel", "pdf", "nf"))
                    continue
                self.assertTrue(re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", t), f"{p}: {n}")


if __name__ == "__main__":
    unittest.main()

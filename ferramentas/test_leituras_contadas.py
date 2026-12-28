#!/usr/bin/env python3
"""test_leituras_contadas.py - toda leitura que o provar_final.sh roda (r NOME ...) entra na conta do fim: mapas, morte-subita e sem-versao-4 rodavam e nao contavam (Duet, 27/12/2026)"""
import re
import unittest
from pathlib import Path


class Teste(unittest.TestCase):
    def test_todas_contam(self):
        t = Path(__file__).with_name("provar_final.sh").read_text(encoding="utf-8")
        leitura = t.split("\nleitura)\n", 1)[1].split("\njogo)\n", 1)[0]
        rodam = set(re.findall(r"\br ([\w-]+) ", leitura))
        fim = leitura[leitura.index('cat "$Q"/{'):]
        contam = set(re.findall(r"[{,]([\w-]+)(?=[,}])", fim)) | set(re.findall(r"\$Q/([\w-]+)\.saida", fim))
        self.assertGreater(len(rodam), 60)
        self.assertEqual(rodam - contam, set())


if __name__ == "__main__":
    unittest.main()

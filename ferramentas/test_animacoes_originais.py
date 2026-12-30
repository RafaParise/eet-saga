#!/usr/bin/env python3
"""Defeito plantado em cada tipo tem de aparecer, e movimento normal nao pode acusar nada. (~1 s, sem o jogo)"""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import animacoes_originais as a  # noqa: E402


def quadro(x, y=20, lado=10):
    m = np.zeros((80, 160), np.uint8)
    m[y:y + lado, x:x + lado] = 9
    m[70:74, :40] = 1  # sombra: nao conta
    return m, 0, 0


class Defeitos(unittest.TestCase):
    def ve(self, qs):
        return a.ciclo([a.medida(q) for q in qs])

    def test_normal(self):
        self.assertEqual(self.ve([quadro(20 + 3 * i) for i in range(8)]), [])

    def test_virada_rapida_nao_e_pulo(self):
        self.assertEqual(self.ve([quadro(x) for x in (20, 22, 60, 62, 64)]), [])

    def test_pula(self):
        self.assertEqual(self.ve([quadro(x) for x in (20, 21, 60, 23, 24)]), [(2, "PULA")])

    def test_some(self):
        vazio = np.zeros((80, 160), np.uint8), 0, 0
        self.assertEqual(self.ve([quadro(20), quadro(21), vazio, quadro(23)]), [(2, "SOME")])

    def test_so_sombra_e_sumir(self):
        so_sombra = np.where(quadro(20)[0] == 1, 1, 0), 0, 0
        self.assertEqual(self.ve([quadro(20), so_sombra, quadro(23)]), [(1, "SOME")])

    def test_encolhe(self):
        self.assertEqual(self.ve([quadro(20), quadro(20, lado=5), quadro(20)]), [(1, "ENCOLHE")])


if __name__ == "__main__":
    unittest.main()

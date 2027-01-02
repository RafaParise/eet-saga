import sys
from pathlib import Path

import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import magias_iguais as g


def efeito(op=272, quando=0, dur=300, p1=1, p2=0, fundo=5, esp=0, **k):
    """monta um dicionario de efeito para batidas (mesmo jeito do teste existente)"""
    e = {"op": op, "quando": quando, "dur": dur, "p1": p1, "p2": p2, "fundo": fundo, "esp": esp}
    e.update(k)
    return e


class TestBatidasEstragoLinha70(unittest.TestCase):
    def test_batidas_272_p1_zero_p2_dois_nao_duplica(self):
        # Linha 70: n = max(1, e["p1"]). Com p1=0, p2=2, cada segundo aparece uma vez.
        # O estrago (max(2, ...)) faz n=2 e duplica cada segundo.
        resultado = list(g.batidas(efeito(p1=0, p2=2, dur=3), ()))
        self.assertEqual(resultado, [0, 1, 2])


if __name__ == "__main__":
    unittest.main()

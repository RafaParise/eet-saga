#!/usr/bin/env python3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_cancelar_e_subir as p  # noqa: E402

A = ({89: (4, 0), 96: (2, 0)}, 8)
B = ({89: (4, 0), 96: (3, 0)}, 9)


class Testes(unittest.TestCase):
    def test_julgar(self):
        self.assertEqual(p.julgar([A, A], [A, A], [B, B]), [])
        self.assertIn("cancelou", p.julgar([A, A], [A, A], [(A[0], 9), B])[0])
        self.assertIn("ao cancelar", p.julgar([A, A], [({}, 8), A], [B, B])[0])
        self.assertIsNone(p.julgar([A, A], [A, A], [A, B]))


if __name__ == "__main__":
    unittest.main()

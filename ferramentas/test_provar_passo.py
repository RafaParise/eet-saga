#!/usr/bin/env python3
"""python3 test_provar_passo.py"""
import unittest

import provar_passo as P


class Passo(unittest.TestCase):
    def test_pistas(self):
        m = [[1] * 100 for _ in range(100)]
        for y in range(20):
            m[y][30] = 0
        r = P.pistas(m, [], 3)
        self.assertEqual(len(r), 3)
        self.assertTrue(all(x // 16 > 30 or y // 12 >= 20 for x, y in r))
        self.assertNotIn(r[0], P.pistas(m, [(r[0][0] + 100, r[0][1])], 3))
        with self.assertRaises(ValueError):
            P.pistas([[0] * 100 for _ in range(100)], [], 3)

    def test_julgar(self):
        t = P.chegadas(["UVREF chegou uvpas00 5000", "chegou uvpas01 10000.0", "chegou uvpas02 5000", "outra"])
        r = P.julgar([(0x6100, 9), (1, 4.5), (2, 4.5), (3, 9)], t)
        self.assertEqual([x[0] for x in r], [True, True, False, None])
        self.assertIsNone(P.julgar([(0x6100, 9)], {})[0][0])


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
import unittest

import componentes as c


class Componentes(unittest.TestCase):
    def test_log_e_marcas(self):
        log = c.ler_log("// x\n~M/M.TP2~ #0 #10 // A -> B: v1\n~M/M.TP2~ #0 #30 // ção: v1\n".encode("cp1252"))
        self.assertEqual(list(log["M/M.TP2"]["comps"]), [10, 30])
        lista = [{"number": 10, "name": "B", "subgroup": "A"}, {"number": 11, "name": "C", "subgroup": "A"}, {"number": 20, "name": "D"}]
        linhas, s, t, p = c.montar("M", log["M/M.TP2"], lista)
        txt = "\n".join(linhas)
        self.assertIn("[x] #10 A -> B", txt)
        self.assertIn("alternativa da #10", txt)
        self.assertIn("[ ] #20 D", txt)
        self.assertEqual((s, t, len(p)), (2, 3, 1))  # o 30 esta no log e nao na lista


if __name__ == "__main__":
    unittest.main()

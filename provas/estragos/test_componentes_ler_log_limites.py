#!/usr/bin/env python3
import unittest

import componentes as c


class LerLogEstragos(unittest.TestCase):
    def test_lingua_usa_primeiro_numero_nao_o_segundo(self):
        log = c.ler_log(b"~MOD.TP2~ #0 #10 // Nome do componente\n")
        self.assertEqual(log["MOD.TP2"]["lingua"], 0)
        self.assertEqual(log["MOD.TP2"]["comps"], {10: "Nome do componente"})


if __name__ == "__main__":
    unittest.main()

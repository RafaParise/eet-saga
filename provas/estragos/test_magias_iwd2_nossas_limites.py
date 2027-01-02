import unittest
import magias_iwd2 as q

class TestNossas(unittest.TestCase):
    def test_nossas_numero_com_primeiro_digito_diferente_do_segundo_define_prefixo_correto(self):
        """num[0]='1' -> sppr; mutacao num[1]='2' -> spwi (errado)"""
        ids = "1234 UVM_SPWI124_A1\n"
        resultado = q.nossas(ids)
        self.assertEqual(resultado, {"spwi124": ["sppr234"]})

if __name__ == "__main__":
    unittest.main()

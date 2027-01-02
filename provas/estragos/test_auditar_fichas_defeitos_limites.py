import struct
import unittest
import auditar_fichas as af
from test_auditar_fichas import bruto, ITENS, cre

def com_ea(classe, pos, ea):
    d = bytearray(bruto(classe, pos))
    d[0x270] = ea
    return af.ler_ficha(bytes(d))

def arco_ataques(*ataques):
    d = bytearray(0x72 + 0x38 * len(ataques))
    d[:8] = b"ITM V1  "
    struct.pack_into("<HI", d, 0x1C, 0x0F, 0)
    d[0x22:0x24] = b"H1"
    d[0x3A:0x3A + 1] = b"i"
    struct.pack_into("<IH", d, 0x64, 0x72, len(ataques))
    for i, a in enumerate(ataques):
        d[0x72 + 0x38 * i] = a
    return af.ler_item(bytes(d))

class TestEstrangos(unittest.TestCase):
    def test_sem_municao_condicao_errada(self):
        itens = dict(ITENS, arco2=arco_ataques(4, 2))
        f = cre(2, {"arma1": "arco2"})
        defects = af.defeitos(f, itens)
        self.assertEqual(defects, [])

    def test_guerreiro_sem_arma_ea_200(self):
        f = com_ea(2, {"armadura": "elmo"}, 200)
        defects = af.defeitos(f, ITENS)
        self.assertIn(("guerreiro sem arma", "guerreiro"), defects)

if __name__ == "__main__":
    unittest.main()

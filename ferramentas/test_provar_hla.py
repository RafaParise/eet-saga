import unittest

import provar_hla as h


class Hla(unittest.TestCase):
    def test_poderes_por_parada(self):
        log = ("UVREF PARADA 0\nUVREF poderes na tabela 9\nUVREF poder Cometa\nUVREF poder Cometa\nUVREF PARADA 1\nUVREF fase 3.\n")
        self.assertEqual(h.poderes(log), {0: (9, {"Cometa": 2}), 1: (0, {})})

    def test_conferir(self):
        self.assertEqual(h.conferir(0, "BG2600", (23, 0), 9, {"x": 1}), [])
        self.assertEqual(len(h.conferir(0, "AR0700", (7, 0), 0, {})), 4)
        self.assertEqual(len(h.conferir(3, "BD0120", (20, 9), 9, {"x": 1})), 1)

    def test_uma_foto_e_um_save_por_parada(self):
        p = h.passos()
        self.assertEqual(sum(x.startswith("saves:") for x in p), len(h.PARADAS))
        self.assertEqual(sum(x.startswith("foto:ficha") for x in p), len(h.PARADAS))


if __name__ == "__main__":
    unittest.main()

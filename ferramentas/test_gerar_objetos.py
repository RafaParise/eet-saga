import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_objetos as G  # noqa: E402


class Testes(unittest.TestCase):
    def test_criterio_por_oficio(self):
        self.assertEqual(G.leva(2, 5), [("potn08", 1)])
        self.assertEqual(G.leva(4, 12), [("potn08", 2), ("potn20", 1)])
        self.assertEqual((G.leva(2, 1), G.leva(155, 9), G.leva(1, 9)), ([], [], []))  # novato, civil e mago
        self.assertEqual(G.leva(213, 1), [("potn08", 1)])  # guarda da cidade

    def test_quem_fica_de_fora(self):
        for n in ("Prisioneiro", "Escravo", "Guarda Espectral", "Clockwork Monk", "", "Imoen", "Criança", "Halfling Mensageiro Morto"):
            self.assertTrue(G.FORA.search(n), n)
        for n in ("Guarda", "Monge", "Traficante de Escravos", "Bandido", "Elven Fighter"):
            self.assertFalse(G.FORA.search(n), n)

    def test_cadaver_nao_leva_nada(self):
        d = bytearray(0x2D4)
        d[0x24] = 10
        self.assertFalse(G.morto(bytes(d)))
        d[0x280:0x28C] = b"DEAD_BODY_01"
        self.assertTrue(G.morto(bytes(d)))
        self.assertTrue(G.morto(bytes(0x2D4)))  # sem vida

    def test_tpa_junta_quem_ganha_igual(self):
        t = G.tpa({"a": ([("potn08", 1)], True, 0), "b": ([("potn08", 1)], True, 0), "c": ([], False, 9)})
        self.assertIn("IN ~a~ ~b~ BEGIN", t)
        self.assertEqual((t.count("uv_roteiro"), t.count("WRITE_LONG 0x1c 9")), (1, 1))


if __name__ == "__main__":
    unittest.main()

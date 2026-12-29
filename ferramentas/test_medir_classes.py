"""Testes do medir_classes.py com dados inventados (nenhum arquivo do jogo)."""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import medir_classes as m  # noqa: E402


def feitico(habilidades):
    """habilidades: [(nivel minimo, [(op, p1, p2, tempo)])]"""
    n = sum(len(e) for _, e in habilidades)
    d = bytearray(0x72 + 0x28 * len(habilidades) + 0x30 * n)
    oe = 0x72 + 0x28 * len(habilidades)
    struct.pack_into("<IHI", d, 0x64, 0x72, len(habilidades), oe)
    k = 0
    for i, (nivel, efs) in enumerate(habilidades):
        p = 0x72 + 0x28 * i
        struct.pack_into("<H", d, p + 0x10, nivel)
        struct.pack_into("<HH", d, p + 0x1E, len(efs), k)
        for op, p1, p2, tempo in efs:
            struct.pack_into("<HBBiiB", d, oe + 0x30 * k, op, 1, 0, p1, p2, tempo)
            k += 1
    return bytes(d)


class Regua(unittest.TestCase):
    def test_punho_do_monge(self):
        self.assertEqual([m.ataques_punho(n, 3) for n in (1, 3, 6, 9, 18, 20, 50)], [1, 1.5, 2, 2.5, 4, 4, 4])

    def test_ataques_por_estrela(self):
        self.assertEqual([m.ataques_por_estrela(v) for v in (0, 1, -1, -2)], [0, 1, .5, 1.5])

    def test_vida_repete_a_ultima_linha(self):
        t = {"1": dict(SIDES="8", ROLLS="1", MODIFIER="0"), "2": dict(SIDES="8", ROLLS="0", MODIFIER="2")}
        self.assertEqual(m.vida(t, 4), 14)

    def test_acerto_tem_piso_e_teto(self):
        self.assertEqual((m.acerto(40, -10), m.acerto(-30, 5), m.acerto(10, 0)), (.05, .95, .55))

    def test_habilidade_do_nivel(self):
        d = feitico([(1, [(0, 9, 16, 9)]), (10, [(0, 4, 16, 9), (166, 3, 0, 9)])])
        self.assertEqual([e[:3] for e in m.efeitos_spl(d, 5)], [(0, 9, 16)])
        self.assertEqual([e[:3] for e in m.efeitos_spl(d, 12)], [(0, 4, 16), (166, 3, 0)])

    def test_feitico_vazio(self):
        self.assertEqual(m.efeitos_spl(b"", 5), [])

    def test_linha_de_nome_repetido_nao_apaga_a_anterior(self):
        t = m.ler_2da("2DA V1.0\n****\n 1\nUVPURA GA_A\nUVPURA GA_B\nUVPURA GA_C\n")[1]
        self.assertEqual(t, {"UVPURA": {"1": "GA_A"}, "UVPURA#2": {"1": "GA_B"}, "UVPURA#3": {"1": "GA_C"}})

    def test_ler_2da(self):
        self.assertEqual(m.ler_2da("2DA V1.0\n0\n A b\nx 1 2\n")[1], {"X": {"A": "1", "B": "2"}})


if __name__ == "__main__":
    unittest.main()

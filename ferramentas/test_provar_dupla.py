import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as C  # noqa: E402
import provar_dupla as D  # noqa: E402
from test_comparar_personagem import cre  # noqa: E402


class Testes(unittest.TestCase):
    def test_so_a_marca_e_o_xp_mudam_entre_as_duas(self):
        base = bytearray(cre([]))
        struct.pack_into("<I", base, 0x10, 0x8810)  # mago original e "ja esteve na equipe"
        a, b = (D.dupla(bytes(base), m, xp) for m, xp, _ in D.FICHAS)
        self.assertEqual([struct.unpack_from("<I", x, 0x10)[0] for x in (a, b)], [0x8808, 0x8800])  # as outras marcas ficam
        self.assertEqual((C.ler_cre(a)["niveis"], a[0x273], b[0x273]), ((7, 7, 0), 7, 7))

    def test_fases_e_roteiro_batem(self):
        n = len(D.fases())
        self.assertEqual([x for x in D.passos(n) if x.startswith("log:UVREF")][-1], f"log:UVREF.fase.{n - 1}[.]")
        self.assertIn("OnLevelUpButtonClick", D.lua())

    def test_conversor_so_o_primeiro_fica_marcado(self):
        fs = [D.caso(cre([]), *q[:5]) for q in D.CASOS]
        self.assertTrue(all(D.k.situacao(f)[1] > D.k.situacao(f)[0] for f in fs))
        for g, (f, q) in enumerate(zip(fs, D.CASOS)):
            x = D.k.converter(f) if g else f
            total = struct.unpack_from("<I", x, 0x18)[0] + D.ganhos(True)[g]
            self.assertEqual(total, q[5] * (2 if g else 1))
        n = len(D.fases(True))
        self.assertEqual([x for x in D.passos(n, True) if x.startswith("log:UVREF")][-1], f"log:UVREF.fase.{n - 1}[.]")
        self.assertIn("uvLog('aberta", D.fases(True)[1 + len(D.CASOS) + 6][1])

    def test_cada_caso_sem_kit_tem_o_poder_esperado(self):
        self.assertEqual(len(D.CASOS_SEM_KIT), len(D.PODERES_SEM_KIT))


if __name__ == "__main__":
    unittest.main()

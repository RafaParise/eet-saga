import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as c  # noqa: E402
import foto_jogo  # noqa: E402
import provar_volta as P  # noqa: E402


def gam(*pessoas):
    """[(ordem, nome)] na equipe"""
    b = bytearray(0x40 + 352 * len(pessoas))
    struct.pack_into("<II", b, 0x20, 0x40, len(pessoas))
    for i, (ordem, nome) in enumerate(pessoas):
        o, f = 0x40 + 352 * i, bytearray(0x2D4)
        f[:8], f[0x33] = b"CRE V1.0", 1
        struct.pack_into("<HHII", b, o, 0, ordem, len(b), len(f))
        b[o + 0xC0:o + 0xC0 + len(nome)] = nome.encode()
        b += f
    return bytes(b)


class Testes(unittest.TestCase):
    def test_monta_a_equipe_ao_lado_do_protagonista(self):
        equipe = P.criados(gam((0, "Rafael"), (1, "Boddil"), (2, "Astrid")))
        r = c.ler_gam(P.montar(gam((0, "Abdel")), equipe))
        self.assertEqual([(n, d, f["interno"]) for n, d, f in r], [("Abdel", True, ""), ("Boddil", True, "UVT0"), ("Astrid", True, "UVT1")])

    def test_passos_validos_e_nome_que_o_motor_carrega(self):
        [foto_jogo.ler_passo(p) for p in P.passos({1: "antes", 3: "fora"}, 2)]
        for viagem, fases in ((False, P.RECARGA), (True, P.VIAGEM)):
            passos = P.passos_recarga(viagem)
            [foto_jogo.ler_passo(p) for p in passos]
            self.assertEqual(sum(p.startswith("log:eval") for p in passos), len(fases))
        self.assertEqual(sum(p.startswith("log:eval") for p in P.passos_ciclos()), len(P.REPETE))
        [foto_jogo.ler_passo(p) for p in P.passos_ciclos()]
        self.assertLessEqual(len(P.LUA.split(".")[0]), 8)


if __name__ == "__main__":
    unittest.main()

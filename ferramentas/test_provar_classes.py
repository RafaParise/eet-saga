import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as C  # noqa: E402
import provar_classes as P  # noqa: E402

LOG = ("INFO: LUA: UVREF MEDE meio 0 |thac0=5|dano=7-8|ataques=2|vida=102|det=PACA0 Base: 11;Modificação de Força: -1;Bônus de Atributo:: -5 // Punho: 1d2;"
       "Bônus de Atributo:: +5;Força: +1 // Classe Pontos de Vida/Nível: +2;Bônus de Atributo: Pontos de Vida/Nível: +2|\n")


class Testes(unittest.TestCase):
    def test_le_a_ficha_e_so_soma_o_bonus_dos_poderes(self):
        m = P.ler_medidas(LOG)["meio", 0]
        self.assertEqual((m["thac0"], m["dano"], m["ataques"], P.bonus(m["det"])), (5, (7, 8), "2", (5, 5)))

    def test_roteiro_espera_as_quatro_paradas(self):
        for casos in P.PARTIDAS:
            ps = P.passos(casos)
            self.assertEqual([x for x in ps if x.startswith("saves:")], [f"saves:{q},{i}" for i, q in enumerate(P.PARADAS, 1)])
            self.assertEqual(P.lua(casos).count("uvMede('"), 4 * len(casos))
        self.assertEqual(sorted(i for q in P.PARTIDAS for i in q), list(range(len(P.CASOS))))

    def test_acusa_reforco_que_falta(self):
        ficha = bytearray(0x400)
        ficha[:8], ficha[0x234] = b"CRE V1.0", 20
        erros = P.conferir(0, 1, {"det": "a // b // c", "ataques": "1"}, bytes(ficha))
        self.assertEqual(len(erros), 3)  # nivel certo; bonus, ataques e efeitos faltando


if __name__ == "__main__":
    unittest.main()

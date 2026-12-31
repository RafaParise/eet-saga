import struct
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

    def test_o_humano_do_2460_para_no_nivel_pedido(self):
        spl = lambda *ops: bytes(0x6A) + struct.pack("<I", 0x72) + bytes(4) + b"".join(struct.pack("<H2xii36x", *o) for o in ops)
        self.assertEqual([P.pct_xp(x) for x in (None, b"", spl((321, 0, 0)), spl((321, 0, 0), (104, 110, 2)), spl((104, 50, 1)))], [100, 100, 100, 110, 100])
        xp, antes = (160001, 2200001, 8800001), P.PCT_XP
        try:
            for pct in (100, 110):
                P.PCT_XP = pct
                for primeira in (100, pct):  # o bonus ja vale na 1a parada, ou ainda nao
                    total = P.ganho(xp, 0) * primeira // 100
                    self.assertTrue(160000 <= total < 220000)  # ladrao 10
                    total += P.ganho(xp, 1) * pct // 100
                    self.assertTrue(2200000 <= total < 2420000, total)  # ladrao 20, e nao 21
            self.assertEqual(P.ganho((1, 13001), 1), 11819)
        finally:
            P.PCT_XP = antes

    def test_raca_e_ficha_de_classe_nao_contam_como_reforco(self):
        antes = P.d.c.ler_cre
        P.d.c.ler_cre = lambda _: {"efeitos": {(321, 0, r): 1 for r in ("UVLV00", "UVHUMANO", "UVAS06A", "UVMO01A", "UVLBAT", "UVLAAT", "SPCL412")}}
        try:
            self.assertEqual(dict(P.reforcos(b"")), {"UVLBAT": 1, "UVLAAT": 1})
        finally:
            P.d.c.ler_cre = antes


if __name__ == "__main__":
    unittest.main()


def test_o_humano_recebe_so_o_que_falta_para_o_nivel_ver(monkeypatch):
    """provar_progressao e provar_duplas_todas: dando o numero da tabela, os 110% passavam do nivel esperado"""
    m = sys.modules["provar_classes"]
    for pct in (100, 110):
        monkeypatch.setattr(m, "PCT_XP", pct)
        assert all(q <= m.a_dar(q) * pct // 100 <= q + 1 for q in (0, 1, 2001, 225_001, 3_000_001, 8_000_001))

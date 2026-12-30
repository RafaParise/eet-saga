#!/usr/bin/env python3
"""provas do armas_de_longe.py (sem jogo, <1 s)"""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import armas_de_longe as A  # noqa: E402

NADA = {t: 0 for t in A.RES}
TABS = {"wspecial": {str(p): {"HIT": h, "DAMAGE": d} for p, h, d in ((1, 0, 0), (2, 1, 2), (5, 2, 4))},
        "wspatck": {"1": {"LEVEL1": "0", "7": "-1", "20": "1"}, "2": {"LEVEL1": "-1", "7": "1", "20": "-2"}, "5": {"LEVEL1": "-1", "7": "1", "20": "-2"}}}


def item(cat, pericia, golpes, veste=(), extra=(), flags=4, enc=0):
    """ITM minimo: golpes = [(tipo, acerto, dados, lados, bonus, tipo de dano, marcas)]; veste e extra = [(op, p1, p2, dados, lados, salvaguarda)]"""
    d = bytearray(0x72)
    d[:8] = b"ITM V1  "
    struct.pack_into("<IH", d, 0x18, flags, cat)
    d[0x31] = pericia
    oe = 0x72 + 0x38 * len(golpes)
    struct.pack_into("<IIHIHH", d, 0x60, enc, 0x72, len(golpes), oe, 0, len(veste))
    for t, hit, dados, lados, bonus, td, marcas in golpes:
        g = bytearray(0x38)
        g[0], g[2], g[0x16], g[0x18] = t, 1, lados, dados
        struct.pack_into("<h", g, 0x14, hit)
        struct.pack_into("<hHHH", g, 0x1A, bonus, td, len(extra), len(veste))
        struct.pack_into("<I", g, 0x26, marcas)
        d += g
    for alvo, lista in ((1, veste), (2, extra)):
        for op, p1, p2, a, b, salva in lista:
            e = bytearray(0x30)
            struct.pack_into("<HBB", e, 0, op, alvo, 0)
            struct.pack_into("<iI", e, 4, p1, p2)
            e[0x12] = 100
            struct.pack_into("<III", e, 0x1C, a, b, salva)
            d += e
    return bytes(d)


class Provas(unittest.TestCase):
    def arma(self, *a, nome="", **k):
        x = A.ler(item(*a, **k))
        x["tipo"] = A.tipo_da(x, nome)
        return x

    def setUp(self):
        self.arco = self.arma(A.ARCO, 104, [(4, 0, 0, 6, 0, 4, 0)], [(1, 2, 1, 0, 0, 0)])
        self.funda = self.arma(A.FUNDA, 107, [(4, 0, 0, 6, 0, 4, 1)], [(1, 1, 1, 0, 0, 0)])
        self.flecha = self.arma(A.FLECHA, 0, [(2, 0, 1, 6, 0, 4, 0)])

    def conta(self, x, nivel=20, pontos=5, regra=(), muni=None, rs=NADA):
        m = muni or self.flecha
        return A.por_rodada(x, x["tiros"][0], (m, m["tiros"][0]), nivel, pontos, TABS, 0, rs, frozenset(regra))

    def test_tipos(self):
        self.assertEqual(self.arco["tipo"], "arco longo")
        self.assertEqual(self.funda["tipo"], "funda")
        self.assertEqual(self.arma(A.BESTA, 103, [(4, 0, 0, 6, 0, 4, 0)], nome="Besta Leve")["tipo"], "besta leve")
        self.assertEqual(self.arma(A.BESTA, 103, [(4, 0, 0, 6, 2, 4, 0)], nome="Besta Pesada")["tipo"], "besta pesada")
        self.assertIsNone(self.flecha["tipo"])

    def test_corpo_a_corpo_fica_fora(self):
        self.assertIsNone(A.ler(item(0x14, 90, [(1, 0, 1, 8, 0, 3, 1)])))

    def test_regra_do_arco_tira_so_do_arco(self):
        self.assertAlmostEqual(self.conta(self.arco, regra=("arco",)) / self.conta(self.arco), 2 / 3.5)
        self.assertEqual(self.conta(self.funda, regra=("arco",)), self.conta(self.funda))

    def test_teto_de_cinco_ataques(self):
        veloz = self.arma(A.ARCO, 104, [(4, 0, 0, 6, 0, 4, 0)], [(1, 4, 1, 0, 0, 0)])
        self.assertAlmostEqual(self.conta(veloz) / self.conta(self.arco), 5 / 3.5)

    def test_arco_no_meio_das_duas_tabelas(self):
        self.assertEqual(tuple(2 + x for x in A.ARCO_MEIO), tuple((a + b) / 2 for a, b in ((2, 2), (2, 3), (2, 4))))
        self.assertAlmostEqual(self.conta(self.arco, regra=("meio",)) / self.conta(self.arco), 3 / 3.5)
        self.assertEqual(self.conta(self.arco, 7, 1, ("meio",)), self.conta(self.arco, 7, 1))  # nunca da mais do que hoje

    def test_treino_do_guerreiro_no_arco(self):
        """componente 2270: o 177 com UVARCP faz o arco partir de 1 1/2, e a regra "meio" nao corta de novo"""
        d = bytearray(item(A.ARCO, 104, [(4, 0, 0, 6, 0, 4, 0)], [(1, 2, 1, 0, 0, 0), (177, 2, 5, 0, 0, 0)]))
        d[-0x30 + 0x14:-0x30 + 0x1C] = b"UVARCP\0\0"
        x = A.ler(bytes(d))
        x["tipo"] = "arco longo"
        self.assertEqual((x["base"], x["treinado"]), (1.5, True))
        self.assertAlmostEqual(self.conta(x) / self.conta(self.arco), 3 / 3.5)
        self.assertEqual(self.conta(x, regra=("meio",)), self.conta(x))

    def test_forca_com_limite_do_2280(self):
        """a arma ja com o vigia da a mesma conta que a regra simulada na arma sem ele"""
        def vigiada(d, *quais):
            d = bytearray(d)
            for i, r in enumerate(reversed(quais)):
                d[len(d) - 48 * (i + 1) + 0x14:len(d) - 48 * (i + 1) + 0x1C] = r.ljust(8, b"\0")
            return A.ler(bytes(d))

        v = (272, 1, 3, 0, 0, 0)
        so = lambda x, m, regra: A.por_rodada(x, x["tiros"][0], m and (m, m["tiros"][0]), 20, 5, TABS, 0, NADA, frozenset(regra), (0, 10))  # noqa: E731
        for velha, nova, tipo, m, regra in (
                (item(0x18, 106, [(2, 0, 1, 3, 0, 4, 1)], [(1, 3, 1, 0, 0, 0)]), vigiada(item(0x18, 106, [(2, 0, 1, 3, 0, 4, 0)], [(1, 3, 1, 0, 0, 0), v]), b"UVFLVD"), "dardo", None, ("miudas",)),
                (item(A.ARCO, 104, [(4, 0, 0, 6, 0, 4, 0)], [(1, 2, 1, 0, 0, 0)]), vigiada(item(A.ARCO, 104, [(4, 0, 0, 6, 0, 4, 0)], [(1, 2, 1, 0, 0, 0), v]), b"UVFLVQ"), "arco longo", self.flecha, ("composto",)),
                (item(A.FUNDA, 107, [(4, 0, 0, 6, 0, 4, 4)], [(1, 1, 1, 0, 0, 0)]), vigiada(item(A.FUNDA, 107, [(4, 0, 0, 6, 0, 4, 0)], [(1, 1, 1, 0, 0, 0), v, v]), b"UVFLVQ", b"UVFLVF"), "funda", self.arma(A.BALA, 0, [(2, 0, 1, 4, 0, 4, 0)]), ("miudas", "funda"))):
            velha = A.ler(velha)
            velha["tipo"] = nova["tipo"] = tipo
            self.assertAlmostEqual(so(nova, m, ()), so(velha, m, regra), msg=tipo)

    def test_pressa_como_em_partida(self):
        self.assertEqual([A.com_pressa(a) for a in (2.5, 3, 3.5, 4)], [3, 4, 4, 5])  # besta, arco de 2, arco de antes, arco de 3
        self.assertAlmostEqual(self.conta(self.arco, regra=("pressa",)) / self.conta(self.arco), 4 / 3.5)

    def test_teto_da_cadencia_magica(self):
        veloz = self.arma(A.ARCO, 104, [(4, 0, 0, 6, 0, 4, 0)], [(1, 4, 1, 0, 0, 0)])
        self.assertAlmostEqual(self.conta(veloz, regra=("teto", "arco")) / self.conta(self.arco, regra=("arco",)), 3 / 2)

    def test_forca_so_onde_a_arma_deixa(self):
        self.assertGreater(self.conta(self.funda) / 2.5, self.conta(self.arco) / 3.5)

    def test_forca_do_dardo_para_no_dado(self):
        dardo = self.arma(0x18, 106, [(2, 0, 1, 3, 0, 4, 1)], [(1, 3, 1, 0, 0, 0)])
        machado = self.arma(0x19, 92, [(2, 0, 1, 6, 0, 3, 1)])
        so = lambda x, regra: A.por_rodada(x, x["tiros"][0], None, 20, 1, TABS, 0, NADA, frozenset(regra), (0, 10))  # noqa: E731
        self.assertAlmostEqual(so(dardo, ("miudas",)) / so(dardo, ()), (2 + 3) / (2 + 10))
        self.assertEqual(so(machado, ("miudas",)), so(machado, ()))
        self.assertAlmostEqual(so(machado, ("dado",)) / so(machado, ()), (3.5 + 6) / (3.5 + 10))

    def test_arco_composto_soma_ate_o_limite(self):
        so = lambda f, regra: A.por_rodada(self.arco, self.arco["tiros"][0], (self.flecha, self.flecha["tiros"][0]), 20, 1, TABS, 0, NADA, frozenset(regra), (0, f))  # noqa: E731
        self.assertEqual(so(10, ()), so(0, ()))
        self.assertEqual(so(10, ("composto",)), so(4, ("composto",)))
        self.assertAlmostEqual(so(2, ("composto",)) / so(2, ()), (3.5 + 2) / 3.5)

    def test_besta_fura_so_quem_veste(self):
        besta = self.arma(A.BESTA, 103, [(4, 0, 0, 6, 0, 4, 0)], [(1, 1, 1, 0, 0, 0)])
        so = lambda x, ca, regra: A.por_rodada(x, x["tiros"][0], (self.flecha, self.flecha["tiros"][0]), 7, 1, TABS, ca, NADA, frozenset(regra))  # noqa: E731
        self.assertEqual(so(besta, [(-5, 5, 1)], ("armadura",)), so(besta, 0, ()))
        self.assertEqual(so(besta, [(-5, 0, 1)], ("armadura",)), so(besta, -5, ()))
        self.assertEqual(so(self.arco, [(-5, 5, 1)], ("armadura",)), so(self.arco, -5, ()))
        besta["base"] = 3
        self.assertEqual(so(besta, [(-5, 5, 1)], ("armadura",)), so(besta, -5, ()))

    def test_funda_ganha_meio_ataque_so_com_treino(self):
        self.assertAlmostEqual(self.conta(self.funda, regra=("funda",)) / self.conta(self.funda), 3 / 2.5)
        self.assertEqual(self.conta(self.funda, pontos=1, regra=("funda",)), self.conta(self.funda, pontos=1))

    def test_livro_igual_a_tabela_35(self):
        for tipo, base, quer in (("besta leve", 1, (1, 1.5, 2)), ("besta pesada", 1, (.5, 1, 1.5)), ("faca", 2, (3, 4, 5)), ("dardo", 3, (4, 5, 6)), ("arco longo", 2, (2, 2, 2)), ("funda", 1, (1.5, 2, 2.5))):
            self.assertEqual(tuple(base + x for x in A.LIVRO.get(tipo, A.LIVRO["outra"])), quer, tipo)

    def test_extra_com_salvaguarda_vale_metade(self):
        cheio = self.arma(A.FLECHA, 0, [(2, 0, 1, 6, 0, 4, 0)], extra=[(12, 0, 0, 2, 6, 0)])
        meio = self.arma(A.FLECHA, 0, [(2, 0, 1, 6, 0, 4, 0)], extra=[(12, 0, 0, 2, 6, 1)])
        self.assertEqual((cheio["tiros"][0]["extra"], meio["tiros"][0]["extra"]), (7, 3.5))

    def test_resistencia_corta_o_dano(self):
        self.assertAlmostEqual(self.conta(self.arco, rs={**NADA, "dist": 50}) / self.conta(self.arco), .5)


if __name__ == "__main__":
    unittest.main()


def test_o_2600_soma_a_forca_de_novo_ate_o_limite():
    """machado (ate 2) e lanca (ate 4) com Forca 22 (+10): +2 e +4 por golpe certo, e nada no dardo"""
    import armas_de_longe as a
    assert a.SOMA == {"UVF3V": 2, "UVF3W": 4}
    tabs = {"wspecial": {"2": {"HIT": "0", "DAMAGE": "0"}}, "wspatck": {"2": {"10": "0"}}}
    tiro = {"hit": 90, "bonus": 0, "dado": 5, "cheio": 9, "tipo": "-", "extra": 0, "forca": 1}
    arma = {"cat": 0, "tipo": "machado", "base": 1, "mais": 0, "treinado": False, "limite": None, "soma": 0, "meio": 0, "hit": 0, "dano": 0}
    quanto = lambda soma: a.por_rodada(arma | {"soma": soma}, tiro, None, 10, 2, tabs, 10, {}, forca=(4, 10))  # noqa: E731
    um = quanto(0) / 15
    assert abs(quanto(2) - 17 * um) < 1e-6 and abs(quanto(4) - 19 * um) < 1e-6

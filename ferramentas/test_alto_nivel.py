"""Sem jogo: tabelas, magias, armas e criaturas falsas, montadas byte a byte."""
import json
import struct
import unittest
from pathlib import Path

import alto_nivel as an
from test_habilidades_originais import ef, fonte, spl


def itm(*veste, dano=(1, 6, 0), golpe=()):
    d = bytearray(0x72 + 56)
    struct.pack_into("<IHIHH", d, 0x64, 0x72, 1, 0x72 + 56, 0, len(veste))
    d[0x72 + 0x18], d[0x72 + 0x16] = dano[0], dano[1]
    struct.pack_into("<h", d, 0x72 + 0x1A, dano[2])
    struct.pack_into("<HH", d, 0x72 + 0x1E, len(golpe), len(veste))
    return bytes(d) + b"".join(veste) + b"".join(golpe)


def cre(ca=5, ataques=2, forca=18, tac0=20):
    d = bytearray(0x2D4)
    struct.pack_into("<h", d, 0x46, ca)
    d[0x52], d[0x53], d[0x238] = tac0, ataques, forca
    return bytes(d)


def lu(*poderes):
    linhas = [f"{i + 1} GA_{p} * * 1 99 20 * * *" for i, p in enumerate(poderes)] + ["9 * * * * * * * * *"]
    return ("2DA V1.0\n*\n ABILITY ICON STRREF MIN_LEV MAX_LEVEL NUM_ALLOWED PREREQUISITE EXCLUDED_BY ALIGNMENT_DISALLOWED\n" + "\n".join(linhas) + "\n").encode()


def jogo(paladino="Pa0", **mais):
    base = {"luabbr_2da": f"2DA V1.0\n*\n ABBREV\nPALADIN Pa0\nBLACKGUARD Pa4\nPL_HELM {paladino}\n".encode(), "lupa0_2da": lu("DEVA"), "lupa4_2da": lu("CAIDO"),
            "kitlist_2da": b"2DA V1.0\n*\n A B C D E F G\n0 RESERVE * * * * *\n1 PL_HELM 1 2 3 clabx 0 0 0\n",
            "deva_spl": spl([ef(67, 0, 1, 60)]), "caido_spl": spl([ef(67, 0, 2, 60)])}
    return fonte(**{**base, **mais})


class AltoNivel(unittest.TestCase):
    def difs(self, a, b):
        guarda, an.FORMAS = an.FORMAS, []
        try:
            return [(m["quem"], m["campo"]) for m in an.medir({"BG2": a}, b)[0]]
        finally:
            an.FORMAS = guarda

    def test_paladino_com_a_tabela_dele(self):
        self.assertEqual(self.difs(jogo(), jogo()), [])

    def test_paladino_com_a_tabela_do_guarda_negro(self):
        orig = jogo(luabbr_2da=b"2DA V1.0\n*\n ABBREV\nPALADIN Pa0\nBLACKGUARD Pa4\n")
        self.assertEqual(self.difs(orig, jogo("Pa4")), [("PL_HELM", "caido"), ("PL_HELM", "deva")])

    def test_tabela_que_falta_e_kit_sem_linha(self):
        self.assertIn(("PL_HELM", "tabela não existe"), self.difs(jogo(), jogo("Pa9")))
        self.assertIn(("PL_HELM", "sem linha na LUABBR"), self.difs(jogo(), jogo(luabbr_2da=b"2DA V1.0\n*\n ABBREV\nPALADIN Pa0\n")))

    def test_numero_da_magia(self):
        self.assertEqual(self.difs(jogo(), jogo(deva_spl=spl([ef(67, 0, 1, 90)]))), [("deva", "números")])

    def test_arma_da_magia(self):
        com = lambda n: jogo(deva_spl=spl([ef(111, 1, 0, 60, "faca")]), faca_itm=itm(dano=(1, 4, n)))  # noqa: E731
        self.assertEqual(self.difs(com(5), com(5)), [])
        self.assertEqual(self.difs(com(5), com(4)), [("deva", "arma")])


class Formas(unittest.TestCase):
    def test_ficha_vem_da_magia_ou_da_arma(self):
        da_magia = fonte(x_spl=spl([ef(135, rec="lobo"), ef(111, rec="garra")]), garra_itm=itm(), lobo_cre=cre())
        da_arma = fonte(x_spl=spl([ef(111, rec="garra")]), garra_itm=itm(ef(135, rec="lobo")), lobo_cre=cre(tac0=3))
        self.assertEqual(an.diferencas(an.ficha(da_magia, "x"), an.ficha(da_arma, "x")), {})  # e o TAC0 da criatura não conta

    def test_aceleracao_a_mais(self):
        f = lambda *v: an.ficha(fonte(x_spl=spl([ef(111, rec="garra")]), garra_itm=itm(ef(135, rec="lobo"), *v), lobo_cre=cre()), "x")  # noqa: E731
        self.assertEqual(an.diferencas(f(), f(ef(16))), {"ganhou o efeito 16": ("-", (0, 0))})
        self.assertEqual(an.diferencas(f(ef(16)), f()), {"perdeu o efeito 16": ((0, 0), "-")})

    def test_bonus_de_dano_ca_e_magia_chamada(self):
        a = an.ficha(fonte(x_spl=spl([ef(111, rec="g")]), g_itm=itm(ef(135, rec="b"), ef(0, -5, 16), dano=(1, 6, 2)), b_cre=cre(ca=-5)), "x")
        b = an.ficha(fonte(x_spl=spl([ef(146, rec="y")]), y_spl=spl([ef(111, 1, 0, 300, "g")]), g_itm=itm(ef(135, rec="b")), b_cre=cre(ca=-5)), "x")
        self.assertEqual(an.diferencas(a, b), {"dano": ("1d6+2", "1d6"), "duração": (0, 300)})

    def test_sem_arma_nao_e_igual(self):
        self.assertEqual(an.ficha(fonte(x_spl=spl([ef(17, 12)])), "x"), {})


class Motivos(unittest.TestCase):
    def test_defeitos_nao_tem_motivo_escrito(self):
        m = json.loads((an.h.EET / "docs/alto-nivel-motivos.json").read_text())
        for quem, campo in (("PL_HELM", "spcl935"), ("cdidrww", "ganhou o efeito 16"), ("cdidrbb", "ganhou o efeito 16")):
            self.assertIsNone(an.motivo({"grupo": "kit", "quem": quem, "campo": campo}, m))


if __name__ == "__main__":
    unittest.main()

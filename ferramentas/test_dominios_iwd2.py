"""Sem jogo: escolha das magias de domínio e as proteções que têm de valer também para a cópia de sacerdote."""
import struct
import unittest

import kits_iwd2 as k
import provar_kits_iwd2 as p
from test_habilidades_originais import ef, fonte, spl


def tipo(d, t):
    d = bytearray(d)
    struct.pack_into("<H", d, 0x1C, t)
    return bytes(d)


MAGO, SACERDOTE = tipo(spl([ef(12, 5, 0)]), 1), tipo(spl([ef(12, 5, 0)]), 2)
COPIAS = {"spwi405": "uvw405"}


class Escolha(unittest.TestCase):
    f = fonte(spwi306_spl=MAGO, sppr208_spl=SACERDOTE, spwi405_spl=MAGO, spwi110_spl=MAGO)

    def test_prefere_a_de_sacerdote(self):
        self.assertEqual(k.do_menu(self.f, ["spwi306", "sppr208"]), "sppr208")

    def test_de_mago_vira_copia(self):
        self.assertEqual(k.do_menu(self.f, ["spwi405"]), "uvw405")

    def test_identificar_e_o_poder_do_primeiro_remendo(self):
        self.assertEqual(k.do_menu(self.f, ["spwi110"]), "uvk2285")

    def test_nivel_do_clerigo_e_o_que_falta_fica_fora(self):
        dom = {c[1]: [] for c in k.KITS.values() if c[1]}
        dom["CIL"] = [(1, "a"), (1, "b"), (9, "a"), (9, "criar"), (5, "criar")]
        ms = k.menus(self.f, dom, {"a": ["sppr208"], "b": ["spwi405"], "criar": []})
        self.assertEqual(ms, [("OHILMATER", "uvg11", 1, ["sppr208", "uvw405"]), ("OHILMATER", "uvg19", 17, ["sppr208"])])
        self.assertIn("~OHILMATER~, ~uvg19~, ~17~, ~sppr208~ => ~~", k.dados_tph(ms, []))


class Conferidor(unittest.TestCase):
    def dado(self, copia):
        menu = spl([ef(214, 0, 0, 0, "uvg11")])
        lista = b"2DA V1.0\n*\n ResRef Type\nPrimeira uvw405 3\n"
        return k.dado(fonte(spwi405_spl=MAGO, uvw405_spl=copia, uvg11_spl=menu, uvg11_2da=lista), {("GA", "uvg11"): [1]}, ["spwi405"])

    def test_copia_certa(self):
        self.assertEqual(self.dado(SACERDOTE), "uvg11")

    def test_copia_de_mago_sairia_no_nivel_1(self):
        self.assertEqual(self.dado(MAGO), "")

    def test_copia_com_outro_numero(self):
        self.assertEqual(self.dado(tipo(spl([ef(12, 6, 0)]), 2)), "")


class Protecao(unittest.TestCase):
    a = spl([ef(206, 0, 0, 0, "spwi405"), ef(12, 5, 0)])

    def test_protege_da_copia_tambem(self):
        d = spl([ef(206, 0, 0, 0, "uvw405"), ef(206, 0, 0, 0, "spwi405"), ef(12, 5, 0)])
        self.assertEqual(p.citacoes("x.spl", self.a, d, COPIAS), [])

    def test_faltou_a_protecao(self):
        self.assertTrue(p.citacoes("x.spl", self.a, self.a, COPIAS))

    def test_mudou_outra_coisa(self):
        d = spl([ef(206, 0, 0, 0, "uvw405"), ef(206, 0, 0, 0, "spwi405"), ef(12, 9, 0)])
        self.assertTrue(p.citacoes("x.spl", self.a, d, COPIAS))

    def test_a_propria_original(self):
        d = spl([ef(324, 0, 0, 0, "spwi405"), ef(321, 0, 0, 0, "spwi405")])
        self.assertEqual(k.deve_citar("spwi405", "spl", d, COPIAS), {(321, "spwi405")})  # não acumula com a cópia; a exceção é só dela
        self.assertEqual(k.deve_citar("outra", "spl", d, COPIAS), {(321, "spwi405"), (324, "spwi405")})

    def test_lancar_nao_e_proteger(self):
        self.assertEqual(k.deve_citar("x", "itm", spl([ef(146, 0, 1, 0, "spwi405")]), COPIAS), set())


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""test_gerar_recrutas.py - 850 e 690: quem nao entra na equipe nao ganha a arma dos recrutaveis, e recrutavel nao ganha pocao nem roteiro de NPC (achados B1 e B2 do Duet, 27/12/2026)"""
import re
import struct
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_objetos as go  # noqa: E402
import medir_recrutaveis as mr  # noqa: E402

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"


def cre(quem):
    d = bytearray(0x2D4)
    d[:8], d[0x271], d[0x280:0x280 + len(quem)] = b"CRE V1.0", go.HUMANOIDE, quem.encode()
    struct.pack_into("<H", d, 0x24, 30)  # vivo
    return bytes(d)


class Jogo:
    A = {"sarevo": cre("sarevok"), "sarevok": cre("sarevok"), "yoshi7": cre("yoshimo"), "guarda": cre("guarda")}

    def __init__(self, *_):
        pass

    def nomes(self, e):
        return list(self.A) if e == "cre" else []

    def ler(self, n, e):
        return b"2DA V1.0\n*\nX\nYOSHIMO a\nSAREVOK b\n" if e == "2da" else self.A.get(n) if e == "cre" else b""


class Testes(unittest.TestCase):
    def test_medidor_so_ve_quem_entra(self):
        self.assertEqual([c for _q, c, *_ in mr.fichas(Jogo())], ["sarevok", "yoshi7"])

    def test_pocao_so_para_quem_nao_e_da_equipe(self):
        f = {n: {"anim": 0x6000, "ea": 128, "nome": n, "classe": 2, "nivel": 5, "itens": [], "magias": []} for n in Jogo.A}
        with mock.patch.object(go, "Leitor", Jogo), mock.patch.object(go, "textos", lambda j: str), mock.patch.object(go.af, "levantar", lambda l: ({}, f)), \
                mock.patch.object(go.af, "excecao", lambda *a: False):
            self.assertEqual(sorted(go.montar("x")), ["guarda", "sarevo"])

    def test_gerados_sem_eles(self):
        r = set(re.findall(r"~(\w+)\.cre~", (LIB / "recrutas.tpa").read_text(encoding="utf-8")))
        self.assertTrue(r)
        self.assertFalse(r & mr.NAO_ENTRA)
        o = set(re.findall(r"~(\w+)~", (LIB / "objetos.tpa").read_text(encoding="utf-8")))
        self.assertFalse([n for n in o if re.fullmatch(r"(yoshi|korgan|anomen|keldor|valyg|jan|haer|aerie|nalia|cernd)\d*", n)])

    def test_quem_e_de_outro_mod_nao_some(self):
        t = (LIB / "objetos.tpa").read_text(encoding="utf-8")
        antigo = go.ler_tpa(t)
        self.assertEqual(go.tpa(antigo), t)  # ler e escrever de volta nao muda um byte
        self.assertTrue({"dw#pumb3", "c#stsrg1", "u!krais", "dw#rnlr1"} <= set(antigo))
        novo, ficam = go.guardar_ausentes({"guarda": ([], False, 5)}, {"dw#a": ([("potn08", 1)], True, 0), "yoshi7": ([], False, 9)}, lambda n: n == "yoshi7")
        self.assertEqual((sorted(novo), ficam), (["dw#a", "guarda"], ["dw#a"]))


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""testes do toques_na_ficha.py, sem jogo"""
import re
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import toques_na_ficha as tf


def ficha(efs, magias=(), kit=(0, 0x4000)):
    d = bytearray(0x2D4)
    struct.pack_into("<HH", d, 0x244, *kit)
    struct.pack_into("<II", d, 0x2C4, 0x2D4, len(efs))
    for op, v, tipo, esp in efs:
        e = bytearray(264)
        struct.pack_into("<I", e, 8, op)
        struct.pack_into("<iiI", e, 20, v, tipo, 9)
        struct.pack_into("<i", e, 0x40, esp)
        d += e
    struct.pack_into("<II", d, 0x2B0, len(d), len(magias))
    for x in magias:
        d += x.encode().ljust(12, b"\0")
    return bytes(d)


class Toques(unittest.TestCase):
    def test_certa(self):
        self.assertEqual(tf.falta("khalid", ficha(tf.TOQUES["khalid"]), 0), [])
        self.assertEqual(tf.falta("montaron", ficha(tf.TOQUES["montaron"], ("SPCL423",), (0, 0x4034)), 0x4034), [])

    def test_efeito_em_dobro_ou_faltando(self):
        self.assertEqual(len(tf.falta("khalid", ficha(tf.TOQUES["khalid"] * 2), 0)), 2)
        self.assertEqual(len(tf.falta("skie", ficha([]), 0)), 2)

    def test_coran_so_com_o_toque(self):  # leva 19: o 2460 tira o +10 de elfo que o 600 dava
        self.assertEqual(tf.falta("coran", ficha(tf.TOQUES["coran"]), 0), [])
        self.assertEqual(len(tf.falta("coran", ficha([(59, 10, 0, 0), (275, 10, 0, 0), *tf.TOQUES["coran"]]), 0)), 2)

    def test_montaron_com_o_kit_do_jogo(self):
        self.assertEqual(len(tf.falta("montaron", ficha(tf.TOQUES["montaron"], ("SPCL423",), (4, 0)), 0x4034)), 1)

    def test_pontos_e_veneno_por_nivel(self):
        def monta(niv, pontos, usos):
            d = bytearray(ficha(tf.TOQUES["montaron"], ("SPCL423",) * usos, (0, 0x4034)))
            d[0x235] = niv
            for p in (0x45, 0x64, 0x65, 0x67, 0x68, 0x69, 0x6A):
                d[p], pontos = min(pontos, 250), pontos - min(pontos, 250)
            return bytes(d)
        for niv, pontos, usos in ((1, 40, 1), (2, 65, 1), (12, 315, 3), (23, 590, 6), (46, 1165, 12)):  # lidos dos saves de 31/12/2026
            self.assertEqual(tf.montaron_no_nivel(monta(niv, pontos, usos)), [])
        self.assertEqual(len(tf.montaron_no_nivel(monta(12, 40 + 15 * 11, 2))), 2)

    def test_o_texto_do_montaron_nao_promete_o_que_o_jogo_ignora(self):
        s = (tf.t.RAIZ / "mods/univo_eet/tra/pt_br/setup.tra").read_text(encoding="utf-8")
        texto = s[s.index("@1681"):s.index("@1682")]
        self.assertNotIn("15 pontos", texto)
        self.assertNotIn("Desvantagens", texto)

    def test_os_dez_sao_os_aprovados(self):
        self.assertEqual(set(tf.TOQUES), {q for q, x in tf.t_dados()["recrutaveis"].items() if x["toque"]})

    def test_o_componente_tem_cada_pessoa_e_cada_efeito(self):
        s = (tf.t.RAIZ / "mods/univo_eet/lib/toques.tph").read_text(encoding="utf-8")
        for nome, efs in tf.TOQUES.items():
            corpo = re.search(rf"~{nome}~ BEGIN(.*?)\n        END", s, re.S).group(1)
            self.assertEqual([int(x) for x in re.findall(r"opcode = (\d+)", corpo)], [e[0] for e in efs], nome)


if __name__ == "__main__":
    unittest.main()

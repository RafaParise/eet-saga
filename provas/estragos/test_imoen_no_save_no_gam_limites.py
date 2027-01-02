"""Prova de no_gam contra os quatro estragos (01/01/2027)"""
import struct
import tempfile
import unittest
from pathlib import Path

import imoen_no_save as m


def cre(nome, **var):
    c = bytearray(0x2D4)
    c[0x33] = 1
    c[0x280:0x280 + len(nome)] = nome.encode()
    c[0x248:0x24F] = b"BDIMOEN"
    struct.pack_into("<II", c, 0x2C4, 0x2D4, len(var) + 1)
    c += bytes(264)  # um efeito que nao e variavel
    for k, v in var.items():
        e = bytearray(264)
        struct.pack_into("<I", e, 8, 187)
        struct.pack_into("<I", e, 0x14, v)
        e[0xA0:0xA0 + len(k)] = k.encode()
        c += e
    return bytes(c)


def cre_curta(nome):
    """Criatura de exatamente 0x2D4 (724) bytes, sem efeito extra."""
    c = bytearray(0x2D4)
    c[0x33] = 1
    c[0x280:0x280 + len(nome)] = nome.encode()
    return bytes(c)


def grava_gam(pasta, equipe, fora):
    g = bytearray(0x4000)
    base_f = 0x200 + 352 * len(equipe)
    struct.pack_into("<II", g, 0x20, 0x200, len(equipe))
    struct.pack_into("<II", g, 0x30, base_f, len(fora))
    for i, cb in enumerate(equipe):
        r = bytearray(352)
        struct.pack_into("<II", r, 4, 0x2000 + i * 0x400, len(cb))
        struct.pack_into("<HH", r, 0x20, 7, 9)
        g[0x200 + i * 352:0x200 + (i + 1) * 352] = r
        g[0x2000 + i * 0x400:0x2000 + i * 0x400 + len(cb)] = cb
    for i, cb in enumerate(fora):
        r = bytearray(352)
        struct.pack_into("<II", r, 4, 0x3000 + i * 0x400, len(cb))
        struct.pack_into("<HH", r, 0x20, 7, 9)
        g[base_f + i * 352:base_f + (i + 1) * 352] = r
        g[0x3000 + i * 0x400:0x3000 + i * 0x400 + len(cb)] = cb
    (pasta / "BALDUR.gam").write_bytes(bytes(g))


def grava_sav_vazio(pasta):
    (pasta / "BALDUR.SAV").write_bytes(
        b"SAV V1.0" + struct.pack("<I", 0) + b"" + struct.pack("<II", 0, 0)
    )


def _monta(equipe, fora):
    tmp = tempfile.TemporaryDirectory()
    pasta = Path(tmp.name)
    grava_gam(pasta, equipe, fora)
    grava_sav_vazio(pasta)
    return pasta, tmp


class TestNoGamEstragos(unittest.TestCase):
    def test_estrago_32_offset_equipe_nao_acha_criatura_na_equipe(self):
        # linha 32: 0x20 virou 33; com 1 criatura na equipe o certo acha, o estragado nao
        pasta, tmp = _monta([cre("IMOEN2")], [])
        try:
            x = m.procura(pasta, "imoen2")
            self.assertEqual(len(x), 1)
            self.assertEqual(x[0]["onde"], "equipe")
            self.assertEqual(x[0]["nome"], "imoen2")
        finally:
            tmp.cleanup()

    def test_estrago_34_step_353_perde_segunda_criatura(self):
        # linha 34: step 352 virou 353; com 2 criaturas o certo acha 2, o estragado acha 1
        pasta, tmp = _monta([cre("IMOEN2"), cre("IMOEN2")], [])
        try:
            x = m.procura(pasta, "imoen2")
            self.assertEqual(len(x), 2)
        finally:
            tmp.cleanup()

    def test_estrago_36_tam_724_rejeitado(self):
        # linha 36: 0x2D4 (724) virou 725; criatura de 724 bytes passa no certo, falha no estragado
        pasta, tmp = _monta([cre_curta("IMOEN2")], [])
        try:
            x = m.procura(pasta, "imoen2")
            self.assertEqual(len(x), 1)
        finally:
            tmp.cleanup()

    def test_estrago_37_cre_menos_tam_slice_vazio(self):
        # linha 37: cre:cre+tam virou cre:cre-tam; slice vazio, nome vazio, nao acha imoen2
        pasta, tmp = _monta([cre("IMOEN2")], [])
        try:
            x = m.procura(pasta, "imoen2")
            self.assertEqual(len(x), 1)
        finally:
            tmp.cleanup()


if __name__ == "__main__":
    unittest.main()

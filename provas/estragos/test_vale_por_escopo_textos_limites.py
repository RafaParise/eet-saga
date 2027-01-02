#!/usr/bin/env python3
"""Teste que reprova estragos na função textos"""
import struct
import tempfile
import unittest
from pathlib import Path


def tlk(*ts):
    n = len(ts)
    base = 18 + 26 * n
    cab = b"TLK V1  " + struct.pack("<HII", 0, n, base)
    dados = b""
    for i, t in enumerate(ts):
        o = len(dados)
        t_len = len(t)
        cab += struct.pack("<H8sIIII", i, b"\x00\x00\x00\x00\x00\x00\x00\x01", 0, 0, o, t_len)
        dados += t
    return cab + dados


class TestTextosFunction(unittest.TestCase):
    def test_id_lido_corretamente(self):
        with tempfile.TemporaryDirectory() as d:
            raiz = Path(d)
            tlk_path = raiz / "dialog.tlk"
            tlk_path.write_bytes(tlk(b"texto1", b"texto2", b"texto3"))
            from vale_por_escopo import textos
            saida = textos(tlk_path)
            self.assertEqual(len(saida), 3)
            ids = [r[0] for r in saida]
            self.assertEqual(ids, [0, 1, 2])


if __name__ == "__main__":
    unittest.main()

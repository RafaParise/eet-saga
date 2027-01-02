#!/usr/bin/env python3
"""Testes que pegam estragos na função tlk"""
import struct
import tempfile
import unittest
from pathlib import Path

import preconceito as p


def _criar_tlk(entradas):
    """Cria um TLK mínimo em bytes.
    entradas: lista de (texto, de, tam) onde de é offset RELATIVO ao início das strings.
    """
    n = len(entradas)
    # Header: 36 bytes
    # strings começam após header + tabela
    header_size = 36
    tabela_size = 26 * n
    o = header_size + tabela_size

    header = bytearray(36)
    header[0:4] = b"TLK "
    header[4:8] = struct.pack("<I", 1)  # version
    header[8:10] = struct.pack("<H", 1)  # lang_count
    struct.pack_into("<II", header, 10, n, o)

    tabela = bytearray(26 * n)
    strings = bytearray()
    for i, (texto, de, tam) in enumerate(entradas):
        struct.pack_into("<II", tabela, 26 * i, de, tam)
        if texto:
            strings += texto.encode("utf-8") + b"\0"

    return bytes(header) + bytes(tabela) + strings


class TestTlkEstragos(unittest.TestCase):
    def test_tlk_linha136_offset10_le_n_e_o_corretos(self):
        """Linha 136 certa: offset 10 lê n=3 e o correto; strings saem certas."""
        # Strings: 'ola\0mundo\0teste\0' -> offsets 0, 4, 10
        tlk_bytes = _criar_tlk([
            ("ola", 0, 3),
            ("mundo", 4, 5),
            ("teste", 10, 5),
        ])

        with tempfile.TemporaryDirectory() as d:
            caminho = Path(d) / "dialog.tlk"
            caminho.write_bytes(tlk_bytes)
            t = p.tlk(str(caminho))

        self.assertEqual(t(0), "ola")
        self.assertEqual(t(1), "mundo")
        self.assertEqual(t(2), "teste")


    def test_tlk_linha141_offset36_le_de_tam_corretos(self):
        """Linha 141 certa: offset 36+26*i lê de=10, tam=5 da entrada 0."""
        # Strings: 'abcde\0xyz\0' -> offsets 0, 6
        tlk_bytes = _criar_tlk([
            ("abcde", 0, 5),
            ("xyz", 6, 3),
        ])

        with tempfile.TemporaryDirectory() as d:
            caminho = Path(d) / "dialog.tlk"
            caminho.write_bytes(tlk_bytes)
            t = p.tlk(str(caminho))

        self.assertEqual(t(0), "abcde")
        self.assertEqual(t(1), "xyz")


    def test_tlk_linha141_stride26_entrada1_correta(self):
        """Linha 141 certa: stride 26 faz entrada 1 ler na posição 62."""
        # Strings: 'primeira\0segunda\0terceira\0' -> offsets 0, 9, 17
        tlk_bytes = _criar_tlk([
            ("primeira", 0, 8),
            ("segunda", 9, 7),
            ("terceira", 17, 8),
        ])

        with tempfile.TemporaryDirectory() as d:
            caminho = Path(d) / "dialog.tlk"
            caminho.write_bytes(tlk_bytes)
            t = p.tlk(str(caminho))

        self.assertEqual(t(0), "primeira")
        self.assertEqual(t(1), "segunda")
        self.assertEqual(t(2), "terceira")


if __name__ == "__main__":
    unittest.main()

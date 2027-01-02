#!/usr/bin/env python3
"""Provas de mutacao para a funcao documento."""
import struct
import tempfile
import unittest
from pathlib import Path

import preconceito as p

# CRE minimo: humano, espaco de roteiro vazio em "general" e dialogo VICFAN1.
CRE = bytearray(0x2D0)
CRE[:8] = b"CRE V1.0"
CRE[0x270] = 128
CRE[0x271] = 1
CRE[0x272] = 1
CRE[0x2CC:0x2D4] = b"VICFAN1\0"
CRE[0x260:0x268] = b"NONE\0\0\0"

# DLG minimo: um estado cujo texto esta no offset 0x30.
DLG = bytearray(64)
DLG[:4] = b"DLG "
struct.pack_into("<2I", DLG, 8, 1, 0x14)
struct.pack_into("<I", DLG, 0x14, 0x30)
DLG[0x30:0x33] = b"Ola"


class JogoFake:
    """Duque do jogo com so o CRE e o DLG necessarios para uma fonte valida."""

    def __init__(self):
        self._cre = {"VICFAN1.CRE": bytes(CRE)}
        self._dlg = {"VICFAN1.DLG": bytes(DLG)}

    def nomes(self, tipo):
        if tipo == "CRE":
            return ["VICFAN1.CRE"]
        if tipo == "DLG":
            return ["VICFAN1.DLG"]
        if tipo == "ARE":
            return []
        return []

    def dado(self, nome):
        nome = nome.upper()
        if nome.endswith(".CRE"):
            return self._cre.get(nome)
        if nome.endswith(".DLG"):
            return self._dlg.get(nome)
        if nome in ("PDIALOG.2DA", "INTERDIA.2DA"):
            return b"2DA V1.0\n\n"
        return None


def tlk_fake(numero):
    return "texto da fala " + str(numero)


class TestDocumentoMutantes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(setattr, p, "DOCS", p.DOCS)
        p.DOCS = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def total_fontes(self):
        return sum(len(fontes) for _, _, fontes, _ in p.FALAS)

    def test_documento_retorna_falta_sem_a_fonte_valida(self):
        """Com a ferramenta certa, documento processa VICFAN1 0 e falta as outras fontes."""
        falta = p.documento(JogoFake(), tlk_fake)
        self.assertEqual(len(falta), self.total_fontes() - 1)
        self.assertNotIn(("VICFAN1", 0), falta)


if __name__ == "__main__":
    unittest.main()

"""test_novo.py - prova de mutantes"""
import unittest
import struct

import preconceito as p


def montar_cre(nome_dialogo, raca=1, ger=1, ea=128):
    """Cria um arquivo .cre valido com os parametros dados."""
    b = bytearray(0x300)
    b[0:8] = b"CRE V1.0"
    b[0x270] = ea
    b[0x271] = ger
    b[0x272] = raca
    b[0x2CC:0x2CC + 8] = nome_dialogo.encode("latin1")[:8].ljust(8, b"\0")
    return bytes(b)


def montar_are(offset_lista, qtd_atores, atores):
    """Cria um arquivo .are com atores.

    atores: lista de (nome, scripts_dict)
    """
    b = bytearray(0x400)
    b[0:4] = b"ARE "
    struct.pack_into("<I", b, 0x54, offset_lista)
    struct.pack_into("<H", b, 0x58, qtd_atores)
    for i, (nome, scripts) in enumerate(atores):
        base = offset_lista + i * 0x110
        b[base + 0x80:base + 0x80 + 8] = nome.encode("latin1")[:8].ljust(8, b"\0")
        for lugar, de in (("override", 0x50), ("general", 0x58), ("class", 0x60), ("race", 0x68), ("default", 0x70)):
            if lugar in scripts:
                b[base + de:base + de + 8] = scripts[lugar].encode("latin1")[:8].ljust(8, b"\0")
    return bytes(b)


class MockJogo:
    """Mock do objeto Jogo para testes sem arquivos de jogo reais."""
    def __init__(self, are_files, cre_files, dlg_names=None):
        self._are = are_files
        self._cre = cre_files
        self._dlg = dlg_names or []

    def nomes(self, tipo):
        if tipo == "ARE":
            return list(self._are.keys())
        if tipo == "CRE":
            return list(self._cre.keys())
        if tipo == "DLG":
            return self._dlg
        return []

    def dado(self, nome):
        if nome in self._are:
            return self._are[nome]
        if nome in self._cre:
            return self._cre[nome]
        return None


class TestOffsetSoma(unittest.TestCase):
    """Offset do segundo ator: soma vs subtracao."""

    def test_dois_atores_segundo_lido_no_offset_correto(self):
        are = montar_are(0x100, 2, [
            ("ATOR0", {}),
            ("ATOR1", {"override": "SCR1", "general": "SCR2"}),
        ])
        cre = montar_cre("ATOR1DLG")
        jogo = MockJogo(
            are_files={"AR0100.are": are},
            cre_files={"ATOR1.cre": cre},
            dlg_names=["ATOR1DLG.DLG"],
        )
        entra, fora = p.pessoas(jogo)
        self.assertEqual(len(entra), 1)
        self.assertEqual(entra[0][0], "ATOR1")
        self.assertEqual(entra[0][2], "race")


class TestOffsetGeneral(unittest.TestCase):
    """Offset 'general': 0x58 vs 89."""

    def test_offset_general_um_byte_deteta_script(self):
        are = montar_are(0x100, 1, [("ATOR1", {"general": "X"})])
        cre = montar_cre("ATOR1DLG")
        jogo = MockJogo(
            are_files={"AR0100.are": are},
            cre_files={"ATOR1.cre": cre},
            dlg_names=["ATOR1DLG.DLG"],
        )
        entra, fora = p.pessoas(jogo)
        self.assertEqual(len(entra), 1)
        self.assertEqual(entra[0][0], "ATOR1")
        self.assertEqual(entra[0][2], "race")


class TestLogicaDrow(unittest.TestCase):
    """Condicao drow: 'and' vs 'or'."""

    def test_and_nao_exclui_quando_apenas_raca_diferente(self):
        cre = montar_cre("HERODLG", raca=1)
        jogo = MockJogo(
            are_files={},
            cre_files={"HERO.cre": cre},
            dlg_names=["HERODLG.DLG"],
        )
        entra, fora = p.pessoas(jogo)
        self.assertEqual(len(entra), 1)
        self.assertEqual(entra[0][0], "HERO")


class TestCondicaoLivre(unittest.TestCase):
    """Lugar livre: 'not in' vs 'in'."""

    def test_lugar_nao_usado_eh_livre(self):
        are = montar_are(0x100, 1, [("ATOR1", {"override": "SCR1"})])
        cre = montar_cre("ATOR1DLG")
        jogo = MockJogo(
            are_files={"AR0100.are": are},
            cre_files={"ATOR1.cre": cre},
            dlg_names=["ATOR1DLG.DLG"],
        )
        entra, fora = p.pessoas(jogo)
        self.assertEqual(len(entra), 1)
        self.assertEqual(entra[0][0], "ATOR1")
        self.assertEqual(entra[0][2], "general")


if __name__ == "__main__":
    unittest.main()

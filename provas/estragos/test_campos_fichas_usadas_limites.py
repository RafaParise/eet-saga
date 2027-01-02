import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campos_fichas as F  # noqa: E402

import struct
import unittest


def area_valida_com_ator(ator):
    """AREAV1.0 com um ator na tabela de atores (offset 0x200, 1 entrada em 0x280)."""
    d = bytearray(0x300)
    d[:8] = b"AREAV1.0"
    struct.pack_into("<I", d, 0x54, 0x200)  # offset da tabela de atores
    struct.pack_into("<H", d, 0x58, 1)      # quantidade de atores
    d[0x200 + 0x80:0x200 + 0x88] = ator.ljust(8, b"\0")[:8]
    return bytes(d)


def area_invalida_com_ator(ator):
    """Mesma coisa, mas nao comeca com AREAV1.0."""
    d = bytearray(0x300)
    d[:8] = b"XXXXXXXX"
    struct.pack_into("<I", d, 0x54, 0x200)
    struct.pack_into("<H", d, 0x58, 1)
    d[0x200 + 0x80:0x200 + 0x88] = ator.ljust(8, b"\0")[:8]
    return bytes(d)


class LeitorFake:
    def __init__(self, areas, cre):
        self._areas = areas
        self._cre = cre

    def nomes(self, ext):
        if ext == "are":
            return list(self._areas)
        if ext == "cre":
            return list(self._cre)
        return []

    def ler(self, nome, ext):
        if ext == "are":
            return self._areas[nome]
        return b""


class TestUsadas(unittest.TestCase):
    def test_de_nove_bytes_ignora_area_valida(self):
        # Linha certa: d[:8] == b"AREAV1.0" casa na area valida e inclui o ator.
        # Estrago d[:9] == b"AREAV1.0" nunca casa (9 bytes contra 8): a area e ignorada.
        l = LeitorFake({"AREA1": area_valida_com_ator(b"goblin")}, ["goblin"])
        self.assertEqual(F.usadas(l), {"goblin"})

    def test_diferente_processa_area_invalida(self):
        # Linha certa ignora area que nao comeca com AREAV1.0.
        # Estrago d[:8] != b"AREAV1.0" processa essa area e inclui o ator lido.
        l = LeitorFake({"AREA1": area_invalida_com_ator(b"goblin")}, ["goblin"])
        self.assertEqual(F.usadas(l), set())


if __name__ == "__main__":
    unittest.main()

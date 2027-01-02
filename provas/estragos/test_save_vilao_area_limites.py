import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import save_vilao as s  # noqa: E402


def make_gam(protagonist_index, areas):
    """
    Cria um BALDUR.gam com n membros na equipe.
    protagonist_index: qual índice (0-based) tem ordem 0 (protagonista).
    areas: lista de 8 bytes para cada membro.
    A função area() lê do array de fichas em o + 0x160*i + 0x18 (não do CRE).
    """
    n = len(areas)
    # Tamanho: header 0x100 + n * 0x160 (array de fichas) + n * 0x300 (fichas CRE)
    size = 0x100 + n * 0x160 + n * 0x300
    g = bytearray(size)
    g[:8] = b"GAMEV2.0"
    # Em 0x20: offset do array de fichas (0x100) e número de membros
    struct.pack_into("<II", g, 0x20, 0x100, n)
    # Reputação da equipe em 0x54 (valor * 10)
    struct.pack_into("<I", g, 0x54, 10)

    for i in range(n):
        ordem = 0 if i == protagonist_index else i + 1  # protagonista tem ordem 0
        cre_offset = 0x100 + 2 * 0x160 + i * 0x300  # offset do CRE na ficha i
        # Entrada no array de fichas: ordem (uint16) em +2, offset CRE (uint32) em +4
        struct.pack_into("<HI", g, 0x100 + i * 0x160 + 2, ordem, cre_offset)
        # Ficha CRE: assinatura "CRE " no início
        g[cre_offset:cre_offset + 4] = b"CRE "
        # Alinhamento em cre_offset + 0x27B (para ler() funcionar)
        g[cre_offset + 0x27B] = 0x11 if i != protagonist_index else 0x33
        # Reputação na ficha em cre_offset + 0x44
        g[cre_offset + 0x44] = 10
        # Área no array de fichas (onde area() lê): offset 0x18 a 0x20 da entrada
        g[0x100 + i * 0x160 + 0x18:0x100 + i * 0x160 + 0x20] = areas[i]

    return bytes(g)


class TestAreaMutations(unittest.TestCase):
    """Testes que pegam mutações na função area()."""

    def test_area_retorna_exatos_8_bytes_protagonista_indice_1(self):
        """Mutações 1 e 2: fim da fatia errado (0x160+i ou 33) devolve 9 bytes ou lixo quando protagonista não está no índice 0."""
        # 3 membros, protagonista no índice 1
        areas = [b"AREA0000", b"AREA1111", b"AREA2222"]
        g = make_gam(protagonist_index=1, areas=areas)
        resultado = s.area(g)
        # Deve retornar exatamente os 8 bytes do protagonista (índice 1)
        self.assertEqual(resultado, b"AREA1111")
        self.assertEqual(len(resultado), 8)

    def test_area_protagonista_indice_2_fatia_negativa_m3(self):
        """Mutações 3: sinal trocado na fatia (o - 0x160*i) devolve lixo quando protagonista está no índice 2."""
        areas = [b"AREA0000", b"AREA1111", b"AREA2222"]
        g = make_gam(protagonist_index=2, areas=areas)
        resultado = s.area(g)
        self.assertEqual(resultado, b"AREA2222")
        self.assertEqual(len(resultado), 8)

if __name__ == "__main__":
    unittest.main()

import unittest
import struct
import posicoes_livres as pl


def criar_gam(atores):
    # atores: list of (area_name, x, y)
    n = len(atores)
    p = 0x40 # Start actor list after header
    size = p + n * 352
    g = bytearray(size)
    
    # Set p and n at 0x30
    struct.pack_into("<II", g, 0x30, p, n)
    
    for i, (area, x, y) in enumerate(atores):
        offset = p + 352 * i
        # Area name at offset 24
        area_bytes = area.encode("latin-1")[:8]
        g[offset + 24 : offset + 24 + len(area_bytes)] = area_bytes
        # Coordinates at offset 32
        struct.pack_into("<HH", g, offset + 32, x, y)
        
    return bytes(g)


class TestEstragos(unittest.TestCase):
    def test_estrago_1_offset_p_n(self):
        # Linha 58: p, n devem ser lidos em 0x30 (48), não em 49.
        g = criar_gam([("area1", 100, 200)])
        self.assertEqual(pl.gente_do_gam(g, "area1"), [(100, 200)])

    def test_estrago_4_filtra_area_igual(self):
        # Linha 59: filtra com == area, não com != area.
        g = criar_gam([("area1", 100, 200), ("area2", 300, 400)])
        self.assertEqual(pl.gente_do_gam(g, "area1"), [(100, 200)])


if __name__ == "__main__":
    unittest.main()

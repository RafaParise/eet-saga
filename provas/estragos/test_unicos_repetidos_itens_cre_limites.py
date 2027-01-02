import unittest
import struct
import unicos_repetidos as u


class TesteEstragos(unittest.TestCase):
    def build_cre(self, items, death_var_bytes):
        d = bytearray(0x400)
        d[0:8] = b"CRE V1.0"
        d[0x280:0x2A0] = death_var_bytes.ljust(32, b"\0")
        o = 0x2D4
        q = len(items)
        struct.pack_into("<II", d, 0x2BC, o, q)
        for i, (res_name, flags) in enumerate(items):
            p = o + i * 20
            d[p:p + 8] = res_name.encode("latin-1").ljust(8, b"\0")
            struct.pack_into("<I", d, p + 0x10, flags)
        return bytes(d)

    def test_estrago_1_bit_cair(self):
        # Flags=1: bit 1 set, bit 4 (0x8) not set.
        # Certa: not (1 & 8) -> True (cai). Estragada: not (1 & 9) -> False (nao cai).
        items = [("item1", 1)]
        d = self.build_cre(items, b"death")
        v, morte = u.itens_cre(d)
        self.assertEqual(v[0][1], True, "item deveria cair")

    def test_estrago_2_loop_itens(self):
        # range(o, o + 20 * q, 20) vs range(o, o + 20 + q, 20).
        # Com 3 itens, certa lê 3; estragada lê 20+3=23 bytes depois de o, ou seja 1 item.
        items = [("item1", 0), ("item2", 0), ("item3", 0)]
        d = self.build_cre(items, b"death")
        v, morte = u.itens_cre(d)
        self.assertEqual(len(v), 3, "deveria ler 3 itens")

    def test_estrago_3_morte_var(self):
        # res(d[0x280:0x2A0]) vs res(d[0x280:673]).
        # 0x2A0 = 672, 673 = 0x2A1: estragada lê um byte a mais.
        # Coloca 'b' no byte 33 (índice 32) para diferenciar.
        death_var = b"a" * 32 + b"b"
        d = self.build_cre([], death_var)
        v, morte = u.itens_cre(d)
        self.assertEqual(morte, "a" * 32, "nome da morte incorreto")


if __name__ == "__main__":
    unittest.main()

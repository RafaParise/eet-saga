import struct
import unittest
import elemento_da_magia as m


def _montar(o=100, n=1, f=200, cabecalhos=None):
    # Buffer size: main header (8 bytes) + item headers (54 bytes per item) + data (48 * q per item)
    # To be safe, use 300 bytes.
    d = bytearray(300)
    struct.pack_into("<IHI", d, 100, o, n, f)
    for h, q, i, valor, dados in (cabecalhos or []):
        struct.pack_into("<HH", d, h + 30, q, i)
        struct.pack_into("<H", d, h + 38, valor)
        for k in range(i, i + q):
            pos = f + 48 * k
            d[pos:pos + 48] = dados
    return bytes(d)


class TestCabecas(unittest.TestCase):
    def test_cabecas_offset_de_leitura_0x64(self):
        # Estrago linha 69: 0x64 -> 101. Com o=100 nos bytes 100-103, a linha
        # certa lê o=100; a estragada lê dos bytes 101-104 (o enorme) e retorna [].
        d = _montar(cabecalhos=[(100, 1, 0, 42, b"A" * 48)])
        self.assertEqual(m.cabecas(d), [(42, [b"A" * 48])])

    def test_cabecas_um_somente_cabecalho(self):
        # Estrago linha 71: 40*n -> 41*n. Com n=1, a certa itera apenas h=100;
        # a estragada itera h=100 e h=140 (se h+40 couber), acrescentando um
        # cabeçalho extra lido de zeros.
        d = _montar(cabecalhos=[(100, 1, 0, 42, b"A" * 48), (140, 0, 0, 0, b"")])
        self.assertEqual(m.cabecas(d), [(42, [b"A" * 48])])

if __name__ == "__main__":
    unittest.main()

"""Testes para ler_portas: pega estragos em offset de leitura e cálculo de casas."""
import struct
import unittest

import porta_dimensional as pd


def _make_buffer():
    """Buffer .are com 1 porta cujos campos são controlados."""
    buf = bytearray(0x20000)
    buf[0:8] = b"AREAV1.0"
    struct.pack_into("<II", buf, 0xA4, 1, 0x100)
    struct.pack_into("<I", buf, 0x7C, 0x1000)
    struct.pack_into("<I", buf, 0x128, 2)  # marca TRANCADA
    # r+0x48 = 0x148: valores corretos
    struct.pack_into("<IHHI", buf, 0x148, 10, 2, 2, 20)
    # r-0x48 = 0xB8: valores DIFERENTES (para pegar o estrago)
    struct.pack_into("<IHHI", buf, 0xB8, 0, 0, 0, 0)
    buf[0x178:0x180] = b"key01\0\0\0"
    struct.pack_into("<I", buf, 0x18C, 50)
    buf[0x100:0x120] = b"PortaTeste\0" + b"\0" * 21
    # casas abertas: índices 10,11
    struct.pack_into("<HH", buf, 0x1000 + 4 * 10, 100, 200)
    struct.pack_into("<HH", buf, 0x1000 + 4 * 11, 101, 200)
    # casas fechadas: índices 20,21
    struct.pack_into("<HH", buf, 0x1000 + 4 * 20, 300, 400)
    struct.pack_into("<HH", buf, 0x1000 + 4 * 21, 301, 400)
    return bytes(buf)


class TestLerPortas(unittest.TestCase):
    def test_offset_correto_le_dados_certos(self):
        """O offset r+0x48 lê ia,na,nf,if_ corretamente."""
        d = _make_buffer()
        portas = pd.ler_portas(d)
        self.assertEqual(len(portas), 1)
        p = portas[0]
        self.assertEqual(p["nome"], "PortaTeste")
        self.assertEqual(p["marca"], 2)
        self.assertEqual(p["chave"], "key01")
        self.assertEqual(p["dif"], 50)
        self.assertTrue(p["presa"])
        self.assertEqual(p["aberta"], [(100, 200), (101, 200)])
        self.assertEqual(p["fechada"], [(300, 400), (301, 400)])

    def test_estrago_offset_r_menos_0x48(self):
        """O estrago na linha 37 (r-0x48) muda o resultado."""
        d = _make_buffer()
        portas = pd.ler_portas(d)
        # Com código correto: lê de 0x148 -> ia=10, na=2 -> casas 10,11
        # Com estrago: leria de 0xB8 -> ia=0, na=0 -> casas vazias
        self.assertEqual(portas[0]["aberta"], [(100, 200), (101, 200)])

if __name__ == "__main__":
    unittest.main()

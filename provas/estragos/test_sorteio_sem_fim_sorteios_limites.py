import struct
import unittest

import sorteio_sem_fim as s

P = {"fraco": 1, "forte": 50, "rdkobold": None}.get


def _area_dois_pontos():
    d = bytearray(0x100 + 400 + 0xE4)
    d[:8] = b"AREAV1.0"
    struct.pack_into("<II", d, 0x60, 0x100, 2)
    d[0x100 + 0x24:0x100 + 0x29] = b"FRAKO"
    d[0x100 + 0x2C:0x100 + 0x31] = b"FORTE\0\0\0"
    struct.pack_into("<HHHH", d, 0x100 + 0x74, 2, 300, 6, 0x60)
    struct.pack_into("<HH", d, 0x100 + 0x98, 0, 9)
    d[0x1C8 + 0x24:0x1C8 + 0x29] = b"GOBLIN"
    d[0x1C8 + 0x2C:0x1C8 + 0x31] = b"ORCO\0\0\0\0\0"
    struct.pack_into("<HHHH", d, 0x1C8 + 0x74, 2, 300, 6, 0x60)
    struct.pack_into("<HH", d, 0x1C8 + 0x98, 0, 9)
    return bytes(d)


def _area_sem_descanso():
    d = bytearray(0x100 + 200 + 0xE4)
    d[:8] = b"AREAV1.0"
    struct.pack_into("<II", d, 0x60, 0, 1)
    d[0x100 + 0x24:0x100 + 0x29] = b"FRAKO"
    d[0x100 + 0x2C:0x100 + 0x31] = b"FORTE\0\0\0"
    struct.pack_into("<HHHH", d, 0x100 + 0x74, 2, 300, 6, 0x60)
    struct.pack_into("<HH", d, 0x100 + 0x98, 0, 9)
    d[0xA6] = 1
    return bytes(d)


def _area_com_descanso():
    d = bytearray(0x1C8 + 0xE4)
    d[:8] = b"AREAV1.0"
    struct.pack_into("<II", d, 0x60, 0x1C8, 0)
    struct.pack_into("<I", d, 0xC0, 0x1C8)
    d[0x1C8 + 0x48:0x1C8 + 0x4D] = b"FRAKO"
    struct.pack_into("<HH", d, 0x1C8 + 0x98, 1, 42)
    struct.pack_into("<H", d, 0x1C8 + 0xA6, 1)
    return bytes(d)


def _area_q_onze():
    d = bytearray(0x100 + 200 + 0xE4)
    d[:8] = b"AREAV1.0"
    struct.pack_into("<II", d, 0x60, 0x100, 1)
    d[0x100 + 0x24:0x100 + 0x29] = b"FRAKO"
    d[0x100 + 0x2C:0x100 + 0x31] = b"FORTE\0\0\0"
    struct.pack_into("<HHHH", d, 0x100 + 0x74, 11, 300, 6, 0x60)
    for i in range(11):
        d[0x100 + 0x98 + i] = i
    return bytes(d)


def _area_descanso_modo_em_o_mais_0xac():
    d = bytearray(0x300)
    d[:8] = b"AREAV1.0"
    struct.pack_into("<I", d, 0xC0, 0x200)
    struct.pack_into("<H", d, 0x200 + 0xA6, 1)
    struct.pack_into("<HH", d, 0x200 + 0x98, 1, 42)
    struct.pack_into("<H", d, 0x200 + 0xAC, 0x60)
    struct.pack_into("<H", d, 0x200 - 0xAC, 0x20)
    d[0x200 + 0x48:0x200 + 0x4D] = b"FRAKO"
    return bytes(d)


class TestSorteioSemFimMutantes(unittest.TestCase):
    def test_segundo_ponto_usa_offset_certo(self):
        resultado = list(s.sorteios("x", _area_dois_pontos()))
        self.assertEqual(resultado[1][0], "x ponto 1")
        self.assertEqual(resultado[1][3], ["goblin", "orco"])

    def test_sem_descanso_quando_o_eh_zero(self):
        resultado = list(s.sorteios("x", _area_sem_descanso()))
        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0][0], "x ponto 0")

    def test_descanso_usa_verba_em_o_mais_0xac(self):
        resultado = list(s.sorteios("x", _area_com_descanso()))
        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0][0], "x descanso")
        self.assertEqual(resultado[0][1], 42)

    def test_pesos_limita_a_dez_mesmo_com_q_maior(self):
        resultado = list(s.sorteios("x", _area_q_onze()))
        self.assertEqual(len(resultado[0][4]), 10)

    def test_descanso_modo_0x60_vs_0x20(self):
        resultado = list(s.sorteios("x", _area_descanso_modo_em_o_mais_0xac()))
        # modo 0x60 no descanso: sorteia até caber; modo 0x20: pesos[0] != 0 impede re-sorteio
        self.assertEqual(resultado[0][2], 0x60)
        self.assertEqual(len(resultado[0][4]), 1)  # pesos[0]=1 -> só a primeira




if __name__ == "__main__":
    unittest.main()

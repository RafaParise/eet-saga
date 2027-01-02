"""test_novo.py - provas de mutacao para mapa.defeitos"""
import struct

import unittest

import mapa


def wmp(tamanho, bam, areas, ligacoes=b""):
    c = bytearray(0x10 + 0xB8)
    struct.pack_into("<8sII", c, 0, b"WMAPV1.0", 1, 0x10)
    ao = len(c)
    lo = ao + mapa.AREA * len(areas)
    struct.pack_into("<8sII", c, 0x10, b"WORLDMAP", *tamanho)
    struct.pack_into("<IIII8s", c, 0x10 + 0x20, len(areas), ao, lo, len(ligacoes) // mapa.LIGACAO, bam)
    for n, marca, icone, x, y, texto in areas:
        a = bytearray(mapa.AREA)
        a[:8] = n.encode().ljust(8, b"\0")
        struct.pack_into("<5I", a, 0x30, marca, icone, x, y, texto)
        c += a
    return bytes(c) + ligacoes


class TestDefeitosMutantes(unittest.TestCase):

    def test_tamanho_diferente_com_areas_iguais_é_defeito(self):
        antigo = wmp((100, 50), b"MAPICONS", [("AR1", 3, 1, 10, 20, 700)], b"L" * mapa.LIGACAO)
        agora = wmp((100, 50), b"MAPICONS", [("AR1", 3, 1, 10, 20, 700)], b"L" * mapa.LIGACAO + b"X")
        self.assertEqual(mapa.defeitos(antigo, agora), ["as areas ou as ligacoes nao sao as do mapa de antes"])

    def test_x_igual_a_um_nao_é_defeito_no_original(self):
        antigo = wmp((100, 50), b"MAPICONS", [("AR1", 3, 1, 10, 20, 700)], b"L" * mapa.LIGACAO)
        agora = wmp((100, 50), b"MAPICONS", [("AR1", 3, 1, 1, 20, 700)], b"L" * mapa.LIGACAO)
        self.assertEqual(mapa.defeitos(antigo, agora), [])

    def test_um_byte_extra_na_ligacao_nao_é_defeito_no_original(self):
        # 217 bytes de ligacoes: 216 iguais + 1 diferente; nl=1 em ambos; mesmo tamanho total
        lig_antigo = b"A" * 216 + b"X"
        lig_agora = b"A" * 216 + b"Y"
        antigo = wmp((100, 50), b"MAPICONS", [("AR1", 3, 1, 10, 20, 700)], lig_antigo)
        agora = wmp((100, 50), b"MAPICONS", [("AR1", 3, 1, 10, 20, 700)], lig_agora)
        self.assertEqual(mapa.defeitos(antigo, agora), [])


if __name__ == "__main__":
    unittest.main()

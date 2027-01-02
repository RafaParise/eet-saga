import struct
import unittest
import posicoes_livres as pl

class TestesLerBusca(unittest.TestCase):
    def test_erro_bits_invalido(self):
        # bits=16, comp=False. Correto: levanta ValueError. Bug: nao levanta.
        b = b"BM" + struct.pack("<IIIIiiHHI", 0, 0, 118, 40, 1, 1, 1, 16, 0)
        with self.assertRaises(ValueError):
            pl.ler_busca(b)

    def test_passo_usa_largura_correta_em_duas_linhas(self):
        # larg=8, bits=4, alt=-2 (duas linhas, de baixo para cima).
        # Correto: passo=4. Estragado: passo=8.
        # Com passo=8, a segunda linha le a partir do byte 8 em vez do byte 4.
        larg, bits, alt = 8, 4, -2
        # linha 0 (baixo): bytes 0-3 -> pixels 1,1,2,2,3,3,4,4
        # linha 1 (cima): bytes 4-7 -> pixels 5,5,6,6,7,7,8,8
        dados = bytes([0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77, 0x88])
        b = b"BM" + struct.pack("<IIIIiiHHI", 0, 0, 118, 40, larg, alt, 1, bits, 0)
        b = b.ljust(118, b"\0") + dados

        # Resultado esperado (alt < 0 retorna linhas na ordem do arquivo: baixo para cima)
        # [[1,1,2,2,3,3,4,4], [5,5,6,6,7,7,8,8]]
        self.assertEqual(pl.ler_busca(b), [[1, 1, 2, 2, 3, 3, 4, 4], [5, 5, 6, 6, 7, 7, 8, 8]])

if __name__ == "__main__":
    unittest.main()

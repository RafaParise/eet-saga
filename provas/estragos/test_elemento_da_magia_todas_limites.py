"""prova que cada estrago em todas() muda o resultado para alguma entrada"""
import struct
import unittest

import elemento_da_magia as m


class _Leitor:
    """leitor minimo: nomes sem extensao, ler devolve os bytes do .spl em memoria"""
    def __init__(self, arquivos):
        self._a = arquivos

    def nomes(self, ext):
        return sorted(self._a)

    def ler(self, nome, ext):
        return self._a.get(nome, b"")


def spl(brilho, tamanho=200, campo2=0):
    """monta um .spl falso com brilho em 0x22 e outro campo em 0x24"""
    d = bytearray(tamanho)
    struct.pack_into("<H", d, 0x22, brilho)
    struct.pack_into("<H", d, 0x24, campo2)
    return bytes(d)


class TestTodasEstragos(unittest.TestCase):
    def test_estrago_not_in_brilho_deixa_de_listar_magia_da_escola(self):
        # brilho 9 (necromancia) esta em BRILHO: com 'not in' a magia some
        l = _Leitor({"magia9": spl(9)})
        self.assertEqual(m.todas(l), ["magia9"])

    def test_estrago_campo1_em_vez_de_campo0_confunde_brilho(self):
        # 0x22 = 9 (em BRILHO), 0x24 = 1 (fora de BRILHO): certo lista, estragado nao
        l = _Leitor({"magia": spl(9, campo2=1)})
        self.assertEqual(m.todas(l), ["magia"])

    def test_estrago_tamanho_115_exige_um_byte_a_mais(self):
        # 0x72 = 114 bytes: certo aceita, estragado (>=115) rejeita
        l = _Leitor({"magia": spl(9, tamanho=0x72)})
        self.assertEqual(m.todas(l), ["magia"])


if __name__ == "__main__":
    unittest.main()

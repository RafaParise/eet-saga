"""Testes para vestidos() que reprovam estragos"""
import struct
import unittest
import chefes_presos as c


def montar_cre(tamanho=800, s=0x100, i=0x200, n=1, equipamentos=None):
    """Cria um CRE com tamanho, s, i, n dados.
    equipamentos: dict {posicao_em_EQUIPADOS: k} ou None para todos -1"""
    d = bytearray(tamanho)
    d[0x2B8:0x2BC] = struct.pack("<III", s, i, n)
    if equipamentos is None:
        equipamentos = {}
    for e in c.EQUIPADOS:
        k = equipamentos.get(e, -1)
        d[s + 2 * e:s + 2 * e + 2] = struct.pack("<h", k)
    return bytes(d)


class TesteVestidosEstragos(unittest.TestCase):
    def test_vestidos_item_valido_posicao_zero(self):
        """Item vestido na posicao 0 deve ser retornado"""
        d = montar_cre(equipamentos={0: 0})
        d = bytearray(d)
        d[0x200:0x208] = b"item0001"
        self.assertEqual(c.vestidos(bytes(d)), ["item0001"])

    def test_vestidos_bounds_exato(self):
        """Quando s + 2*e + 2 == len(d), versao certa lê, estragada nao"""
        d = montar_cre(tamanho=800, s=798, i=0, n=1, equipamentos={0: 0})
        d = bytearray(d)
        d[0:8] = b"item0001"
        self.assertEqual(c.vestidos(bytes(d)), ["item0001"])

    def test_vestidos_offset_negativo(self):
        """Quando s - 2*e aponta para k invalido, item nao deve ser retornado"""
        d = montar_cre(s=10, i=100, n=1, equipamentos={1: 0})
        d = bytearray(d)
        d[8:10] = struct.pack("<h", -1)  # versao estragada le k=-1 aqui
        d[100:108] = b"item0001"
        self.assertEqual(c.vestidos(d), ["item0001"])

    def test_vestidos_limite_exato(self):
        """Quando i + 20*k + 8 == len(d), versao certa lê, estragada nao"""
        d = montar_cre(tamanho=800, s=0x100, i=792, n=1, equipamentos={0: 0})
        d = bytearray(d)
        d[792:800] = b"item0001"
        self.assertEqual(c.vestidos(bytes(d)), ["item0001"])

    def test_vestidos_multiplicador_vinte(self):
        """Com k=1, 20*k != 21*k, leitura do nome esta em lugar diferente"""
        d = montar_cre(tamanho=800, s=0x100, i=0x200, n=2, equipamentos={0: 1})
        d = bytearray(d)
        # versao certa le em i + 20*1 = 532 ate 540
        d[532:540] = b"item0001"
        # versao estragada le em i + 21*1 = 533 ate 540 (7 bytes, shift de 1)
        self.assertEqual(c.vestidos(bytes(d)), ["item0001"])

    def test_vestidos_limite_mais_estrito(self):
        """Linha 51: < vs <=, quando i+20k+8 == len(d) a certa inclui, estragada exclui"""
        d = montar_cre(tamanho=800, s=0x100, i=792, n=1, equipamentos={0: 0})
        d = bytearray(d)
        # i + 20*0 + 8 = 792 + 8 = 800 = len(d)
        # certa: 800 <= 800 = True, le d[792:800]
        # estragada: 800 < 800 = False, NAO le
        d[792:800] = b"12345678"
        self.assertEqual(c.vestidos(bytes(d)), ["12345678"])


if __name__ == "__main__":
    unittest.main()

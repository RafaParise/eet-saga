import struct
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import arremesso_variantes as av
from lojas_itens import ler_sto


def montar_itm(cat=0x19, enc=1):
    """ITM valido com um ataque a distancia (tipo 2)."""
    d = bytearray(0x72 + 0x38)
    d[:4] = b"ITM "
    struct.pack_into("<H", d, 0x1C, cat)
    struct.pack_into("<IIHIHH", d, 0x60, enc, 0x72, 1, 0x72 + 0x38, 0, 0)
    d[0x72] = 2  # ataque a distancia
    return bytes(d)


def montar_sto(infinito=True, flag_compra=True, nono_byte=b"STORV1.0"):
    """STORV1.0 com um item."""
    d = bytearray(0x44 + 28)
    d[:9] = nono_byte
    struct.pack_into("<Ii", d, 8, 0, 0)  # tipo, nome
    struct.pack_into("<I", d, 0x10, 1 if flag_compra else 0)  # flag de compra
    struct.pack_into("<II", d, 0x34, 0x2C, 1)  # offset dos itens, numero de itens
    d[0x2C:0x34] = b"item0000"  # nome do item (8 bytes)
    struct.pack_into("<II", d, 0x2C + 20, 10, 1 if infinito else 0)  # estoque, infinito
    return bytes(d)


class MockLeitor:
    def __init__(self, itens_dados, sto_dados):
        self.itens_dados = itens_dados  # {nome: bytes}
        self.sto_dados = sto_dados  # {nome: bytes}
    def nomes(self, ext):
        if ext == "itm":
            return list(self.itens_dados.keys())
        if ext == "sto":
            return list(self.sto_dados.keys())
        return []
    def ler(self, nome, ext):
        if ext == "itm":
            return self.itens_dados.get(nome, b"")
        if ext == "sto":
            return self.sto_dados.get(nome, b"")
        return b""


class TestEstragos(unittest.TestCase):
    """Testes que detectam mutantes na funcao levantar."""

    def test_estrago_1_comprimento_sto_errado(self):
        """Estrago 1: d[:9] em vez de d[:8]. STORV1.0 com 9o byte diferente e ignorado pelo estrago."""
        itm = montar_itm()
        # STO com 9o byte diferente de 'STORV1.0' -> estrago ignora, codigo certo aceita
        sto = montar_sto(nono_byte=b"STORV1.0X")
        l = MockLeitor({"item0000": itm}, {"test_sto": sto})
        itens, vende, sem = av.levantar(l)
        # Codigo certo: STO valido, item aparece em vende
        self.assertIn("test_sto", vende.get("?", {}).get("item0000", {}))
        # Se o estrago estivesse ativo, o STO seria ignorado e vende estaria vazio

    def test_estrago_2_operador_logico_errado(self):
        """Estrago 2: 'and' em vez de 'or'. STO valido sem flag de compra e aceito pelo estrago."""
        itm = montar_itm()
        # STO valido (8 bytes corretos) mas sem flag de compra -> codigo certo ignora
        sto = montar_sto(flag_compra=False)
        l = MockLeitor({"item0000": itm}, {"test_sto": sto})
        itens, vende, sem = av.levantar(l)
        # Codigo certo: STO sem flag de compra e ignorado, vende vazio
        self.assertEqual(vende, {})
        # Se o estrago estivesse ativo ('and'), o STO seria processado e item apareceria em vende

    def test_estrago_3_indice_errado(self):
        """Estrago 3: ler_sto(d)[3] em vez de ler_sto(d)[2]. IndexError no estrago."""
        d = montar_sto()
        resultado = ler_sto(d)
        self.assertEqual(len(resultado), 3)
        # Verificamos que o terceiro elemento e' a lista de itens (index 2)
        itens = resultado[2]
        self.assertEqual(len(itens), 1)
        self.assertEqual(itens[0][0], "item0000")  # nome do item como string
        self.assertEqual(itens[0][1], 10)  # estoque
        self.assertTrue(itens[0][2])  # infinito


if __name__ == "__main__":
    unittest.main()

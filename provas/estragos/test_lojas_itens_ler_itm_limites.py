import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lojas_itens as li  # noqa: E402


def _buffer(tamanho, o, n, ataques):
    """Monta um buffer de itm com o, n na cabeca de ataques e bytes nos ataques."""
    d = bytearray(tamanho)
    struct.pack_into("<IH", d, 0x64, o, n)
    for i, valor in enumerate(ataques):
        d[o + 0x38 * i] = valor
    return bytes(d)


class LerItm(unittest.TestCase):
    def test_ignora_ataque_que_nao_cabe_no_arquivo(self):
        # linha 51: certa usa o + 0x38*i < len(d); estragada usa o - 0x38*i < len(d)
        # n=2, o=0x72, len=0xAA: o ataque 1 (indice 0xAA) nao cabe; a certa descarta,
        # a estragada tenta ler d[0xAA] e estoura.
        d = _buffer(0xAA, 0x72, 2, [2])
        i = li.ler_itm(d)
        self.assertTrue(i["arremesso"])

    def test_ataque_de_arremesso_no_segundo_slot(self):
        # linha 51: certa usa o + 56*i; estragada usa o + 57*i
        # len=0xAB: o ataque 1 (indice 0xAA) cabe para a certa, a estragada descarta.
        d = _buffer(0xAB, 0x72, 2, [1, 2])
        i = li.ler_itm(d)
        self.assertTrue(i["arremesso"])

    def test_duas_maos_falso_com_flag_01(self):
        # linha 53: certa usa flags & 2; estragada usa flags & 3
        d = bytearray(0x72)
        struct.pack_into("<IH", d, 0x18, 1, 0x19)
        i = li.ler_itm(bytes(d))
        self.assertFalse(i["duas_maos"])

    def test_corpo_reconhece_ataque_1(self):
        # linha 53: certa usa 1 in ataques; estragada usa 2 in ataques
        d = _buffer(0xAA, 0x72, 1, [1])
        i = li.ler_itm(d)
        self.assertTrue(i["corpo"])


if __name__ == "__main__":
    unittest.main()

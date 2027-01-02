"""provas de mutacao para dialogo"""
import struct
import unittest

import despedidas_do_tob as d


def _cabecalho(b, ns, oe, ot):
    struct.pack_into("<10I", b, 8, ns, oe, 0, ot, 0, 0, 0, 0, 0, 0)


def _estado(b, oe, i, ref, f, c, g):
    struct.pack_into("<4i", b, oe + 16 * i, ref, f, c, g)


def _saida(b, ot, k, fl, alvo=None, indice=0):
    struct.pack_into("<I4i", b, ot + 32 * k, fl, 0, 0, 0, 0)
    if alvo is not None:
        b[ot + 32 * k + 20:ot + 32 * k + 28] = alvo
        struct.pack_into("<i", b, ot + 32 * k + 28, indice)


class TestDialogoMutantes(unittest.TestCase):
    def test_cabecalho_usa_offset_oito_na_leitura_dos_campos(self):
        b = bytearray(80)
        _cabecalho(b, 1, 48, 100)
        _estado(b, 48, 0, 0, 0, 0, -1)
        self.assertEqual(d.dialogo(bytes(b)), [("", 0, [])])

    def test_estados_usam_stride_dezesseis_entre_si(self):
        b = bytearray(80)
        _cabecalho(b, 2, 48, 100)
        _estado(b, 48, 0, 0, 0, 0, -1)
        _estado(b, 48, 1, 0, 0, 0, -1)
        self.assertEqual(d.dialogo(bytes(b)), [("", 0, []), ("", 0, [])])

    def test_alvo_da_saida_le_de_ot_mais_32k_mais_vinte(self):
        b = bytearray(140)
        _cabecalho(b, 1, 48, 100)
        _estado(b, 48, 0, 0, 0, 1, -1)
        _saida(b, 100, 0, 0, alvo=b"AR4000\0", indice=0)
        self.assertEqual(
            d.dialogo(bytes(b)),
            [("", 0, [("", "", ("ar4000", 0), -1)])],
        )

    def test_indice_do_estado_alvo_le_de_ot_mais_32k_mais_vinte_oito(self):
        b = bytearray(140)
        _cabecalho(b, 1, 48, 100)
        _estado(b, 48, 0, 0, 0, 1, -1)
        _saida(b, 100, 0, 0, alvo=b"AR4000\0", indice=7)
        self.assertEqual(
            d.dialogo(bytes(b)),
            [("", 0, [("", "", ("ar4000", 7), -1)])],
        )


if __name__ == "__main__":
    unittest.main()

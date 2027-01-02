import struct
import tempfile
import unittest
from pathlib import Path

import furia_animal as p


def _monta(fo, efeito):
    """Escreve um binario minimo: fo em 0x6A, efeito a partir de fo (fo > 0x6A, nao colide)."""
    dados = bytearray(fo + len(efeito))
    struct.pack_into("<I", dados, 0x6A, fo)
    dados[fo:fo + len(efeito)] = efeito
    return bytes(dados)


def _efeito(op=3, p1=1, p2=0, s=6, ma=5, mi=0, recurso="LOUCURAS"):
    """48 bytes de um efeito (passo 0x30)."""
    e = bytearray(48)
    struct.pack_into("<H", e, 0, op)
    struct.pack_into("<iI", e, 4, p1, p2)
    struct.pack_into("<I", e, 14, s)
    e[18] = ma
    e[19] = mi
    rec = recurso.encode("latin-1")
    e[20:20 + len(rec)] = rec
    return bytes(e)


ESPERADO = [(3, 1, 0, 6, 5, 0, "loucuras")]


class TestEfeitosEstragos(unittest.TestCase):
    def test_linha_18_fo_lido_em_0x6a_nao_em_107(self):
        # 0x6A = 106; o estragado le fo em 107. Com byte 107 = 0, fo estragado = 0
        # e o loop comeca no lixo, nao no efeito real.
        with tempfile.TemporaryDirectory() as d:
            caminho = f"{d}/a.spl"
            fo = 0x70
            Path(caminho).write_bytes(_monta(fo, _efeito()))
            b = Path(caminho).read_bytes()
            self.assertEqual(list(p.efeitos(b)), ESPERADO)

    def test_linha_19_loop_para_em_len_menos_0x2f(self):
        # O certo para antes do lixo; o estragado (+ 0x2F) le um efeito extra de lixo.
        with tempfile.TemporaryDirectory() as d:
            caminho = f"{d}/a.spl"
            fo = 0x70
            dados = bytearray(_monta(fo, _efeito()))
            dados += b"\x00" * 47  # lixo abaixo de um efeito completo
            Path(caminho).write_bytes(dados)
            b = Path(caminho).read_bytes()
            self.assertEqual(list(p.efeitos(b)), ESPERADO)

    def test_linha_20_p1_e_p2_lidos_em_o_mais_4(self):
        # o+5 vs o+4 desloca p1/p2 em um byte: byte em o+5 muda so o estragado.
        with tempfile.TemporaryDirectory() as d:
            caminho = f"{d}/a.spl"
            fo = 0x70
            e = bytearray(_efeito(p1=1, p2=0))
            e[12] = 1  # p2 certo = 0 (bytes o+8..o+11); p2 estragado = 16777216 (o+12 entra so nele)
            Path(caminho).write_bytes(_monta(fo, bytes(e)))
            b = Path(caminho).read_bytes()
            self.assertEqual(list(p.efeitos(b)), ESPERADO)

    def test_linha_21_recurso_corta_em_0x1c_nao_em_29(self):
        # Recurso de 8 chars sem \0; o byte 29 entra so no estragado.
        with tempfile.TemporaryDirectory() as d:
            caminho = f"{d}/a.spl"
            fo = 0x70
            e = bytearray(_efeito(recurso="LOUCURAS"))
            e[28] = 95  # '_' apos o recurso: certo pega "LOUCURAS", estragado "LOUCURAS_"
            Path(caminho).write_bytes(_monta(fo, bytes(e)))
            b = Path(caminho).read_bytes()
            self.assertEqual(list(p.efeitos(b)), ESPERADO)


if __name__ == "__main__":
    unittest.main()

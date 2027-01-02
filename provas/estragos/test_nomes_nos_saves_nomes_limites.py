import struct
import sys
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nomes_nos_saves as m


def sav(*arqs):
    out = b"SAV V1.0"
    for n, d in arqs:
        z = zlib.compress(d)
        out += struct.pack("<I", len(n) + 1) + n.encode() + b"\0" + struct.pack("<II", len(d), len(z)) + z
    return out


def _area_conteudo(dados):
    """conteudo da primeira area de um .sav montado em memoria"""
    return m.dentro(sav(("a.are", dados)))[0][1]


class TestEstragos(unittest.TestCase):
    def test_estrago_i_menos_k_nao_gera_string_vazia(self):
        # estrago da linha 26: t[i:i-k] vira string vazia sempre que i >= k
        self.assertNotIn("", m.nomes(_area_conteudo(b"abcdefghi")))

    def test_estrago_menor_estrito_mantem_substring_ate_o_fim(self):
        # estrago da linha 26: i + k < len(t) deixa de fora t[1:9] == "bcdefghi"
        self.assertIn("bcdefghi", m.nomes(_area_conteudo(b"abcdefghi")))

    def test_estrago_ate_9_nao_gera_nome_de_nove(self):
        # estrago da linha 26: range(2, 10) adiciona "abcdefghi" com 9 caracteres
        self.assertNotIn("abcdefghi", m.nomes(_area_conteudo(b"abcdefghi")))


if __name__ == "__main__":
    unittest.main()

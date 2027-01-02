"""Testes que reprovam estragos na função desenho"""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import desenho_da_magia as d


def L(projetil):
    """Mock de leitor que devolve o projetil dado na ultima habilidade"""
    class _L:
        def ler(self, *_):
            ef = lambda op, p2, r: struct.pack("<HBBIIBBIBB8sIIIII", op, 2, 0, 0, p2, 0, 0, 0, 100, 0, r, 0, 0, 0, 0, 0)
            b = bytearray(0x72 + 80) + ef(215, 1, b"VELHO") + ef(215, 1, b"BLESSH") + ef(141, 30, b"") + ef(12, 0, b"NADA")
            struct.pack_into("<IHI", b, 0x64, 0x72, 2, 0x72 + 80)
            for h, (q, i, p) in enumerate(((1, 0, 1), (3, 1, projetil))):
                struct.pack_into("<HH", b, 0x72 + 40 * h + 0x1E, q, i)
                struct.pack_into("<H", b, 0x72 + 40 * h + 0x26, p)
            return bytes(b)
    return _L()


class TestEstragosDesenho(unittest.TestCase):
    def test_prova_estrago_projetil_um(self):
        """Prova o estragao <= 1 -> < 1: projetil=1 fora de pro deve dar 'nenhum' no certo, '1' no estragado"""
        leitura = type("R", (), {"pro": {}})
        resultado = d.desenho(L(1), leitura, "x")
        self.assertEqual(resultado[0], "nenhum")

    def test_prova_estrago_projetil_dois(self):
        """Prova o estragao <= 1 -> <= 2: projetil=2 fora de pro deve dar '2' no certo, 'nenhum' no estragado"""
        leitura = type("R", (), {"pro": {}})
        resultado = d.desenho(L(2), leitura, "x")
        self.assertEqual(resultado[0], "2")


if __name__ == "__main__":
    unittest.main()

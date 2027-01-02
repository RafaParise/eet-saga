import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posicoes_livres as pl


def monta_are(caixas=None, entradas=None, baus=None):
    """Monta um binario .are minimo na memoria para ler_area ler."""
    d = bytearray(1000)
    struct.pack_into("<IH", d, 0x54, 0x100, 0)  # gente: p, n=0
    n_cx = len(caixas) if caixas else 0
    struct.pack_into("<HI", d, 0x5A, n_cx, 0x200)  # caixas: n, p
    n_en = len(entradas) if entradas else 0
    struct.pack_into("<II", d, 0x68, 100, n_en)  # entradas: p, n
    n_ba = len(baus) if baus else 0
    struct.pack_into("<IH", d, 0x70, 0x300, n_ba)  # baus: p, n
    for i, cx in enumerate(caixas or []):
        base = 0x200 + 196 * i
        struct.pack_into("<H", d, base + 0x20, 0)  # tipo != 1 (nao e so texto)
        struct.pack_into("<4H", d, base + 0x22, *cx)
    for i, en in enumerate(entradas or []):
        struct.pack_into("<HH", d, 100 + 104 * i + 32, *en)
    for i, ba in enumerate(baus or []):
        struct.pack_into("<HH", d, 0x300 + 192 * i + 32, *ba)
    return bytes(d)


class Testes(unittest.TestCase):
    def test_caixa_offset_mais_nao_menos(self):
        # Linha 48: p + 196*i + 0x22 (certo) vs p - 196*i + 0x22 (estrago).
        # Com 2 caixas, i=1 lê de offset diferente: 0x2E6 certo vs 0x15E estragado.
        d = monta_are(caixas=[(10, 20, 30, 40), (50, 60, 70, 80)])
        self.assertEqual(pl.ler_area(d)["caixas"], [(10, 20, 30, 40), (50, 60, 70, 80)])

    def test_caixa_filtro_diferente_nao_igual(self):
        # Linha 49: tipo != 1 (certo) vs tipo == 1 (estrago).
        # Caixa de tipo 0 entra no certo e fica de fora do estragado.
        d = monta_are(caixas=[(10, 20, 30, 40)])
        self.assertEqual(pl.ler_area(d)["caixas"], [(10, 20, 30, 40)])

    def test_entrada_offset_0x68_nao_105(self):
        # Linha 50: unpack_from("<II", d, 0x68) (certo) vs (d, 105) (estrago).
        # O deslocamento de 1 byte inverte n para 0, então entradas fica vazia.
        d = monta_are(entradas=[(0, 0)])
        self.assertEqual(pl.ler_area(d)["entradas"], [(0, 0)])

    def test_bau_offset_mais_nao_menos(self):
        # Linha 53: p + 192*i + 32 (certo) vs p + 192*i - 32 (estrago).
        # i=0: 0x320 certo vs 0x2E0 estragado (zeros).
        d = monta_are(baus=[(100, 200)])
        self.assertEqual(pl.ler_area(d)["baus"], [(100, 200)])


if __name__ == "__main__":
    unittest.main()

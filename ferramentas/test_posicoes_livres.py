import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posicoes_livres as pl


def sala(*linhas):
    return [[0 if c == "#" else 1 for c in l] for l in linhas]


def area(**k):
    return {"gente": [], "caixas": [], "entradas": [(24, 18)], "baus": [], **k}


class Testes(unittest.TestCase):
    def test_bmp_de_4_bits_vem_de_baixo_para_cima(self):
        # 3x2: linha de baixo 1,2,3; linha de cima 4,5,6; cada linha ocupa 4 bytes
        dados = bytes([0x12, 0x30, 0, 0, 0x45, 0x60, 0, 0])
        b = b"BM" + struct.pack("<IIIIiiHHI", 0, 0, 118, 40, 3, 2, 1, 4, 0)
        b = b.ljust(118, b"\0") + dados
        self.assertEqual(pl.ler_busca(b), [[4, 5, 6], [1, 2, 3]])

    def test_sala_aberta_respeita_distancia_e_gente(self):
        s = sala("#" * 32, *["#" + "." * 30 + "#"] * 28, "#" * 32)
        gente = [(256, 180)]
        postos, _ = pl.escolher(s, area(gente=gente), 6)
        self.assertEqual(len(postos), 6)
        todos = postos + gente
        for i, p in enumerate(todos):
            for o in todos[i + 1:]:
                self.assertGreaterEqual(pl.dist(p, o), pl.ENTRE)

    def test_corredor_estreito_nao_e_trancado(self):
        # duas salas ligadas por um corredor de 3 casas: parar nele fecharia a passagem
        cheio, vao = "#" + "." * 26 + "#", "#" * 12 + "..." + "#" * 13
        s = sala("#" * 28, *[cheio] * 8, *[vao] * 12, *[cheio] * 8, "#" * 28)
        postos, _ = pl.escolher(s, area(), 40, perto=(216, 180))
        self.assertTrue(postos)
        self.assertFalse([p for p in postos if 9 <= p[1] // pl.LY <= 20])

    def test_sala_sem_ligacao_com_a_entrada_nao_serve(self):
        s = sala("#" * 40, *["#" + "." * 18 + "##" + "." * 18 + "#"] * 20, "#" * 40)
        postos, _ = pl.escolher(s, area(), 40)
        self.assertTrue(postos)
        self.assertTrue(all(x < 19 * pl.LX for x, _ in postos))

    def test_passagem_e_bau_ficam_livres(self):
        s = sala("#" * 32, *["#" + "." * 30 + "#"] * 28, "#" * 32)
        cx, bau = (200, 100, 300, 200), (400, 250)
        postos, _ = pl.escolher(s, area(caixas=[cx], baus=[bau]), 60)
        self.assertTrue(all(pl.fora_da_caixa(p, cx, 0) and pl.dist(p, bau) >= pl.LONGE_BAU for p in postos))


if __name__ == "__main__":
    unittest.main()

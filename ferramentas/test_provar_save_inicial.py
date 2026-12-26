import struct
import tempfile
import unittest
from pathlib import Path

import provar_save_inicial as p


def gam(area=b"BG2600", ouro=100, itens=(b"DAGG01",), **var):
    cre = bytearray(0x2D4 + 20 * len(itens))
    struct.pack_into("<II", cre, 0x2BC, 0x2D4, len(itens))
    for i, x in enumerate(itens):
        cre[0x2D4 + 20 * i:0x2D4 + 20 * i + len(x)] = x
    g = bytearray(0x60 + 0x160)
    struct.pack_into("<I", g, 8, 2000)  # segundos de jogo
    struct.pack_into("<I", g, 0x18, ouro)
    struct.pack_into("<II", g, 0x20, 0x60, 1)
    struct.pack_into("<II", g, 0x64, len(g), len(cre))
    g[0x78:0x78 + len(area)] = area
    g[0x60 + 0xC0:0x60 + 0xC5] = b"Abdel"
    g += cre
    struct.pack_into("<II", g, 0x38, len(g), len(var))
    for k, v in var.items():
        r = bytearray(84)
        r[:len(k)] = k.encode()
        struct.pack_into("<i", r, 0x28, v)
        g += r
    return bytes(g)


def por(pasta, nome, g):
    (pasta / nome).mkdir(parents=True)
    (pasta / nome / "BALDUR.gam").write_bytes(g)


class SaveInicial(unittest.TestCase):
    def rodada(self, nasceu, veio, novo=None):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            por(t, "novo/save/000000001-x", novo or gam(CHAPTER=0, CENA=1))
            por(t, "novo/comeco/000000056-x", nasceu)
            if veio:
                por(t, "000000056/save/000000001-x", veio)
            return p.julgar(t)

    def test_igual(self):
        s, linhas = self.rodada(gam(CHAPTER=0), gam(CHAPTER=0, CENA=1, XTIMER=9))
        self.assertEqual(s, 0, linhas)

    def test_antes_da_abertura_reprova_mesmo_igual(self):
        self.assertEqual(self.rodada(gam(CHAPTER=-1), gam(CHAPTER=0, CENA=1))[0], 1)

    def test_black_pits_nao_tem_capitulo(self):
        n = gam(CHAPTER=-1, CENA=1)
        self.assertEqual(self.rodada(n, n, n)[0], 0)
        self.assertEqual(self.rodada(n, gam(CHAPTER=-1), n)[0], 1)

    def test_cada_diferenca_reprova(self):
        for g in (gam(CHAPTER=0), gam(CHAPTER=1, CENA=1), gam(b"BG2601", CHAPTER=0, CENA=1), gam(ouro=1, CHAPTER=0, CENA=1), gam(itens=(), CHAPTER=0, CENA=1)):
            self.assertEqual(self.rodada(gam(CHAPTER=0), g)[0], 1)

    def test_arma_sorteada_do_black_pits_1(self):
        def g(*itens, area=b"OH9310"):
            return gam(area, itens=itens, CHAPTER=-1)
        novo = g(b"BPRNG1", b"SW1H07")
        self.assertEqual(self.rodada(novo, g(b"BPRNG1", b"DAGG01"), novo)[0], 0)
        self.assertEqual(self.rodada(novo, g(b"BPRNG1", b"BOW05", b"AROW01"), novo)[0], 0)
        self.assertEqual(self.rodada(novo, g(b"BPRNG1"), novo)[0], 1)  # sem arma nenhuma continua reprovado
        fora = g(b"SW1H07", area=b"BG2600")
        self.assertEqual(self.rodada(fora, g(b"DAGG01", area=b"BG2600"), fora)[0], 1)

    def test_prazo_correndo_nao_conta_mas_numero_grande_conta(self):
        novo = gam(CHAPTER=0, UVUNICOS=2000 * 15 + 290)
        self.assertEqual(self.rodada(gam(CHAPTER=0), gam(CHAPTER=0, UVUNICOS=2000 * 15 + 10), novo)[0], 0)
        self.assertEqual(self.rodada(gam(CHAPTER=0), gam(CHAPTER=0, CENA=2000 * 15 - 1), novo)[0], 1)

    def test_partida_que_nao_acabou(self):
        self.assertEqual(self.rodada(gam(CHAPTER=0), None)[0], 2)
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(p.julgar(Path(t))[0], 2)


if __name__ == "__main__":
    unittest.main()

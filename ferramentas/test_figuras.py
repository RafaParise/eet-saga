"""P119: figura repetida se acha pelo desenho, e nenhum disfarce barato (cabeca, esticao, deslocamento) passa por raca nova."""
import unittest
from unittest import mock

import numpy as np

import figuras as F
from gerar_corpos import escala, grava_bam


def boneco(semente, h=134, w=64):
    """um desenho qualquer com jeito de boneco: manchas de tinta, tronco e pernas"""
    r = np.random.default_rng(semente)
    m = np.kron(r.integers(4, 88, (h // 4 + 1, w // 4 + 1)), np.ones((4, 4), int))[:h, :w] + r.integers(0, 3, (h, w))
    y, x = np.mgrid[0:h, 0:w]
    return np.where(np.abs(x - w / 2) < w * (.5 - .2 * np.sin(y / 17)), m, 0).astype(np.uint8)


def par(t):
    return F.corta(t), F.corta(t[-round(t.shape[0] * 74 / 134):])


def cabeca(t, semente, chifre=0):
    n = np.vstack([np.zeros((chifre, t.shape[1]), np.uint8), t])
    n[:chifre + 28] = np.where(n[:chifre + 28] > 0, boneco(semente, w=t.shape[1])[:chifre + 28], 0)
    n[:chifre + 1, 30:33] = 20
    return n


def estica(t, x, y):
    return escala(t, 0, 0, x, y)[0]


class Desenho(unittest.TestCase):
    def setUp(self):
        self.t = boneco(1)

    def v(self, outro):
        return F.veredito(F.mede(par(self.t), par(outro)))

    def test_o_mesmo_e_igual(self):
        self.assertEqual(self.v(self.t.copy()), "IGUAL")

    def test_outro_desenho_passa(self):
        self.assertLess(F.mede(par(self.t), par(boneco(2)))["igual"], .25)
        self.assertEqual(self.v(boneco(2)), "")

    def test_so_a_cabeca_trocada_reprova_mesmo_com_chifre(self):
        for chifre in (0, 5, 9):
            m = F.mede(par(self.t), par(cabeca(self.t, 3, chifre)))
            self.assertEqual(F.veredito(m), "QUASE", (chifre, m))
            self.assertLess(m["ate"], .35)

    def test_esticar_pouco_reprova(self):
        for x, y in ((1.03, 1.03), (1.05, 1.0), (1.08, 1.03), (1.12, 1.0), (.93, .97), (1.1, 1.1)):
            self.assertEqual(self.v(estica(self.t, x, y)), "QUASE", (x, y, F.mede(par(self.t), par(estica(self.t, x, y)))))

    def test_esticar_e_trocar_a_cabeca_reprova(self):
        self.assertEqual(self.v(cabeca(estica(self.t, 1.08, 1.05), 3)), "QUASE")

    def test_bem_maior_passa(self):
        self.assertEqual(self.v(estica(self.t, 1.18, 1.0)), "")


class Leitura(unittest.TestCase):
    def test_sombra_e_lugar_no_arquivo_nao_contam(self):
        t = boneco(4)
        cima, baixo = t[:64], t[64:]
        pal = bytes(1024)
        a = grava_bam([(cima, -25, -16), (baixo, -25, 0)], [[0, 0, 1, 1]], pal)
        sujo = np.where(baixo == 0, 2, baixo).astype(np.uint8)
        b = grava_bam([(cima, -20, -14), (sujo, -20, 2)], [[0, 0, 1, 1]], pal)
        self.assertEqual(F.veredito(F.mede(F.tela(a), F.tela(b))), "IGUAL")

    def test_familias_juntam_por_ligacao(self):
        x = [dict(era="novo", sexo="H", a=dict(raca=p), b=dict(raca=q)) for p, q in (("orc", "ogro"), ("goblin", "kobold"), ("ogro", "gnoll"))]
        self.assertEqual(sorted(F.familias(x)), [("novo", "H", ["goblin", "kobold"]), ("novo", "H", ["orc", "ogro", "gnoll"])])


class Saida(unittest.TestCase):
    """o jogo sem os corpos tem de reprovar: em 24/12 o conferidor velho lia a pasta do gerador e aprovava a versao final sem nenhum"""

    def roda(self, linhas, faltam):
        with mock.patch.object(F.g, "Fonte") as fonte, mock.patch.object(F, "coleta", return_value=(linhas, faltam)), mock.patch("builtins.print"):
            s = F.main(["x", "--conferir"])
        self.assertIs(fonte.call_args.kwargs["corpos"], False)
        return s

    def linha(self, raca, t):
        return dict(era="novo", classe="Guerreiro", sexo="H", nivel=1, raca=raca, nome=raca, tela=par(t))

    def test_saidas(self):
        a, b, c = self.linha("humano", boneco(1)), self.linha("elfo", boneco(2)), self.linha("orc", cabeca(boneco(1), 3))
        self.assertEqual(self.roda([a, b], []), 0)
        self.assertEqual(self.roda([a, b], ["orc"]), 1)
        self.assertEqual(self.roda([a, b, c], []), 1)
        self.assertEqual(self.roda([], []), 2)


if __name__ == "__main__":
    unittest.main()

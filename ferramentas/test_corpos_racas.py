"""P119: o detector de corpo repetido e a escala que nao estraga as tintas nem solta a arma da mao."""
import unittest
from unittest import mock

import corpos_racas as c
import prova_racas as p


def linha(raca, corpo, sexo="H", era="novo"):
    return dict(raca=raca, corpo=corpo, figura=None, nome=raca, sexo=sexo, era=era, classe="Mago", nivel=1)


class Teste(unittest.TestCase):
    def test_acha_racas_com_o_mesmo_corpo(self):
        r = c.repetidos([linha("anão", "x"), linha("gnomo", "x"), linha("elfo", "y")], "corpo")
        self.assertEqual(list(r.values()), [[["anão", "gnomo"]]])

    def test_sexo_modelo_e_vazio_nao_contam(self):
        self.assertEqual(c.repetidos([linha("anão", "x"), linha("gnomo", "x", "M"), linha("elfo", "x", era="BG1"), linha("humano", None), linha("orc", None)], "corpo"), {})

    def test_motivo_so_vale_para_o_modelo_dele(self):
        r = c.repetidos([linha("anão", "x"), linha("gnomo", "x"), linha("anão", "x", era="BG1"), linha("gnomo", "x", era="BG1")], "corpo")
        self.assertEqual([k[0] for k in c.sem_motivo(r, {"BG1:anão=gnomo": "original"})], ["novo"])

    def roda(self, quase=(), faltam=()):
        with mock.patch.object(c.g, "Fonte") as fonte, mock.patch.object(c, "coleta", return_value=[linha("orc", "x")]), mock.patch("sys.argv", ["x", "jogo"]), \
                mock.patch.object(c.figuras, "coleta", return_value=([], list(faltam))), mock.patch.object(c.figuras, "pares", return_value=list(quase)), mock.patch("builtins.print"):
            s = c.main()
        self.assertIs(fonte.call_args.kwargs["corpos"], False)  # 24/12: lia a pasta do gerador e aprovava a final sem nenhum corpo
        return s

    def test_figura_quase_igual_e_raca_sem_corpo_reprovam(self):
        par = dict(era="novo", sexo="H", par="orc=ogro", a=dict(raca="orc"), b=dict(raca="ogro"), veredito="QUASE")
        self.assertFalse(self.roda())
        self.assertTrue(self.roda(quase=[par]))
        self.assertTrue(self.roda(faltam=["orc"]))

    def test_escala_nao_cria_cor(self):
        w, h = 13, 17
        px = bytes((x * y) % 7 * 30 for y in range(h) for x in range(w))
        (nw, nh), novo, _ = p.escala((w, h), px, (6, 15), .76, 1.16)
        self.assertEqual((nw, nh, len(novo)), (10, 20, 200))
        self.assertLessEqual(set(novo), set(px))

    def test_mao_e_arma_continuam_juntas(self):
        # um ponto do corpo e um da arma no mesmo lugar do mundo (relativo ao pe) continuam a ate 1 ponto um do outro
        def onde(tam, em, centro):
            px = bytearray(tam[0] * tam[1])
            px[em[1] * tam[0] + em[0]] = 9
            (w, _), novo, c2 = p.escala(tam, bytes(px), centro, .8, .9)
            i = [k for k, v in enumerate(novo) if v]
            return (sum(k % w for k in i) / len(i) - c2[0], sum(k // w for k in i) / len(i) - c2[1]) if i else None
        a, b = onde((40, 50), (30, 20), (20, 45)), onde((24, 12), (14, 3), (4, 28))
        if a and b:
            self.assertLessEqual(max(abs(a[0] - b[0]), abs(a[1] - b[1])), 1.01)

    def test_igual_quando_a_escala_e_um(self):
        self.assertEqual(p.escala((2, 1), b"\1\2", (1, 1), 1, 1), ((2, 1), b"\1\2", (1, 1)))

    def test_bam_na_escala_guarda_ciclos_paleta_e_centro(self):
        import struct
        import bam_foto
        import provar_letras as v
        pal = bytes(range(256)) * 4
        b = b"BAM V1  " + struct.pack("<HBBIII", 1, 1, 0, 24, 40, 1064) + struct.pack("<HHhhI", 4, 2, 2, 1, 1066 | 0x80000000) + struct.pack("<HH", 1, 0) + pal + struct.pack("<H", 0) + bytes([5, 6] * 4)
        n = v.bam_na_escala(b, 2, 1.5)
        self.assertEqual(bam_foto.ciclos(n), [[0]])
        tam, px, p2 = bam_foto.cru(n, 0)
        self.assertEqual((tam, set(px), p2), ((8, 3), {5, 6}, bam_foto.cru(b, 0)[2]))
        self.assertEqual(struct.unpack_from("<hh", n, 28), (4, 2))


if __name__ == "__main__":
    unittest.main()

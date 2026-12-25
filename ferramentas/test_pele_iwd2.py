import unittest

from PIL import Image

import pele_iwd2 as p


class Teste(unittest.TestCase):
    pedra = Image.merge("RGBA", (*(Image.linear_gradient("L").point(lambda v, k=k: round(v * k)) for k in (1, 0.97, 0.75)), Image.new("L", (256, 256), 255)))

    def test_nada_azul_sobra_e_o_furo_continua(self):
        im = Image.new("RGBA", (4, 1), (40, 50, 90, 255))
        im.putpixel((3, 0), (0, 0, 0, 0))
        r = p.vestir(im, p.tom(self.pedra), 1.5)
        v, g, a, o = r.getpixel((0, 0))
        self.assertTrue(v >= g >= a and v > 40, (v, g, a))
        self.assertEqual((o, r.getpixel((3, 0))[3]), (255, 0))

    def test_cobre_escurece_e_pergaminho_fica(self):
        im = Image.new("RGBA", (1, 1), (220, 150, 60, 255))
        t = p.tom(self.pedra)
        self.assertLess(max(p.vestir(im, t, 1.5).getpixel((0, 0))[:3]), 130)
        self.assertEqual(p.vestir(im, t, 1.5, True).getpixel((0, 0)), (220, 150, 60, 255))

    def test_botao_do_tamanho_pedido(self):
        self.assertEqual(p.esticar(Image.new("RGBA", (117, 25), (9, 9, 9, 255)), 300, 44).size, (300, 44))

    def test_capitulo_guarda_a_moldura(self):
        m = Image.new("RGBA", (1024, 768), (1, 2, 3, 255))
        r = p.capitulo(Image.new("RGBA", (1024, 768), (200, 0, 0, 255)), m)
        self.assertEqual(r.getpixel((5, 5)), (1, 2, 3, 255))
        self.assertGreater(r.getpixel((512, 300))[0], 190)


if __name__ == "__main__":
    unittest.main()

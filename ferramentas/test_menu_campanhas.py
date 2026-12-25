import struct
import tempfile
import unittest
from pathlib import Path

import menu_campanhas as mc


class Menu(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.jogo = Path(self.t.name)
        (self.jogo / "override").mkdir()
        self.f = self.jogo / "override" / mc.NOME
        self.antes = "startCampaignData = {\n\t{id = 'BG1', name = 'EET_CMP_TITLE_BG1'},\n}\neetStrings = {\n" + "".join(
            f'\t{k} = "\\"Old\\" text\\n\\nx",\n' for k in mc.TEXTOS) + "}\n"
        self.f.write_text(self.antes)

    def tearDown(self):
        self.t.cleanup()

    def test_ciclo(self):
        j = str(self.jogo)
        self.assertEqual(mc.main([j]), 1)
        self.assertEqual(self.f.read_text(), self.antes)
        self.assertEqual(mc.main([j, "--aplicar"]), 0)
        novo = self.f.read_text()
        self.assertNotIn("Old", novo)
        self.assertIn("{id = 'BG1', name = 'EET_CMP_TITLE_BG1'},", novo)
        self.assertEqual(novo.count("\n"), self.antes.count("\n"))
        self.assertEqual(mc.main([j, "--aplicar"]), 0)
        mc.main([j, "--desfazer"])
        self.assertEqual(self.f.read_text(), self.antes)

    def test_campanhas_do_iwd_quando_existem(self):
        self.f.write_text(self.antes[:-2] + '\tEET_CMP_TITLE_ID1 = "Icewind Dale",\n\tEET_CMP_TEXT_ID1 = "\\"Welcome\\" - x",\n}\n')
        self.assertEqual(mc.main([str(self.jogo), "--aplicar"]), 0)
        novo = self.f.read_text()
        self.assertIn("Bem-vindo a Icewind Dale.", novo)
        self.assertNotIn("Welcome", novo)

    def test_titulo_do_iwd2(self):
        def bam(ultimo):
            q = b"".join(struct.pack("<HHhhHH", 605, 108, 0, 0, i, 1) for i in range(10))
            return (b"BAM V2  " + struct.pack("<6I", 10, 1, 10, 32, 152, 156) + q + struct.pack("<HH", 10, 0)
                    + b"".join(struct.pack("<7I", 4019, 1, i, 605, 108, 0, 0) for i in range(9)) + struct.pack("<7I", *ultimo))
        alvo, j = self.jogo / "override/TITLE.BAM", str(self.jogo)
        alvo.write_bytes(bam((1, 2, 3, 4, 5, 6, 7)))  # interface desconhecida: nao mexe
        mc.main([j, "--aplicar"])
        self.assertEqual(alvo.read_bytes(), bam((1, 2, 3, 4, 5, 6, 7)))
        alvo.write_bytes(bam(mc.ICEWIND))
        self.assertEqual(mc.main([j]), 1)
        mc.main([j, "--aplicar"])
        b = alvo.read_bytes()
        nf, _, nb, of, oc, ob = struct.unpack_from("<6I", b, 8)
        self.assertEqual((nf, nb, struct.unpack_from("<HH", b, oc)), (11, 13, (11, 0)))
        self.assertEqual(struct.unpack_from("<HHhhHH", b, of + 120), (605, 108, 0, 0, 10, 3))
        for k in range(3):
            pag, _, _, larg, _, para, _ = struct.unpack_from("<7I", b, ob + 28 * (10 + k))
            self.assertEqual(pag, 4021)
            self.assertLessEqual(para + larg, 605)
        self.assertEqual(struct.unpack_from("<7I", b, ob + 28 * 9), mc.ICEWIND)
        self.assertEqual(len(b), ob + 28 * nb)
        self.assertEqual(mc.main([j]), 0)
        mc.main([j, "--desfazer"])
        self.assertEqual(alvo.read_bytes(), bam(mc.ICEWIND))

    def test_forma_inesperada_nao_grava(self):
        self.f.write_text(self.antes.replace("EET_CHAPTER", "OUTRO"))
        antes = self.f.read_text()
        self.assertEqual(mc.main([str(self.jogo), "--aplicar"]), 2)
        self.assertEqual(self.f.read_text(), antes)


if __name__ == "__main__":
    unittest.main()

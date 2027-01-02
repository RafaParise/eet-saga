import unittest

import fichas_wiki as W


def _tab():
    return {
        "gender": {1: "MALE", 2: "FEMALE"},
        "race": {1: "HUMAN", 2: "ELF"},
        "class": {1: "FIGHTER", 2: "MAGE"},
        "align": {1: "LAWFUL_GOOD", 2: "CHAOTIC_EVIL"},
        "kit": {},
    }


def _d():
    d = bytearray(700)
    d[0x275] = 1   # gender
    d[0x272] = 1   # race
    d[0x273] = 1   # class (0x273 = 627)
    d[628] = 2     # byte ao lado, o que o estrago da linha 137 leria no class
    d[0x27B] = 1   # alignment
    return bytes(d)


class TestFichaMutante(unittest.TestCase):
    def test_gender_usa_offset_certo(self):
        tab = _tab()
        d = _d()
        g = W.ficha(d, tab)
        self.assertEqual(g["gender"], "MALE")

    def test_race_usa_offset_certo(self):
        tab = _tab()
        d = _d()
        g = W.ficha(d, tab)
        self.assertEqual(g["race"], "HUMAN")

    def test_alignment_usa_offset_certo(self):
        tab = _tab()
        d = _d()
        g = W.ficha(d, tab)
        self.assertEqual(g["alignment"], "LAWFUL_GOOD")

    def test_class_usa_offset_certo(self):
        tab = _tab()
        d = _d()
        g = W.ficha(d, tab)
        self.assertEqual(g["class"], "FIGHTER")


if __name__ == "__main__":
    unittest.main()

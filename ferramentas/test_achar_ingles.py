import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import achar_ingles as A
import corrigir_textos as K

PT = {1000 + i: "Quando a torre cai, o mago de Ilmater sai da vila com os amigos e o animal dele." for i in range(3)}


class Testes(unittest.TestCase):
    def achar(self, t, fica=()):
        return A.achar({**PT, 1: t}, dict.fromkeys(fica, "x")).get(1, (None,))[0]

    def test_frase_no_meio_do_portugues(self):
        self.assertEqual(self.achar("Bola de Fogo\n\nCausa dano a todos.\n\nThis creature may use this power at will."), "frase")

    def test_titulo_curto_e_nome_proprio_junto(self):
        self.assertEqual(self.achar("Lost Cat"), "palavra")
        self.assertEqual(self.achar("Ilmater Temple"), "palavra")

    def test_portugues_nome_e_etiqueta_passam(self):
        for t in ("Templo de Ilmater", "Edwin", "[Note from Tazok to Nimbul]Nimbul, o dinheiro acabou.", "animal", "torre", "<CHARNAME>"):
            self.assertIsNone(self.achar(t), t)

    def test_o_que_fica_por_digital_ou_comeco(self):
        self.assertIsNone(self.achar("Lost Cat", [K.digital(b"Lost Cat")]))
        self.assertIsNone(self.achar("This is the end of it.", ["This is"]))

    def test_efeito_de_texto_do_item_conta(self):
        d = bytearray(0x72 + 48)
        d[0x6A:0x6E] = (0x72).to_bytes(4, "little")
        d[0x72:0x74] = (139).to_bytes(2, "little")
        d[0x76:0x7A] = (777).to_bytes(4, "little")
        self.assertIn(777, A.campos(bytes(d), "itm"))
        d[0x72] = 1
        self.assertNotIn(777, A.campos(bytes(d), "itm"))

    def test_nenhuma_traducao_nossa_e_acusada(self):
        t = {i: x for i, x in enumerate([v for v in K.restos().values() if v[0] != "="] + [b for _, b in K.trocas()])}
        ruins = {i: t[i] for i in t if A.frases(t[i])}
        self.assertEqual(ruins, {})


if __name__ == "__main__":
    unittest.main()

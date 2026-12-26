import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import achar_ingles as A
import corrigir_textos as K

PT = {1000 + i: "Quando a torre cai, o mago de Ilmater sai da vila com os amigos e o animal dele." for i in range(3)}


class Testes(unittest.TestCase):
    def achar(self, t, fica=(), quem=()):
        return A.achar({**PT, 1: t}, dict.fromkeys(fica, "x"), quem).get(1, (None,))[0]

    def test_palavra_das_duas_linguas_nao_absolve(self):
        for t in ("Girl with no tongue", "No deal.  Die, scum!", "You as well.  Farewell.", "Do you command these Aurilites?", "Me no Guthma.  Guthma send me.",
                  "No, I haven't found them yet.  I'll return when I do."):
            self.assertIsNotNone(self.achar(t), t)
        for t in ("As armas no chão.", "Me dê as chaves do portão.", "Come algo.", "No bosque.", "A Capa do Real"):
            self.assertIsNone(self.achar(t), t)

    def test_titulo_com_nome_que_se_repete(self):
        t = {**PT, 1: "Hellhole", 2: "Prisma", **{10 + k: "O Hellhole é uma arma que o anão fez para os amigos dele." for k in range(4)}}
        self.assertEqual(A.achar(t, {}, {1: "bgee.lua", 2: "bgee.lua"}), {1: ("titulo", "Hellhole")})

    def test_trecho_curto_no_meio(self):
        self.assertEqual(self.achar("Boa sorte para vocês! Sturdy stone! Vamos embora."), "trecho")

    def test_nome_em_ingles_dentro_do_portugues(self):
        self.assertEqual(self.achar("Vocês já foram ao Dragon's Eye, no norte?"), "nome")
        self.assertEqual(self.achar("Shaengarne agora pertence ao Clã Broken Tusk!"), "nome")
        self.assertIsNone(self.achar("Bem-vindo ao Shadows of Amn, que começa agora.", ["nome:Shadows of"]))
        self.assertIsNone(self.achar("Isto é meu. [Slightly angry]Agora saia daqui, que não quero você."))

    def test_nota_do_tradutor(self):
        self.assertEqual(self.achar("O Umbreterna é traduzido como Umbreterna."), "nota")
        self.assertEqual(self.achar("Bosque Sinistro se traduz em Bosque Sinistro."), "nota")
        self.assertIsNone(self.achar("A runa frequentemente é traduzida como sendo o símbolo do Mar."))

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

"""Testes do eet_ptbr.py (TLK falso, .tra falsos; nada do jogo)."""
import struct
import tempfile
import unittest
from pathlib import Path

import eet_ptbr as E


def tlk_falso(caminho, textos):
    """Escreve um dialog.tlk V1 minimo com as strings dadas."""
    corpo = b"".join(t.encode("utf-8") for t in textos)
    inicio = 18 + 26 * len(textos)
    cab = b"TLK V1  " + struct.pack("<HII", 0, len(textos), inicio)
    entradas, desloc = b"", 0
    for t in textos:
        n = len(t.encode("utf-8"))
        entradas += struct.pack("<H8sIIII", 1, b"", 0, 0, desloc, n)
        desloc += n
    Path(caminho).write_bytes(cab + entradas + corpo)


EN_CHAPTERS = """/////                                                  \\\\\\\\\\
///// BG1                                              \\\\\\\\\\
//@0+@1 removed newlines
@2000000 = ~The dawn. You awake.~ [CHAP00A]
//@2 no changes
@2000001 = ~With your flight~ [CHAPTER1]
//@2 Chapter 2
@2000025 = ~Chapter 2

With my flight~
/////                                                  \\\\\\\\\\
///// BG2:SoA                                          \\\\\\\\\\
//@1 removed CHAPTER TWO
@2000014 = ~The deal is made~
//@0 Chapter 2 -> Chapter 14
@2000039 = ~Chapter 14

I escaped~
///// textscreens titles                               \\\\\\\\\\
//@71022 Chapter 10
@2000064 = ~Chapter Thirteen~
@2000095 = ~CHAPTER TWENTY TWO~
"""


class TestEetPtbr(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        tlk_falso(self.tmp / "bg1.tlk", ["O amanhecer.\n", "Você\ndesperta.", "Com a sua fuga"])
        tlk_falso(self.tmp / "bg2.tlk", ["Capítulo 2\n\nEu escapei", "CAPÍTULO DOIS\n\nO negócio está feito", ""])
        en = self.tmp / "en"
        en.mkdir()
        (en / "chapters.tra").write_text(EN_CHAPTERS, encoding="utf-8")
        for nome in ["2da.tra", "compatibility.tra", "dialog.tra"]:
            (en / nome).write_text("//x\n@4000300 = ~Hours~\n" if nome == "2da.tra" else "", encoding="utf-8")
        (en / "prompts.tra").write_text("@-1005 = ~to~\n", encoding="utf-8")
        (en / "setup.tra").write_text("@900000 = ~EET core~\n", encoding="utf-8")
        (en / "map_mods_trans.tra").write_text('@BG0500 = "Durlag\'s###Tower" //@781042\n', encoding="utf-8")
        self.manual = self.tmp / "manual.tra"
        self.manual.write_text("@2000025 = ~Capítulo 2\n\nCom a minha fuga~\n@4000300 = ~Horas~\n@-1005 = ~para~\n",
                               encoding="utf-8")
        self.mapa = self.tmp / "mapa.tra"
        self.mapa.write_text('@BG0500 = "Torre de Durlag"\n', encoding="utf-8")

    def montar(self):
        return E.montar(self.tmp / "en", self.tmp / "bg1.tlk", self.tmp / "bg2.tlk", self.manual, self.mapa)

    def test_ler_tlk(self):
        self.assertEqual(E.ler_tlk(self.tmp / "bg1.tlk")[1], "Você\ndesperta.")

    def test_regras_automaticas_e_manual(self):
        res, faltam = self.montar()
        self.assertEqual(faltam, [])
        cap = dict((n, (t, s)) for n, t, s, _c, _sec in E.ler_tra(res["chapters.tra"]))
        self.assertEqual(cap[2000000], ("O amanhecer. Você desperta.", "[CHAP00A]"))   # juntou sem quebras
        self.assertEqual(cap[2000001], ("Com a sua fuga", "[CHAPTER1]"))               # no changes + som
        self.assertEqual(cap[2000025][0], "Capítulo 2\n\nCom a minha fuga")             # manual
        self.assertEqual(cap[2000014][0], "O negócio está feito")                       # tirou o titulo (TLK do BG2)
        self.assertEqual(cap[2000039][0], "Capítulo 14\n\nEu escapei")                   # trocou o titulo
        self.assertEqual(cap[2000064][0], "Capítulo Treze")
        self.assertEqual(cap[2000095][0], "CAPÍTULO VINTE E DOIS")
        self.assertIn("@-1005 = ~para~", res["prompts.tra"])                            # numero negativo
        self.assertEqual(res["map_mods_trans.tra"], '@BG0500 = "Torre###de###Durlag"\n')

    def test_falta_aparece(self):
        self.manual.write_text("", encoding="utf-8")
        _res, faltam = self.montar()
        self.assertTrue(any("@2000025" in f for f in faltam))
        self.assertTrue(any("@-1005" in f for f in faltam))

    def test_acrescentar_idempotente_e_desfazer(self):
        eet = self.tmp / "EET"
        (eet / "lang").mkdir(parents=True)
        original = "BACKUP ~x~\nLANGUAGE ~English~\n  ~en_US~\n  ~a.tra~\nLANGUAGE ~Italiano~\n  ~it_IT~\n  ~b.tra~\n\nBEGIN ~core~\n"
        (eet / "EET.tp2").write_text(original, encoding="utf-8")
        origem = self.tmp / "saida"
        origem.mkdir()
        for nome in E.ARQUIVOS + [E.MAPA] + E.COPIAR_EN:
            (origem / nome).write_text("@1 = ~x~\n", encoding="utf-8")
        self.assertEqual(E.acrescentar(eet, origem), 2)
        texto = (eet / "EET.tp2").read_text(encoding="utf-8")
        self.assertLess(texto.index("~pt_BR~"), texto.index("BEGIN ~core~"))
        self.assertGreater(texto.index("~pt_BR~"), texto.index("~it_IT~"))
        self.assertEqual(E.acrescentar(eet, origem), 2)                                 # 2a vez nao duplica
        self.assertEqual((eet / "EET.tp2").read_text(encoding="utf-8").count("~pt_BR~"), 1)
        self.assertTrue((eet / "lang" / "pt_BR" / "map_mods_trans.tra").exists())
        E.desfazer(eet)
        self.assertEqual((eet / "EET.tp2").read_text(encoding="utf-8"), original)
        self.assertFalse((eet / "lang" / "pt_BR").exists())


if __name__ == "__main__":
    unittest.main()

"""Testes para pegar estragos em cmd_montar (linhas 204 e 212)."""
import argparse
import shutil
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


class TestCmdMontarEstragos(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        # TLKs falsos com strings que o EN_CHAPTERS referencia
        tlk_falso(self.tmp / "bg1.tlk", ["O amanhecer.\n", "Você\ndesperta.", "Com a sua fuga"])
        tlk_falso(self.tmp / "bg2.tlk", ["Capítulo 2\n\nEu escapei", "CAPÍTULO DOIS\n\nO negócio está feito", ""])
        # Diretório en_US falso
        en = self.tmp / "en"
        en.mkdir()
        (en / "chapters.tra").write_text(EN_CHAPTERS, encoding="utf-8")
        for nome in ["2da.tra", "compatibility.tra", "dialog.tra"]:
            (en / nome).write_text("//x\n@4000300 = ~Hours~\n" if nome == "2da.tra" else "", encoding="utf-8")
        (en / "prompts.tra").write_text("@-1005 = ~to~\n", encoding="utf-8")
        (en / "setup.tra").write_text("@900000 = ~EET core~\n", encoding="utf-8")
        (en / "map_mods_trans.tra").write_text('@BG0500 = "Durlag\'s###Tower" //@781042\n', encoding="utf-8")
        # Manual e mapa
        self.manual = self.tmp / "manual.tra"
        self.manual.write_text(
            "@2000025 = ~Capítulo 2\n\nCom a minha fuga~\n"
            "@4000300 = ~Horas~\n"
            "@-1005 = ~para~\n",
            encoding="utf-8"
        )
        self.mapa = self.tmp / "mapa.tra"
        self.mapa.write_text('@BG0500 = "Torre de Durlag"\n', encoding="utf-8")
        # Diretório de saída
        self.saida = self.tmp / "saida"

    def _args(self, aplicar):
        return argparse.Namespace(
            en=self.tmp / "en",
            tlk1=self.tmp / "bg1.tlk",
            tlk2=self.tmp / "bg2.tlk",
            manual=self.manual,
            mapa=self.mapa,
            saida=self.saida,
            aplicar=aplicar,
        )

    def test_cmd_montar_simulacao_retorna_zero(self):
        """Sem --aplicar e sem faltas: cmd_montar deve retornar 0 (estrago linha 204 faz retornar 1)."""
        rc = E.cmd_montar(self._args(aplicar=False))
        self.assertEqual(rc, 0)

    def test_cmd_montar_aplicar_retorna_zero(self):
        """Com --aplicar e sem faltas: cmd_montar deve retornar 0 após gravar (estrago linha 212 faz retornar 1)."""
        rc = E.cmd_montar(self._args(aplicar=True))
        self.assertEqual(rc, 0)
        # Verifica que gravou os arquivos esperados
        self.assertTrue((self.saida / "chapters.tra").exists())
        self.assertTrue((self.saida / "map_mods_trans.tra").exists())
        self.assertTrue((self.saida / "setup.tra").exists())


if __name__ == "__main__":
    unittest.main()

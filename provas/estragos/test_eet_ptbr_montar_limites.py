"""Prova do estrago na linha 170: 's or som' virou 's and som'."""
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


class TestSomManualVazioUsaSomIngles(unittest.TestCase):
    """Entrada no manual tem texto mas SEM som; a inglesa tem som. O certo preserva o som ingles."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        tlk_falso(self.tmp / "bg1.tlk", [])
        tlk_falso(self.tmp / "bg2.tlk", [])
        en = self.tmp / "en"
        en.mkdir()
        for nome in E.ARQUIVOS:
            (en / nome).write_text("", encoding="utf-8")
        (en / "2da.tra").write_text("@5000 = ~Hello~ [SOM1]\n", encoding="utf-8")
        (en / "map_mods_trans.tra").write_text("", encoding="utf-8")
        self.manual = self.tmp / "manual.tra"
        self.mapa = self.tmp / "mapa.tra"

    def montar(self, manual_texto=""):
        self.manual.write_text(manual_texto, encoding="utf-8")
        self.mapa.write_text("", encoding="utf-8")
        return E.montar(self.tmp / "en", self.tmp / "bg1.tlk", self.tmp / "bg2.tlk",
                        self.manual, self.mapa)

    def test_som_manual_vazio_usa_som_ingles(self):
        """Manual tem texto sem som; ingles tem som. O certo (s or som) preserva [SOM1]."""
        _res, faltam = self.montar("@5000 = ~Oi~\n")
        self.assertEqual(faltam, [])
        self.assertIn("[SOM1]", _res["2da.tra"],
                      "O certo preserva o som ingles quando o manual tem texto mas sem som proprio")


if __name__ == "__main__":
    unittest.main()

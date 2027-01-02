"""Prova dos estragos: python3 -m unittest test_novo"""
import tempfile
import unittest
from pathlib import Path

import musica_etiquetas as E

BP4 = b"BP4\r\n4\r\nA1              @TAG ENDA1\r\nB1   @tag  ZB\r\nXA1     BP4 A2      @TAG ENDA1\r\nC1  @TAG END\r\n\r\n"


class Estragos(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.eet = Path(self.tmp.name)
        self.m = self.eet / "music"
        self.por("bp4", BP4, "bp4a1", "bp4enda1", "bp4zb", "bp4end")

    def por(self, nome, partitura, *sons):
        (self.m / nome).mkdir(parents=True)
        (self.m / f"{nome}.mus").write_bytes(partitura)
        for s in sons:
            (self.m / nome / f"{s}.acm").write_text(s)

    def ler(self, nome="bp4"):
        return (self.m / f"{nome}.mus").read_bytes()

    def test_arquivo_que_nao_e_mus_nao_entra_no_planejamento(self):
        # estrago da linha 24: 'or' coloca arquivos nao-.mus no loop
        (self.m / "leia.txt").write_bytes(b"@TAG FOO\n")
        mudar, ausentes = E.planejar(self.m)
        self.assertEqual(ausentes, [])


if __name__ == "__main__":
    unittest.main()

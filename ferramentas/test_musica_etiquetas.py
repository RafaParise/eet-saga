"""Testes do musica_etiquetas.py: python3 -m unittest test_musica_etiquetas (pasta falsa; nao toca jogo nenhum)."""
import os
import tempfile
import unittest
from pathlib import Path

import musica_etiquetas as E

BP4 = b"BP4\r\n4\r\nA1              @TAG ENDA1\r\nB1   @tag  ZB\r\nXA1     BP4 A2      @TAG ENDA1\r\nC1  @TAG END\r\n\r\n"


class Etiquetas(unittest.TestCase):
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

    def test_so_a_etiqueta_muda_e_o_resto_fica_byte_a_byte(self):
        self.assertEqual(E.musica_etiquetas(self.eet), (3, []))
        self.assertEqual(self.ler(), BP4.replace(b"ENDA1", b"enda1").replace(b"ZB", b"zb"))
        self.assertIn(b"@TAG END\r\n", self.ler())  # a palavra de parar nao e arquivo
        self.assertEqual(sorted(p.name for p in (self.m / "bp4").iterdir()), ["bp4a1.acm", "bp4end.acm", "bp4enda1.acm", "bp4zb.acm"])

    def test_etiqueta_que_ja_abre_nao_muda(self):
        self.por("x", b"X\n1\nA @TAG ENDA\nB @TAG endb\n", "xENDA", "xenda", "xendb")
        antes = self.ler("x")
        E.musica_etiquetas(self.eet)
        self.assertEqual(self.ler("x"), antes)

    def test_ausente_vai_para_a_lista_sem_inventar_arquivo(self):
        self.por("d4", b"B4\n1\nA1  @TAG ENDA1\nA2  @TAG ENDA1\n", "d4enda1")
        antes = self.ler("d4")
        self.assertEqual(E.musica_etiquetas(self.eet)[1], [("d4.mus", "ENDA1")])
        self.assertEqual(self.ler("d4"), antes)
        self.assertFalse((self.m / "b4").exists())

    def test_de_novo_nao_acha_nada_e_desfazer_volta_tudo(self):
        E.musica_etiquetas(self.eet)
        self.assertEqual(E.musica_etiquetas(self.eet), (0, []))
        self.assertEqual(E.desfazer(self.eet), 3)
        self.assertEqual(self.ler(), BP4)
        self.assertEqual(E.desfazer(self.eet), 0)

    def test_simulacao_nao_grava(self):
        self.assertEqual(E.main([str(self.eet)]), 0)
        self.assertEqual(self.ler(), BP4)
        self.assertFalse((self.m / E.REGISTRO).exists())

    def test_copia_por_link_nao_muda_junto(self):
        os.link(self.m / "bp4.mus", self.eet / "outra.mus")
        E.musica_etiquetas(self.eet)
        self.assertEqual((self.eet / "outra.mus").read_bytes(), BP4)

    def test_desfazer_recusa_partitura_mexida_por_outro(self):
        E.musica_etiquetas(self.eet)
        (self.m / "bp4.mus").write_bytes(b"outra coisa")
        self.assertEqual(E.main([str(self.eet), "--desfazer"]), 2)
        self.assertTrue((self.m / E.REGISTRO).exists())

    def test_pasta_errada(self):
        self.assertEqual(E.main([str(self.eet / "nao")]), 2)
        self.assertEqual(E.musica_etiquetas(self.eet / "nao"), (0, []))


if __name__ == "__main__":
    unittest.main()

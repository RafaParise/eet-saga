"""Testes do musica_voltas.py (pasta falsa; nao toca jogo nenhum)."""
import tempfile
import unittest
from pathlib import Path

import musica_etiquetas as E
import musica_voltas as V

D4 = b"B4\r\n2\r\nA1   @TAG ENDA1\r\nE4     B4 A1   @TAG ENDA1\r\n"


class Voltas(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.eet = Path(self.tmp.name)
        self.m = self.eet / "music"
        self.por("d4", D4, "d4a1", "d4e4", "d4enda1")

    def por(self, nome, partitura, *sons):
        (self.m / nome).mkdir(parents=True)
        (self.m / f"{nome}.mus").write_bytes(partitura)
        for s in sons:
            (self.m / nome / f"{s}.acm").write_text(s)

    def ler(self, n):
        return (self.m / f"{n}.mus").read_bytes()

    def test_cabecalho_e_volta_e_depois_os_finais(self):
        V.musica_voltas(self.eet)
        self.assertEqual(self.ler("d4"), b"D4\r\n2\r\nA1   @TAG ENDA1\r\nE4     D4 A1   @TAG ENDA1\r\n")
        self.assertEqual(E.musica_etiquetas(self.eet), (2, []))
        self.assertEqual(V.musica_voltas(self.eet), {})
        self.assertEqual(V.desfazer(self.eet), 1)
        self.assertEqual(self.ler("d4"), D4)

    def test_volta_sem_etiqueta_e_com_tabulacao(self):
        self.por("w1", b"W1\n1\nLOOP\tB1\tA2\n", "w1a2")
        V.musica_voltas(self.eet)
        self.assertEqual(self.ler("w1"), b"W1\n1\nLOOP\tW1\tA2\n")

    def test_pasta_que_existe_ou_trecho_que_nao_ha_nao_muda(self):
        self.por("npc", b"npc\n2\nC\nB  D4 A1\nX  B9 Z9\nA1   @TAG ENDA1\n", "npcc", "npcb")
        antes = self.ler("npc")
        self.assertNotIn("npc.mus", V.musica_voltas(self.eet))
        self.assertEqual(self.ler("npc"), antes)

    def test_desfazer_recusa_o_que_outro_mexeu(self):
        V.musica_voltas(self.eet)
        (self.m / "d4.mus").write_bytes(b"outra")
        self.assertEqual(V.main([str(self.eet), "--desfazer"]), 2)
        self.assertEqual(self.ler("d4"), b"outra")


if __name__ == "__main__":
    unittest.main()

"""Testes do provar_musica.py (sem jogo)."""
import tempfile
import unittest
from pathlib import Path

import provar_musica as P

LOG = """UVREF toca bp4
INFO: ERROR! Failed to load file (install:/music/bp4/bp4ENDA1.acm) at path: /x
INFO: ERROR! Failed to load file (install:/music/bp4/bp4ENDA1.acm) at path: /x
UVREF toca d1
UVREF toca nada
INFO: ERROR! Failed to load file (install:/music/x/x.acm) at path: /x
"""


class Musica(unittest.TestCase):
    def test_cada_falha_na_sua_musica_e_o_que_vem_depois_do_fim_nao_conta(self):
        self.assertEqual(P.falhas(LOG), {"bp4": ["bp4/bp4ENDA1.acm"], "d1": []})

    def test_veredito(self):
        ruim = {"bp4": ["e"]}
        self.assertEqual(P.veredito(["bp4"], ruim, {"bp4": []})[0], 0)
        self.assertEqual(P.veredito(["bp4"], ruim, ruim)[0], 1)
        self.assertEqual(P.veredito(["bp4"], ruim, {})[0], 2)            # nao tocou
        self.assertEqual(P.veredito(["bp4"], {"bp4": []}, {"bp4": []})[0], 2)  # o antes nao acusa: a prova nao ve nada
        self.assertEqual(P.veredito(["bp4"], None, {"bp4": []})[0], 0)
        self.assertEqual(P.veredito(["bp4", "d1"], {"bp4": ["e"], "d1": []}, {"bp4": ["e"], "d1": []})[0], 1)  # defeito ganha de sem prova

    def test_partitura_consertada_e_numero_da_musica(self):
        with tempfile.TemporaryDirectory() as t:
            m = Path(t) / "music"
            (m / "bp4").mkdir(parents=True)
            (m / "bp4/bp4enda1.acm").write_text("")
            (m / "bp4.mus").write_bytes(b"BP4\r\n1\r\nA1 @TAG ENDA1\r\n")
            self.assertEqual(P.consertadas(m, ["bp4"]), {m / "bp4.mus": b"BP4\r\n1\r\nA1 @TAG enda1\r\n"})
            (m / "SONGLIST.2da").write_text("2DA V1.0\n****\n  Name RESOURCE\n132 BP4 BP4.MUS\n211 IDBTLE1 D1.mus\n")
            self.assertEqual(P.numeros(m), {"bp4": 132, "d1": 211})

    def test_duracao(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "a.acm"
            f.write_bytes(b"\x97\x28\x03\x01" + (88200).to_bytes(4, "little") + (2).to_bytes(2, "little") + (22050).to_bytes(2, "little") + b"xxxx")
            self.assertEqual(P.duracao(f), 2.0)
            self.assertEqual(P.duracao(Path(t) / "nao"), 6.0)

    def test_sonda_da_volta(self):
        with tempfile.TemporaryDirectory() as t:
            m = Path(t)
            (m / "d1").mkdir()
            velho, novo = (f"D1\n3\nA1 @TAG E\nA2  @TAG E\nLoop {x} A2  @TAG E\n" for x in ("B1", "D1"))
            antes, depois, espera = P.sondas(m, {"d1.mus": (velho, novo, [])})
            self.assertEqual(antes, {m / "d1.mus": b"D1\n4\nA2\nLOOP B1 NAOA\nNAOB\nNAOA\n"})
            self.assertEqual(depois, {m / "d1.mus": b"D1\n4\nA2\nLOOP D1 NAOA\nNAOB\nNAOA\n"})
            self.assertEqual(espera, {"d1": 18.0})
            self.assertEqual(len(P.fases(["d1"], {"d1": 211}, espera)), 2)

    def test_veredito_das_voltas(self):
        a, b = {"d1": ["d1/d1NAOA.acm"]}, {"d1": ["d1/d1NAOB.acm"]}
        self.assertEqual(P.veredito_voltas(["d1"], b, a)[0], 0)
        self.assertEqual(P.veredito_voltas(["d1"], {"d1": []}, a)[0], 0)   # sem o conserto parava
        self.assertEqual(P.veredito_voltas(["d1"], a, a)[0], 2)            # ja voltava: conserto a toa
        self.assertEqual(P.veredito_voltas(["d1"], a, b)[0], 1)
        self.assertEqual(P.veredito_voltas(["d1"], a, {})[0], 2)

    def test_final_pede_a_do_dia_e_da_tempo(self):
        fs = P.fases(["bp4", "d1"], {"bp4": 132, "d1": 211, "mx": 9}, {"bp4": 11.0, "d1": 9.0}, "mx")
        self.assertEqual([ms for ms, _ in fs], [500, 20000, 5000, 11000, 5000, 9000])
        self.assertIn("SetMusic(0,9)", fs[0][1])
        self.assertTrue(all("StartMusic(0,2)" in fs[i][1] for i in (2, 4)))
        self.assertEqual(P.passos(["bp4", "d1"]), "log:UVREF.toca.bp4[.] log:UVREF.toca.d1[.] log:UVREF.toca.nada[.] log:UVREF.fim")
        self.assertEqual(P.falhas("UVREF toca bp4.\nFailed to load file (install:/music/bp4/bp4ENDA1.acm)\nUVREF toca nada.\n"), {"bp4": ["bp4/bp4ENDA1.acm"]})

    def test_tocou_de_menos_no_depois_nao_e_certo(self):
        log = lambda n: "UVREF toca bp4.\n" + (P.GIRO + "m_nValue=1\n") * n + "UVREF toca nada.\n" + P.GIRO  # noqa: E731
        self.assertEqual(P.giros(log(11)), {"bp4": 11, "nada": 1})
        self.assertEqual(P.curtas(["bp4"], P.giros(log(11)), P.giros(log(1))), {"bp4"})
        self.assertEqual(P.curtas(["bp4"], P.giros(log(11)), P.giros(log(10))), set())
        self.assertEqual(P.curtas(["bp4"], {}, P.giros(log(0))), set())  # copia sem o giro: nao ha o que comparar
        self.assertEqual(P.veredito(["bp4"], {"bp4": ["e"]}, {"bp4": []}, {"bp4"})[0], 2)
        self.assertEqual(P.veredito(["bp4"], {"bp4": ["e"]}, {"bp4": ["e"]}, {"bp4"})[0], 1)


if __name__ == "__main__":
    unittest.main()

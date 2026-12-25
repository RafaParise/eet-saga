import io
import struct
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vozes_jogador as V


def tlk(falas):
    ent, txt = b"", b""
    for som, t in falas:
        t = t.encode()
        ent += struct.pack("<H8sIIII", 3, som.encode(), 0, 0, len(txt), len(t))
        txt += t
    return b"TLK V1  \0\0" + struct.pack("<II", len(falas), 18 + len(ent)) + ent + txt


def iwd_falso(raiz, falas_pt, som_da_9="FEMALE1A"):
    """IWD com 2 conjuntos (female1, mmage1), 2 falas cada, mais um bdtp que tem de ficar de fora."""
    charsnd = b"2DA V1.0\r\n-1\r\n FEMALE1 MMAGE1 BDTPAM\r\n6 0 2 4\r\n9 1 3 -1\r\n"
    lua = b"filenames_stringrefs['FEMALE1'] = {5, 2}\nfilenames_stringrefs['MMAGE1'] = {6, 2}\n"
    dados = [(b"CHARSND", 0x3F4, charsnd), (b"BGEE", 0x409, lua)]
    pos = 20 + 16 * 2
    tab, corpo = b"", b""
    for i, (_, t, d) in enumerate(dados):
        tab += struct.pack("<IIIHH", i, pos + len(corpo), len(d), t, 0)
        corpo += d
    (raiz / "data").mkdir()
    (raiz / "data/DEFAULT.bif").write_bytes(b"BIFFV1  " + struct.pack("<III", 2, 0, 20) + tab + corpo)
    nome = b"data\\default.bif\0"
    k = b"KEY V1  " + struct.pack("<IIII", 1, 2, 24, 36) + struct.pack("<IIHH", 0, 64, len(nome), 1)
    k += b"".join(struct.pack("<8sHI", n, t, i) for i, (n, t, _) in enumerate(dados))
    (raiz / "chitin.key").write_bytes(k + nome)
    sons = ["FEMALE1B", som_da_9, "MMAGE1B", "MMAGE1A", "BDTPAMB", "", ""]
    en = ["one", "two", "three", "four", "aon", "Female 1", "Mage 1"]
    for lingua, falas in (("en_US", en), ("pt_BR", falas_pt)):
        (raiz / "lang" / lingua).mkdir(parents=True)
        (raiz / "lang" / lingua / "dialog.tlk").write_bytes(tlk(list(zip(sons, falas))))
    s = raiz / "lang/en_US/sounds"
    s.mkdir()
    for n in ("Female1a", "female1b", "mmage1a", "mmage1b", "bdtpama"):
        (s / f"{n}.wav").write_bytes(n.lower().encode())
    return raiz


PT = ["um", "[Low]dois", "três", "quatro", "aon", "Mulher 1", "Mago 1"]


class Testes(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.raiz = Path(t.name)
        (self.raiz / "iwd").mkdir()
        self.iwd = iwd_falso(self.raiz / "iwd", PT)

    def test_renomeia_so_as_que_batem_com_o_bg2_e_deixa_o_bdtp(self):
        plano = V.planejar(self.iwd)
        self.assertEqual([(p[0], p[1]) for p in plano], [("female1", "iwfeml1"), ("mmage1", "mmage1")])
        self.assertEqual(plano[0][3], {6: (0, "b"), 9: (1, "a")})

    def test_nome_novo_cabe_no_motor_com_a_letra(self):
        self.assertTrue(all(len(n) + 1 <= 8 for n in V.NOVOS.values()))

    def test_fala_sem_o_som_recusa(self):
        with tempfile.TemporaryDirectory() as t, self.assertRaises(SystemExit):
            V.planejar(iwd_falso(Path(t), PT, som_da_9="FEMALE1Z"))

    def test_nota_do_ator_sai_e_fala_que_e_so_nota_fica(self):
        self.assertEqual(V.sem_nota("[Low, sinister]Venha."), "Venha.")
        self.assertEqual(V.sem_nota("[risada]"), "[risada]")

    def test_montar_simula_por_padrao_e_aplicar_repete_igual(self):
        saida = self.raiz / "saida"
        args = ["--iwd", str(self.iwd), "--saida", str(saida)]
        with redirect_stdout(io.StringIO()):
            self.assertEqual(V.main(args), 0)
            self.assertFalse(saida.exists())
            V.main(args + ["--aplicar"])
            um = {p.relative_to(saida): p.read_bytes() for p in saida.rglob("*") if p.is_file()}
            V.main(args + ["--aplicar"])
        self.assertEqual(um, {p.relative_to(saida): p.read_bytes() for p in saida.rglob("*") if p.is_file()})
        self.assertEqual({f.name for f in (saida / "vozes_iwd/sons").iterdir()},
                         {"iwfeml1a.wav", "iwfeml1b.wav", "mmage1a.wav", "mmage1b.wav"})
        tra = (saida / "vozes_iwd/tra/pt_br/setup.tra").read_text()
        self.assertIn("~~~~~dois~~~~~ [IWFEML1A]", tra)
        self.assertIn("@100 = ~IWD: Mulher 1~", tra)

    def test_conferir_acha_o_que_falta(self):
        jogo = self.raiz / "jogo"
        (jogo / "lang/en_US/sounds").mkdir(parents=True)
        (jogo / "lang/pt_BR").mkdir()
        (jogo / "override").mkdir()
        plano = V.planejar(self.iwd)
        for _, novo, sons, _ in plano:
            for l, f in sons.items():
                (jogo / f"lang/en_US/sounds/{novo}{l}.wav").write_bytes(f.read_bytes())
        (jogo / "lang/pt_BR/dialog.tlk").write_bytes(tlk([("IWFEML1B", "um"), ("IWFEML1A", "dois"), ("MMAGE1B", "três"),
                                                          ("MMAGE1A", "quatro"), ("", "IWD: Mulher 1"), ("", "IWD: Mago 1")]))
        (jogo / "override/bgee.lua").write_text("filenames_stringrefs['IWFEML1'] = {4, 2}\nfilenames_stringrefs['MMAGE1'] = {5, 2}\n")
        tab = jogo / "override/charsnd.2da"
        tab.write_text("2DA V1.0\n-1\n IWFEML1 MMAGE1\n6 0 2\n9 1 3\n")
        self.assertEqual(V.conferir(plano, self.iwd, jogo), [])
        tab.write_text("2DA V1.0\n-1\n IWFEML1 MMAGE1\n6 1 2\n9 0 3\n")  # falas trocadas de linha
        (jogo / "lang/en_US/sounds/mmage1a.wav").unlink()
        self.assertEqual(len(V.conferir(plano, self.iwd, jogo)), 3)


if __name__ == "__main__":
    unittest.main()

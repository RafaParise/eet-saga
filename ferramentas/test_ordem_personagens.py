"""Testes do ordem_personagens.py com mods inventados (nenhum arquivo do jogo, nenhum WeiDU)."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ordem_personagens as o  # noqa: E402


def mod(tp2, **mais):
    return [{"tp2": tp2, "raiz": ".", "ingles": 0, "componentes": [{"number": 7}], **mais}]


def nomes(mods):
    return [(o.curto(t["tp2"]), passada) for _, t, passada, _ in o.ordenar(mods)]


class Ordem(unittest.TestCase):
    def test_bg1_saga_bg2_iwd(self):
        m = {"D [IWD]": mod("d/d.tp2"), "C [BG2]": mod("c/c.tp2"), "B [BG1+BG2]": mod("b/b.tp2"), "A [BG1]": mod("a/a.tp2")}
        self.assertEqual([n for n, _ in nomes(m)], ["a", "b", "c", "d"])

    def test_before_e_after_mandam_na_lista(self):
        m = {"A [BG2]": mod("a/setup-a.tp2", after=["c", "eet"]), "B [BG2]": mod("b/b.tp2"), "C [BG2]": mod("c/c.tp2", before=["b", "stratagems"])}
        self.assertEqual([n for n, _ in nomes(m)], ["c", "a", "b"])

    def test_dependencia_que_o_autor_nao_declarou(self):
        m = {"Askaria [BG1]": mod("x/Askaria.tp2") + mod("x/ChaosKnight.tp2")}
        self.assertEqual([n for n, _ in nomes(m)], ["chaosknight", "askaria"])

    def test_volta_para_si_mesma_e_acusada(self):
        with self.assertRaises(SystemExit):
            o.ordenar({"A [BG2]": mod("a/a.tp2", after=["b"]), "B [BG2]": mod("b/b.tp2", after=["a"])})

    def test_fala_entre_mods_so_depois_de_todos(self):
        m = {"Adrian [BG2]": mod("adrian/adrian.tp2"), "Z [BG2]": mod("z/z.tp2")}
        self.assertEqual(nomes(m), [("adrian", 1), ("z", 1), ("adrian", 2)])

    def test_componente_unico_usa_o_numero_do_autor(self):
        self.assertEqual(o.ordenar({"A [BG2]": mod("a/a.tp2")})[0][3], [7])

    def test_pacote_com_tres_mods_e_copias_repetidas(self):
        tres = mod("m/TheBeaurinLegacy.tp2") + mod("m/Setup-Zakrion_BG1.tp2") + mod("m/Zakrion_BG1.tp2") + mod("m/Setup-Zakrion_BG2.tp2")
        m = {"The Beaurin Legacy [BG2]": tres, "Zakrion [BG1]": tres, "Zakrion for BG2 [BG2]": tres}
        self.assertEqual([n for n, _ in nomes(m)], ["zakrion_bg1", "thebeaurinlegacy", "zakrion_bg2"])


class Arquivos(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = Path(t.name)

    def test_ini_ignora_comentario_no_lugar_do_valor(self):
        (self.d / "a.ini").write_text("[Metadata]\nBefore = # This mod must be installed *after*\nAfter = EET, Isra\n")
        self.assertEqual(o.ini(self.d), {"after": ["eet", "isra"]})

    def test_raiz_com_tp2_dentro_ou_ao_lado(self):
        (self.d / "Mod/tra").mkdir(parents=True)
        (self.d / "Mod/tra/setup.tra").touch()
        texto = "LANGUAGE ~English~ ~english~ ~mod/tra/setup.tra~"
        self.assertEqual(o.raiz_do_mod(self.d / "Mod/mod.tp2", texto), self.d)
        self.assertEqual(o.raiz_do_mod(self.d / "setup-mod.tp2", texto), self.d)

    def test_log_so_conta_o_mod_e_nao_o_comentario(self):
        (self.d / "WeiDU.log").write_text("// ~A/A.TP2~ #0 #9\n~A/SETUP-A.TP2~ #0 #1 // x\n~B/B.TP2~ #0 #2\n")
        self.assertEqual(o.no_log(self.d, "a/setup-a.tp2"), {1})

    def test_nao_escreve_por_cima_do_que_e_do_jogo(self):
        raiz, jogo = self.d / "r", self.d / "j"
        for p in (raiz / "mod", raiz / "override", jogo / "override"):
            p.mkdir(parents=True)
        (raiz / "override/x").write_text("mod")
        self.assertEqual(o.por_no_jogo(raiz, jogo), ["override"])
        self.assertFalse((jogo / "override/x").exists())
        self.assertTrue((jogo / "mod").is_dir())
        self.assertEqual(o.por_no_jogo(raiz, jogo), ["override"])  # a pasta do proprio mod, na 2a passada, nao e choque

    def test_dois_mods_com_a_mesma_pasta_recebem_so_o_que_falta(self):
        jogo = self.d / "j"
        jogo.mkdir()
        for m, extra in (("a", "um"), ("b", "dois")):
            (self.d / m / "EE").mkdir(parents=True)
            (self.d / m / "EE/igual").write_text(m)
            (self.d / m / "EE" / extra).write_text(m)
        self.assertEqual(o.por_no_jogo(self.d / "a", jogo), [])
        self.assertEqual(o.por_no_jogo(self.d / "b", jogo), ["EE/igual"])
        self.assertEqual((jogo / "EE/igual").read_text(), "a")
        self.assertTrue((jogo / "EE/dois").is_file())
        self.assertEqual(o.por_no_jogo(self.d / "b", jogo), [])

    def test_raiz_com_mod_folder(self):
        (self.d / "Mod/tra").mkdir(parents=True)
        (self.d / "Mod/tra/setup.tra").touch()
        self.assertEqual(o.raiz_do_mod(self.d / "Mod/setup-mod.tp2", "LANGUAGE ~E~ ~e~ ~%MOD_FOLDER%/tra/setup.tra~"), self.d)

    def test_conserto_do_kitanya_uma_vez_so(self):
        errado, certo = o.CONSERTOS["kitanya.tp2"][0]
        f = self.d / "kitanya.tp2"
        f.write_text("A\n" + errado + "B\n")
        o.consertar(f)
        o.consertar(f)
        self.assertEqual(f.read_text(), "A\n" + certo + "B\n")

    def test_recusa_pasta_que_nao_e_copia(self):
        with self.assertRaises(SystemExit):
            o.provar(self.d, self.d / "s.jsonl", {}, {})

    def test_ve_o_jogo_aberto(self):
        (self.d / "12").mkdir()
        (self.d / "12/comm").write_text("bash\n")
        self.assertFalse(o.jogo_aberto(self.d))
        (self.d / "12/comm").write_text("BaldursGateII\n")
        self.assertTrue(o.jogo_aberto(self.d))


if __name__ == "__main__":
    unittest.main()

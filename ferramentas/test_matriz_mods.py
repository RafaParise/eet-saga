"""Testes do matriz_mods.py com um jogo de mentira."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matriz_mods as M  # noqa: E402


class Falso:
    def __init__(self, d):
        self.d = d

    def nomes(self, e):
        return sorted(n for n, x in self.d if x == e)

    def ler(self, n, e):
        return self.d.get((n, e), b"")


JOGO = Falso({("bg0100", "are"): b"\0GORION\0\0id1000\0", ("id1000", "are"): b"\0hrothgar\0", ("gorion", "cre"): b"\0gordlg\0espada\0",
              ("gordlg", "dlg"): b"", ("espada", "itm"): b"\0hrothgar\0", ("hrothgar", "cre"): b"", ("solto", "bcs"): b""})


class Testes(unittest.TestCase):
    def test_areas(self):
        for a, j in (("oh9310", "BP"), ("oh2010", "BG1"), ("oh6300", "BG2"), ("ar4000", "ToB"), ("ar0602", "BG2"), ("bd0120", "SoD"), ("iw0000", "IWD2")):
            self.assertEqual(M.jogo_da_area(a), j)
        self.assertIsNone(M.jogo_da_area("tu0015"))

    def test_alcance_nao_atravessa_area_nem_item(self):
        de = M.alcance(JOGO)
        self.assertEqual(de["gordlg", "dlg"], {"BG1"})
        self.assertEqual(de["espada", "itm"], {"BG1"})
        self.assertEqual(de["hrothgar", "cre"], {"IWD1"})
        self.assertNotIn(("solto", "bcs"), de)

    def test_nome_livre_nao_e_recurso(self):
        self.assertEqual(M.so_recursos(b'xx"BERNARD"y ola gorion', "dlg"), b"BERNARD")
        a = bytearray(0x11C + 0x110)
        a[:8] = b"AREAV1.0"
        M.struct.pack_into("<IH", a, 0x54, 0x11C, 1)
        a[0x11C:0x123], a[0x19C:0x1A2] = b"Bernard", b"GORION"
        self.assertNotIn(b"Bernard", M.so_recursos(bytes(a), "are"))
        self.assertIn(b"GORION", M.so_recursos(bytes(a), "are"))

    def test_celulas(self):
        de = M.alcance(JOGO)
        c = M.celulas({"gorion.cre", "gordlg.dlg", "bg0100.are", "kit.2da"}, de)
        self.assertEqual((c["BG1"], c["IWD1"]), (3, "-"))
        self.assertEqual(set(M.celulas({"kit.2da", "solto.bcs"}, de).values()), {"regra"})

    def test_registro_e_motivo(self):
        with tempfile.TemporaryDirectory() as t:
            j = Path(t)
            (j / "Mod/backup/7").mkdir(parents=True)
            (j / "Mod/m.tp2").write_text("BACKUP ~mod/backup/~\n")
            (j / "Mod/backup/7/MAPPINGS.7").write_text("override/gorion.cre\tmod/backup/7/gorion.cre\n")
            (j / "Mod/backup/7/UNINSTALL.7").write_text("override/novo.itm\nweidu_external/lang/x.tra\n")
            p = M.pasta_do_registro(j, "MOD/M.TP2")
            self.assertEqual(M.tocados(p / "7", 7), {"gorion.cre", "novo.itm"})
        linhas = [{"mod": "MOD", "comp": 7, "nome": "x", "arquivos": 1, "cel": M.celulas({"gorion.cre"}, M.alcance(JOGO))}]
        self.assertEqual(len(M.abertas(linhas, {})), 6)
        self.assertEqual(M.abertas(linhas, {"MOD:7": {"*": "impossivel: x"}}), [])
        self.assertEqual(len(M.abertas(linhas, {"MOD:7": {"*": "aberto: x"}})), 6)
        self.assertIn("**FALTA**", M.texto_md(linhas, {"MOD": {"SoD": "similar: y"}}))


if __name__ == "__main__":
    unittest.main()

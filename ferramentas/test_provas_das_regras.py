"""testes do provas_das_regras.py: nenhuma prova orfa, e toda chamada usa so opcao que a prova conhece"""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provas_das_regras as r  # noqa: E402


class T(unittest.TestCase):
    def test_nenhuma_orfa(self):
        self.assertEqual(r.orfas(), [], "por em PROVAS, noutra bateria, ou em FORA com o motivo")

    def test_a_orfa_aparece(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "provar_nova.py").write_text("")
            Path(d, "provar_velha.py").write_text("")
            Path(d, "provar_final.sh").write_text("    velha|outra) rj \"$n\" python3 \"$F/provar_$n.py\" ;;\n")
            self.assertEqual(r.orfas(Path(d), Path(d)), ["nova"])

    def test_opcoes_existem(self):
        for n, (_, prova, args) in r.PROVAS.items():
            f = r.AQUI / ("provar_saga_racas.sh" if prova == "saga_racas" else f"provar_{prova}.py")
            self.assertTrue(f.is_file(), n)
            t = f.read_text(encoding="utf-8")
            for x in args:
                if x.startswith("--"):
                    self.assertRegex(t, re.escape(x) + r"\b", f"{n}: {x}")

    def test_exige_o_que_a_prova_exige(self):
        for n, (_, prova, args) in r.PROVAS.items():
            if prova != "saga_racas":
                t = (r.AQUI / f"provar_{prova}.py").read_text(encoding="utf-8")
                # --base e --equipe sem valor proprio tambem: a racas-livro quebrou na copia do save, sem --base (01/01/2027)
                for x in re.findall(r'add_argument\("(--[\w-]+)"[^\n]*required=True', t) + re.findall(r'add_argument\("(--base|--equipe)"(?![^\n]*default)', t):
                    self.assertIn(x, args, n)

    def test_passagens_usam_o_save_dos_seis(self):
        with tempfile.TemporaryDirectory() as d:
            c = r.comando("poderes-passagens", Path("COPIA"), Path(d))
            self.assertEqual(subprocess.run(c, capture_output=True).returncode, 2)  # sem o save: sem prova, nunca vermelha nem equipe comum
            save = Path(d, "poderes-dos-seis/poderes/s0/000000001-(Prova) x")
            save.mkdir(parents=True)
            (save / "BALDUR.gam").write_bytes(b"")
            c = r.comando("poderes-passagens", Path("COPIA"), Path(d))
            self.assertEqual(c[c.index("--equipe") + 1], str(save))
            self.assertNotIn("{SEIS}", " ".join(c))

    def test_sem_motivo_repetido(self):
        self.assertFalse({p for _, p, _ in r.PROVAS.values()} & set(r.FORA))

    def test_pedido_escrito(self):
        for n, (ped, *_) in r.PROVAS.items():
            self.assertRegex(ped, r"^P\d+( P\d+)*$", n)

    def test_joga_o_que_esta_instalado(self):
        """01/01/2027: a `queda` montava o conserto na hora; na versao final passaria ate com a instalacao errada"""
        tem = {n: args for n, (_, prova, args) in r.PROVAS.items() if (f := r.AQUI / f"provar_{prova}.py").is_file() and 'add_argument("--instalado"' in f.read_text(encoding="utf-8")}
        self.assertLessEqual({"queda", "entrega-esquecida"}, set(tem))
        self.assertEqual([n for n, args in tem.items() if "--instalado" not in args], [])

    def test_comando(self):
        c = r.comando("bandos", Path("/x/_prova-a"), Path("/s"))
        self.assertIn("/x/_prova-a/override", c)
        self.assertEqual(c[4], "/s/bandos")


if __name__ == "__main__":
    unittest.main()

"""Falas inventadas: nenhum texto do jogo entra no git. O WeiDU de verdade instala num jogo de mentira."""
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vozes_desperados as W
from test_vozes_jogador import tlk

LINHAS = [1, 6, 7, 8, 9, 10, 18, 19, 20, 26, 27, 32, 35, 53, 65, 67, 84]


class Testes(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.r = Path(t.name)
        self.tabela = {c: {"nome": n, "falas": {str(l): [f"{i:02d}e{l:02d}v00", f"line {l} {n}", f"fala {l} é {n}"] for l in LINHAS}}
                       for i, (c, n) in enumerate((("DWAAAAA", "Ana"), ("DWBBBBB", "Zé O'Dor")))}
        (self.r / "dados/sons").mkdir(parents=True)
        for v in self.tabela.values():
            for s, _, _ in v["falas"].values():
                (self.r / f"dados/sons/{s}.wav").write_bytes(s.encode())

    def plano(self):
        (self.r / "dados/falas.json").write_text(json.dumps(self.tabela), encoding="utf-8")
        return W.planejar(self.r / "dados")

    def test_recursos_unicos_com_ate_8_letras(self):
        rec = [f[1] for p in self.plano() for f in p[2]]
        self.assertEqual(len(rec), len(set(rec)))
        self.assertTrue(all(len(x) <= 8 for x in rec))

    def test_recusa_buraco_repetida_sem_texto_e_linha_que_falta(self):
        f = self.tabela["DWAAAAA"]["falas"]
        for estraga in (lambda: f.update({"12": ["x", "a", "b"]}), lambda: f.update({"10": f["9"]}), lambda: f.update({"10": ["y", "a", " "]}), lambda: f.pop("7")):
            antes = dict(f)
            estraga()
            with self.assertRaises(SystemExit):
                self.plano()
            f.clear()
            f.update(antes)
        self.plano()

    @unittest.skipUnless(shutil.which("weidu"), "sem weidu no PATH")
    def test_instala_num_jogo_de_mentira_e_confere(self):
        plano, j = self.plano(), self.r / "jogo"
        mod = W.montar(plano, self.r / "dados", j, conv=lambda p: shutil.copyfile(*p))
        t = (mod / f"{W.MOD}.tp2").read_text(encoding="utf-8").replace("REQUIRE_PREDICATE GAME_IS ~eet~ ~EET~\n", "")
        (mod / f"{W.MOD}.tp2").write_text(t, encoding="utf-8")
        (j / "override").mkdir()
        (j / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<IIII", 0, 0, 24, 24))
        for _, l in W.IDIOMAS:
            (j / f"lang/{l}/sounds").mkdir(parents=True)
            (j / f"lang/{l}/dialog.tlk").write_bytes(tlk([("", "zero")]))
        (j / "override/CHARSND.2da").write_text("2DA V1.0\n-1\nMALE1\n" + "".join(f"{l} -1\n" for l in range(1, 100)))
        (j / "override/bgee.lua").write_text("x = 1\nfilenames_stringrefs = {}\nfilenames_stringrefs['MALE1'] = {0, 2}\n")
        r = subprocess.run(["weidu", f"{W.MOD}/{W.MOD}.tp2", "--nogame", "--tlkin", "lang/pt_BR/dialog.tlk", "--tlkout", "lang/pt_BR/dialog.tlk", "--search", "override",
                            "--language", "1", "--force-install", "0", "--no-exit-pause", "--noautoupdate"], cwd=j, capture_output=True, text=True, stdin=subprocess.DEVNULL)
        self.assertIn("SUCCESSFULLY INSTALLED", r.stdout, r.stdout[-1500:])
        self.assertEqual(W.conferir(plano, j, mod), [])
        (j / "override/dwv0001.wav").unlink()
        self.assertEqual(len(W.conferir(plano, j, mod)), 1)


if __name__ == "__main__":
    unittest.main()

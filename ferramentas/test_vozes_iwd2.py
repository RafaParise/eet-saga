import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vozes_iwd2 as W
from test_vozes_jogador import tlk

LET = list(W.LETRA.items())


class Testes(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.r = Path(t.name)
        for pasta, pre, n in (("Male_Monk_1", "mk_", 43), ("HoW_Male_1", "HMONE0", 41)):
            (self.r / "sons" / pasta).mkdir(parents=True)
            for i in range(1, n + 1):
                (self.r / "sons" / pasta / f"{pre}{i:02d}.wav").write_bytes(f"{pasta}{i}".encode())
        # os 25 sons do IWD1: a linha de cada letra diz o numero que o IWD2 deu a ela
        num = {l: n for ns, ls in W.GRUPOS for n, l in zip(ns, ls)}
        self.pares = {"HoW_Male_1": {"iguais": {"male1": 25}, "pares": {f"HMONE0{num[l]:02d}": f"Male1{c}" for l, c in LET if l != 65}}}
        with redirect_stdout(io.StringIO()):
            self.plano = W.planejar(self.r / "sons", self.pares)
        self.falas = {l: {f[3]: f"{l} {f[3]}" for p in self.plano for f in p[2]} for l in ("en_US", "pt_BR")}

    def test_grupos_cobrem_1_a_41_sem_repetir_linha(self):
        self.assertEqual([n for g in W.GRUPOS for n in g[0]], list(range(1, 42)))
        linhas = [l for g in W.GRUPOS for l in g[1]]
        self.assertEqual((len(linhas), len(set(linhas))), (41, 41))
        self.assertTrue(all(len(a) == len(b) for a, b in W.GRUPOS))

    def test_voz_nova_inteira_e_a_que_existe_so_em_linha_vazia(self):
        velha, nova = self.plano
        self.assertEqual((velha[0], velha[1], len(velha[2])), ("IWMALE1", False, 16))
        self.assertFalse({f[0] for f in velha[2]} & (set(W.LETRA) - {65}))
        self.assertEqual((nova[0], nova[1], len(nova[2])), ("I2MMONK", True, 41))

    def test_nomes_de_som_unicos_e_com_ate_8_letras(self):
        n = [f[1] for p in self.plano for f in p[2]]
        self.assertEqual(len(n), len(set(n)))
        self.assertTrue(all(len(x) <= 8 for x in n))
        self.assertTrue(all(len(v[0]) == 7 for v in W.NOVAS.values()))

    def test_ocasiao_cheia_deixa_o_som_fora_e_avisa(self):
        d = self.pares["HoW_Male_1"]["pares"]
        velho = next(k for k, v in d.items() if v == "Male1m")
        d["HMONE035"] = d.pop(velho)  # a morte do IWD1 virou ferimento no IWD2
        with redirect_stdout(io.StringIO()) as s:
            plano = W.planejar(self.r / "sons", self.pares)
        self.assertIn("fora: HoW_Male_1 som 38", s.getvalue())
        self.assertEqual(len(plano[0][2]), 15)

    def test_sem_traducao_recusa(self):
        (self.r / "legendas.json").write_text(json.dumps(self.falas["en_US"]))
        with self.assertRaises(SystemExit):
            W.textos(self.plano, self.r)

    def jogo(self, mod):
        j = self.r / "jogo"
        (j / "override").mkdir(parents=True)
        shutil.copytree(mod / "sons", j / "lang/en_US/sounds")
        for f in (mod / "avulsos").iterdir():
            shutil.copy(f, j / "override")
        falas, cols = [], {}
        for col, _, fs in self.plano:
            cols[col] = {l: 7 for l in W.LETRA} if col == "IWMALE1" else {}
            for linha, som, _, chave in fs:
                cols[col][linha] = len(falas)
                falas.append((som, self.falas["pt_BR"][chave]))
        lua = []
        for col, pt, _ in W.NOVAS.values():
            lua.append(f"filenames_stringrefs['{col}'] = {{{len(falas)}, 2}}")
            falas.append(("", f"IWD2: {pt}"))
        (j / "override/bgee.lua").write_text("\n".join(lua))
        (j / "override/CHARSND.2DA").write_text("2DA V1.0\n-1\n" + " ".join(cols) + "\n" + "\n".join(
            f"{l} " + " ".join(str(c.get(l, -1)) for c in cols.values()) for l in range(1, 100)))
        (j / "lang/pt_BR").mkdir(parents=True)
        (j / "lang/pt_BR/dialog.tlk").write_bytes(tlk(falas))
        return j

    def test_montar_e_conferir_acusa_o_que_estraga(self):
        mod = W.montar(self.plano, self.falas, self.r / "saida", conv=lambda p: shutil.copy(*p))
        j = self.jogo(mod)
        self.assertEqual(W.conferir(self.plano, self.falas, j, mod), [])
        (j / "override/i2v0001.wav").unlink()
        self.assertEqual(len(W.conferir(self.plano, self.falas, j, mod)), 1)
        t = j / "override/CHARSND.2DA"
        t.write_text("\n".join(l if not l.startswith("27 ") else "27 -1 -1" for l in t.read_text().splitlines()))
        self.assertTrue(any("o motor para ali" in e for e in W.conferir(self.plano, self.falas, j, mod)))


if __name__ == "__main__":
    unittest.main()

"""a biblioteca dos convidados e a prova das telas, sem abrir o jogo"""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convidados as c  # noqa: E402
import provar_telas_convidado as t  # noqa: E402

LOG = ("UVREF estado antes -1 1 2 3 4 5 6 6\nUVREF convidado MINSC 70 X 1/1\nUVREF estado mochila 5 1 2 3 4 5 70 6\nUVREF tela mochila 70 Minsc\nUVREF estado salvou 5 1 2 3 4 5 70 6\n"
       "UVREF estado fechou-mochila -1 1 2 3 4 5 6 6\nUVREF convidado DYNAHEIR 80 X 1/1\nUVREF estado ficha 5 1 2 3 4 5 80 6\nUVREF tela ficha 80 Dynaheir\nUVREF estado fechou-ficha -1 1 2 3 4 5 6 6\n"
       "UVREF estado magias 5 1 2 3 4 5 80 6\nUVREF tela magias 80 Dynaheir\nUVREF estado fechou-magias -1 1 2 3 4 5 6 6\n")


def save(minsc, heroi):
    eq = {n: {"area": "BG2600", "ea": 2, "itens": []} for n in ("Player1", "A", "B", "C", "D", "E")}
    eq["Player1"]["itens"] = heroi
    return {"equipe": eq, "fora": {"Minsc": {"area": "BG2600", "ea": 3, "itens": minsc}, "Dynaheir": {"area": "BG2600", "ea": 3, "itens": ["Z"]}}}


class Convidados(unittest.TestCase):
    def test_build_id(self):
        self.assertEqual(c.build_id().hex(), "4247821a11692cc5a3e5a2a55b721254f0b104eb")

    def test_serve(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(c.serve(d))
            Path(d, "BaldursGateII").write_bytes(b"\x7fELF" + b"GNU\0" + c.build_id())
            self.assertTrue(c.serve(d))
            Path(d, "BaldursGateII").write_bytes(b"\x7fELF" + b"GNU\0" + bytes(20))
            self.assertFalse(c.serve(d))

    def test_compila_e_fica_parada_fora_do_jogo(self):
        with tempfile.TemporaryDirectory() as d:
            so = c.compilar(Path(d, "c.so"))
            x = subprocess.run(["/bin/echo", "oi"], env={**os.environ, "LD_PRELOAD": str(so)}, capture_output=True, text=True)
            self.assertEqual((x.returncode, x.stdout, x.stderr), (0, "oi\n", ""))

    def test_nome_da_biblioteca_nao_se_repete_no_menu(self):
        """26/12: o menu tinha uma uvConvSobe (o brilho do nivel) que apagava a da biblioteca, e o convidado nunca subia para a vaga"""
        raiz = Path(__file__).resolve().parent
        dela = set(re.findall(r'\{"(uvConv\w*)", l_', (raiz / "convidados" / "convidados.c").read_text(encoding="utf-8")))
        lib = raiz.parent / "mods" / "univo_eet" / "lib"
        do_menu = set(re.findall(r"function (uvConv\w*)", "".join(x.read_text(encoding="utf-8") for x in lib.glob("convidados*.menu"))))
        self.assertGreater(len(dela), 10)
        self.assertEqual(dela & do_menu, set())

    def test_comparar(self):
        antes, depois = save(["ESPADA", "MACA"], []), save(["MACA"], ["ESPADA"])
        s = {"juntos": antes, "dentro": depois, "depois": depois}
        self.assertEqual(t.comparar(s, LOG), [])
        self.assertTrue(t.comparar({**s, "depois": save(["MACA"], [])}, LOG))  # sumiu
        self.assertTrue(t.comparar({**s, "depois": save(["ESPADA", "MACA"], ["ESPADA"])}, LOG))  # dobrou
        self.assertTrue(t.comparar({"juntos": antes, "dentro": antes, "depois": antes}, LOG))  # nada passou
        self.assertTrue(t.comparar(s, LOG.replace("fechou-ficha -1 1 2 3 4 5 6 6", "fechou-ficha -1 1 2 3 4 5 80 6")))  # vaga perdida
        self.assertTrue(t.comparar(s, LOG.replace("tela ficha 80 Dynaheir", "tela ficha 6 Kaira")))
        self.assertTrue(t.comparar(s, ""))


if __name__ == "__main__":
    unittest.main()

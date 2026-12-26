import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import livros_classes as lc  # noqa: E402

TODAS = {c: {"tabela": "t", "livro": "L", "url": "u", "linhas": []} for c in lc.CLASSES}


def com(como, valor):
    return {**TODAS, "PALADIN": {**TODAS["PALADIN"], "linhas": [{"o_que": "aura", "nivel": 1, "como": como, "valor": valor}]}}


class Livros(unittest.TestCase):
    def test_certo(self):
        self.assertEqual(lc.conferir(com("tabela", "AP_X"), {"t": {"AP_X": [1]}}, {}), [])
        self.assertEqual(lc.conferir(com("texto", "Aura de"), {}, {"PALADIN": "- aura de Proteção"}), [])
        self.assertEqual(lc.conferir(com("fora", "o motor não tem"), {}, {}), [])

    def test_falta(self):
        self.assertEqual(len(lc.conferir(com("tabela", "AP_X"), {"t": {}}, {})), 1)
        self.assertEqual(len(lc.conferir(com("texto", "Aura"), {}, {"PALADIN": "nada"})), 1)
        self.assertEqual(len(lc.conferir(com("fora", ""), {}, {})), 1)
        self.assertEqual(len(lc.conferir({}, {}, {})), len(lc.CLASSES))

    def test_nivel(self):
        cl = com("tabela", "AP_X")
        self.assertEqual(lc.niveis(cl, {"t": {"AP_X": [1, 5]}}, {}, {}), ({("PALADIN", "aura"): 1}, []))
        self.assertEqual(len(lc.niveis(cl, {"t": {"AP_X": [7]}}, {"BG2": {"t": {"AP_X": [3]}}}, {})[1]), 1)
        self.assertEqual(lc.niveis(cl, {"t": {"AP_X": [7]}}, {"BG2": {"t": {"AP_X": [7]}}}, {})[1], [])
        self.assertEqual(lc.niveis(cl, {"t": {"AP_X": [7]}}, {}, {"AP_X": {}})[1], [])

    def test_kit_sem_origem(self):
        self.assertEqual(lc.origem_kits({"A": 1, "B": 2, "RESERVE": 3}, {"BG2": {"A"}}), {"A": ["BG2"], "B": []})

    def test_dados(self):
        d = json.loads((lc.ks.PROJETO / "docs/classes-livros.json").read_text(encoding="utf8"))["classes"]
        self.assertEqual(set(d), lc.CLASSES)


if __name__ == "__main__":
    unittest.main()

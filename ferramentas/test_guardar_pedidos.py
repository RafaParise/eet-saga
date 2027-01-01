import json
import tempfile
import unittest
from pathlib import Path

import guardar_pedidos as g


class Teste(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d, self.l = Path(t.name) / "copia", Path(t.name) / "l.json"

    def poe(self, *ids):
        self.l.write_text(json.dumps({"itens": [{"id": i} for i in ids]}))

    def test_guarda_cada_versao_e_nao_repete(self):
        self.poe("P1")
        a = g.guardar_lista(self.l, self.d, "1")
        self.assertEqual(g.guardar_lista(self.l, self.d, "2"), a)
        self.poe("P1", "P2")
        g.guardar_lista(self.l, self.d, "3")
        self.assertEqual(len(g.copias(self.d)), 2)

    def test_pedido_que_sumiu_e_recusado_e_a_copia_boa_fica(self):
        self.poe("P1", "P2")
        a = g.guardar_lista(self.l, self.d, "1")
        self.poe("P1")
        with self.assertRaises(ValueError):
            g.guardar_lista(self.l, self.d, "2")
        self.assertEqual(g.ids(a.read_text()), {"P1", "P2"})


if __name__ == "__main__":
    unittest.main()


def test_fala_vai_inteira_e_volta_igual(tmp_path):
    import guardar_pedidos as gp
    tem = {"aaaaaaaa": ("2026-12-26T00:04", "quero ## tudo | sem faltar"), "bbbbbbbb": ("2026-12-25T10:00", "outra fala")}
    arq = tmp_path / "FALAS.md"
    arq.write_text(gp.escrever_falas(tem, {"aaaaaaaa": {"itens": ["P199", "P200"]}}), encoding="utf-8")
    assert gp.ler_falas(arq) == tem
    assert "aaaaaaaa | 2026-12-26T00:04 | P199, P200" in arq.read_text(encoding="utf-8")
    assert gp.ler_falas(tmp_path / "nao-ha.md") == {}


def test_fora_do_git_copia_o_que_mudou_e_nunca_apaga(tmp_path, monkeypatch):
    raiz, copia = tmp_path / "projeto", tmp_path / "copia"
    (raiz / "mods/univo_continuidade").mkdir(parents=True)
    a, b = raiz / "mods/univo_continuidade/a.tp2", raiz / "mods/univo_continuidade/b.baf"
    a.write_text("1")
    b.write_text("2")
    monkeypatch.setattr(g, "RAIZ", raiz)
    g.guardar_fora_do_git(copia)
    a.write_text("novo")
    b.unlink()
    g.guardar_fora_do_git(copia)
    d = copia / "fora-do-git/mods/univo_continuidade"
    assert (d / "a.tp2").read_text() == "novo" and (d / "b.baf").read_text() == "2"

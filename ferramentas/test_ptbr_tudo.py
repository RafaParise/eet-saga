#!/usr/bin/env python3
"""Testes do ptbr_tudo.py com pastas falsas, sem tocar o jogo de verdade.
Monkeypatcha as funcoes wrappers (refazer, acrescentar_ptbr, instalar_mods) para
validar o encadear de etapas: simulacao por default, para no primeiro erro, retoma.
"""
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ptbr_tudo as T  # noqa: E402


def montar(raiz):
    base, bg2 = raiz / "EET", raiz / "BG2"
    bgee = base / "bgee"
    bgee.mkdir(parents=True)
    (bgee / "WeiDU.log").write_text("// log\n~BG1UB/BG1UB.TP2~ #0 #0 // x\n")
    (bgee / "cdtweaks").mkdir()
    (bgee / "EET.tp2").write_text("sobra")
    eet = base / "eet"
    eet.mkdir()
    (eet / "WeiDU.log").write_text("~EET/EET.TP2~ #0 #0 // EET core: v15.0\n")
    (eet / "marca-v1").write_text("v1")
    (eet / "EET.tp2").write_text("LANGUAGE ~English~\n")
    (eet / "weidu").write_text("#!/bin/sh\n")
    bg2.mkdir()
    (bg2 / "chitin.key").write_text("k")
    (bg2 / "BaldursGateII").write_text("elf")
    dl = base / "downloads"
    dl.mkdir()
    import zipfile
    for pasta, tp2, comps, langs in [
        ("cdtweaks", "cdtweaks.tp2", [10], "LANGUAGE ~English~\n"),
        ("classic-movies", "BGEEClassicMovies.tp2", [4], "LANGUAGE ~English~\n"),
        ("subrace", "subrace.tp2", [3], "LANGUAGE ~Russian~\nLANGUAGE ~English~\n"),
    ]:
        with zipfile.ZipFile(dl / (pasta + ".zip"), "w") as z:
            z.writestr(f"{pasta}/{tp2}", langs)
            z.writestr(f"{pasta}/setup-{pasta}", "weidu")
    saida = base / "_instaladores" / "eet-pt_BR"
    saida.mkdir(parents=True)
    (saida / "EET.tp2").write_text("LANGUAGE ~Portugues do Brasil~\nLANGUAGE ~English~\n")
    (saida / "setup-EET.tp2").write_text("x")
    return base, bg2, dl


class Testes(unittest.TestCase):
    def setUp(self):
        cache = Path.home() / ".cache"
        cache.mkdir(exist_ok=True)
        self._tmp = tempfile.TemporaryDirectory(dir=cache)
        self.raiz = Path(self._tmp.name)
        self.base, self.bg2, self.dl = montar(self.raiz)
        self.chamadas = []
        self._logs, T.LOGS = T.LOGS, self.raiz / "_logs"  # nunca gravar no _logs do jogo de verdade

    def tearDown(self):
        T.LOGS = self._logs
        self._tmp.cleanup()

    def _fake(self, cod=0, out="ok"):
        def fake(*args, **kw):
            aplicar = kw.get("aplicar")
            if aplicar is None:
                for v in args[2:4]:
                    if isinstance(v, bool):
                        aplicar = v
                        break
            self.chamadas.append(("refazer", aplicar))
            return cod, out
        return fake

    def test_simulacao_nao_chama_aplicar(self):
        T.refazer = self._fake(0, "ok")
        T.acrescentar_ptbr = self._fake(0, "ok")
        T.instalar_mods = self._fake(0, "ok")
        cod = T.main(["--base", str(self.base), "--downloads", str(self.dl)])
        self.assertEqual(cod, 0)
        for _, aplicar in self.chamadas:
            self.assertFalse(aplicar)

    def test_aplicar_chama_todas_com_aplicar(self):
        T.refazer = self._fake(0, "ok")
        T.acrescentar_ptbr = self._fake(0, "ok")
        T.instalar_mods = self._fake(0, "ok")
        cod = T.main(["--base", str(self.base), "--downloads", str(self.dl), "--aplicar"])
        self.assertEqual(cod, 0)
        self.assertEqual(len(self.chamadas), 3)
        for _, aplicar in self.chamadas:
            self.assertTrue(aplicar)

    def test_para_no_primeiro_erro(self):
        def falha_refazer(*a, **k):
            aplicar = k.get("aplicar")
            if aplicar is None:
                for v in a[2:4]:
                    if isinstance(v, bool):
                        aplicar = v
                        break
            self.chamadas.append(("refazer", aplicar))
            return 1, "erro refazer"
        T.refazer = falha_refazer
        T.acrescentar_ptbr = self._fake(0, "ok")
        T.instalar_mods = self._fake(0, "ok")
        cod = T.main(["--base", str(self.base), "--downloads", str(self.dl), "--aplicar"])
        self.assertEqual(cod, 2)
        self.assertEqual(len(self.chamadas), 1)  # so refazer, parou
        self.assertTrue(self.chamadas[0][1])

    def test_etapa_unica(self):
        T.refazer = self._fake(0, "ok")
        T.acrescentar_ptbr = self._fake(0, "ok")
        T.instalar_mods = self._fake(0, "ok")
        cod = T.main(["--base", str(self.base), "--downloads", str(self.dl), "--etapa", "eet_ptbr"])
        self.assertEqual(cod, 0)
        self.assertEqual(len(self.chamadas), 1)

    def test_status_refazer(self):
        T.refazer = self._fake(0, "ok")
        cod = T.main(["--base", str(self.base), "--idioma", "pt_BR", "--status"])
        self.assertEqual(cod, 0)
        self.assertEqual(len(self.chamadas), 0)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""provas de mutacao para perfis_abertos"""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dificuldade_bg1 as df


class PerfisAbertos(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.proc = Path(t.name)
        m = mock.patch.object(df.subprocess, "run", lambda *_a, **_k: mock.Mock(stdout="\n".join(x.name for x in self.proc.iterdir())))
        m.start()
        self.addCleanup(m.stop)

    def jogo(self, pid, amb):
        (self.proc / pid).mkdir()
        (self.proc / pid / "environ").write_bytes(amb)

    def test_split_divide_no_primeiro_igual_somente(self):
        # linha 45: split("=", 1) vs split("=", 2); valor com '=' extra quebra a estragada
        self.jogo("1", b"HOME=/tmp/foto=x\0")
        com = df.perfis_abertos(self.proc)
        esperado = [Path("/tmp/foto=x/.local/share") / "Baldur's Gate - Enhanced Edition Trilogy" / "Baldur.lua"]
        self.assertEqual(com, esperado)

    def test_xdg_data_home_sem_home_usa_xdg(self):
        # linha 50: 'or' vs 'and'; XDG_DATA_HOME sem HOME: certa usa XDG, estragada faz KeyError em HOME
        self.jogo("1", b"XDG_DATA_HOME=/tmp/x\0")
        com = df.perfis_abertos(self.proc)
        esperado = [Path("/tmp/x") / "Baldur's Gate - Enhanced Edition Trilogy" / "Baldur.lua"]
        self.assertEqual(com, esperado)


if __name__ == "__main__":
    unittest.main()

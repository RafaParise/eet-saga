#!/usr/bin/env python3
"""a trava do dificuldade_bg1.py: so o jogo que usa aquele Baldur.lua impede de gravar"""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dificuldade_bg1 as df


class Trava(unittest.TestCase):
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

    def aberto(self):
        com = df.perfis_abertos(self.proc)
        with mock.patch.object(df, "perfis_abertos", lambda: com):
            return df.jogo_aberto(df.PADRAO)

    def test_sem_jogo_nenhum(self):
        self.assertFalse(self.aberto())

    def test_prova_com_pasta_propria_nao_trava(self):
        self.jogo("1", b"HOME=/tmp/foto\0XDG_DATA_HOME=/tmp/foto/.local/share\0")
        self.assertFalse(self.aberto())

    def test_o_jogo_dele_trava(self):
        self.jogo("1", b"HOME=/tmp/foto\0")
        self.jogo("2", f"HOME={Path.home()}\0".encode())
        self.assertTrue(self.aberto())

    def test_sem_ler_o_ambiente_trava(self):
        self.jogo("1", b"")
        self.assertTrue(self.aberto())

    def test_recusa_sem_gravar(self):
        arq = self.proc / "Baldur.lua"
        arq.write_text("SetPrivateProfileString('Game Options','Suppress Extra Difficulty Damage','1')\n")
        antes = arq.read_bytes()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(df.main([str(arq), "--aplicar"], aberto=lambda a: a == arq), 2)
            self.assertEqual(arq.read_bytes(), antes)
            self.assertEqual(df.main([str(arq), "--aplicar"], aberto=lambda _a: False), 0)
        self.assertIn("Damage','0'", arq.read_text())


if __name__ == "__main__":
    unittest.main()

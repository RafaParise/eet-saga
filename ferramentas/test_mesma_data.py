#!/usr/bin/env python3
"""test_mesma_data.py - so a data volta, e so em arquivo de conteudo igual"""
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesma_data as m  # noqa: E402


class Teste(unittest.TestCase):
    def test_data(self):
        with tempfile.TemporaryDirectory() as t:
            a, b = Path(t) / "jogo", Path(t) / "_prova-x"
            for d in (a, b):
                d.mkdir()
                for n in ("igual", "outro"):
                    (d / n).write_bytes(b"12")
                    os.utime(d / n, ns=(1798448475541723175,) * 2)
            os.utime(b / "igual")
            self.assertEqual(m.main([str(a), str(b)]), 0)
            self.assertEqual((b / "igual").stat().st_mtime_ns, 1798448475541723175)
            (b / "outro").write_bytes(b"21")
            (b / "novo").write_bytes(b"")
            data = (b / "outro").stat().st_mtime_ns
            self.assertEqual(m.main([str(a), str(b)]), 1)
            self.assertEqual((b / "outro").stat().st_mtime_ns, data)
            self.assertEqual(m.main([str(b), str(a)]), 2)  # so escreve em _prova*


if __name__ == "__main__":
    unittest.main()

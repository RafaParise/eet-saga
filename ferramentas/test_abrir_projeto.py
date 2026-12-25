import os
import tempfile
import unittest
from pathlib import Path

import abrir_projeto as a


class Teste(unittest.TestCase):
    def test_acha_so_conversa_do_eet(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            eet, outro = t / "x" / a.RAIZ.name, t / "outro"
            eet.mkdir(parents=True), outro.mkdir()
            for pid, nome, pasta in ((1, "claude", eet), (2, "claude", outro), (3, "bash", eet)):
                p = t / "proc" / str(pid)
                p.mkdir(parents=True)
                (p / "comm").write_text(nome + "\n")
                os.symlink(pasta, p / "cwd")
            (t / "proc" / "sys").mkdir()
            self.assertEqual(a.abertas(t / "proc"), [(1, str(eet))])


if __name__ == "__main__":
    unittest.main()

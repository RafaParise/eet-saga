"""testar_tudo.sh, passo testes-dos-scripts: teste que falha reprova nos dois estilos, e arquivo sem teste tambem (01/01/2027: 395 dos 529 saiam 0 sem executar nada)."""
import os
import re
import subprocess
from pathlib import Path

import pytest

PASSO = re.search(r"(?m)^testes\(\) .*$", Path(__file__).with_name("testar_tudo.sh").read_text(encoding="utf-8"))[0]
UNIT = "import unittest\nclass T(unittest.TestCase):\n    def test_a(self):\n        self.assertEqual(%s, 1)\nif __name__ == '__main__':\n    unittest.main()\n"


@pytest.mark.parametrize("texto, passa", [
    ("def test_a():\n    assert 1 == 1\n", True),
    ("def test_a():\n    assert 2 == 1\n", False),
    (UNIT % 1, True),
    (UNIT % 2, False),
    ("", False),
])
def test_o_passo_executa_o_teste(tmp_path, texto, passa):
    (tmp_path / "ferramentas").mkdir()
    (tmp_path / "ferramentas/test_bom.py").write_text("def test_b(tmp_path):\n    assert tmp_path.is_dir()\n")
    (tmp_path / "ferramentas/test_x.py").write_text(texto)
    (tmp_path / "q").mkdir()
    x = subprocess.run(["bash", "-c", PASSO + "\ntestes"], cwd=tmp_path, capture_output=True, text=True, timeout=60, env={**os.environ, "Q": str(tmp_path / "q")})
    assert (x.returncode == 0) is passa, x.stdout + x.stderr
    assert ("test_x.py" in x.stdout) is not passa

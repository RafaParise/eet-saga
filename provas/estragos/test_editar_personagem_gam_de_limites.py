import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import editar_personagem as E  # noqa: E402


class Testes(unittest.TestCase):
    def test_gam_de_retorna_baldur_gam_quando_ele_esta_sozinho(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "baldur.gam").write_bytes(b"x")
            self.assertEqual(E.gam_de(d).name, "baldur.gam")


if __name__ == "__main__":
    unittest.main()

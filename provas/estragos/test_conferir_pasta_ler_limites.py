import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import conferir_pasta as cp  # noqa: E402


class TestLer(unittest.TestCase):
    def test_um_byte_zero_e_zerado(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = pathlib.Path(tmp) / "um.bin"
            caminho.write_bytes(b"\0")
            tam, soma, todo_zero = cp.ler(caminho)
            self.assertEqual(tam, 1)
            self.assertTrue(todo_zero)


if __name__ == "__main__":
    unittest.main()

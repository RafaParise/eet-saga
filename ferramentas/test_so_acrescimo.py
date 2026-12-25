import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import so_acrescimo as S  # noqa: E402


class Testes(unittest.TestCase):
    def test_mudou(self):
        a = [(10, [1, 2, -1]), (11, [])]
        self.assertEqual(S.mudou(a, [(10, [1, 9, 2, -1]), (11, [5]), (12, [])]), [])
        self.assertEqual(len(S.mudou(a, [(10, [1])])), 2)
        self.assertEqual(len(S.mudou(a, [(99, [1, 2]), (11, [])])), 1)

    def test_comando_proibido(self):
        self.assertTrue(S.PROIBIDO.search("REPLACE_SAY ~X~ 1 @2"))
        self.assertFalse(S.PROIBIDO.search("REPLACE_TRANS_ACTION ~X~ BEGIN 1 END EXTEND_BOTTOM x 1"))


if __name__ == "__main__":
    unittest.main()

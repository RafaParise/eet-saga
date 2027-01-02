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

    def test_resposta_colorida_diz_o_mesmo(self):
        self.assertEqual(S.limpo("^0xffffb878Preciso  ir embora agora.^-"), "Preciso ir embora agora.")
        self.assertEqual(S.mudou([("oi", ["sim", -1])], [("oi", [S.limpo("^0xFFFFB878sim^-"), -1])]), [])
        self.assertEqual(len(S.mudou([("oi", ["sim"])], [("oi", ["talvez"])])), 1)

    def test_alter_trans_so_reprova_se_puder_trocar_a_resposta(self):
        ini = "ALTER_TRANS dogre BEGIN 1 2 END BEGIN 4 END BEGIN "
        for certo in ("TRIGGER ~Global(\"x\",\"GLOBAL\",1)~ END", "ACTION ~~ END", "TRIGGER ~~ ACTION ~~ END", "EPILOGUE ~GOTO 19~ END"):
            self.assertIsNone(S.PROIBIDO.search(ini + certo), certo)
        self.assertIsNone(S.PROIBIDO.search('ALTER_TRANS x BEGIN %uv_a% %uv_b% END BEGIN 0 END BEGIN "TRIGGER" ~a~ "ACTION" ~b~ END'))
        for ruim in ('"REPLY" @1 END', "REPLY @1 END", "TRIGGER ~~ REPLY ~oi~ END", "JOURNAL @2 END", "ACTION ~~"):  # o que nao sei ler reprova
            self.assertIsNotNone(S.PROIBIDO.search(ini + ruim), ruim)

    def test_comando_proibido(self):
        self.assertTrue(S.PROIBIDO.search("REPLACE_SAY ~X~ 1 @2"))
        self.assertFalse(S.PROIBIDO.search("REPLACE_TRANS_ACTION ~X~ BEGIN 1 END EXTEND_BOTTOM x 1"))


if __name__ == "__main__":
    unittest.main()

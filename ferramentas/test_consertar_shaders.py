import tempfile
import unittest
from pathlib import Path

import consertar_shaders as cs

RUIM = b"const lowp float a7kelvin     = 6500;      // nota\r\nconst lowp float a7contrast   = 1.2;\nint n = 3;\n"


class Shaders(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.jogo = Path(self.t.name)
        (self.jogo / "override").mkdir()
        self.f = self.jogo / "override" / "fpYUV.GLSL"
        self.f.write_bytes(RUIM)

    def tearDown(self):
        self.t.cleanup()

    def test_so_o_inteiro_em_float_muda(self):
        self.assertEqual(cs.consertar(RUIM), RUIM.replace(b"6500;", b"6500.0;"))

    def test_simula_aplica_repete_e_desfaz(self):
        j = str(self.jogo)
        self.assertEqual(cs.main([j]), 1)
        self.assertEqual(self.f.read_bytes(), RUIM)
        self.assertEqual(cs.main([j, "--aplicar"]), 0)
        self.assertEqual(cs.main([j, "--aplicar"]), 0)
        self.assertIn(b"6500.0;", self.f.read_bytes())
        self.assertEqual(cs.main([j]), 0)
        cs.main([j, "--desfazer"])
        self.assertEqual(self.f.read_bytes(), RUIM)


class TelaPreta(unittest.TestCase):
    def test_shader_recusado_reprova_a_estabilidade(self):
        import testar_estabilidade as te
        self.assertTrue(te.verificar_erros_criticos("Mesa: error: GL_INVALID_OPERATION in glUseProgram(program 3 not linked)"))
        self.assertFalse(te.verificar_erros_criticos("INFO: LUA: Initializing Quests"))


if __name__ == "__main__":
    unittest.main()

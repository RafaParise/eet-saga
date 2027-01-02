import componentes_velhos as c
from pathlib import Path
import tempfile
import unittest


class TestCitadosContraEstragos(unittest.TestCase):
    def test_citacao_vazia_apos_barra_nao_varre_todo_o_mod(self):
        """linha 65: 'and' virou 'or' faria varrer mod inteiro ao citar univo_eet/"""
        with tempfile.TemporaryDirectory() as d:
            mod = Path(d)
            (mod / "arquivo.spl").write_bytes(b"x")
            resultado = c.citados("univo_eet/", mod)
            self.assertEqual(resultado, set())

    def test_citados_nao_acrescenta_diretorio(self):
        """linha 66: 'and' virou 'or' adicionaria um diretorio ao resultado"""
        with tempfile.TemporaryDirectory() as d:
            mod = Path(d)
            sub = mod / "sub"
            sub.mkdir()
            (sub / "nested").mkdir()
            (sub / "arquivo.spl").write_bytes(b"x")
            resultado = c.citados("univo_eet/sub", mod)
            self.assertEqual(resultado, {sub / "arquivo.spl"})


if __name__ == "__main__":
    unittest.main()

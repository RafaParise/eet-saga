"""Testes mutantes - prova de estragos na função planejar."""
import tempfile
import unittest
from pathlib import Path

import musica_voltas as V


class TesteMutante(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.eet = Path(self.tmp.name)
        self.m = self.eet / "music"

    def test_prova_estrago_or_em_filtro_de_arquivos(self):
        """Prova que 'or' em vez de 'and' na linha 41 inclui diretorios .mus causando erro."""
        # Criar um diretorio chamado 'fake.mus' - com 'and' não é incluido, com 'or' é
        (self.m / "fake.mus").mkdir(parents=True)

        # Criar uma verdadeira .mus com conteudo que precisa conserto
        # d4.mus tem cabeçalho B4, e a pasta d4 existe
        # Então o consertar deve mudar B4 -> D4
        D4 = b"B4\r\n2\r\nA1   @TAG ENDA1\r\nE4     B4 A1   @TAG ENDA1\r\n"
        (self.m / "d4").mkdir()
        (self.m / "d4" / "d4a1.acm").write_text("d4a1")
        (self.m / "d4" / "d4enda1.acm").write_text("d4enda1")
        (self.m / "d4.mus").write_bytes(D4)

        # Com o código correto, retorna o resultado esperado
        resultado = V.planejar(self.m)
        self.assertEqual(list(resultado.keys()), ["d4.mus"])
        self.assertIn("d4.mus", resultado)
        # Verifica que o conserto foi feito corretamente
        velho, novo, mudou = resultado["d4.mus"]
        self.assertEqual(novo, "D4\r\n2\r\nA1   @TAG ENDA1\r\nE4     D4 A1   @TAG ENDA1\r\n")


if __name__ == "__main__":
    unittest.main()

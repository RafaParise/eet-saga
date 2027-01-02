"""Teste que detecta estragos na função arquivo"""
import tempfile
import unittest
from pathlib import Path

import mapa


class TestArquivoProva(unittest.TestCase):
    """Prova que a função arquivo encontra o arquivo correto (case-insensitive)"""

    def test_arquivo_encontrado_com_outros_no_diretorio(self):
        """A função deve retornar o arquivo com mesmo nome ignorando caixa, mesmo com outros arquivos"""
        with tempfile.TemporaryDirectory() as d:
            pasta = Path(d)
            # Cria dois arquivos: um com nome procurado, outro com nome diferente
            (pasta / "arquivo.txt").write_text("correto")
            (pasta / "outro.txt").write_text("errado")
            # Procura por arquivo.txt (case-insensitive)
            # Com == certo: retorna arquivo.txt
            # Com != estragado: retorna outro.txt (primeiro com nome != "arquivo.txt")
            resultado = mapa.arquivo(pasta, "ARQUIVO.TXT")
            self.assertIsNotNone(resultado)
            self.assertEqual(resultado.name.lower(), "arquivo.txt")


if __name__ == "__main__":
    unittest.main()

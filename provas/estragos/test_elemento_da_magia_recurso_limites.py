"""Teste para a função recurso - prova de mutantes"""
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import elemento_da_magia as m


class TestRecursoEstragos(unittest.TestCase):
    """Testes que reprovam estragos na função recurso"""

    def test_estrago_primeiro_elemento_split(self):
        """Prova que o estragado [1] em vez de [0] é detectado"""
        # Entrada: bytes com dois valores separados por null
        # e[20:28] = b"fogo\0morte" -> split -> [b"fogo", b"morte"]
        # Certo: pega [0] = "fogo"
        # Estragado: pega [1] = "morte"
        entrada = b"x" * 20 + b"fogo\0morte" + b"x" * 10
        esperado = "fogo"
        obtido = m.recurso(entrada)
        self.assertEqual(obtido, esperado,
            f"recurso(entrada) = {obtido!r}, esperado {esperado!r}")

    def test_estrago_inicio_offset(self):
        """Prova que o estragado [21:28] em vez de [20:28] é detectado"""
        # Entrada: bytes onde o caractere 20 é relevante
        # e[20:28] = b"acid\0xxx" -> "acid"
        # e[21:28] = b"cide\0xx" -> "cide"
        entrada = b"x" * 20 + b"acid\0xxx" + b"x" * 10
        esperado = "acid"
        obtido = m.recurso(entrada)
        self.assertEqual(obtido, esperado,
            f"recurso(entrada) = {obtido!r}, esperado {esperado!r}")

if __name__ == "__main__":
    unittest.main()

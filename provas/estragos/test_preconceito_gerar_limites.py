#!/usr/bin/env python3
"""Testes para pegar estragos na funcao gerar"""
import re
import tempfile
import unittest
from pathlib import Path

import preconceito as p


class TestGerar(unittest.TestCase):
    def test_tph_batch_size_200(self):
        """TPH usa blocos de 200 fichas por ACTION_FOR_EACH (nao 201)"""
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp) / "lib"
            pasta.mkdir()

            original_pessoas = p.pessoas

            def mock_pessoas(j):
                entra = [(f"CRE{i:03d}", "humano", "general") for i in range(201)]
                fora = {}
                return entra, fora

            p.pessoas = mock_pessoas

            try:
                class MockJogo:
                    pass

                j = MockJogo()
                entra, fora, falas = p.gerar(j, pasta)

                tph = (pasta / "preconceito.tph").read_text(encoding="utf-8")

                matches = re.findall(r"ACTION_FOR_EACH f IN (.*?) BEGIN", tph)
                self.assertEqual(len(matches), 2, f"Esperado 2 blocos para 201 fichas, got {len(matches)}")

                fichas_bloco1 = matches[0].count("~CRE")
                self.assertEqual(fichas_bloco1, 200, f"Primeiro bloco deve ter 200 fichas, tem {fichas_bloco1}")

                fichas_bloco2 = matches[1].count("~CRE")
                self.assertEqual(fichas_bloco2, 1, f"Segundo bloco deve ter 1 ficha, tem {fichas_bloco2}")
            finally:
                p.pessoas = original_pessoas

    def test_tph_write_text_concatenation(self):
        """TPH escreve arquivo com join + newline, nao join - newline"""
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp) / "lib"
            pasta.mkdir()

            original_pessoas = p.pessoas

            def mock_pessoas(j):
                entra = [("CRE001", "humano", "general")]
                fora = {}
                return entra, fora

            p.pessoas = mock_pessoas

            try:
                class MockJogo:
                    pass

                j = MockJogo()
                entra, fora, falas = p.gerar(j, pasta)

                tph = (pasta / "preconceito.tph").read_text(encoding="utf-8")
                self.assertIn("ACTION_FOR_EACH", tph)
                self.assertTrue(tph.endswith("\n"))
            finally:
                p.pessoas = original_pessoas


if __name__ == "__main__":
    unittest.main()

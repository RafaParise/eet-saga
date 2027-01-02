#!/usr/bin/env python3
"""Teste que prova estragos na função txt"""
import unittest

import preconceito as p


class TestTxtEstragos(unittest.TestCase):
    """Prova que a função txt diferencia corretamente os estragos."""

    def test_txt_tamanho_padrao_corta_corretamente(self):
        """A função txt corta exatamente n bytes e pega o primeiro segmento antes de nulo."""
        # Buffer: 8 bytes de dados, nulo, depois mais dados
        dados = b"ABCDEFGH\x00IJKLMNOPQRSTUVWXYZ"
        # txt(dados, 0, 8) retorna "ABCDEFGH"
        # txt(dados, 0, 9) estragado retornaria "ABCDEFGHI"
        resultado = p.txt(dados, 0, 8)
        self.assertEqual(resultado, "ABCDEFGH")

    def test_txt_pega_primeiro_segmento_antes_do_nulo(self):
        """A função txt pega o primeiro segmento antes de nulo, não o segundo."""
        # Buffer: 8 bytes, nulo, depois mais texto
        dados = b"TESTDATA\x00OUTRO"
        # txt(dados, 0, 8) retorna "TESTDATA"
        # txt(dados, 0, 8) estragado com [1] retornaria "OUTRO"
        resultado = p.txt(dados, 0, 8)
        self.assertEqual(resultado, "TESTDATA")

    def test_txt_tamanho_padrao_novo_inclui_caracter(self):
        """A função txt com n=8 corta antes do nulo; n=9 inclui o caráter antes do nulo."""
        # Buffer: 9 bytes de dados, nulo na posição 9
        # txt(dados, 0) com n=8 padrão: b[0:8]="ABCDEFGH" -> "ABCDEFGH"
        # txt(dados, 0) com n=9 estragado: b[0:9]="ABCDEFGHI\x00" -> "ABCDEFGHI"
        dados = b"ABCDEFGHI\x00XYZ"
        resultado = p.txt(dados, 0)
        self.assertEqual(resultado, "ABCDEFGH")


if __name__ == "__main__":
    unittest.main()

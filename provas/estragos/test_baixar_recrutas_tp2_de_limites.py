#!/usr/bin/env python3
"""Teste que pega a mutação na função tp2_de (linha 40: or -> and)."""
import unittest
from unittest.mock import patch

import baixar_recrutas as b


class Tp2De(unittest.TestCase):
    def test_tp2_de_arquivo_vazio_retorna_none(self):
        """bsdtar -tf em tar vazio: returncode=0, nomes=[].
        Original: returncode or not nomes -> 0 or True -> True -> None.
        Mutado: returncode and not nomes -> 0 and True -> False -> [].
        """
        with patch("baixar_recrutas.subprocess.run") as mock_run:
            mock_run.return_value.returncode = 0
            mock_run.return_value.stdout = b""
            resultado = b.tp2_de("qualquer.tar")
            self.assertIsNone(resultado, "tar vazio deve retornar None")


if __name__ == "__main__":
    unittest.main()

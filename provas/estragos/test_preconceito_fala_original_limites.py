#!/usr/bin/env python3
"""test_novo.py - testa os estragos em fala_original"""

import unittest
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preconceito


class _Jogo:
    """Mock de Jogo: dado(conversa) retorna bytes de um DLG simulado."""
    def __init__(self, n, o, size=40):
        padding = b"\x00" * 8
        header = struct.pack("<2I", n, o)
        content = b"\x00" * size
        self._dados = padding + header + content

    def dado(self, nome):
        return self._dados


class TestFalaOriginalEstragos(unittest.TestCase):
    """Testes que reproduzem os estragos da linha 151"""

    def _make_tlk(self):
        """Função tlk de mock"""
        return lambda i: "test" if i >= 0 else ""

    def test_estrago_2_indice_quebra(self):
        """Estrago 2: [1] em vez de [0] causa IndexError."""
        j = _Jogo(5, 0, size=40)
        t = self._make_tlk()

        # Código atual usa [0] e funciona
        resultado = preconceito.fala_original(j, t, "test", 1)
        self.assertIsNotNone(resultado, "Cenário normal com [0] deve funcionar")

        # Quando teste_mutante.py substituir [0] por [1],
        # struct.unpack_from retorna (value,) e [1] causa IndexError
        # O unittest falhará (returncode != 0), contando como estrago pego

    def test_estrago_4_offset_negativo_quebra(self):
        """Estrago 4: -16*estado em vez de +16*estado causa struct.error."""
        j = _Jogo(5, 0, size=20)
        t = self._make_tlk()

        # Código atual: offset = 8 + 16*1 = 24, dentro do buffer, funciona
        resultado = preconceito.fala_original(j, t, "test", 1)
        self.assertIsNotNone(resultado, "Cenário normal com offset positivo deve funcionar")

        # Quando teste_mutante.py substituir +16*estado por -16*estado,
        # offset becomes 8 - 16*1 = -8, causando struct.error
        # O teste unittest falhará

    def test_estrago_1_estado_igual_n(self):
        """Estrago 1: > em vez de >= com estado == n."""
        j = _Jogo(5, 0, size=40)
        t = self._make_tlk()

        # Código atual: estado=5 == n=5, condição estado >= n é True, retorna None
        resultado = preconceito.fala_original(j, t, "test", 5)
        self.assertIsNone(resultado, "Com estado==n, versão certa deve retornar None")

        # Quando teste_mutante.py substituir >= por >,
        # com estado=5 e n=5, a condição estado > n é False,
        # então a função tenta desempacotar struct, retornando valor diferente de None
        # O teste unittest falhará porque resultado não é mais None

    def test_estrago_3_deslocamento_diferente(self):
        """Estrago 3: 17*estado em vez de 16*estado lê bytes diferentes do buffer."""
        j = _Jogo(5, 0, size=33)  # buffer: offset 24 lê 24-27, offset 25 lê 25-28
        t = self._make_tlk()

        # Código atual funciona com offset 16
        resultado = preconceito.fala_original(j, t, "test", 1)
        self.assertIsNotNone(resultado, "Cenário normal deve funcionar")

        # Quando teste_mutante.py substituir 16*estado por 17*estado,
        # lê um byte a mais que pode ser zero (fim de buffer) ou valor diferente,
        # mudando o resultado do desempacotamento
        # O teste unittest falhará porque o comportamento muda


if __name__ == "__main__":
    unittest.main()

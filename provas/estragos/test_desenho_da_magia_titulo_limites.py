"""Testes que reprova estragos na função titulo"""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import desenho_da_magia as d


class MockLeitor:
    """Mock que simula leitura de arquivos com título em offset 8"""
    def __init__(self, titulo_strref):
        self.titulo_strref = titulo_strref
        self.tlk = {titulo_strref: "Fogo da Saga"}
    
    def ler(self, nome, ext):
        b = bytearray(0x72)
        struct.pack_into("<i", b, 8, self.titulo_strref)
        return bytes(b)
    
    def txt(self, i):
        return self.tlk.get(i, "")


class TestTituloOffset8vs9(unittest.TestCase):
    """Prova que o offset 8 está correto (não 9)"""
    def test_offset_correto(self):
        l = MockLeitor(100)
        resultado = d.titulo(l, "spwi001")
        self.assertEqual(resultado, "Fogo da Saga")


class TestTituloValor0vs1(unittest.TestCase):
    """Prova que lê o primeiro valor (índice 0), não o segundo (índice 1)"""
    def test_primeiro_valor(self):
        b = bytearray(0x72)
        struct.pack_into("<i", b, 8, 42)
        
        class LeitorEspecifico:
            def ler(self, nome, ext):
                return bytes(b)
            def txt(self, i):
                return f"Título_{i}"
        
        l = LeitorEspecifico()
        resultado = d.titulo(l, "spwi001")
        self.assertEqual(resultado, "Título_42")


class TestTituloOrVsAnd(unittest.TestCase):
    """Prova que o padrão 'or ""' está correto (não 'and ""')"""
    def test_or_padrao(self):
        b = bytearray(0x72)
        struct.pack_into("<i", b, 8, 100)
        
        class LeitorVazio:
            def ler(self, nome, ext):
                return bytes(b)
            def txt(self, i):
                return ""
        
        l = LeitorVazio()
        resultado = d.titulo(l, "spwi001")
        self.assertEqual(resultado, "")


class TestTituloMaiorIgualZero(unittest.TestCase):
    """Prova que a condição é 'r > 0', não 'r >= 0'"""
    def test_zero_nao_e_titulo(self):
        b = bytearray(0x72)
        struct.pack_into("<i", b, 8, 0)
        
        class LeitorZero:
            def ler(self, nome, ext):
                return bytes(b)
            def txt(self, i):
                return "Título_0"
        
        l = LeitorZero()
        resultado = d.titulo(l, "spwi001")
        self.assertEqual(resultado, "")


if __name__ == "__main__":
    unittest.main()

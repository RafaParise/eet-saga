#!/usr/bin/env python3
"""Testes mutantes para a função efeitos"""
import struct
import unittest

import algoz_iwd2 as f


class TestEfeitosLinha17OffsetErrado(unittest.TestCase):
    """Testa se o cálculo do offset usa 0x1E (certo) ou 31 (estragado)."""
    
    def test_offset_correto_0x1E(self):
        """Offset 0x1E = 30, que é o tamanho do campo de offset de efeito."""
        # Configuração: pf=100, nh=1, i=0, n=0
        # O cálculo de fim depende do offset lido em ph + 56*0 + 0x1E vs 31
        d = bytearray(600)
        struct.pack_into("<IHIHH", d, 0x64, 100, 1, 100, 0, 0)
        # Offset 130 (0x1E): coloca 10 (soma de dois HH = 5+5)
        struct.pack_into("<HH", d, 130, 5, 5)
        # Offset 131: coloca 20 (soma de dois HH = 10+10)
        struct.pack_into("<HH", d, 131, 10, 10)
        d = bytes(d)
        
        # Com 0x1E: fim = max([0] + [10]) = 10
        # Com 31: fim = max([0] + [20]) = 20
        # range(100, 100+48*10, 48) = [100, 148, 196, 244, 292, 340, 388, 436, 484, 532]
        # range(100, 100+48*20, 48) = mais itens
        
        resultado = f.efeitos(d)
        # O correto deve ter 10 itens, o estragado teria mais
        self.assertEqual(len(resultado), 10, "Deveria ter 10 efeitos com offset 0x1E")


class TestEfeitosLinha17MenosN(unittest.TestCase):
    """Testa se usa i+n (certo) ou i-n (estragado)."""
    
    def test_i_mais_n(self):
        """Com i-n, o fim pode ser negativo ou menor."""
        d = bytearray(800)
        struct.pack_into("<IHIHH", d, 0x64, 0, 0, 0, 5, 10)  # i=5, n=10
        d = bytes(d)
        
        # Com i+n: fim = max([15]) = 15
        # Com i-n: fim = max([-5]) = -5
        # range(0, 0+48*(-5), 48) = [] (vazio)
        # range(0, 0+48*15, 48) = [0, 48, 96, 144, 192, 240, 288, 336, 384, 432, 480, 528, 576, 624, 672]
        
        resultado = f.efeitos(d)
        self.assertEqual(len(resultado), 15, "Deveria ter 15 efeitos com i+n")


class TestEfeitosLinha18RangeNegativo(unittest.TestCase):
    """Testa se usa pf + 48*fim (certo) ou pf - 48*fim (estragado)."""
    
    def test_range_positivo(self):
        """Com pf - 48*fim, o range pode ser negativo."""
        d = bytearray(200)
        struct.pack_into("<IHIHH", d, 0x64, 100, 0, 100, 0, 2)  # pf=100, fim=2
        d = bytes(d)
        
        # Com pf + 48*fim: range(100, 196, 48) = [100, 148]
        # Com pf - 48*fim: range(100, 100-96, 48) = range(100, 4, 48) = []
        
        resultado = f.efeitos(d)
        self.assertEqual(len(resultado), 2, "Deveria ter 2 efeitos com pf + 48*fim")


class TestEfeitosLinha18FimAdicional(unittest.TestCase):
    """Testa se usa pf + 48*fim (certo) ou pf + 48 + fim (estragado)."""
    
    def test_fim_com_offset_extra(self):
        """Com pf + 48 + fim, o cálculo é diferente."""
        d = bytearray(300)
        struct.pack_into("<IHIHH", d, 0x64, 100, 0, 100, 0, 3)  # pf=100, fim=3
        d = bytes(d)
        
        # Com pf + 48*fim: range(100, 244, 48) = [100, 148, 196, 244] -> [100, 148, 196]
        # Com pf + 48 + fim: range(100, 100+48+3, 48) = range(100, 151, 48) = [100, 148]
        
        resultado = f.efeitos(d)
        self.assertEqual(len(resultado), 3, "Deveria ter 3 efeitos com pf + 48*fim")


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""test_novo.py - testes para mutações na ferramenta"""
import struct
import unittest

import algoz_iwd2 as f


class MockLeitor:
    """Mock do Leitor para testes isolados."""
    
    def __init__(self, itens=None, magias=None):
        self.itens = itens or {}
        self.magias = magias or {}
    
    def nomes(self, ext):
        return sorted(self.itens.keys() if ext == "itm" else self.magias.keys())
    
    def ler(self, nome, ext):
        if ext == "itm":
            return self.itens.get(nome, b"")
        elif ext == "spl":
            return self.magias.get(nome, b"")
        return b""


def criar_item_com_uvalg():
    """Cria um item que contém UVALG1 na descrição."""
    item_data = bytearray(0x100)
    item_data[0:4] = b"ITM "
    item_data[0x1C:0x1E] = struct.pack("<H", 16)  # tipo
    item_data[0x3A:0x42] = b"IDAGGM0"
    # Coloca UVALG na descrição (offset 0x3A-0x42)
    item_data[0x3A:0x42] = b"UVALG1\x00"
    return bytes(item_data)


def criar_magia_uvalg1(dano_base=5, dados=2, faces=6):
    """Cria uma magia UVALG1 com dados de dano especificados.
    
    Estrutura SPL:
    - Offset 0x6A (106): offset do primeiro efeito
    - Em o (offset do efeito):
      - o + 4: dano base (int32)
      - o + 28: dados (uint32) e faces (uint32)
    """
    magia_data = bytearray(0x200)
    magia_data[0:4] = b"SPL "
    # Offset dos efeitos aponta para 0x40 (64)
    offset_efetos = 0x40
    struct.pack_into("<I", magia_data, 0x6A, offset_efetos)
    # Dados do primeiro efeito
    struct.pack_into("<i", magia_data, offset_efetos + 4, dano_base)  # dano base
    struct.pack_into("<II", magia_data, offset_efetos + 28, dados, faces)  # dados e faces
    return bytes(magia_data)


class TestMutacaoLinha35(unittest.TestCase):
    """Testa se a função detecta quando nenhum item chama UVALG1."""
    
    def test_nenhum_item_chama_uvalg_detecta(self):
        """Se nenhum item contém UVALG, a função deve reportar."""
        # Cria um item SEM UVALG1
        item_data = bytearray(0x100)
        item_data[0:4] = b"ITM "
        item_data[0x1C:0x1E] = struct.pack("<H", 16)  # tipo
        item_data[0x3A:0x42] = b"IDAGGM0"
        
        leitor = MockLeitor(itens={"test_item": bytes(item_data)}, magias={})
        resultados = list(f.faltas(leitor))
        
        # Deve detectar que nenhum item chama UVALG1
        self.assertIn("nenhum item chama a UVALG1: o 2630 nao entrou", resultados)


class TestMutacaoLinha37(unittest.TestCase):
    """Testa se a função lida corretamente com itens que não existem."""
    
    def test_item_inexistente_nao_gera_erro(self):
        """Se um item não existe, o código deve continuar sem erro."""
        # Leitor vazio - nenhum item
        leitor = MockLeitor(itens={}, magias={})
        
        # Não deve levantar exceção
        resultados = list(f.faltas(leitor))
        
        # Deve reportar que nenhum item chama UVALG1
        self.assertIn("nenhum item chama a UVALG1: o 2630 nao entrou", resultados)


class TestMutacaoLinha45(unittest.TestCase):
    """Testa se o offset 0x6A (107) é usado corretamente para ler dados de magia."""
    
    def test_offset_magia_correto(self):
        """O offset 0x6A deve ser usado para ler o offset dos efeitos da magia."""
        # Cria itens com UVALG e magias com dados corretos
        # DADOS = {"uvalg1": (2, 2, 6), "uvalg2": (2, 1, 6)}
        item = criar_item_com_uvalg()
        magia1 = criar_magia_uvalg1(dano_base=2, dados=2, faces=6)
        magia2 = criar_magia_uvalg1(dano_base=2, dados=1, faces=6)
        
        leitor = MockLeitor(itens={"algoz": item}, magias={"uvalg1": magia1, "uvalg2": magia2})
        resultados = list(f.faltas(leitor))
        
        # Com os dados corretos, não deve ter faltas
        self.assertEqual(resultados, [])


class TestMutacaoLinha46(unittest.TestCase):
    """Testa se o cálculo do offset dos dados da magia está correto."""
    
    def test_calculo_offset_dados_magia(self):
        """O cálculo o + 28 deve ser usado para ler os dados da magia."""
        # Cria itens com UVALG e magias com dados corretos
        # DADOS = {"uvalg1": (2, 2, 6), "uvalg2": (2, 1, 6)}
        item = criar_item_com_uvalg()
        magia1 = criar_magia_uvalg1(dano_base=2, dados=2, faces=6)
        magia2 = criar_magia_uvalg1(dano_base=2, dados=1, faces=6)
        
        leitor = MockLeitor(itens={"algoz": item}, magias={"uvalg1": magia1, "uvalg2": magia2})
        resultados = list(f.faltas(leitor))
        
        # Os dados devem ser (2, 2, 6) e (2, 1, 6)
        # Se o cálculo usar o - 28 em vez de + 28, lê no lugar errado
        self.assertEqual(resultados, [])


if __name__ == "__main__":
    unittest.main()

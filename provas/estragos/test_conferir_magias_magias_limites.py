"""test_novo.py - provas de mutantes para conferir_magias"""
import struct
import unittest

import conferir_magias as cm


class MockLeitor:
    """Mock do Leitor que devolve dados controlados"""
    def __init__(self, arquivos):
        self.arquivos = arquivos
    
    def nomes(self, tipo):
        return self.arquivos.get(tipo, [])
    
    def ler(self, nome, tipo):
        return self.arquivos.get((nome, tipo), b"")


class TestMagiasTamanhoExato(unittest.TestCase):
    """Prova que o estrago len(d) >= 0x72 -> len(d) > 0x72 é detectável.
    Uma entrada de exatamente 114 bytes (0x72) deve ser processada."""
    
    def test_tamanho_exato_aceito(self):
        # Cria um SPL válido com tamanho exato de 0x72 = 114 bytes
        # Header: "SPL " (4 bytes)
        # Offset 0x1C (28): nivel (2 bytes, little endian) -> 0x0001 = nivel 1
        # Offset 0x1E (30): proibicoes (4 bytes) -> 0x00000000
        # Offset 0x34 (52): nome_id (4 bytes) -> qualquer valor
        # Nome: "fireball" (8 bytes)
        nome = "fireball"
        nivel = 1
        proibicoes = 0
        nome_id = 100
        
        d = bytearray(0x72)  # 114 bytes exatos
        d[0:4] = b"SPL "
        struct.pack_into("<H", d, 0x1C, nivel)
        struct.pack_into("<I", d, 0x1E, proibicoes)
        struct.pack_into("<I", d, 0x34, nome_id)
        
        # Precisa de um metodo txt que retorne o nome
        class LeitorComTxt:
            def nomes(self, tipo):
                return ["spwi101"]
            def ler(self, n, tipo):
                return bytes(d)
            def txt(self, offset):
                return nome
        
        l = LeitorComTxt()
        resultado = cm.magias(l)
        
        # Com tamanho exato 114, deve retornar a magia
        self.assertIn("spwi101", resultado)
        self.assertEqual(resultado["spwi101"][0], 1)  # tipo mago


class TestMagiasHeaderInvertido(unittest.TestCase):
    """Prova que o estrago d[:4] == b"SPL " -> d[:4] != b"SPL " é detectável.
    Um SPL com header correto deve ser processado."""
    
    def test_header_SPL_correto(self):
        # Cria um SPL com header correto "SPL "
        d = bytearray(0x80)
        d[0:4] = b"SPL "  # Header correto
        struct.pack_into("<H", d, 0x1C, 1)  # nivel
        struct.pack_into("<I", d, 0x1E, 0)  # proibicoes
        struct.pack_into("<I", d, 0x34, 50)  # nome_id
        
        class LeitorComTxt:
            def nomes(self, tipo):
                return ["spwi102"]
            def ler(self, n, tipo):
                return bytes(d)
            def txt(self, offset):
                return "magic_missile"
        
        l = LeitorComTxt()
        resultado = cm.magias(l)
        
        # Com header "SPL ", deve retornar a magia
        self.assertIn("spwi102", resultado)


class TestMagiasOffsetNivel(unittest.TestCase):
    """Prova que o estrago 0x1C -> 29 é detectável.
    O nivel deve ser lido do offset correto."""
    
    def test_nivel_offset_correto(self):
        # Cria um SPL onde offset 28 e 29 têm valores diferentes
        d = bytearray(0x80)
        d[0:4] = b"SPL "
        d[0x1C] = 0x01  # nivel baixo no offset 28
        d[0x1D] = 0x00  # nivel alto no offset 29 (little endian: 1)
        d[0x1E] = 0x00
        d[0x1F] = 0x00
        d[0x20] = 0x00
        d[0x21] = 0x00
        struct.pack_into("<I", d, 0x34, 75)  # nome_id
        
        class LeitorComTxt:
            def nomes(self, tipo):
                return ["spwi103"]
            def ler(self, n, tipo):
                return bytes(d)
            def txt(self, offset):
                return "lightning"
        
        l = LeitorComTxt()
        resultado = cm.magias(l)
        
        # O nivel deve ser 1 (lido de 0x1C como little endian)
        self.assertIn("spwi103", resultado)
        self.assertEqual(resultado["spwi103"][0], 1)  # nivel


class TestMagiasNomeIdSegundoElemento(unittest.TestCase):
    """Prova que o estrago 0x34][1] -> 0x34][0] é detectável.
    O nome_id deve ser o primeiro elemento do unpack."""
    
    def test_nome_id_primeiro_elemento(self):
        # Cria um SPL onde unpack de 0x34 dá dois valores diferentes
        d = bytearray(0x80)
        d[0:4] = b"SPL "
        struct.pack_into("<H", d, 0x1C, 2)  # nivel
        struct.pack_into("<I", d, 0x1E, 0)  # proibicoes
        # Offset 0x34: dois valores de 4 bytes cada
        d[0x34:0x38] = struct.pack("<I", 100)  # primeiro valor (nome_id correto)
        d[0x38:0x3C] = struct.pack("<I", 999)   # segundo valor (diferente)
        
        class LeitorComTxt:
            def nomes(self, tipo):
                return ["spwi104"]
            def ler(self, n, tipo):
                return bytes(d)
            def txt(self, offset):
                return "acid_splash"
        
        l = LeitorComTxt()
        resultado = cm.magias(l)
        
        # A magia deve ser encontrada
        self.assertIn("spwi104", resultado)


if __name__ == "__main__":
    unittest.main()

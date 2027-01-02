"""test_novo.py passa na ferramenta certa e reprova as estragadas?"""
import unittest
import struct

import conferir_magias as c


def montar_item_scroll(nome_magia):
    """Cria um item .itm válido com um efeito de tipo 147 (scroll de magia)."""
    d = bytearray(0x200)
    d[0x1C:0x1E] = struct.pack("<H", 11)
    o_ext = 0x80
    q_ext = 1
    fx_feat = 0x100
    d[0x64:0x68] = struct.pack("<I", o_ext)
    d[0x68:0x6A] = struct.pack("<H", q_ext)
    d[0x6A:0x6E] = struct.pack("<I", fx_feat)
    c_feat = 1
    i_feat = 0
    d[o_ext + 0x1E:o_ext + 0x20] = struct.pack("<HH", c_feat, i_feat)
    d[fx_feat:fx_feat+2] = struct.pack("<H", 147)
    nome_bytes = nome_magia.encode('latin1')[:8].ljust(8, b'\x00')
    d[fx_feat + 0x14:fx_feat + 0x1C] = nome_bytes
    return bytes(d)


def montar_item_dois_features_sem_null():
    """Cria item com 2 features, sem null no nome.
    
    Slice correto: 8 bytes, sem null -> res() devolve o nome inteiro
    Slice mutado: 9 bytes, inclui byte extra não-null -> res() devolve nome + byte
    """
    d = bytearray(0x300)
    d[0x1C:0x1E] = struct.pack("<H", 11)
    o_ext = 0x80
    q_ext = 1
    fx_feat = 0x100
    d[0x64:0x68] = struct.pack("<I", o_ext)
    d[0x68:0x6A] = struct.pack("<H", q_ext)
    d[0x6A:0x6E] = struct.pack("<I", fx_feat)
    c_feat = 2
    i_feat = 0
    d[o_ext + 0x1E:o_ext + 0x20] = struct.pack("<HH", c_feat, i_feat)
    
    # Feature 0 (z=0)
    d[fx_feat:fx_feat+2] = struct.pack("<H", 147)
    d[fx_feat + 0x14:fx_feat + 0x1C] = b"spwi101\x00"
    
    # Feature 1 (z=1): nome sem null no 8º byte
    feat1_offset = fx_feat + 48
    d[feat1_offset:feat1_offset+2] = struct.pack("<H", 147)
    # Nome de 8 chars sem null
    d[feat1_offset + 0x14:feat1_offset + 0x1C] = b"spwi202!"
    # Byte 8 não-null (o mutado lê até aqui)
    d[feat1_offset + 0x1C] = ord('X')
    
    return bytes(d)


class TestEstragoLinha49(unittest.TestCase):
    """Prova que a condição != 11 na linha 49 é estragada para == 11."""
    
    def test_tipo_11_processado(self):
        d = montar_item_scroll("spwi101")
        class MockLeitor:
            def nomes(self, tipo): return ["item1.itm"]
            def ler(self, n, t): return d
        resultado = c.ensinadas(MockLeitor())
        self.assertIn("spwi101", resultado)
    
    def test_tipo_nao_11_ignorado(self):
        d = montar_item_scroll("spwi101")
        d = bytearray(d)
        d[0x1C:0x1E] = struct.pack("<H", 12)
        d = bytes(d)
        class MockLeitor:
            def nomes(self, tipo): return ["item1.itm"]
            def ler(self, n, t): return d
        resultado = c.ensinadas(MockLeitor())
        self.assertNotIn("spwi101", resultado)


class TestEstragoLinha51(unittest.TestCase):
    """Prova que o offset 0x64 na linha 51 é estragado para 101."""
    
    def test_offset_0x64_correto(self):
        d = montar_item_scroll("spwi147")
        class MockLeitor:
            def nomes(self, tipo): return ["item1.itm"]
            def ler(self, n, t): return d
        resultado = c.ensinadas(MockLeitor())
        self.assertIn("spwi147", resultado)


class TestEstragoLinha53(unittest.TestCase):
    """Prova que a fórmula o + 56 * k na linha 53 é estragada para o + 56 + k."""
    
    def test_multiplicacao_56_k(self):
        d = montar_item_scroll("spwi101")
        class MockLeitor:
            def nomes(self, tipo): return ["item1.itm"]
            def ler(self, n, t): return d
        resultado = c.ensinadas(MockLeitor())
        self.assertIn("spwi101", resultado)


class TestEstragoLinha54(unittest.TestCase):
    """Prova que o passo 48 na linha 54 é estragado para 49."""
    
    def test_passo_48_features(self):
        d = montar_item_scroll("spwi147")
        class MockLeitor:
            def nomes(self, tipo): return ["item1.itm"]
            def ler(self, n, t): return d
        resultado = c.ensinadas(MockLeitor())
        self.assertIn("spwi147", resultado)
    
    def test_dois_features_sem_null(self):
        """Com 2 features sem null no nome, slice 9 bytes vs 8 bytes dá resultado diferente."""
        d = montar_item_dois_features_sem_null()
        class MockLeitor:
            def nomes(self, tipo): return ["item1.itm"]
            def ler(self, n, t): return d
        resultado = c.ensinadas(MockLeitor())
        # Correto: lê "spwi101" e "spwi202!" (8 bytes cada)
        # Mutado: 2º feature lê 9 bytes -> "spwi202!x" (inclui o byte extra)
        self.assertIn("spwi101", resultado)
        self.assertIn("spwi202!", resultado)


if __name__ == "__main__":
    unittest.main()

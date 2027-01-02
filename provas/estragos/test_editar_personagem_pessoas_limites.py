import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import editar_personagem as E  # noqa: E402


def cria_ficha(nome):
    """Cria uma ficha CRE V1.0 com o nome na posicao 0x280."""
    f = bytearray(0x2D4)
    f[:8] = b"CRE V1.0"
    f[0x33] = 1
    f[0x238:0x23F] = bytes([10, 0, 10, 10, 10, 10, 10])
    vagas = len(f)
    f += struct.pack("<h", -1) * 38 + bytes(4)
    struct.pack_into("<I", f, 0x2B8, vagas)
    sabe = len(f)
    f += struct.pack("<8sHH", b"SPWI112", 0, 1)
    struct.pack_into("<II", f, 0x2A0, sabe, 1)
    for p in (0x2B0, 0x2BC, 0x2C4):
        struct.pack_into("<II", f, p, len(f), 0)
    f[0x280:0x280 + len(nome)] = nome
    return bytes(f)


def gam_3_personagens_nome_na_ficha():
    """GAM com 3 personagens: nomes apenas na ficha (registros vazios)."""
    f1 = cria_ficha(b"Lia")
    f2 = cria_ficha(b"Bob")
    f3 = cria_ficha(b"Ana")
    
    # Layout: GAM base + 3 registros + 3 fichas
    # Total: 256 + 352*3 + 816*3 = 3760
    g = bytearray(3760)
    struct.pack_into("<II", g, 0x20, 256, 3)  # o=256, n=3
    
    # Registro 1: offset 256, co=1312, ct=816
    struct.pack_into("<II", g, 256 + 4, 1312, len(f1))
    
    # Registro 2: offset 608, co=2128, ct=816
    struct.pack_into("<II", g, 608 + 4, 2128, len(f2))
    
    # Registro 3: offset 960, co=2944, ct=816
    struct.pack_into("<II", g, 960 + 4, 2944, len(f3))
    
    # Fichas
    g[1312:1312 + len(f1)] = f1
    g[2128:2128 + len(f2)] = f2
    g[2944:2944 + len(f3)] = f3
    
    return bytes(g)


class TestPessoasPassoErrado(unittest.TestCase):
    """Prova que o passo 352 em vez de 353 na linha 36 e' essencial."""

    def test_passo_352_encontrar_todos_personagens(self):
        """Com passo 352, pessoas encontra os 3 personagens."""
        g = gam_3_personagens_nome_na_ficha()
        resultado = E.pessoas(g)
        self.assertEqual(len(resultado), 3)
        nomes = [r[0] for r in resultado]
        self.assertEqual(nomes, ["Lia", "Bob", "Ana"])


class TestPessoasLimiteErrado(unittest.TestCase):
    """Prova que o limite o + 352 * n em vez de o + 352 + n e' essencial."""

    def test_limite_correto_encontrar_todos(self):
        """Com limite correto, pessoas encontra todos os personagens."""
        g = gam_3_personagens_nome_na_ficha()
        resultado = E.pessoas(g)
        self.assertEqual(len(resultado), 3)


class TestPessoasOffsetErrado(unittest.TestCase):
    """Prova que o offset co + 0x280 em vez de co + 641 e' essencial."""

    def test_offset_correto_extrai_nome_da_ficha(self):
        """Com offset correto, o nome e' extraido da ficha."""
        g = gam_3_personagens_nome_na_ficha()
        resultado = E.pessoas(g)
        nomes = [r[0] for r in resultado]
        self.assertEqual(nomes, ["Lia", "Bob", "Ana"])


class TestPessoasSubtracaoErrada(unittest.TestCase):
    """Prova que co - 0x280 em vez de co + 0x280 e' essencial."""

    def test_soma_offset_extrai_nome(self):
        """Com co + 0x280, o nome e' extrai do lugar certo."""
        g = gam_3_personagens_nome_na_ficha()
        resultado = E.pessoas(g)
        nomes = [r[0] for r in resultado]
        self.assertEqual(nomes, ["Lia", "Bob", "Ana"])


if __name__ == "__main__":
    unittest.main()

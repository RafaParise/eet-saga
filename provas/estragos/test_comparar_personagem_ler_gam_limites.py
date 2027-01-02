import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as C


def cre(memo, nivel=8):
    b = bytearray(0x2D4)
    b[:8], b[0x33], b[0x234] = b"CRE V1.0", 1, nivel
    struct.pack_into("<HH", b, 0x24, 40, 49)
    struct.pack_into("<II", b, 0x2B0, 0x2D4, len(memo))
    return bytes(b) + b"".join(m.encode().ljust(12, b"\0") for m in memo)


def gam_dois_dentro(nome1, ficha1, nome2, ficha2):
    """monta um baldur.gam com 2 personagens dentro da equipe"""
    b = bytearray(0x40 + 2 * 352 + len(ficha1) + len(ficha2))
    struct.pack_into("<II", b, 0x20, 0x40, 2)  # dentro: offset 0x40, count 2
    struct.pack_into("<II", b, 0x30, 0x40 + 2 * 352, 0)  # fora: count 0
    co1 = 0x40 + 2 * 352
    co2 = co1 + len(ficha1)
    struct.pack_into("<II", b, 0x40 + 4, co1, len(ficha1))
    struct.pack_into("<II", b, 0x40 + 352 + 4, co2, len(ficha2))
    b[0x40 + 0xC0:0x40 + 0xC0 + len(nome1)] = nome1.encode()
    b[0x40 + 352 + 0xC0:0x40 + 352 + 0xC0 + len(nome2)] = nome2.encode()
    b[co1:co1 + len(ficha1)] = ficha1
    b[co2:co2 + len(ficha2)] = ficha2
    return bytes(b)


class TestEstrago1FimInvertido(unittest.TestCase):
    """linha 65: 'o - 352 * (i + 1)' no fim do slice corta vazio"""
    def test_fim_invertido_devolve_vazio(self):
        f = cre(["Fulano"])
        # a lista longe do comeco: com ela em 0x40 o fim negativo ainda caia depois do nome, e o estrago passava
        g = bytearray(0x400) + bytearray(352) + f
        struct.pack_into("<II", g, 0x20, 0x400, 1)
        struct.pack_into("<II", g, 0x30, 0x400 + 352, 0)
        struct.pack_into("<II", g, 0x400 + 4, 0x400 + 352, len(f))
        g[0x400 + 0xC0:0x400 + 0xC0 + 6] = b"Fulano"
        resultado = C.ler_gam(g)
        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0][0], "Fulano")


class TestEstrago2FaltaMultiplicacao(unittest.TestCase):
    """linha 65: 'o + 352 + (i + 1)' no fim do slice pega poucos bytes"""
    def test_falta_multiplicacao_pega_pouco(self):
        f1 = cre(["Primeiro"])
        f2 = cre(["Segundo"])
        g = gam_dois_dentro("Primeiro", f1, "Segundo", f2)
        resultado = C.ler_gam(g)
        self.assertEqual(len(resultado), 2)
        nomes = [r[0] for r in resultado]
        self.assertIn("Primeiro", nomes)
        self.assertIn("Segundo", nomes)


class TestEstrago3ErroNoInicio(unittest.TestCase):
    """linha 65: 'o - 352 * i' no inicio do slice pega posicao errada"""
    def test_erro_no_inicio_pega_posicao_errada(self):
        f1 = cre(["Primeiro"])
        f2 = cre(["Segundo"])
        g = gam_dois_dentro("Primeiro", f1, "Segundo", f2)
        resultado = C.ler_gam(g)
        self.assertEqual(len(resultado), 2)
        nomes = [r[0] for r in resultado]
        self.assertIn("Primeiro", nomes)
        self.assertIn("Segundo", nomes)


class TestEstrago4NomeOuCt(unittest.TestCase):
    """linha 68: 'nome or ct' aceita personagem sem ct"""
    def test_nome_ou_ct_aceita_sem_ct(self):
        f = cre(["SohNome"])
        b = bytearray(0x40 + 352 + len(f))
        struct.pack_into("<II", b, 0x20, 0x40, 1)  # dentro: offset 0x40, count 1
        struct.pack_into("<II", b, 0x30, 0x40 + 352, 0)  # fora: count 0
        co_ficha = 0x40 + 352
        struct.pack_into("<II", b, 0x40 + 4, co_ficha, 0)  # ct=0
        b[0x40 + 0xC0:0x40 + 0xC0 + 7] = b"SohNome"
        b[co_ficha:co_ficha + len(f)] = f
        g = bytes(b)
        resultado = C.ler_gam(g)
        self.assertEqual(len(resultado), 0)


if __name__ == "__main__":
    unittest.main()

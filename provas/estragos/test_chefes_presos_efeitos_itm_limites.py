"""Testes que pegam estragos em efeitos_itm - cada teste prova uma linha que o teste original deixa passar."""
import struct
import unittest

import chefes_presos as c


def _itm_minimo():
    """ITM válido mínimo: 0x72 bytes, sem efeitos."""
    d = bytearray(0x72)
    d[:8] = b"ITM V1.0"
    struct.pack_into("<I", d, 0x6A, 0x72)
    struct.pack_into("<HH", d, 0x6E, 0, 0)
    return bytes(d)


class TestEfeitosItmEstragoLinha31(unittest.TestCase):
    """Estrago linha 31: len(d) < 0x72 -> len(d) <= 0x72.
    Arquivo com exatamente 0x72 bytes: certo retorna [], estragado tenta ler efeitos (lixo)."""

    def test_arquivo_exato_0x72_bytes_retorna_lista_vazia(self):
        d = _itm_minimo()
        self.assertEqual(len(d), 0x72)
        self.assertEqual(c.efeitos_itm(d), [])


class TestEfeitosItmEstragoLinha34(unittest.TestCase):
    """Estrago linha 34: offset 0x6E (110) -> 111.
    Precisa de arquivo onde bytes 110-111 (i,n) diferem de bytes 111-112."""

    def test_offset_i_n_em_0x6E_nao_em_111(self):
        # i=1, n=2 em 0x6E; em 111 seria lixo (parte do n e byte seguinte)
        # Precisa de espaço para efeitos nos índices 1 e 2: o + 48*1 até o + 48*3
        # o=0x72, então efeitos em 0x72+48=0xA2 e 0x72+96=0xD2
        # Tamanho mínimo = 0xD2 + 48 = 0x102 = 258
        d = bytearray(0x102)
        d[:8] = b"ITM V1.0"
        struct.pack_into("<I", d, 0x6A, 0x72)
        struct.pack_into("<HH", d, 0x6E, 1, 2)  # i=1, n=2 no offset correto
        # Efeito 0 (índice 1): opcode=208 (minimo), p1=1, p2=0
        struct.pack_into("<Hii", d, 0xA2, 208, 1, 0)
        # Efeito 1 (índice 2): opcode=98 (regenera), p1=6, p2=2
        struct.pack_into("<Hii", d, 0xD2, 98, 6, 2)
        # Certo: lê i=1,n=2 -> efeitos índices 1 e 2
        # Estragado: lê em 111 -> valores errados, provavelmente n=0 ou lixo
        res = c.efeitos_itm(bytes(d))
        self.assertEqual(len(res), 2)
        self.assertEqual(res[0][0], 208)
        self.assertEqual(res[1][0], 98)


class TestEfeitosItmEstragoLinha35Condicao(unittest.TestCase):
    """Estrago linha 35: k + 48 <= len(d) -> k - 48 <= len(d).
    Último efeito exatamente no limite: certo inclui, estragado também inclui (condição sempre verdadeira).
    Precisa caso onde k + 48 > len(d) mas k - 48 <= len(d): efeito parcial no final."""

    def test_efeito_parcial_no_final_nao_e_lido(self):
        # Arquivo com espaço para 1.5 efeitos: 0x72 + 48 + 24 = 0x72 + 72 = 186 bytes
        # Efeito 0 completo em 0x72..0x9F, efeito 1 começa em 0xA2 mas só tem 24 bytes
        d = bytearray(0x72 + 48 + 24)  # 186 bytes
        d[:8] = b"ITM V1.0"
        struct.pack_into("<I", d, 0x6A, 0x72)
        struct.pack_into("<HH", d, 0x6E, 0, 2)  # i=0, n=2
        # Efeito 0 completo
        struct.pack_into("<Hii", d, 0x72, 208, 1, 0)
        # Efeito 1 parcial (só 24 bytes dos 48) em 0xA2
        struct.pack_into("<Hii", d, 0xA2, 98, 6, 2)
        # Tamanho total = 186
        # Certo: k=0x72 -> 0x72+48=0xA2 <= 186 OK; k=0xA2 -> 0xA2+48=0xD2 > 186 PULA
        # Estragado: k=0xA2 -> 0xA2-48=0x72 <= 186 INCLUI (lixo)
        res = c.efeitos_itm(bytes(d))
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0][0], 208)


class TestEfeitosItmEstragoLinha35Passo(unittest.TestCase):
    """Estrago linha 35: step 48 -> 49.
    Com 2 efeitos: certo lê em 0x72 e 0xA2; estragado lê em 0x72 e 0xA3 (desalinhado)."""

    def test_dois_efeitos_step_48_nao_49(self):
        # o=0x72, i=0, n=2 -> range(0x72, 0x72+96, 48) = 0x72, 0xA2
        # Para ter efeito em 0xA2, buffer precisa ter efeito em 0xA2+48=0xD2
        # Então buffer = 0xD2 + 48 = 0x102 = 258 bytes
        d = bytearray(0x102)
        d[:8] = b"ITM V1.0"
        struct.pack_into("<I", d, 0x6A, 0x72)
        struct.pack_into("<HH", d, 0x6E, 0, 2)  # i=0, n=2
        # Efeito 0 em 0x72: opcode=208
        struct.pack_into("<Hii", d, 0x72, 208, 1, 0)
        # Efeito 1 em 0xA2 (0x72+48): opcode=98
        struct.pack_into("<Hii", d, 0xA2, 98, 6, 2)
        # Certo: step 48 -> índices 0x72, 0xA2
        # Estragado: step 49 -> índices 0x72, 0xA3 (desalinhado, lê lixo)
        res = c.efeitos_itm(bytes(d))
        self.assertEqual(len(res), 2)
        self.assertEqual(res[0][0], 208)
        self.assertEqual(res[1][0], 98)


if __name__ == "__main__":
    unittest.main()

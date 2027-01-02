"""Testes mutantes para a função chaves do módulo de itens de história"""
import struct
import unittest

import itens_historia as ih


def montar_area(portas=0, baus=0, chaves_porta=None, chaves_bau=None):
    """Constrói um arquivo AREA mínimo com portas/baús e chaves conhecidas."""
    if chaves_porta is None:
        chaves_porta = []
    if chaves_bau is None:
        chaves_bau = []

    # Header AREA precisa ter pelo menos 0xAC bytes para caber todos os offsets
    # (0xA8 + 4 para offset das portas)
    dados = bytearray(b"AREAV1.0" + bytes(0xAC - 8))

    # Offsets no header AREA:
    # PORTA: onde=0xA8, quantos=0xA4, formato="I", tamanho=0xC8, chave=0x78
    # BAU:   onde=0x70, quantos=0x74, formato="H", tamanho=0xC0, chave=0x78

    lista_portas_inicio = len(dados)
    for i in range(portas):
        entrada = bytearray(0xC8)
        chave = (chaves_porta[i] if i < len(chaves_porta) else f"KEY{i:02d}").ljust(8, "\0")[:8]
        entrada[0x78:0x80] = chave.encode("ascii")
        dados.extend(entrada)

    lista_baus_inicio = len(dados)
    for i in range(baus):
        entrada = bytearray(0xC0)
        chave = (chaves_bau[i] if i < len(chaves_bau) else f"CHEST{i:02d}").ljust(8, "\0")[:8]
        entrada[0x78:0x80] = chave.encode("ascii")
        dados.extend(entrada)

    # Preenche os offsets no header
    struct.pack_into("<I", dados, 0xA4, portas)
    struct.pack_into("<I", dados, 0xA8, lista_portas_inicio)
    struct.pack_into("<H", dados, 0x74, baus)
    struct.pack_into("<I", dados, 0x70, lista_baus_inicio)

    return bytes(dados)


class TestChavesMutantes(unittest.TestCase):
    """Testes que passam com código correto e falham com estragos conhecidos."""

    def test_chaves_porta_unica(self):
        """Uma porta com chave conhecida - pega estrago linha 77 (inverte header)."""
        dados = montar_area(portas=1, chaves_porta=["KEY01"])
        resultado = list(ih.chaves(dados))
        self.assertEqual(resultado, ["key01"])

    def test_chaves_bau_unico(self):
        """Um baú com chave conhecida - pega estrago linha 77 (inverte header)."""
        dados = montar_area(baus=1, chaves_bau=["CHEST01"])
        resultado = list(ih.chaves(dados))
        self.assertEqual(resultado, ["chest01"])

    def test_chaves_multiplas_portas(self):
        """Duas portas com chaves diferentes - pega estrago linha 82 (ini - i*tam ou ini + i + tam)."""
        dados = montar_area(portas=2, chaves_porta=["KEYA", "KEYB"])
        resultado = list(ih.chaves(dados))
        self.assertEqual(sorted(resultado), ["keya", "keyb"])

    def test_chaves_multiplos_baus(self):
        """Dois baús com chaves diferentes - pega estrago linha 82 (ini - i*tam ou ini + i + tam)."""
        dados = montar_area(baus=2, chaves_bau=["CHESTA", "CHESTB"])
        resultado = list(ih.chaves(dados))
        self.assertEqual(sorted(resultado), ["chesta", "chestb"])

    def test_arquivo_nao_area_retorna_vazio(self):
        """Arquivo sem header AREA retorna vazio - pega estrago linha 77 (inverte)."""
        dados = b"NOTAREA" + bytes(100)
        resultado = list(ih.chaves(dados))
        self.assertEqual(resultado, [])

    def test_area_sem_portas_nem_baus(self):
        """AREA válido mas sem portas/baús retorna vazio."""
        dados = montar_area(portas=0, baus=0)
        resultado = list(ih.chaves(dados))
        self.assertEqual(resultado, [])


if __name__ == "__main__":
    unittest.main()

"""test_novo.py - prova que pega estragos em sem_filho (unittest)."""
import struct
import unittest

import furia_animal as p


class LeitorFake:
    """Leitor controlado para testar sem_filho sem jogo real."""

    def __init__(self, nomes_spl, nomes_itm, arquivos):
        self._nomes = {"spl": set(nomes_spl), "itm": set(nomes_itm)}
        self._arquivos = {}
        for (nome, tipo), dados in arquivos.items():
            self._arquivos[(nome.lower(), tipo)] = dados

    def nomes(self, ext):
        return sorted(self._nomes.get(ext, set()))

    def ler(self, nome, ext):
        return self._arquivos.get((nome.lower(), ext), b"")

    def txt(self, i):
        return ""


def _efeito_333(recurso=b""):
    """Gera bytes de um efeito 333 mínimo (0x30 = 48 bytes).
    Recurso fica em o+0x14 a o+0x1C, como o efeitos() espera.
    """
    b = bytearray(48)
    struct.pack_into("<H", b, 0, 333)      # op em o+0
    struct.pack_into("<H", b, 2, 0)        # p1 em o+2
    struct.pack_into("<i", b, 4, 0)        # p2 em o+4
    struct.pack_into("<I", b, 8, 0)        # s em o+8
    struct.pack_into("<I", b, 12, 0)       # ma em o+12
    b[18] = 0                               # mi em o+18
    b[19] = 0                               # o+19
    rec = recurso.ljust(8, b"\0")[:8]
    b[20:28] = rec                          # recurso em o+0x14 a o+0x1C
    return bytes(b)


def _spl_com_efeitos(efeitos_bytes, offset_efeitos=0x80):
    """Gera um .spl mínimo com a tabela de efeitos no offset_efeitos.
    O offset da tabela fica em 0x6A (como o efeitos() lê), sem sobrescrever os efeitos.
    """
    tamanho = max(offset_efeitos + len(efeitos_bytes) + 0x2F, 0x72)
    b = bytearray(tamanho)
    b[0:8] = b"SPL V1.0"
    struct.pack_into("<I", b, 0x6A, offset_efeitos)
    b[offset_efeitos:offset_efeitos + len(efeitos_bytes)] = efeitos_bytes
    return bytes(b)


class TestSemFilhoEstrago1(unittest.TestCase):
    """Estrago linha 34: 'or b""' -> 'and b""'.
    Quando ler retorna bytes não-vazios, original usa eles, estragado usa b''.
    Com b'', len < 0x72, não processa efeitos 333.
    """

    def test_ler_retorna_bytes_nao_vazios_processa_efeito_333(self):
        # spl "teste" tem efeito 333 com recurso "filhob"
        # "filhob" NÃO está em nomes("spl") -> deve aparecer em sem_filho
        efeitos = _efeito_333(b"filhob")
        spl_bytes = _spl_com_efeitos(efeitos)

        leitor = LeitorFake(
            nomes_spl=["teste", "outro"],  # "filhob" NÃO está aqui
            nomes_itm=[],
            arquivos={("teste", "spl"): spl_bytes},
        )

        resultado = p.sem_filho(leitor)
        self.assertIn(("teste", "filhob"), resultado)


class TestSemFilhoEstrago4(unittest.TestCase):
    """Estrago linha 36: 'not in tem' -> 'in tem'.
    Inverte a lógica: original adiciona quando filho NÃO existe, estragado adiciona quando EXISTE.
    """

    def test_filho_nao_existe_entra_na_saida(self):
        # "pai" tem efeito 333 -> filho "paib" (sem recurso, usa nome[:7]+'b')
        # "paib" NÃO está em nomes("spl") -> deve aparecer
        efeitos = _efeito_333(b"")  # recurso vazio -> filho = "pai"[:7] + "b" = "paib"
        spl_bytes = _spl_com_efeitos(efeitos)

        leitor = LeitorFake(
            nomes_spl=["pai"],  # "paib" NÃO está aqui
            nomes_itm=[],
            arquivos={("pai", "spl"): spl_bytes},
        )

        resultado = p.sem_filho(leitor)
        self.assertIn(("pai", "paib"), resultado)

    def test_filho_existe_nao_entra_na_saida(self):
        # "pai" tem efeito 333 -> filho "paib"
        # "paib" ESTÁ em nomes("spl") -> NÃO deve aparecer
        efeitos = _efeito_333(b"")
        spl_bytes = _spl_com_efeitos(efeitos)

        leitor = LeitorFake(
            nomes_spl=["pai", "paib"],  # "paib" EXISTE
            nomes_itm=[],
            arquivos={("pai", "spl"): spl_bytes},
        )

        resultado = p.sem_filho(leitor)
        self.assertNotIn(("pai", "paib"), resultado)


if __name__ == "__main__":
    unittest.main()

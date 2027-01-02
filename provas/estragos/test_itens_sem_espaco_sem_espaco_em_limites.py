import struct
import unittest

import itens_sem_espaco as m


def monta(tamanho=0x2d4, esp=8, its=None, n=1, espacos=None, header=b"CRE V1.0"):
    """Monta um CRE mínimo com valores brutos de esp, its, n e shorts de espaco."""
    if its is None:
        its = tamanho
    d = bytearray(tamanho)
    d[:8] = header
    struct.pack_into("<III", d, 0x2b8, esp, its, n)
    if espacos is not None:
        shorts = [espacos.get(i, -1) for i in range(38)]
        d[esp:esp + 76] = struct.pack("<38h", *shorts)
    return bytes(d)


class TestSemEspacoEmMutantes(unittest.TestCase):
    def test_linha54_menor_ou_igual_reprova_tamanho_exato_0x2d4(self):
        # linha 54: '<' virou '<='; com len == 0x2d4 a certa processa, a estragada retorna set()
        d = monta(tamanho=0x2d4, esp=8, its=0x2d4, n=1, espacos={0: -1})
        self.assertEqual(m.sem_espaco_em(d), {0})

    def test_linha54_and_em_lugar_de_or_reprova_header_certo_tamanho_curto(self):
        # linha 54: 'or' virou 'and'; header certo e tamanho < 0x2d4: certa retorna set(), estragada processa
        d = monta(tamanho=723, esp=8, its=723, n=1, espacos={0: -1})
        self.assertEqual(m.sem_espaco_em(d), set())

    def test_linha57_menor_em_lugar_de_menor_ou_igual_reprova_limite_exato(self):
        # linha 57: '<=' virou '<'; com esp + 76 == len(d) a certa processa, a estragada retorna set()
        d = monta(tamanho=784, esp=708, its=784, n=1, espacos={0: -1})
        self.assertEqual(m.sem_espaco_em(d), {0})

    def test_linha57_77_em_lugar_de_76_reprova_limite_exato(self):
        # linha 57: 76 virou 77; com esp + 76 == len(d) a certa processa, a estragada retorna set()
        d = monta(tamanho=784, esp=708, its=784, n=1, espacos={0: -1})
        self.assertEqual(m.sem_espaco_em(d), {0})


if __name__ == "__main__":
    unittest.main()

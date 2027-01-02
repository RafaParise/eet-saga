import unittest
import itens_sem_espaco as m


class KFalsa:
    def ler(self, n, t):
        return b"CRE V1.0" + b"\0" * 20

    def pega(self, n, t):
        return b""


class TestDeFabrica(unittest.TestCase):
    def test_de_fabrica_retorna_conteudo_do_bif_quando_ler_retorna_bytes(self):
        k = KFalsa()
        esperado = b"CRE V1.0" + b"\0" * 20
        self.assertEqual(m.de_fabrica(k, "QUALQUER")[0], esperado)


if __name__ == "__main__":
    unittest.main()

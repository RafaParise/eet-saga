import unittest

import campos_fichas as F


class _FonteIds:
    """Objeto minimo com ler(nome, tipo) que devolve o conteudo de um .ids."""

    def __init__(self, texto):
        self._texto = texto.encode("latin-1")

    def ler(self, nome, tipo):
        return self._texto


def ids_de(texto):
    return F.ids(_FonteIds(texto), "race")


class TestIdsMutantes(unittest.TestCase):
    def test_ids_int_base_zero_nao_um(self):
        # int("7", 0) == 7; int("7", 1) levanta ValueError (base invalida)
        self.assertEqual(ids_de("7 ORC\n"), {7})

    def test_ids_grupo_um_nao_dois(self):
        # m[1] captura o numero; m[2] nao existe e levanta IndexError
        self.assertEqual(ids_de("0x0A ELFO\n"), {10})


if __name__ == "__main__":
    unittest.main()

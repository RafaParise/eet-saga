import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fichas_wiki as W  # noqa: E402

IDS = "0x0001 GENDER_MALE\n0x0002 GENDER_FEMALE\n"
ESPERADO = {1: "GENDER_MALE", 2: "GENDER_FEMALE"}


class LeitorFake:
    def ler(self, nome, tipo):
        return IDS.encode("latin-1")


def ids_de():
    return W.ids(LeitorFake(), "ficha.ids")


class TestIdsMutantes(unittest.TestCase):
    def test_ids_chave_eh_o_numero_da_linha_nao_o_nome(self):
        # estrago linha 115: int(m[2], 0) tenta converter o nome em chave -> ValueError
        self.assertEqual(ids_de(), ESPERADO)

if __name__ == "__main__":
    unittest.main()

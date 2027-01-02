import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itens_orfaos as io_  # noqa: E402


class SorteiosMutante(unittest.TestCase):
    def test_uma_linha_com_chave_e_um_item_vai_para_o_resultado(self):
        texto = "2DA V1.0\n*\n 1 2\nL1TRES item1\n"
        self.assertEqual(io_.sorteios(texto), {"l1tres": {"item1"}})

    def test_linha_com_apenas_a_chave_nao_cria_entrada_vazia(self):
        texto = "2DA V1.0\n*\n 1 2\nL1TRES\n"
        self.assertEqual(io_.sorteios(texto), {})


if __name__ == "__main__":
    unittest.main()

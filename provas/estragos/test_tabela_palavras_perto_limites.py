import unittest
from unittest.mock import patch
import tabela_palavras as t


class TestPertoEstragos(unittest.TestCase):
    def test_perto_com_um_lado_vazio_nao_chama_sequence_matcher(self):
        """Se um lado ficou vazio depois de limpar, perto retorna 0.0 sem chamar SequenceMatcher (a estragada chama e pode retornar outro valor)"""
        with patch('tabela_palavras.SequenceMatcher') as mock_sm:
            mock_sm.return_value.ratio.return_value = 0.5
            resultado = t.perto("Vita Mortis!", "[MUSIC PLAYING]")
            self.assertEqual(resultado, 0.0)
            mock_sm.assert_not_called()


if __name__ == "__main__":
    unittest.main()

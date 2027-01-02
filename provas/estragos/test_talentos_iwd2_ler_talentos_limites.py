import unittest
from unittest.mock import patch, MagicMock
import talentos_iwd2 as t

class TestLerTalentos(unittest.TestCase):

    @patch('eet_ptbr.ler_tlk')
    @patch('magias_iwd2.JogoIwd2')
    def test_estrago1_usa_id_correto(self, mock_jogo, mock_ler_tlk):
        # Estrago 1: muda 1012 para 1013
        mock_jogo_instance = MagicMock()
        mock_jogo.return_value = mock_jogo_instance
        mock_jogo_instance.conteudo.return_value = b"H1\nH2\nH3\n"
        mock_ler_tlk.return_value = {}
        
        t.ler_talentos("fake_pasta")
        
        # Verifica se chamou com 1012 (0x3F4)
        mock_jogo_instance.conteudo.assert_called_with("feats", 1012)

    @patch('eet_ptbr.ler_tlk')
    @patch('magias_iwd2.JogoIwd2')
    def test_estrago2_filtra_linhas_com_5_elementos(self, mock_jogo, mock_ler_tlk):
        # Estrago 2: muda len(w) > 4 para len(w) > 5
        mock_jogo_instance = MagicMock()
        mock_jogo.return_value = mock_jogo_instance
        # Linha com 5 elementos: 0 10 20 30 40
        mock_jogo_instance.conteudo.return_value = b"H1\nH2\nH3\n0 10 20 30 40\n"
        mock_ler_tlk.return_value = {10: "Talento1", 20: "Desc1", 30: "Desc30"}
        
        result = t.ler_talentos("fake_pasta")
        # Deve incluir a linha (len 5 > 4)
        self.assertEqual(len(result), 1)

    @patch('eet_ptbr.ler_tlk')
    @patch('magias_iwd2.JogoIwd2')
    def test_estrago3_usa_id_do_talento_correto(self, mock_jogo, mock_ler_tlk):
        # Estrago 3: muda int(w[1]) para int(w[2])
        mock_jogo_instance = MagicMock()
        mock_jogo.return_value = mock_jogo_instance
        # Linha: 0 10 20 30 40
        # w[1] é 10, w[2] é 20
        mock_jogo_instance.conteudo.return_value = b"H1\nH2\nH3\n0 10 20 30 40\n"
        mock_ler_tlk.return_value = {10: "Talento10", 20: "Talento20", 30: "Desc30"}
        
        result = t.ler_talentos("fake_pasta")
        # O ID deve ser 10 (w[1])
        self.assertEqual(result[0][0], 10)

    @patch('eet_ptbr.ler_tlk')
    @patch('magias_iwd2.JogoIwd2')
    def test_estrago4_usa_descricao_correta(self, mock_jogo, mock_ler_tlk):
        # Estrago 4: muda tlk[int(w[2])] para tlk[int(w[3])]
        mock_jogo_instance = MagicMock()
        mock_jogo.return_value = mock_jogo_instance
        # Linha: 0 10 20 30 40
        # w[2] é 20, w[3] é 30
        mock_jogo_instance.conteudo.return_value = b"H1\nH2\nH3\n0 10 20 30 40\n"
        mock_ler_tlk.return_value = {10: "Talento1", 20: "Desc20", 30: "Desc30"}
        
        result = t.ler_talentos("fake_pasta")
        # O nome deve ser Desc20 (tlk[w[2]])
        self.assertEqual(result[0][1], "Desc20")

if __name__ == "__main__":
    unittest.main()

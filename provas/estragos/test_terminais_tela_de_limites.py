import unittest
from unittest.mock import patch
import terminais


class TestTelaDe(unittest.TestCase):
    def test_tela_de_retorna_conteudo_da_tela(self):
        f = {
            "tmux": ["tmux", "-S", "x.sock"],
            "sessao": "conversa",
            "maquina": None,
            "pasta": "/tmp",
            "titulo": "t",
        }
        with patch("terminais.roda", return_value="● Lendo itens"):
            resultado = terminais.tela_de(f)
        self.assertEqual(resultado, "● Lendo itens")


if __name__ == "__main__":
    unittest.main()

import hashlib
import unittest

import vozes_feitico as V


class TestLista(unittest.TestCase):
    def test_lista_ignora_linha_com_nome_com_espacos_com_split_2(self):
        """split(None, 2) pula linha cujo nome tem espaço; split(None, 1) aceita."""
        nome_com_espaco = "CAS M 01.wav"
        hash_val = hashlib.sha256(b"abc").hexdigest()
        texto = f"{hash_val}  {nome_com_espaco}\n"
        sons = V.lista(texto)
        self.assertIn(nome_com_espaco.lower(), sons)
        self.assertEqual(sons[nome_com_espaco.lower()], (nome_com_espaco, hash_val))


if __name__ == "__main__":
    unittest.main()

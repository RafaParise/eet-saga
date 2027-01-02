import unittest

import concordancia as c


class TestConcordancia(unittest.TestCase):
    def test_voto_duplo_nao_aproveita_palavra_abaixo_do_piso(self):
        # Linha 35: += 2 dobra os votos; 13 ocorrências (26 com estrago) fica de fora com a ferramenta certa (13 < PISO=25).
        self.assertEqual(c.generos(["o casa " * 13]), {})

    def test_certeza_exata_097_entra_no_dicionario(self):
        # Linha 39 (>= CERTEZA): 97/100 = 0.97 entra com >= e fica de fora com >.
        self.assertEqual(c.generos(["o casa " * 97 + "a casa " * 3]), {"casa": "ms"})

    def test_piso_exato_25_entra_no_dicionario(self):
        # Linha 39 (>= PISO): 25 ocorrências entra com >= e fica de fora com >.
        self.assertEqual(c.generos(["o casa " * 25]), {"casa": "ms"})


if __name__ == "__main__":
    unittest.main()

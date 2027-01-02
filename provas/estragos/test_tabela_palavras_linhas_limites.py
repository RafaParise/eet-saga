import unittest
from tabela_palavras import linhas

def s(medio, grande, som="x"):
    return {"medio": medio, "grande": grande, "som": som}

class TestDe2004ProvaQuandoPertoIgualConcordancia(unittest.TestCase):
    def test_de2004_grau_provavel_quando_perto_igual_07(self):
        ouvido = {
            "jogo": {},
            "dele": {
                "CHA_FP01": s("abcdefg", "abcdefghijklm", "som1")
            }
        }
        resultado = linhas(ouvido)
        entrada = next((x for x in resultado if x[0] == "de 2004" and x[1] == "CHA_FP01"), None)
        self.assertIsNotNone(entrada)
        self.assertEqual(entrada[4], "Provável")

if __name__ == "__main__":
    unittest.main()

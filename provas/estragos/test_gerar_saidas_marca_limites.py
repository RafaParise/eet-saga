import unittest
import gerar_saidas as g

class TestMarca(unittest.TestCase):
    def test_marca_deve_ter_8_caracteres(self):
        # Ação conhecida: "LeaveParty()"
        # Hash SHA1 de "leaveparty()" é 4d0fe2c2dab42df0d87704034de83ce5f9636410
        # Os primeiros 8 caracteres são 4d0fe2c2
        acao = "LeaveParty()"
        esperado = "4d0fe2c2"
        resultado = g.marca(acao)
        
        self.assertEqual(len(resultado), 8, f"Marca deve ter 8 caracteres, mas tem {len(resultado)}: {resultado}")
        self.assertEqual(resultado, esperado, f"Marca incorreta: {resultado}")

if __name__ == "__main__":
    unittest.main()

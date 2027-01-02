import unittest

import mesma_aparencia as m


class MockLeitor:
    """Mock do leitor que fornece dados para testar a função ids"""
    def ler(self, nome, tipo):
        if nome == "animate" and tipo == "ids":
            # Cada linha: ID valor_correto valor_errado
            # w[0]=ID, w[1]=correto, w[2]=errado (diferente)
            dados = "header\n10 CORRETO ERRADO\n20 OUTRO errado2\n"
            return dados.encode("latin1")
        return b""


class TestIdsEstrago(unittest.TestCase):
    """Prova que a função ids usa w[1] corretamente, não w[2]"""
    
    def test_ids_usa_segundo_campo(self):
        """Se ids usar w[2] em vez de w[1], o resultado muda"""
        l = MockLeitor()
        resultado = m.ids(l, "animate")
        # w[1] é "CORRETO" e "OUTRO", w[2] é "ERRADO" e "errado2"
        # Se usar w[1], deve ter: {10: "CORRETO", 20: "OUTRO"}
        # Se usar w[2], teria: {10: "ERRADO", 20: "errado2"}
        esperado = {10: "CORRETO", 20: "OUTRO"}
        self.assertEqual(resultado, esperado)


if __name__ == "__main__":
    unittest.main()

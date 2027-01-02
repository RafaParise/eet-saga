import unittest
from magias_iwd2 import tabela

class TestMagiasIwd2(unittest.TestCase):
    def test_strago_1(self):
        # Stragos: linha 15 multiplica por 3 em vez de 2
        m = {'p': (1, 2, 'NomeMagia', 0)}  # m[p] = (tipo, nivel, nome, proibicoes)
        linhas = [('sp123', 'MagiaX', ['arcana'], 'par', ['p'], [])]
        jogo = 'test_game'
        result = tabela(linhas, m, jogo)
        self.assertIn('2º', result)  # Certo: 2º, Estragado: 1º

    def test_strago_2(self):
        # Stragos: linha 22 soma 20 em vez de 10
        m = {'p': (1, 3, 'NomeMagia', 0)}  # m[p] = (tipo, nivel, nome, proibicoes)
        linhas = [('sp123', 'MagiaY', ['arcana'], 'par', ['p'], [])]
        jogo = 'test_game'
        result = tabela(linhas, m, jogo)
        self.assertIn('3º', result)  # Certo: 2º, Estragado: 3º

    def test_strago_linha_157(self):
        # Linha 157: x[1] (nome) vs x[2] (classes) na secao "Mesmo nome"
        m = {'p': (1, 2, 'NomeMagia', 0)}
        # destino="nome" para cair no grupo("nome")
        linhas = [('sp123', 'Fogo', ['arcana', 'clerigo'], 'nome', ['p'], [])]
        jogo = 'test_game'
        result = tabela(linhas, m, jogo)
        # Certo: mostra "Fogo" (x[1]), Estragado: mostra "['arcana', 'clerigo']" (x[2])
        self.assertIn('Fogo', result)
        self.assertNotIn("['arcana', 'clerigo']", result)

    def test_strago_linha_160(self):
        # Linha 160: + vs - na concatenacao de lista para "Com defeito"
        m = {'p': (1, 2, 'NomeMagia', 0)}
        # destino="quebrado" para cair no grupo("quebrado", "sem destino")
        linhas = [('sp123', 'Quebrada', ['arcana'], 'quebrado', ['p'], [])]
        jogo = 'test_game'
        result = tabela(linhas, m, jogo)
        # Certo: mostra a linha com "- Quebrada (`sp123`): quebrado ['p']"
        # Estragado: TypeError ou lista vazia (o - falha)
        self.assertIn('Quebrada', result)
        self.assertIn('quebrado', result)
        self.assertIn('sp123', result)

if __name__ == "__main__":
    unittest.main()

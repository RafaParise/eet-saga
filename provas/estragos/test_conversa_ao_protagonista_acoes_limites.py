"""test_novo.py - prova de mutantes da função acoes"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conversa_ao_protagonista as c

PC = '2 0 0 0 0 0 0 0 0 0 0 0 ""OB\n'
VISTO = '0 0 0 0 0 0 0 1 18 0 0 0 ""OB\n'

def ac(n, alvo):
    return f'AC\n{n}OB\n{c.NADA}OB\n{alvo}OB\n{c.NADA}0 0 0 0 0"" "" AC\n'

class TestEstragoLinha68(unittest.TestCase):
    """Prova que estrago linha 68: return m[0] -> return m[1] falha quando n not in ANDA mas mudou ja e True"""
    def test_acao_nao_andamantida_nao_corrompe(self):
        """Certo: acao 1 (nao em ANDA) retorna m[0] inalterado quando mudou ja e True por outra acao"""
        # Acao 198 (em FALA, alvo solto) faz mudou=True
        # Acao 1 (nao em ANDA) deve retornar m[0] inalterado
        resposta = ac(198, PC) + ac(1, PC)
        r = c.acoes(resposta)
        self.assertIsNotNone(r)
        # Acao 1 deve aparecer inalterada no resultado
        self.assertIn('AC\n1OB', r)


class TestEstragoLinha70MenosDoQueDois(unittest.TestCase):
    """Prova que estrago linha 70: len(o) < 2 -> len(o) < 3 falha com exatamente 2 objetos"""
    def test_exatamente_dois_objetos_processa(self):
        """Certo: com exatamente 2 objetos OBJ e alvo solto, a funcao processa"""
        # String com exatamente 2 OBJ matches (NADA termina com ""OB, criando um OBJ extra)
        resposta = ('AC\n198OB\n' + c.NADA + 'OB\n' + PC + 'OB\n'
                    + '0 0 0 0 0"" "" AC\n')
        r = c.acoes(resposta)
        self.assertIsNotNone(r)
        self.assertIn(c.P1, r)


class TestEstragoLinha70IndiceErrado(unittest.TestCase):
    """Prova que estrago linha 70: o[1][2] -> o[2][2] falha com exatamente 2 objetos"""
    def test_acesso_segundo_objeto_nao_erra(self):
        """Certo: acessa o segundo objeto (o[1]) normalmente com exatamente 2 objetos"""
        # String com exatamente 2 OBJ matches
        resposta = ('AC\n198OB\n' + c.NADA + 'OB\n' + PC + 'OB\n'
                    + '0 0 0 0 0"" "" AC\n')
        r = c.acoes(resposta)
        self.assertIsNotNone(r)
        self.assertIn(c.P1, r)


class TestEstragoLinha71(unittest.TestCase):
    """Prova que estrago linha 71: return m[0] -> return m[1] falha quando alvo nao e solto mas mudou ja e True"""
    def test_nao_solto_nao_corrompe(self):
        """Certo: alvo nao solto retorna m[0] inalterado quando mudou ja e True por outra acao"""
        # Acao 198 (em FALA, alvo solto) faz mudou=True
        # Acao 198 com alvo com nome (nao solto) deve retornar m[0] inalterado
        resposta = ac(198, PC) + ac(198, '0 0 0 0 0 0 0 0 0 0 0 0 "ALVO"OB\n')
        r = c.acoes(resposta)
        self.assertIsNotNone(r)
        # Acao 198 com alvo nao solto deve aparecer inalterada
        self.assertIn('"ALVO"', r)


if __name__ == "__main__":
    unittest.main()

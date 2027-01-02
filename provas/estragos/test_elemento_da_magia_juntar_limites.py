"""Testes para estragos da função juntar"""
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import elemento_da_magia as m


class TestEstragos(unittest.TestCase):
    """Prova que os estragos da funcao juntar mudam o resultado"""

    def test_estrago_linha_171_counter_prova_emvez_elemento(self):
        """O estrago usa x[2] (prova) em vez de x[1] (elemento) no Counter.
        Com 3 itens: 2 com elemento 'fogo' (provas 'dano' e 'escola') e 1 com 'raio' (prova 'dano').
        Certo: Counter de elementos = {'fogo': 2, 'raio': 1}, o 'fogo' vence.
        Estrago: Counter de provas = {'dano': 2, 'escola': 1}, n['fogo'] = 0, n['raio'] = 0,
        o desempate vai para x[0] e o 'raio' (linha 3) vence o 'fogo' (linha 1)."""
        linhas = [
            (1, "fogo", "dano", 15, "Bola de Fogo"),
            (2, "fogo", "escola", 15, "Bola de Fogo"),
            (3, "raio", "dano", 15, "Bola de Fogo"),
        ]
        resultado = m.juntar(linhas)
        # Com a logica certa, o elemento escolhido eh 'fogo' (mais comum)
        self.assertEqual(resultado[0][1], "fogo")

    def test_estrago_linha_173_comparacao_errada(self):
        """O estrago compara m[2] (prova do melhor) em vez de m[1] (elemento do melhor).
        Melhor = (1, 'fogo', 'dano', 15, 'Bola de Fogo'): m[1]='fogo', m[2]='dano'.
        Para o item (2, 'fogo', 'escola', 15, 'Bola de Fogo'):
        Certo: m[1] != x[1] -> 'fogo' != 'fogo' = False, nao muda.
        Estrago: m[2] != x[1] -> 'dano' != 'fogo' = True, muda para 'fogo' (mas ja era 'fogo').
        Para o item (3, 'raio', 'escola', 15, 'Bola de Fogo'):
        Certo: m[1] != x[1] -> 'fogo' != 'raio' = True, muda elemento para 'fogo'.
        Estrago: m[2] != x[1] -> 'dano' != 'raio' = True, tb muda.
        Precisamos de um caso onde o elemento do item seja igual à prova do melhor.
        Melhor = (1, 'fogo', 'dano', 15, 'Bola de Fogo'), item = (2, 'dano', 'escola', 15, 'Bola de Fogo'):
        Certo: m[1] != x[1] -> 'fogo' != 'dano' = True, muda.
        Estrago: m[2] != x[1] -> 'dano' != 'dano' = False, nao muda."""
        linhas = [
            (1, "fogo", "dano", 15, "Bola de Fogo"),
            (2, "dano", "escola", 15, "Bola de Fogo"),
        ]
        resultado = m.juntar(linhas)
        # Com a logica certa, o item 2 tem elemento 'dano' diferente de 'fogo', entao muda para 'fogo'
        self.assertEqual(resultado[1][1], "fogo")


if __name__ == "__main__":
    unittest.main()

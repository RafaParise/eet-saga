#!/usr/bin/env python3
"""Teste que detecta o estrago na função tabela (linha 159: +i vira -i)."""
import unittest

import preconceito as p


class TestTabelaNumerosOrdem(unittest.TestCase):
    """A função tabela deve atribuir números de fala consecutivos e crescentes
    para cada (povo, vitima, tom). O estrago inverte a ordem (-i em vez de +i)."""

    def test_tabela_numeros_crescentes_por_tom(self):
        onde, falas = p.tabela()
        # Para cada chave (povo, vitima, tom), os números devem ser consecutivos crescentes
        for chave, numeros in onde.items():
            self.assertEqual(len(numeros), len(set(numeros)), f"números duplicados em {chave}")
            # Verifica se são consecutivos crescentes (diferença 1 entre cada)
            for i in range(1, len(numeros)):
                self.assertEqual(
                    numeros[i] - numeros[i - 1], 1,
                    f"números não consecutivos crescentes em {chave}: {numeros}"
                )

    def test_tabela_numeros_apontam_para_falas_corretas(self):
        onde, falas = p.tabela()
        # Cada número n em onde[chave] deve corresponder a falas[n - BASE]
        # e essa fala deve estar entre as falas esperadas para aquele (povo, vitima, tom)
        for povos, vit, _, tons in p.FALAS:
            for tom, xs in tons.items():
                for pvo in povos:
                    chave = (pvo, vit, tom)
                    numeros = onde.get(chave, [])
                    self.assertEqual(len(numeros), len(xs), f"quantidade de números != falas em {chave}")
                    for idx, n in enumerate(numeros):
                        fala_esperada = xs[idx]
                        fala_real = falas[n - p.BASE]
                        self.assertEqual(
                            fala_real, fala_esperada,
                            f"número {n} aponta para fala errada em {chave}: "
                            f"esperado '{fala_esperada}', got '{fala_real}'"
                        )


if __name__ == "__main__":
    unittest.main()

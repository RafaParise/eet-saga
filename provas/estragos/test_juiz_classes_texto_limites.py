import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import juiz_classes as j


class TestBug1SortX2(unittest.TestCase):
    """Bug 1: sort key usa x[2] (nome do dominante) em vez de x[3] (tamanho de onde)."""

    def test_ordenacao_por_tamanho_onde_deve_vir_primeiro(self):
        """Com onde de tamanho 1 vs 2, o correto coloca o maior onde primeiro (SEMPRE)."""
        achados = [
            ("DRUID", "B", "ALICE", {1: ["vida"]}),
            ("DRUID", "B", "BOB", {1: ["vida"], 5: ["thac0"]}),
        ]
        result = j.texto(achados, [1, 5])
        lines = result.split("\n")
        # Correto: -len(x[3]) => B: -2, A: -1; B primeiro (SEMPRE)
        # Estragado: -len(x[2]) => B: -3, A: -5; A primeiro (nivel 1)
        self.assertTrue(lines[0].startswith("SEMPRE"),
                        f"Primeira linha deveria ser SEMPRE (onde len=2), veio: {lines[0]}")


class TestBug2SortX4(unittest.TestCase):
    """Bug 2: sort key usa x[4], que causa IndexError (tupla so tem indices 0-3)."""

    def test_nao_causar_indexerror_com_x3(self):
        """texto() deve funcionar sem IndexError quando o sort usa x[3]."""
        achados = [
            ("CLASSE1", "BASE1", "CLASSE2", {1: ["vida"]}),
        ]
        result = j.texto(achados, [1])
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)


class TestBug3SortX1(unittest.TestCase):
    """Bug 3: sort key usa x[1] (dominado) em vez de x[2] (dominante) como terceira chave."""

    def test_ordenacao_terciaria_por_dominado_nao_por_dominante(self):
        """Mesmo base e mesmo tamanho de onde: ordem deve ser por x[1] (dominado), nao x[2] (dominante)."""
        # Tupla: (classe_base, dominado, dominante, onde)
        # Mesma base, mesmo len(onde)=1, mas dominado e dominante diferentes
        # Linha 1: base="CLASSE", dominado="ALICE", dominante="BOB"
        # Linha 2: base="CLASSE", dominado="BOB", dominante="ALICE"
        # Correto: chave = (-1, "CLASSE", "ALICE") vs (-1, "CLASSE", "BOB") => ALICE < BOB => linha 1 primeira
        # Buggy: chave = (-1, "CLASSE", "BOB") vs (-1, "CLASSE", "ALICE") => ALICE < BOB => linha 2 primeira
        achados = [
            ("CLASSE", "ALICE", "BOB", {1: ["vida"]}),
            ("CLASSE", "BOB", "ALICE", {1: ["vida"]}),
        ]
        result = j.texto(achados, [1])
        lines = result.split("\n")
        # Correto: linha 1 primeira => "CLASSE: ALICE dominado por BOB..."
        # Buggy: linha 2 primeira => "CLASSE: BOB dominado por ALICE..."
        self.assertTrue("CLASSE: ALICE dominado por BOB" in lines[0],
                        f"Com codigo correto, primeira linha tem ALICE dominado por BOB, veio: {lines[0]}")


class TestBug4OLHOS0_1(unittest.TestCase):
    """Bug 4: deve usar OLHOS[o][0] (nome como 'vida'), nao OLHOS[o][1] (sinal 1/-1)."""

    def test_saida_deve_conter_nomes_dos_olhos(self):
        """Saida deve conter nomes dos olhos, nao apenas valores de sinal."""
        achados = [
            ("CLASSE1", "BASE1", "CLASSE2", {1: ["vida"]}),
        ]
        result = j.texto(achados, [1])
        self.assertIn("vida", result,
                      f"Saida deveria conter o nome do olho 'vida', veio: {result}")
        self.assertNotIn("em 1 dominado", result,
                         f"Saida nao deveria ter apenas o valor de sinal, veio: {result}")


if __name__ == "__main__":
    unittest.main()

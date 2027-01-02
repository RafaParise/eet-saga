import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vozes_iwd2 as W

LET = list(W.LETRA.items())


class TestesNovos(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.r = Path(t.name)
        # Voz nova: Male_Monk_1 (I2MMONK) - precisa de sons 1..41
        (self.r / "sons" / "Male_Monk_1").mkdir(parents=True)
        for i in range(1, 42):
            (self.r / "sons" / "Male_Monk_1" / f"mk_{i:02d}.wav").write_bytes(f"mk{i}".encode())
        # Voz velha: HoW_Male_1 - 25 pares para as letras do IWD1
        (self.r / "sons" / "HoW_Male_1").mkdir(parents=True)
        for i in range(1, 42):
            (self.r / "sons" / "HoW_Male_1" / f"HMONE0{i:02d}.wav").write_bytes(f"hm{i}".encode())
        # pares.json mínimo: mapeia cada som do IWD2 para a letra correspondente do IWD1
        num = {l: n for ns, ls in W.GRUPOS for n, l in zip(ns, ls)}
        self.pares = {
            "HoW_Male_1": {
                "iguais": {"male1": 25},
                "pares": {f"HMONE0{num[l]:02d}": f"Male1{c}" for l, c in LET if l != 65}
            }
        }
        with redirect_stdout(io.StringIO()):
            self.plano = W.planejar(self.r / "sons", self.pares)

    def test_voz_nova_falas_ordenadas_por_linha_nao_por_nome_do_som(self):
        """A voz nova (Male_Monk_1) deve ter falas ordenadas por número da linha (x[0]),
        não por nome do som (x[1]). O nome do som usa LETRA[linha] que não é sequencial:
        linha 9->'a', 10->'8', 11->'9' -> ordem lexicográfica '8','9','a' ≠ 9,10,11."""
        # Encontra a voz nova no plano (a segunda, pois pastas em ordem alfabética)
        voz_nova = next(p for p in self.plano if p[1])  # p[1] == True para voz nova
        self.assertEqual(voz_nova[0], "I2MMONK")
        falas = voz_nova[2]  # lista de (linha, som, arquivo, chave)
        self.assertEqual(len(falas), 41)

        # Verifica que as falas estão ordenadas por linha (primeiro elemento da tupla)
        linhas = [f[0] for f in falas]
        self.assertEqual(linhas, sorted(linhas), "falas devem estar ordenadas por linha")

        # Checa especificamente as linhas 9,10,11 (grupo 2 do GRUPOS) que provam a diferença:
        # linha 9 -> som I2MMONKa, linha 10 -> I2MMONK8, linha 11 -> I2MMONK9
        # Ordem correta (por linha): 9, 10, 11
        # Ordem errada (por som): 10 (8), 11 (9), 9 (a)
        idx9 = linhas.index(9)
        idx10 = linhas.index(10)
        idx11 = linhas.index(11)
        self.assertLess(idx9, idx10, "linha 9 deve vir antes da 10")
        self.assertLess(idx10, idx11, "linha 10 deve vir antes da 11")

        # E que os nomes dos sons correspondem às linhas certas (LETRA é maiúsculo no código)
        self.assertEqual(falas[idx9][1], "I2MMONKA")
        self.assertEqual(falas[idx10][1], "I2MMONK8")
        self.assertEqual(falas[idx11][1], "I2MMONK9")


if __name__ == "__main__":
    unittest.main()

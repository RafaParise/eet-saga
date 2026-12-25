import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_racas as R  # noqa: E402


class Testes(unittest.TestCase):
    def test_so_vale_o_que_o_jogo_ofereceu_e_criou(self):
        log = "UVREF OFERECE 0 classe 5 sim: 1 5\nUVREF CRIADO 0 <<x>>\nUVREF OFERECE 1 classe 19 nao: 1 2\nUVREF CRIADO 1 <<x>>\nUVREF OFERECE 2 classe 1 sim: 1\n" \
              "UVREF OFERECE 2 kit 29 nao: 26\nUVREF CRIADO 2 <<x>>\nUVREF OFERECE 3 classe 6 sim: 6\n"
        erros = [e for _, e in R.conferir(log)]
        self.assertEqual(erros[:4], [None, "nao ofereceu classe 19", "nao ofereceu kit 29", "nao chegou ao fim da criacao"])

    def test_uma_foto_por_caso(self):
        self.assertEqual(sum(x.startswith("foto:caso") for x in R.passos()), len(R.CASOS))


if __name__ == "__main__":
    unittest.main()

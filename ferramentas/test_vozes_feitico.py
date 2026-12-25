import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vozes_feitico as V  # noqa: E402


class Testes(unittest.TestCase):
    def test_aplica_duas_vezes_e_desfaz(self):
        with tempfile.TemporaryDirectory() as t:
            fonte, jogo = Path(t) / "f", Path(t) / "j"
            for p in (fonte, jogo / "override"):
                p.mkdir(parents=True)
            (fonte / "CAS_M01.wav").write_bytes(b"dele")
            (fonte / "CAS_M02.wav").write_bytes(b"dele2")
            (jogo / "override/cas_m01.WAV").write_bytes(b"do jogo")
            sons = V.lista("".join(f"{hashlib.sha256(b).hexdigest()}  {n}\n" for n, b in (("CAS_M01.wav", b"dele"), ("CAS_M02.wav", b"dele2"))))
            for _ in range(2):
                V.aplicar(jogo, fonte, sons)
            self.assertEqual(V.faltam(jogo, sons), [])
            self.assertEqual(len(list((jogo / "override").iterdir())), 2)  # o de outra caixa foi trocado, nao duplicado
            V.desfazer(jogo)
            self.assertEqual([(p.name, p.read_bytes()) for p in (jogo / "override").iterdir()], [("cas_m01.WAV", b"do jogo")])


if __name__ == "__main__":
    unittest.main()

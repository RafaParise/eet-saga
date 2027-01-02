import hashlib
import tempfile
import unittest
from pathlib import Path
import vozes_feitico as V

class TestDesfazerRetornoZeroSemGuarda(unittest.TestCase):
    def test_desfazer_retorna_zero_quando_nao_hay_guarda(self):
        with tempfile.TemporaryDirectory() as t:
            jogo = Path(t) / "j"
            jogo.mkdir()
            (jogo / "override").mkdir()
            # Sem diretório de guarda: desfazer deve retornar 0
            self.assertEqual(V.desfazer(jogo), 0)

class TestDesfazerRetornoUmComNovosArquivos(unittest.TestCase):
    def test_desfazer_retorna_um_quando_hay_novos_arquivos(self):
        with tempfile.TemporaryDirectory() as t:
            fonte = Path(t) / "f"
            jogo = Path(t) / "j"
            for p in (fonte, jogo / "override"):
                p.mkdir(parents=True)
            
            (fonte / "CAS_M01.wav").write_bytes(b"dele")
            (jogo / "override" / "cas_m01.WAV").write_bytes(b"do jogo")
            
            sons = V.lista("".join(f"{hashlib.sha256(b).hexdigest()}  {n}\n" for n, b in (("CAS_M01.wav", b"dele"),)))
            
            V.aplicar(jogo, fonte, sons)
            self.assertEqual(V.faltam(jogo, sons), [])
            
            resultado = V.desfazer(jogo)
            
            with open(jogo / "override" / "cas_m01.WAV", "rb") as f:
                self.assertEqual(f.read(), b"do jogo")
            
            # Na ferramenta certa, desfazer retorna 1 quando há algo para desfazer
            self.assertEqual(resultado, 1)

if __name__ == "__main__":
    unittest.main()

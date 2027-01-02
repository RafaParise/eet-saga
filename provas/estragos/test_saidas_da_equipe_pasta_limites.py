import unittest
import tempfile
from pathlib import Path
import saidas_da_equipe as s

class TestPasta(unittest.TestCase):
    def test_pasta_processa_arquivos_d(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            (tmp_path / "teste.d").write_text(
                'IF ~~ THEN BEGIN 1\n  SAY #1 /* ~texto~ */\n  IF ~~ THEN DO ~LeaveParty()~ EXIT\nEND\n',
                encoding="utf-8"
            )
            
            resultados = list(s.pasta(tmpdir))
            
            self.assertEqual(len(resultados), 1)
            self.assertEqual(resultados[0]["arquivo"], "TESTE")
            self.assertEqual(resultados[0]["estado"], "1")

if __name__ == "__main__":
    unittest.main()

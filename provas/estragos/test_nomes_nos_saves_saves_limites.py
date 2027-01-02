import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nomes_nos_saves as m


class TestSavesMutantes(unittest.TestCase):
    def test_saves_ignora_baldur_gam_sem_save_no_pai(self):
        # Estrago 1: 'or' aceita baldur.gam mesmo quando o pai nao tem 'save'
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "jogo" / "dados"
            d.mkdir(parents=True)
            (d / "baldur.gam").write_bytes(b"x")
            self.assertEqual(m.saves([Path(tmp)]), [])

    def test_saves_ignora_pasta_save_sem_baldur_gam(self):
        # Estrago 2: '!=' aceita pasta com 'save' no pai e outro arquivo, sem baldur.gam
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "jogo" / "save" / "000000001-Prova"
            d.mkdir(parents=True)
            (d / "leitura.txt").write_bytes(b"x")
            self.assertEqual(m.saves([Path(tmp)]), [])

    def test_saves_aceita_baldur_gam_dentro_de_save(self):
        # Caso certo: baldur.gam em pasta cujo pai tem 'save'
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "jogo" / "save" / "000000001-Prova"
            d.mkdir(parents=True)
            (d / "baldur.gam").write_bytes(b"x")
            self.assertEqual(m.saves([Path(tmp)]), [d])


if __name__ == "__main__":
    unittest.main()

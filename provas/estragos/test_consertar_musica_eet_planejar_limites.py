import tempfile
import unittest
from pathlib import Path

import consertar_musica_eet as cm  # noqa: E402


def montar_estagio(base):
    """bgee/music/bf1 com bf1a1.acm; eet/music com BF3 (maiuscula, vazia)."""
    bgee = base / "bgee"
    eet = base / "eet"
    m = bgee / "music"
    (m / "bf1").mkdir(parents=True)
    (m / "bf1" / "bf1a1.acm").write_bytes(b"ACM bf1a1.acm")
    e = eet / "music"
    e.mkdir(parents=True)
    (eet / "chitin.key").write_bytes(b"KEY V1  ")
    (eet / "bgee_dir.txt").write_text(str(bgee))
    (e / "BF3").mkdir()  # maiuscula e vazia: sera renomeado para bf3
    return eet, bgee


class PlanoMutante(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.eet, self.bgee = montar_estagio(Path(self.tmp.name))

    def tearDown(self):
        self.tmp.cleanup()

    def test_bf1_copia_para_bf3_quando_bf3_esta_maiuscula_e_vazia(self):
        """bf1 do BG:EE deve gerar copias para bf3 (destino do BF3 maiusculo renomeado)."""
        renomear, copiar, conflitos = cm.planejar(self.eet, self.bgee)
        alvos = {dest for _, dest in copiar}
        self.assertIn(self.eet / "music" / "bf3" / "bf3a1.acm", alvos)
        origem = next(o for o, d in copiar if d.name == "bf3a1.acm")
        self.assertEqual(origem.read_bytes(), b"ACM bf1a1.acm")


if __name__ == "__main__":
    unittest.main()

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import trocar_montagem as m  # noqa: E402


class Troca(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        r = self.r = Path(self.d.name).resolve()
        for n, dado in (("Jogos/EET-iwd/eet", "velha"), ("Jogos/_prova-congelada", "nova")):
            (r / n).mkdir(parents=True)
            (r / n / "WeiDU.log").write_text(dado)
        (r / "perfil/save/1").mkdir(parents=True)
        (r / "projeto/ferramentas").mkdir(parents=True)
        self.responde("")
        p = mock.patch.object(m.crash_eet, "pasta_dos_saves", return_value=r / "perfil/save")
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(self.d.cleanup)

    def responde(self, faltam):
        (self.r / "projeto/ferramentas/provar_final.sh").write_text(f"echo {faltam}\n")

    def rodar(self, *x):
        r = self.r
        return m.main(["--montagem", str(r / "Jogos/_prova-congelada"), "--final", str(r / "Jogos/EET-iwd/eet"), "--placar", str(r / "q"),
                       "--copias", str(r / "copias"), "--projeto", str(r / "projeto"), *x])

    def test_simulacao_nao_muda_nada(self):
        self.assertEqual(self.rodar(), 0)
        self.assertEqual((self.r / "Jogos/EET-iwd/eet/WeiDU.log").read_text(), "velha")
        self.assertFalse((self.r / "copias").exists())

    def test_aplicar_troca_guarda_a_velha_e_os_saves(self):
        self.assertEqual(self.rodar("--aplicar"), 0)
        self.assertEqual((self.r / "Jogos/EET-iwd/eet/WeiDU.log").read_text(), "nova")
        velha, = (self.r / "Jogos/EET-iwd").glob("eet-ANTES-*")
        self.assertEqual((velha / "WeiDU.log").read_text(), "velha")
        self.assertEqual(len(list((self.r / "copias").glob("*/save/1"))), 1)

    def test_prova_faltando_recusa(self):
        self.responde("mira")
        self.assertEqual(self.rodar("--aplicar"), 2)
        self.assertEqual((self.r / "Jogos/EET-iwd/eet/WeiDU.log").read_text(), "velha")

    def test_trocador_recusou_a_montagem_volta(self):
        with mock.patch.object(m.t, "main", return_value=2):
            self.assertEqual(self.rodar("--aplicar"), 2)
        self.assertEqual((self.r / "Jogos/_prova-congelada/WeiDU.log").read_text(), "nova")


if __name__ == "__main__":
    unittest.main()

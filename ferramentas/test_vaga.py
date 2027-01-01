"""vaga.sh com memoria e partidas de mentira: quantas entram com a troca folgada, cheia e sem troca."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

VAGA = Path(__file__).resolve().parent / "vaga.sh"


class Vaga(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.t)
        (self.t / "rede").mkdir()
        shutil.copy2(shutil.which("sleep"), self.t / "uvjogofalso")

    def entra(self, partidas, troca_livre, livre=4000000, total=6000000):
        """abre `partidas` jogos falsos e diz se mais uma prova entra em 3 s"""
        (self.t / "mem").write_text(f"MemAvailable: {livre} kB\nSwapTotal: {total} kB\nSwapFree: {troca_livre} kB\n")
        jogos = [subprocess.Popen([self.t / "uvjogofalso", "30"]) for _ in range(partidas)]
        amb = {k: v for k, v in os.environ.items() if k != "EET_VAGA_DENTRO"}
        amb |= {"EET_VAGA_DIR": str(self.t / "v"), "EET_VAGA_JOGO": "uvjogofalso", "EET_VAGA_WEIDU": "uvweidufalso", "EET_VAGA_PAUSA": "0",
                "EET_VAGA_REDE": str(self.t / "rede"), "EET_VAGA_MEMINFO": str(self.t / "mem")}
        p = subprocess.Popen(["bash", VAGA, "touch", self.t / "entrou"], env=amb, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            p.wait(3)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
        finally:
            for j in jogos:
                j.kill()
                j.wait()
        return (self.t / "entrou").exists()

    def test_troca_folgada_deixa_a_terceira(self):
        self.assertTrue(self.entra(2, 2000000))

    def test_troca_cheia_segura_a_terceira(self):
        self.assertFalse(self.entra(2, 60000))

    def test_troca_cheia_deixa_a_segunda(self):
        self.assertTrue(self.entra(1, 60000))

    def test_nunca_a_quarta(self):
        self.assertFalse(self.entra(3, 2000000))

    def test_maquina_sem_troca_segue_com_tres(self):
        self.assertTrue(self.entra(2, 0, total=0))

    def test_ram_curta_segura(self):
        self.assertFalse(self.entra(0, 2000000, livre=1000000))


if __name__ == "__main__":
    unittest.main()


def test_prazo_da_fila(tmp_path):
    """com a porta ocupada, desiste no prazo pedido e diz que nao aconteceu (saida 3)"""
    import fcntl
    import os
    import subprocess
    from pathlib import Path
    with open(tmp_path / "porta", "w") as porta:
        fcntl.flock(porta, fcntl.LOCK_EX)
        amb = {k: v for k, v in os.environ.items() if k != "EET_VAGA_DENTRO"} | {"EET_VAGA_DIR": str(tmp_path), "EET_VAGA_ESPERA": "1", "EET_VAGA_PAUSA": "0", "EET_VAGA_REDE": str(tmp_path)}
        r = subprocess.run(["bash", str(Path(__file__).with_name("vaga.sh")), "true"], env=amb, capture_output=True, text=True, timeout=20)
    assert r.returncode == 3 and "sem vaga" in r.stdout

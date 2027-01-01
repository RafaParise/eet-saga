"""passada_por_cima.sh: recusa o que nao e copia de prova ou nao esta no mod, e sem --aplicar nao muda nada"""
import subprocess
from pathlib import Path

S = Path(__file__).with_name("passada_por_cima.sh")


def roda(*a):
    r = subprocess.run(["bash", S, *map(str, a)], capture_output=True, text=True, timeout=60)
    return r.returncode, r.stdout


def test_recusa_e_simula(tmp_path):
    c, fora = tmp_path / "Jogos/_prova-mentira", tmp_path / "Jogos/EET"
    for p in (c, fora):
        p.mkdir(parents=True)
        (p / "WeiDU.log").write_text("~UNIVO_EET/UNIVO_EET.TP2~ #0 #1690 // x\n")
    assert roda(fora, 2900, "--aplicar")[0] == 2
    assert roda(c, "--aplicar")[0] == 2
    assert roda(c, 9999, "--aplicar")[0] == 2
    s, t = roda(c, 2900, 2920)
    assert s == 0 and "simulacao" in t and [p.name for p in c.iterdir()] == ["WeiDU.log"]

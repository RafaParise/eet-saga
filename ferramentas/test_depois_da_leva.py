"""depois_da_leva.sh: espera o WeiDU da propria copia, e nao o de outra (30/12/2026)"""
import os
import shutil
import subprocess
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def rodar(tmp_path, onde):
    casa = tmp_path / "Jogos"
    for n in ("_prova-minha", "_prova-outra"):
        (casa / n).mkdir(parents=True)
    falso = tmp_path / "weidu"
    shutil.copy(shutil.which("sleep"), falso)
    w = subprocess.Popen([falso, "60"], cwd=casa / onde)
    try:
        time.sleep(.3)
        return subprocess.run(["bash", AQUI / "depois_da_leva.sh", casa / "_prova-minha"], env={**os.environ, "ESPERAS": "1", "SO_A_ESPERA": "1", "Q": str(tmp_path / "q")}, capture_output=True, text=True)
    finally:
        w.kill()
        w.wait()


def test_o_de_outra_copia_nao_segura(tmp_path):
    assert rodar(tmp_path, "_prova-outra").returncode == 0


def test_o_da_propria_copia_segura(tmp_path):
    r = rodar(tmp_path, "_prova-minha")
    assert r.returncode == 1 and "nesta copia" in r.stdout

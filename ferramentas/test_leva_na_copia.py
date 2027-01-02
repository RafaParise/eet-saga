"""leva_na_copia.sh: as recusas e a simulacao, sem WeiDU"""
import os
import subprocess
from pathlib import Path

S = Path(__file__).with_name("leva_na_copia.sh")


def roda(t, *arg):
    v = t / "vozes"
    v.mkdir(exist_ok=True)
    (v / "vozes_desperados.tp2").write_text("")
    r = subprocess.run(["bash", str(S), *map(str, arg)], env=dict(os.environ, LEVA_VOZES=str(v), LEVA_MARCA=str(t / "marca")), capture_output=True, text=True, timeout=30)
    return r.returncode, r.stdout


def test_recusas_e_simulacao(tmp_path):
    c = tmp_path / "Jogos/_prova-x"
    (c / "univo_eet").mkdir(parents=True)
    (c / "WeiDU.log").write_text("")
    s, t = roda(tmp_path, c)
    assert s == 0 and "vozes: a instalar" in t and "0 arquivos" in t and "saida 0: simulacao" in t
    (c / "WeiDU.log").write_text("~VOZES_DESPERADOS/VOZES_DESPERADOS.TP2~ #1 #0 // x\n")
    assert "vozes: ja tem" in roda(tmp_path, c)[1]
    c.with_name("_prova-x-antes").mkdir()
    assert roda(tmp_path, c, "--aplicar")[0] == 2
    jogo = tmp_path / "Jogos/EET"
    jogo.mkdir()
    (jogo / "WeiDU.log").write_text("")
    assert roda(tmp_path, jogo, "--aplicar")[0] == 2 and not (tmp_path / "marca").exists()

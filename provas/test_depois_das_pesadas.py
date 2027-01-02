import os
import subprocess
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def roda(t, aviso, espera="0"):
    (t / "aviso.txt").write_text(aviso)
    (t / "falso.py").write_text("import sys; print('RODOU', *sys.argv[1:])")
    return subprocess.run(["bash", str(AQUI / "depois_das_pesadas.sh"), str(t / "_prova-x")], capture_output=True, text=True, timeout=20,
                          env={**os.environ, "AVISO": str(t / "aviso.txt"), "ESPERA_MAX": espera, "PASSO": "0.1", "RODA": str(t / "falso.py")})


def test_so_roda_com_o_fim_de_verdade_e_com_a_copia(tmp_path):
    r = roda(tmp_path, "23:40:35 espera FIM leva em /x\n23:41 espera FIM pesadas em /y\n")
    assert r.returncode == 2 and "RODOU" not in r.stdout
    r = roda(tmp_path, "04:10:00 FIM pesadas: saida 0\n")
    assert r.returncode == 2 and "nao existe" in r.stdout
    (tmp_path / "_prova-x/override").mkdir(parents=True)
    for linha in ("04:10:00 FIM pesadas: saida 0\n", "FIM pesadas\n"):
        r = roda(tmp_path, linha)
        assert r.returncode == 0 and "RODOU rodar" in r.stdout


def test_fim_com_erro_nao_solta_a_fila_e_o_que_vem_depois_solta(tmp_path):
    (tmp_path / "_prova-x/override").mkdir(parents=True)
    r = roda(tmp_path, "11:42:00 FIM pesadas saida 1\n")
    assert r.returncode == 2 and "RODOU" not in r.stdout and "nao parto com: 11:42:00 FIM pesadas saida 1" in r.stdout
    r = roda(tmp_path, "11:42:00 FIM pesadas saida 1\n12:30:00 FIM pesadas saida 0\n")
    assert r.returncode == 0 and "RODOU rodar" in r.stdout

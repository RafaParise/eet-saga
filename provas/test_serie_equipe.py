import subprocess
from pathlib import Path

S = Path(__file__).with_name("serie_equipe.sh")


def roda(tmp, *a):
    return subprocess.run(["bash", S, *a], env={"PATH": "/usr/bin:/bin", "HOME": str(tmp), "SERIE_DIR": str(tmp)}, capture_output=True, text=True)


def luta(tmp, pasta, fim):
    (tmp / pasta).mkdir(parents=True)
    (tmp / pasta / "jogo.log").write_text(f"x\nUVREF {fim}\n")


def test_sem_troca_nao_conta_as_classes_e_luta_pronta_nao_se_repete(tmp_path):
    for k, fim in enumerate(("VENCEU em 9 s", "VENCEU em 8 s", "DERROTA: o protagonista morreu")):
        luta(tmp_path, f"equipe/gemeos-forte-monk-{k}", fim)
        luta(tmp_path, f"junta-gole/kieran-forte-{k}", "VENCEU em 9 s")
    x = roda(tmp_path, "--placar").stdout
    assert "gemeos MONK: venceu 2, perdeu 1, tempo 0" in x and "gemeos sem: venceu 0, perdeu 0, tempo 0" in x and "kieran sem: venceu 3" in x
    y = roda(tmp_path).stdout
    assert len(y.splitlines()) == 10 and "gemeos MONK" not in y and "kieran sem" not in y and "gemeos sem" in y


def test_opcao_errada_nao_joga(tmp_path):
    assert roda(tmp_path, "--ajuda").returncode == 2 and not (tmp_path / "equipe.txt").exists()

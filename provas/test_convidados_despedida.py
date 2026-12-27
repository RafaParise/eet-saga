"""convidados_despedida.patch e convidado_se_despede.tph: o patch entra limpo na fonte da EET e compila sem aviso; o roteiro compila, com um caso so que fala"""
import shutil
import subprocess
from pathlib import Path

import pytest
import roteiro_consertado as r

AQUI, EET, JOGO = Path(__file__).parent, Path.home() / "Projetos/Enhanced Edition Trilogy (EET)", Path.home() / "Jogos/_teste-limpo"


@pytest.mark.skipif(not (EET / "ferramentas/convidados").is_dir() or not shutil.which("gcc"), reason="precisa da fonte e do gcc")
def test_entra_e_compila(tmp_path):
    d = tmp_path / "ferramentas/convidados"
    d.mkdir(parents=True)
    shutil.copy(EET / "ferramentas/convidados/convidados.c", d)
    if "pela_tela" not in (d / "convidados.c").read_text(encoding="utf-8"):  # ainda nao entrou la
        subprocess.run(["git", "apply", "-p1", AQUI / "convidados_despedida.patch"], cwd=tmp_path, check=True, capture_output=True)
        assert "pela_tela" in (d / "convidados.c").read_text(encoding="utf-8")
    subprocess.run(["gcc", "-O2", "-fPIC", "-shared", "-Wall", "-Wextra", "-Werror", "-o", tmp_path / "c.so", d / "convidados.c"], check=True, capture_output=True)


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_o_roteiro():
    t = r.consertar(JOGO, AQUI / "convidado_se_despede.tph", ["uvdespe"], vezes=2)["uvdespe"][1]
    blocos = t.split("\nEND")
    fala = [b for b in blocos if "Dialog(Player1)" in b]
    assert t.count("IF\n") == 3 and len(fala) == 1 and "!ActuallyInCombat()" in fala[0] and "!AreaType(IWDAREA)" in fala[0]
    assert t.count('ChangeAIScript("",DEFAULT)') == 3

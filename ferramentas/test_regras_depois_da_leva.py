"""regras_depois_da_leva.sh: quando espera e quando desiste, sem jogo (01/01/2027). A copia nao existe de proposito: passou da espera = saida 4 no cp"""
import subprocess
from pathlib import Path

import pytest

SH = Path(__file__).with_name("regras_depois_da_leva.sh")


def rodar(tmp_path, texto, prazo=1.5):
    t = tmp_path / "tudo.txt"
    t.write_text(texto)
    try:
        return subprocess.run(["bash", str(SH), str(t), str(tmp_path / "_prova-a"), str(tmp_path / "_prova-b")], capture_output=True, text=True, timeout=prazo).returncode
    except subprocess.TimeoutExpired:
        return "espera"


@pytest.mark.parametrize("texto, quer", [
    ("10:41:05 refaz o 985 em diante\n", "espera"),
    ("10:41:05 refaz-985 saida 0\n", "espera"),
    ("12:00:00 FIM saida 0\n12:00:01 montagem saida 0\n", "espera"),  # falta a ultima leitura do largar.sh
    ("12:00:00 FIM saida 0\n", "espera"),
    ("12:00:00 FIM saida 0\n12:00:01 montagem saida 0\nFIM saida 0\n", 4),
    ("FIM saida 1\n", 3),
    ("12:00:00 PAROU em 03-univo_aparencia-0\n", 3),
    ("12:00:01 montagem saida 1\n", 3),
    ("ACABOU 12:00\n", 4),
    ("leva parou em 2700\nACABOU 12:00\n", 3),
])
def test_espera(tmp_path, texto, quer):
    assert rodar(tmp_path, texto) == quer

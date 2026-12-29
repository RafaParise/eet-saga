"""o que o apos_leva.sh faz com cada recado, sem --aplicar (nada roda)"""
import os
import subprocess
from pathlib import Path

import pytest

AQUI = Path(__file__).parent
EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)"


def roda(tmp_path, *recados):
    for n, de, para, corpo in recados:
        (tmp_path / f"{n:04}.md").write_text(f"de: {de}\npara: {para}\nquando: hoje\n---\n{corpo}\n", encoding="utf-8")
    r = subprocess.run(["bash", str(AQUI / "apos_leva.sh"), "10"], env={**os.environ, "RECADOS": str(tmp_path)}, capture_output=True, text=True)
    return r.returncode, r.stdout


def test_sem_aviso_nao_roda(tmp_path):
    velho = (10, "eet", "univo-core", "LEVA 9 FECHADA, hash 45a29d0")
    rodando = (11, "eet", "univo-core", "LEVA 10b RODANDO na 45a29d0. NAO usar ate eu mandar LEVA FECHADA.")
    outro = (12, "eet", "parise-linux", "LEVA 10b FECHADA: 45a29d0")
    imitador = (13, "parise-linux", "univo-core", "LEVA 10b FECHADA: 45a29d0")
    assert roda(tmp_path, velho, rodando, outro, imitador)[0] == 3


@pytest.mark.parametrize("corpo", ["LEVA 10b ainda não FECHADA, fonte 45a29d0", "LEVA 10b NAO FECHADA: 45a29d0"])
def test_nao_fechada_nao_roda(tmp_path, corpo):
    assert roda(tmp_path, (11, "eet", "univo-core", corpo))[0] == 3


@pytest.mark.parametrize("inicio", ["LEVA 10c FECHADA", "LEVA 10b FECHADA, não mexam nela"])
def test_nome_novo_ou_nao_depois_vale(tmp_path, inicio):
    assert roda(tmp_path, (11, "eet", "univo-core", f"{inicio}: 0000000"))[0] == 2  # leu como aviso e so parou no hash


@pytest.mark.parametrize("corpo", ["LEVA 10b FECHADA, sem hash", "LEVA 10b FECHADA: 45a29d0, com c712b8b dentro", "LEVA 10b FECHADA: 0000000"])
def test_hash_duvidoso_para(tmp_path, corpo):
    assert roda(tmp_path, (11, "eet", "univo-core", corpo))[0] == 2


@pytest.mark.skipif(not EET.is_dir(), reason="sem o projeto EET")
def test_hash_bom_so_diz_o_que_faria(tmp_path):
    h = subprocess.run(["git", "-C", str(EET), "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    s, dito = roda(tmp_path, (11, "eet", "univo-core", f"LEVA 10b FECHADA: {h}\n\n**univo-core, 29/12/2026 20:00:** lido, abc1234"))
    assert s == 0 and h in dito and "simulacao" in dito

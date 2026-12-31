"""o WeiDU de verdade, sem jogo (--nogame), tira so os blocos marcados do roteiro compilado"""
import shutil
import subprocess
from pathlib import Path

import pytest

LIB = Path(__file__).resolve().parent.parent / "mods/univo_aparencia/sem_blocos.tph"


def bloco(nome, fim):
    return fim.join(["CR", "CO", "TR", f'16399 1 0 0 0 "" "" OB', "TR", "CO", "RS", "RE", "100AC", f'160OB0 0 0"{nome}" "" AC', "RE", "RS", "CR", ""])


@pytest.mark.skipif(not shutil.which("weidu"), reason="sem weidu")
@pytest.mark.parametrize("fim", ["\n", "\r\n"])
def test_so_os_marcados_saem(tmp_path, fim):
    nomes = ["UVRSOL", "OUTRO1", "UVOGM2", "UVOGM5", "UVOGM9", "OUTRO2", "UVRSOL"]
    (tmp_path / "a.bcs").write_bytes(("SC" + fim + "".join(bloco(n, fim) for n in nomes) + "SC" + fim).encode())
    shutil.copy(LIB, tmp_path)
    (tmp_path / "t.tp2").write_text("BACKUP ~b~\nAUTHOR ~x~\nBEGIN ~x~\nINCLUDE ~sem_blocos.tph~\nCOPY ~a.bcs~ ~c.bcs~\n  LPF uv_sem_blocos STR_VAR marca = ~UVRSOL\\|UVOGM[2-5]\\|UVRPN[0-9]\\|UVRPORC~ END\n")
    r = subprocess.run(["weidu", "t.tp2", "--nogame", "--no-exit-pause", "--noautoupdate", "--force-install", "0", "--language", "0"], cwd=tmp_path, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
    assert (tmp_path / "c.bcs").is_file(), r.stdout[-800:]
    assert (tmp_path / "c.bcs").read_bytes().decode() == "SC" + fim + "".join(bloco(n, fim) for n in ("OUTRO1", "UVOGM9", "OUTRO2")) + "SC" + fim

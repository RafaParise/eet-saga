"""P169: o 1920 no WeiDU de verdade, num rascunho so com os dois roteiros: a mina inundada vira o capitulo 5, com o que o ENDCH4 faz, e o resto do BG1800 fica igual"""
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from lojas_itens import Leitor

COPIA, MOD = Path.home() / "Jogos/_prova-pccand", Path(__file__).resolve().parent.parent / "mods/univo_eet"


def weidu(pasta, *mais):
    return subprocess.run(["weidu", *mais, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate"], cwd=pasta, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100).stdout


def blocos(pasta, nome):
    weidu(pasta, f"override/{nome}.bcs", "--out", ".")
    t = next(p for p in pasta.iterdir() if p.name.lower() == f"{nome}.baf").read_text(encoding="utf-8")
    return [[x.split("//")[0].strip() for x in b.strip().splitlines()] for b in re.split(r"(?m)^END\s*$", t) if b.strip()]


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_mina_inundada_vira_o_capitulo(tmp_path):
    for d in ("override", "lang/en_US", "lang/pt_BR", "univo_eet/lib"):
        (tmp_path / d).mkdir(parents=True)
    (tmp_path / "data").symlink_to((COPIA / "data").resolve())
    shutil.copy(COPIA / "chitin.key", tmp_path)
    for i in ("en_US", "pt_BR"):
        os.symlink((COPIA / f"lang/{i}/dialog.tlk").resolve(), tmp_path / "lang" / i / "dialog.tlk")
    for q in (COPIA / "override").iterdir():
        if q.suffix.lower() == ".ids":
            shutil.copy(q, tmp_path / "override" / q.name.lower())
    jogo = Leitor(COPIA)
    for n in ("bg1800", "endch4"):
        (tmp_path / f"override/{n}.bcs").write_bytes(jogo.ler(n, "bcs"))
    shutil.copy(MOD / "lib/mina_inundada.tph", tmp_path / "univo_eet/lib")
    (tmp_path / "univo_eet/univo_eet.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~univo~\nBEGIN ~x~\nINCLUDE ~univo_eet/lib/mina_inundada.tph~\n", encoding="utf-8")
    (tmp_path / "WeiDU.log").touch()
    antes, fim = blocos(tmp_path, "bg1800"), blocos(tmp_path, "endch4")
    r = weidu(tmp_path, "univo_eet/univo_eet.tp2", "--language", "0", "--skip-at-view", "--force-install", "0")
    assert "SUCCESSFULLY INSTALLED" in r and "WARN" not in r, r[-900:]
    depois = blocos(tmp_path, "bg1800")
    k = len(depois) - len(antes)
    assert depois[k:] == antes and blocos(tmp_path, "endch4") == fim
    novo = [b for b in depois[:k] if 'IncrementChapter("Chptxt5")' in b]
    velho = next(b for b in fim if 'IncrementChapter("Chptxt5")' in b)
    assert len(novo) == 1 and novo[0][novo[0].index("THEN"):] == velho[velho.index("THEN"):]
    assert novo[0][:novo[0].index("THEN")] == ["IF", "True()", 'GlobalGT("FLOODED","GLOBAL",0)', 'Global("Chapter","GLOBAL",4)']
    assert k == 1  # o SmallWait do ENDCH4 nao pode vir junto: seguraria o resto do roteiro

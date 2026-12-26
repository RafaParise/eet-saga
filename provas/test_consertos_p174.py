"""instala o consertos_p174.tph duas vezes num jogo minimo de rascunho (BIFs so de leitura) e le os roteiros que sairam"""
import shutil
import subprocess
from pathlib import Path

import pytest

JOGO = Path.home() / "Jogos/_prova-boo"
TROCAS = {"zombiew": ("cd_dead_do_once", 2), "yago": ("STATE_CHARMED", 1), "bandic": ("STATE_CHARMED", 1), "shoutdlg": ("STATE_CHARMED", 1), "gdchange": ("STATE_REALLY_DEAD", 1),
          "ldchange": ("STATE_REALLY_DEAD", 1), "c6behold": ("UnseeingEye", 4), "bd5300": ('DisplayStringHead("bdhalata"', 1)}


@pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not shutil.which("weidu"), reason="precisa do jogo e do WeiDU")
def test_entra_uma_vez_em_cada_roteiro(tmp_path):
    (tmp_path / "override").mkdir()
    (tmp_path / "lang/en_US").mkdir(parents=True)
    shutil.copy(JOGO / "chitin.key", tmp_path)
    shutil.copy(JOGO / "lang/en_US/dialog.tlk", tmp_path / "lang/en_US")
    (tmp_path / "data").symlink_to(JOGO / "data")
    for p in (JOGO / "override").iterdir():
        if p.suffix.lower() == ".ids" or p.name.lower() in ("c6behold.bcs", "bd5300.bcs"):
            shutil.copy(p, tmp_path / "override")
    w = ["weidu", "--game", ".", "--use-lang", "en_US", "--no-exit-pause", "--noautoupdate", "--skip-at-view"]
    roda = lambda *a: subprocess.run([*w, *a], cwd=tmp_path, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
    for mod in ("um", "dois"):
        (tmp_path / mod).mkdir()
        shutil.copy(Path(__file__).with_name("consertos_p174.tph"), tmp_path / mod)
        (tmp_path / mod / f"{mod}.tp2").write_text(f"BACKUP ~{mod}/backup~\nAUTHOR ~univo~\nBEGIN ~{mod}~\nINCLUDE ~{mod}/consertos_p174.tph~\n")
        r = roda(f"{mod}/{mod}.tp2", "--force-install", "0")
        assert "SUCCESSFULLY INSTALLED" in r.stdout and "P174:" not in r.stdout, r.stdout[-1500:]
    (tmp_path / "out").mkdir()
    roda("--out", "out", *[f"{n}.bcs" for n in TROCAS])
    assert {n: (tmp_path / "out" / f"{n}.baf").read_text().count(t) for n, (t, _) in TROCAS.items()} == {n: q for n, (_, q) in TROCAS.items()}

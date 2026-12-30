#!/usr/bin/env python3
"""Os 43 desenhos de conjurar com 62 ciclos ganham os dois que faltam, com o WeiDU de verdade: depois disso cada ciclo usa os mesmos quadros que o do irmao inteiro. Rodar de novo nao muda nada."""
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guardadas as g  # noqa: E402

COPIA = Path.home() / "Jogos/_prova-congelada"
MOD = Path(__file__).resolve().parents[1] / "mods/univo_eet"
ALVO = re.compile(r"(WP[LMST]..|CMNK1|MSKL1)CA$")


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_componente(tmp_path):
    t, f = tmp_path, g.Fonte(COPIA)
    for d in ("override", "lang/pt_BR", "m/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes())
    struct.pack_into("<II", k, 8, 0, 0)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    ref, antes = f.le("WPLH0CA")[1], {}
    for n in filter(ALVO.match, f.nomes):
        x = f.le(n)
        antes[n] = x
        (t / f"override/{n.lower()}.bam").write_bytes(f.j.pega(n, g.BAM))
    curtos = [n for n, x in antes.items() if len(x[1]) == 62]
    assert len(ref) == 64 and len(curtos) in (0, 43)
    if not curtos:
        pytest.skip("esta copia ja tem o conserto")
    shutil.copy(MOD / "lib/gesto_deslocado.tph", t / "m/lib")
    inc = "INCLUDE ~m/lib/gesto_deslocado.tph~\n"
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    vistos = []
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "m/m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-1500:]
        vistos.append({p.stem.upper(): p.read_bytes() for p in (t / "override").glob("*.bam")})
    assert vistos[0] == vistos[1]
    for n, (qs, cic) in ((n, x[:2]) for n, x in antes.items()):
        q2, c2 = g.le_quadros(vistos[0][n])[:2]
        assert len(q2) == len(qs) and all(a[1:] == b[1:] and np.array_equal(a[0], b[0]) for a, b in zip(qs, q2)), n  # nenhum quadro mudou
        if n in curtos:
            assert c2 == ref, n
            assert c2[:55] + c2[56:57] + c2[58:] == cic, n  # so entraram dois ciclos
        else:
            assert c2 == cic, n

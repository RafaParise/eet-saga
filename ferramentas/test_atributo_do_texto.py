#!/usr/bin/env python3
"""test_atributo_do_texto.py - o componente 2020 com o WeiDU de verdade: so o byte da Forca muda, so nos tres, e rodar de novo nao muda nada"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import atributo_do_texto as a  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from test_gerar_arremesso import COPIA  # noqa: E402

MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"
CERTO = {"ohfullp": 15, "uvj123": 15, "t-hamm03": 9}


def test_le_o_texto():
    assert a.pedidos("x\nRequer:\n 15 Força\n\nPeso: 70") == [("Força", 15)]
    assert a.pedidos("Requer: Força 6\nNão Utilizável Por:\n Mago") == [("Força", 6)]
    assert a.pedidos("Bônus: 3 Força") == []


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_componente(tmp_path):
    t = tmp_path
    for d in ("override", "lang/pt_BR", "lang/en_US", "m/lib"):
        (t / d).mkdir(parents=True)
    (t / "data").symlink_to((COPIA / "data").resolve())
    shutil.copy(COPIA / "chitin.key", t)
    for g in ("pt_BR", "en_US"):
        shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / f"lang/{g}/dialog.tlk")
    l = Leitor(COPIA)
    antes = {}
    for n in (*CERTO, "plat04"):
        b = bytearray(l.ler(n, "itm"))
        if n in CERTO:
            b[0x26] = {15: 14, 9: 4}[CERTO[n]]  # como no jogo sem o componente, mesmo que a COPIA ja o tenha
        antes[n] = bytes(b)
        (t / f"override/{n}.itm").write_bytes(b)
    shutil.copy(MOD / "lib/atributo_do_texto.tph", t / "m/lib")
    inc = "INCLUDE ~m/lib/atributo_do_texto.tph~\n"
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "m/m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-1200:]
        for n, b in antes.items():
            f = next(p for p in (t / "override").iterdir() if p.name.lower() == f"{n}.itm").read_bytes()
            assert [i for i in range(len(b)) if f[i] != b[i]] == ([0x26] if n in CERTO else []) and len(f) == len(b)
            assert n not in CERTO or f[0x26] == CERTO[n]


def test_na_ordem_da_montagem():
    o = re.search(r'ORDEM="([^"]+)"', (MOD.parent.parent / "ferramentas/instalar_na_prova.sh").read_text(encoding="utf-8"))[1].split()
    assert o.index("1970") < o.index("2020") < o.index("1690")


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))

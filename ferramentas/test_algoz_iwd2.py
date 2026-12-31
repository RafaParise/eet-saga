"""2630 com WeiDU de verdade num jogo de mentira: o +2 vai para o dono, so os itens certos mudam, e instalar de novo da no mesmo."""
import os
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import algoz_iwd2 as f
from lojas_itens import Leitor

COPIA = Path(os.environ.get("EET_COPIA", Path.home() / "Jogos/_prova-congelada"))  # EET_COPIA: outra copia, enquanto a leva monta
LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"
MEXE = ("zzl6ma", "zzg6ct", "zzz6bs", "zzj6bs", "zzj6us", "zzh6dh", "z0dagg93")
FICA = ("z0mace94", "z0dagg94", "zzr6wb")


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_instala_duas_vezes_e_so_mexe_no_que_deve(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    for n in (*MEXE, *FICA):
        (t / f"override/{n}.itm").write_bytes(l.ler(n, "itm"))
    (t / "override/effuhc1.spl").write_bytes(l.ler("effuhc1", "spl"))
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    ja = "#2630 " in (COPIA / "WeiDU.log").read_text(encoding="utf-8", errors="replace")
    ruins = {x.split(":")[0] for x in f.faltas(Leitor(t))}
    assert ja or set(MEXE) <= ruins and not ruins & set(FICA)
    shutil.copy(LIB / "algoz_iwd2.tph", t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/algoz_iwd2.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    voltas = []
    for k in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", k, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2500:]
        voltas.append({p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()})
    assert voltas[0] == voltas[1]
    assert list(f.faltas(Leitor(t))) == []
    assert ja or {n for n, d in antes.items() if voltas[0][n] != d} == {f"{n}.itm" for n in MEXE}

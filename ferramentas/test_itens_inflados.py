"""2610 com WeiDU de verdade num jogo de mentira: numero e texto novos em toda copia, o vizinho nao muda e instalar de novo da no mesmo."""
import os
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import itens_inflados as f
from equilibrio_de_itens import nome
from lojas_itens import Leitor

COPIA = Path(os.environ.get("EET_COPIA", Path.home() / "Jogos/_prova-congelada"))  # EET_COPIA: outra copia, enquanto a leva monta
LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"


def test_texto_do_escudo_torre_muda_as_tres_linhas_e_deixa_o_fogo():
    assert f.QUER["ushld3b"][1].count("+5%") == 3 and f.QUER["ushld3b"][1].endswith("Fogo: +15%")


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
    alvo = {nome(l.ler(b, "itm")) for b in f.QUER}
    mexe = [n for n in l.nomes("itm") if len(d := l.ler(n, "itm") or b"") > 0x71 and nome(d) in alvo]
    assert len(mexe) >= 8  # o original e as copias que as lojas vendem
    for n in (*mexe, "leat25"):
        (t / f"override/{n}.itm").write_bytes(l.ler(n, "itm"))
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    faltavam = {x.split(":")[0].lower() for x in f.faltas(Leitor(t))}  # numa copia com o 2610 de antes, so a armadura
    assert {"c#stsrva", "ushld3b", "argent", "secret05"} <= faltavam
    shutil.copy(LIB / "itens_inflados.tph", t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/itens_inflados.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    voltas = []
    for k in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", k, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2500:]
        voltas.append({p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()} | {"tlk": (t / "lang/pt_BR/dialog.tlk").read_bytes()})
    assert voltas[0] == voltas[1]
    assert list(f.faltas(Leitor(t))) == []
    assert {n.lower()[:-4] for n, d in antes.items() if voltas[0][n.lower()] != d} == faltavam

#!/usr/bin/env python3
"""2520 (P306) com o WeiDU de verdade num jogo pequeno: as conversas mudam como o plano manda, a grafia do texto 200358 e consertada, e o conferidor reprova antes e aprova depois."""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import registro_primeiro as r
from lojas_itens import Leitor

COPIA = Path.home() / "Jogos/_prova-congelada"
MOD = Path(__file__).resolve().parents[1] / "mods/univo_eet"


@pytest.mark.skipif(not (COPIA / "chitin.key").exists() or not r.ENTREGAS.exists(), reason="precisa do jogo")
def test_componente(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    if any(r.MARCA.search(l.ler(n, "dlg")) for n in l.nomes("dlg")):
        pytest.skip("esta copia ja tem o 2520")
    texto, plano, _ = r.g.montar(COPIA)
    assert len(plano) >= 20
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "univo_eet/registro"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    for n in ("trigger", "action", "object", "ea", "general", "race", "class", "specific", "gender", "align"):
        if b := l.ler(n, "ids"):
            (t / f"override/{n}.ids").write_bytes(b)
    for n in plano:
        (t / f"override/{n}.dlg").write_bytes(l.ler(n, "dlg"))
    for c in l.nomes("cre"):  # so quem usa uma dessas conversas
        d = l.ler(c, "cre")
        if d[:8] == b"CRE V1.0" and d[0x2CC:0x2D4].split(b"\0")[0].decode("latin1").lower() in plano:
            (t / f"override/{c}.cre").write_bytes(d)
    antes, _ = r.conferir(t, t / "nada")
    assert any("ainda sorteada" in x for x in antes) and "texto 200358: a viajem" in antes
    (t / "univo_eet/registro/registro_primeiro.d").write_text(texto, encoding="utf-8")
    shutil.copy(MOD / "lib/registro_primeiro.tph", t / "univo_eet/lib")
    (t / "univo_eet/univo_eet.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~ DESIGNATED 2520\nINCLUDE ~univo_eet/lib/registro_primeiro.tph~\n")
    (t / "WeiDU.log").touch()
    s = subprocess.run(["weidu", "univo_eet/univo_eet.tp2", "--force-install", "2520", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                       cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=200)
    assert s.returncode == 0 and "ERROR" not in s.stdout and "WARNING" not in s.stdout, s.stdout[-1500:]
    assert r.conferir(t) == ([], len(plano))
    assert Leitor(t).txt(200358) == l.txt(200358).replace("viajem", "viagem") != l.txt(200358)

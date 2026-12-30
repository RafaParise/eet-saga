#!/usr/bin/env python3
"""2510 (P320, P341) com o WeiDU de verdade: o pergaminho novo e o original sem trava e sem a copia no grimorio; entra em toda loja que vende o de Pedra para Carne, uma vez so, e em nenhuma outra."""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import so_uma_classe
from lojas_itens import Leitor, ler_sto, res

COPIA = Path.home() / "Jogos/_prova-congelada"
MOD = Path(__file__).resolve().parents[1] / "mods/univo_eet"


def sem(d, item):
    """a loja sem aquele item a venda"""
    o, n = struct.unpack_from("<II", d, 0x34)
    k = next((k for k in range(n) if d[o + 28 * k:o + 28 * k + 8].split(b"\0")[0].lower() == item), None)
    if k is None:
        return d
    b = bytearray(d[:o + 28 * k] + d[o + 28 * k + 28:])
    struct.pack_into("<I", b, 0x38, n - 1)
    for c in (0x2C, 0x4C, 0x70):  # o que comeca depois da lista de vendas anda 28 para tras
        v, = struct.unpack_from("<I", b, c)
        if v > o + 28 * k:
            struct.pack_into("<I", b, c, v - 28)
    return bytes(b)


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_componente(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    velho = l.ler("scrl9z", "itm")
    for n, e in (("scrl9z", "itm"), ("scrlpet", "itm"), ("spwi917", "spl")):
        (t / f"override/{n}.{e}").write_bytes(l.ler(n, e))
    (t / "override/uvusar.txt").write_text("SCRL9Y UVUS0517 2\nSCRL9Z UVUS0518 2\nWAND01 UVUS0600 1\n")
    lojas = {s: l.ler(s, "sto") for s in l.nomes("sto")}
    lojas = {s: d if d[:8] != b"STORV1.0" else sem(d, b"uvliber") for s, d in lojas.items()}  # a copia que ja tem o 2510 volta ao que era
    for s, d in lojas.items():
        (t / f"override/{s}.sto").write_bytes(d)
    vende = {s: [a.lower() for a, *_ in ler_sto(d)[2]] for s, d in lojas.items()}
    alvo = {s for s, v in vende.items() if "scrlpet" in v}
    assert len(alvo) >= 30
    shutil.copy(MOD / "lib/liberdade_para_todos.tph", t / "univo_eet/lib")
    shutil.copy(MOD / "tra/pt_br/setup.tra", t / "univo_eet/setup.tra")
    inc = "INCLUDE ~univo_eet/lib/liberdade_para_todos.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nLANGUAGE ~p~ ~p~ ~univo_eet/setup.tra~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    vistos = []
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--language", "0", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=200)
        assert r.returncode == 0 and "ERROR" not in r.stdout and "WARNING" not in r.stdout, r.stdout[-1500:]
        vistos.append({p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()})
    assert vistos[0] == vistos[1]
    assert vistos[0]["uvusar.txt"].decode().split("\n") == ["SCRL9Y UVUS0517 2", "SCRL9Z UVUS0518 2", "UVLIBER UVUS0518 2", "WAND01 UVUS0600 1", ""]
    g, n = Leitor(t), vistos[0]["uvliber.itm"]
    assert vistos[0]["scrl9z.itm"] == velho and len(n) == len(velho) - 104
    a, q, f = struct.unpack_from("<IHI", n, 0x64)
    assert q == 1 and f == a + 56 and len(n) == f + 48
    assert n[a:a + 56] == velho[a:a + 56] and n[f:f + 48] == velho[a + 112:a + 160]
    assert struct.unpack_from("<HB", n, f)[0] == 146 and res(n[f + 0x14:f + 0x1C]) == "spwi917"
    assert not any(n[0x1E:0x22] + n[0x24:0x32]) and n[0x22:0x24] == velho[0x22:0x24] and n[0x34:0x38] == velho[0x34:0x38]
    assert g.txt(struct.unpack_from("<i", n, 0xC)[0]) == "Pergaminho de Liberdade" and "Aprisionamento" in g.txt(struct.unpack_from("<i", n, 0x54)[0])
    for s, d in lojas.items():
        agora = [x.lower() for x, *_ in ler_sto(vistos[0][f"{s}.sto"])[2]]
        assert [x for x in agora if x != "uvliber"] == vende[s] and agora.count("uvliber") == (s in alvo), s
        if s not in alvo:
            assert vistos[0][f"{s}.sto"] == d, s
    assert any(nome == "Pergaminho de Liberdade" and todos for nome, todos in so_uma_classe.Conta(t).itens()["libertar quem foi aprisionado"])

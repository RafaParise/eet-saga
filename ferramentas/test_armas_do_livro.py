#!/usr/bin/env python3
"""test_armas_do_livro.py - o componente 2070 com o WeiDU de verdade: numero e texto do livro, nada fora do lugar, e rodar de novo nao muda nada"""
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import armas_do_livro as a  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from test_gerar_arremesso import COPIA  # noqa: E402

MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"
TOCA = ["sper01", "sper02", "slayer", "sper04", "bdhamm03", "ax1h04", "dagg05", "dart01"]
FICA = ["sw1h04", "bow01", "arow01", "bull01", "halb01", "bdsemahl", "z1spernp", "staf01", "hamm01"]


def item(cat, modo, lados=6, bonus=0, tipo=1, acerto=0, prof=98):
    d = bytearray(0x72 + 0x38)
    d[:4], d[0x18], d[0x31] = b"ITM ", 6, prof
    struct.pack_into("<H", d, 0x1C, cat)
    struct.pack_into("<IH", d, 0x64, 0x72, 1)
    d[0x72], d[0x72 + 0x16], d[0x72 + 0x18] = modo, lados, 1
    struct.pack_into("<h", d, 0x72 + 0x14, acerto)
    struct.pack_into("<hH", d, 0x72 + 0x1A, bonus, tipo)
    return bytes(d)


def test_julgar():
    assert a.julgar(item(29, 1)) and a.julgar(item(29, 1, 8, 2, acerto=2)) and a.julgar(item(21, 2, tipo=4)) and a.julgar(item(25, 2, tipo=4))
    assert not a.julgar(item(29, 1, 8, 1)) and not a.julgar(item(29, 1, 8, 3, acerto=2)) and not a.julgar(item(25, 2, tipo=3)) and not a.julgar(item(5, 2, tipo=4))
    assert a.julgar(item(25, 2, tipo=3), "Tipo de Dano (arremessado): Projétil") and a.julgar(item(29, 1, 8, 1), "Dano: 1d6 (perfuração)")
    assert not a.julgar(item(29, 1, 8, 1), "Dano: 1d8+1 (perfuração)")


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_componente(tmp_path):
    t = tmp_path
    for d in ("override", "lang/pt_BR", "m/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes())  # sem recurso nenhum: so os itens postos no override, e em segundos
    struct.pack_into("<II", k, 8, 0, 0)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")  # sem a en_US o WeiDU nao reconhece uma EE, e sem mod traduzido grava o texto novo nela
    l, antes = Leitor(COPIA), {}
    for n in TOCA + FICA:
        antes[n] = l.ler(n, "itm")
        assert antes[n], n
        (t / f"override/{n}.itm").write_bytes(antes[n])
    shutil.copy(MOD / "lib/armas_do_livro.tph", t / "m/lib")
    inc = "INCLUDE ~m/lib/armas_do_livro.tph~\n"
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    vistos = []
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "m/m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-1500:]
        vistos.append({p.name.lower()[:-4]: p.read_bytes() for p in (t / "override").iterdir() if p.suffix.lower() == ".itm"})
    assert vistos[0] == vistos[1]
    novo = Leitor(t)
    for n, b in antes.items():
        f = vistos[0][n]
        texto = "\n".join(novo.txt(struct.unpack_from("<i", f, p)[0]) for p in (0x50, 0x54))
        assert bool(texto.strip()) == bool("".join(l.txt(struct.unpack_from("<i", b, p)[0]) for p in (0x50, 0x54))), n
        assert len(f) == len(b) and n in a.EXCECAO or not a.julgar(f, texto), (n, a.julgar(f, texto))
        if n in FICA:
            assert f == b, n
    o = struct.unpack_from("<I", vistos[0]["sper02"], 0x64)[0]
    assert (vistos[0]["sper02"][o + 0x16], vistos[0]["sper02"][o + 0x1A]) == (8, 2)
    assert "1d8+2 (perfuração)" in novo.txt(struct.unpack_from("<i", vistos[0]["sper02"], 0x54)[0])


def test_na_ordem_da_montagem():
    o = re.search(r'ORDEM="([^"]+)"', (MOD.parent.parent / "ferramentas/instalar_na_prova.sh").read_text(encoding="utf-8"))[1].split()
    assert o.index("2000") < o.index("2070") < o.index("1690") and o.index("1980") < o.index("2070")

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
TOCA = ["eneblade", "sper01", "sper02", "slayer", "sper04", "bdhamm03", "ax1h04", "dagg05", "dart01", "z1spernp", "bddagg07", "lover", "z0sper95", "uvj691", "sw1h01", "ubswd3a", "amaunat", "uvj596", "tonggf", "uhalb3a", "uhalb1a", "uvj453", "uvj703", "z0halb02", "wa2halb",
        "z0mace97", "z0mace91", "z0mace90", "uvj485", "z0flal99", "flailsk", "z0hammsc", "z0mace96", "uvj618", "z0swdl95", "z0swdc96"]
FICA = ["sw1h04", "bow01", "arow01", "bull01", "halb01", "sw1h07", "bdsemahl", "staf01", "hamm01", "spermel", "z0cwspea", "blun04", "blun05", "blun12", "blun25", "hamm09", "hamm10", "hamm02", "z5hammva", "zza7ch", "blun02", "kris"]


def item(cat, modo, lados=6, bonus=0, tipo=1, encanto=0, prof=98, cai=4):
    d = bytearray(0x72 + 0x38)
    d[:4], d[0x18], d[0x31] = b"ITM ", 2 | cai, prof
    struct.pack_into("<H", d, 0x1C, cat)
    struct.pack_into("<IH", d, 0x64, 0x72, 1)
    d[0x72], d[0x72 + 0x16], d[0x72 + 0x18] = modo, lados, 1
    struct.pack_into("<I", d, 0x60, encanto)
    struct.pack_into("<hH", d, 0x72 + 0x1A, bonus, tipo)
    return bytes(d)


def test_julgar():
    assert a.julgar(item(29, 1)) and a.julgar(item(29, 1, 8, 2, encanto=2)) and a.julgar(item(21, 2, tipo=4)) and a.julgar(item(25, 2, tipo=4))
    assert not a.julgar(item(29, 1, 8, 1)) and not a.julgar(item(29, 1, 8, 3, encanto=2)) and not a.julgar(item(25, 2, tipo=3)) and not a.julgar(item(5, 2, tipo=4))
    assert a.julgar(item(25, 2, tipo=3), "Tipo de Dano (arremessado): Projétil") and a.julgar(item(29, 1, 8, 1), "Dano: 1d6 (perfuração)")
    assert not a.julgar(item(29, 1, 8, 1), "Dano: 1d8+1 (perfuração)")
    assert not a.julgar(item(29, 1, 8, 5, encanto=5, cai=0), "Dano: 1d6 (perfuração)") and a.julgar(item(29, 1, cai=0)) and a.julgar(item(16, 2, tipo=5))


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
        texto = "\0\n".join(novo.txt(struct.unpack_from("<i", f, p)[0]) for p in (0x50, 0x54))
        assert bool(texto.strip("\0\n ")) == bool("".join(l.txt(struct.unpack_from("<i", b, p)[0]) for p in (0x50, 0x54))), n
        assert len(f) == len(b) and n in a.EXCECAO or not a.julgar(f, texto), (n, a.julgar(f, texto))
        if n in FICA:
            assert f == b, n
    o = struct.unpack_from("<I", vistos[0]["sper02"], 0x64)[0]
    assert (vistos[0]["sper02"][o + 0x16], vistos[0]["sper02"][o + 0x1A]) == (8, 2)
    com = lambda n: "\n".join(novo.txt(struct.unpack_from("<i", vistos[0][n], p)[0]) for p in (0x50, 0x54))  # noqa: E731
    vel = lambda n: vistos[0][n][struct.unpack_from("<I", vistos[0][n], 0x64)[0] + 0x12]  # noqa: E731
    assert [vel(n) for n in ("sw1h01", "ubswd3a", "amaunat", "uvj596")] == [6, 6, 1, 4]
    assert "1d4+5 pontos de dano de perfuração mais" in com("eneblade") and "rojétil" not in com("eneblade")
    assert "1d10+1 (perfuração ou corte)" in com("uhalb3a") and "Tipo de Dano: Perfuração/Corte" in com("uvj703") and "Corte/Corte" not in com("uvj453") and "10d4+10 de dano de frio" in com("tonggf")
    o = struct.unpack_from("<I", vistos[0]["z1spernp"], 0x64)[0]
    assert (vistos[0]["z1spernp"][o + 0x16], vistos[0]["z1spernp"][o + 0x1A]) == (8, 1)  # Nove Passos: +1 so no acerto, sobre a base do livro
    assert "Dano: 1d8+1\n" in novo.txt(struct.unpack_from("<i", vistos[0]["z1spernp"], 0x54)[0]).replace("\r", "")
    assert "1d8+2 (perfuração)" in novo.txt(struct.unpack_from("<i", vistos[0]["sper02"], 0x54)[0])


    golpe = lambda n: (o := struct.unpack_from("<I", vistos[0][n], 0x64)[0]) and (vistos[0][n][o + 0x16], struct.unpack_from("<h", vistos[0][n], o + 0x1A)[0])  # noqa: E731
    assert [golpe(n) for n in ("z0mace97", "z0mace91", "z0mace90", "z0flal99", "flailsk", "z0hammsc", "z0mace96", "z0swdc96")] == [(6, 5), (6, 1), (6, 1), (6, 1), (6, 5), (4, 3), (6, 6), (8, 4)]
    assert "Dano: 1d8 +4" in com("z0swdc96") and "Dano: 1d6+6" in com("z0mace96")
    assert "Dano: 1d6+5, +1d4 de dano" in com("flailsk") and "Dano: 1d6+1\n" in com("z0mace91").replace("\r", "") and "1d0" not in com("z0mace91")
    assert [struct.unpack_from("<I", vistos[0][n], 0x60)[0] for n in ("z0mace96", "uvj618", "z0swdl95", "z0mace91")] == [5, 1, 1, 5]


def test_base_e_nome():
    maca = lambda b, acerto, enc, cai=4: (d := bytearray(item(17, 1, 6, b, 2, enc, 101, cai))) and struct.pack_into("<h", d, 0x72 + 0x14, acerto) or bytes(d)  # noqa: E731
    assert a.julgar(maca(4, 4, 4)) and a.julgar(maca(0, 0, 5)) and not a.julgar(maca(1, 0, 5)) and not a.julgar(maca(5, 4, 4)) and not a.julgar(maca(0, 0, 0, 0))
    assert a.julgar(maca(5, 4, 4), "Dano: 1d6 +4") and not a.julgar(maca(5, 4, 4), "Dano: 1d6+5")
    assert a.encanto_do_nome(maca(6, 5, 4), "Maça +5") and not a.encanto_do_nome(maca(2, 1, 3), "Maça de Rompimento +1") and not a.encanto_do_nome(maca(3, 2, 2), "Adaga +3")


def test_na_ordem_da_montagem():
    o = re.search(r'ORDEM="([^"]+)"', (MOD.parent.parent / "ferramentas/instalar_na_prova.sh").read_text(encoding="utf-8"))[1].split()
    assert o.index("2000") < o.index("2070") < o.index("1690") and o.index("1980") < o.index("2070")


def test_bastarda_nas_duas_maos():
    b = bytearray(item(20, 1, 4, prof=89))  # item() ja vem com a marca de duas maos
    b[0x72 + 0x12] = 8
    assert not a.julgar(bytes(b))
    b[0x18] = 4
    assert a.julgar(bytes(b))

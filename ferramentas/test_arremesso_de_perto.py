"""2330 com WeiDU de verdade, num jogo de mentira: so a arma que se arremessa e golpeia ganha a marca, os estados ocupados ficam com o dono, e instalar de novo da no mesmo."""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import arremesso_de_perto as f
from lojas_itens import Leitor
from test_gerar_arremesso import COPIA

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"
MEXE = {"uvdagg2", "dagg11", "t-dagg02", "bdax1h02", "z0hamt05", "bddagg07"}
FICA = {"dagg01", "ax1h04", "dart01", "bow01", "sw1h25", "valiant", "uvj208"}


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_instala_duas_vezes_e_so_mexe_no_que_deve(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    assert all(l.ler(n, "itm") for n in MEXE | FICA)
    for n in MEXE | FICA:
        (t / f"override/{n}.itm").write_bytes(l.ler(n, "itm"))
    (t / "override/weapprof.2da").write_bytes(l.ler("weapprof", "2da"))
    for n in ("splstate", "trigger", "action", "object", "ea", "general", "race", "class", "specific", "gender", "align", "svtriobj"):
        if d := l.ler(n, "ids"):
            (t / f"override/{n}.ids").write_bytes(d)
    for n in f.ROTEIROS:
        (t / f"override/{n}.bcs").write_bytes(b"SC\nSC\n")
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    assert f.faltas(t)
    for n in ("arremesso_de_perto.tph", "arremesso_de_perto.baf", "feitico.tpa"):
        shutil.copy(LIB / n, t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/arremesso_de_perto.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    voltas = []
    for k in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", k, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2500:]
        assert f.faltas(t) == []
        voltas.append({p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()} | {"tlk": (t / "lang/pt_BR/dialog.tlk").read_bytes()})
    assert voltas[0] == voltas[1]
    depois = voltas[0]
    assert set(depois) - set(antes) == {"uvperto.spl", "uvlonge.spl", "tlk"}
    assert {n for n in antes if depois[n] != antes[n]} == {f"{n}.itm" for n in MEXE} | {f"{n}.bcs" for n in f.ROTEIROS} | {"splstate.ids"}
    velhos = {x.split()[0] for x in antes["splstate.ids"].decode("latin-1").splitlines() if x.split()}
    novos = [x.split() for x in depois["splstate.ids"].decode("latin-1").splitlines() if x.strip()][-2:]
    assert [x[1] for x in novos] == list(f.NOMES) and not {x[0] for x in novos} & velhos  # nenhum estado com dono foi tomado
    for n in MEXE:
        a, d = antes[n + ".itm"], depois[n + ".itm"]
        assert len(d) == len(a) + 48 and f.vestir(d)[:-1] == f.vestir(a)
        assert habilidades(a) == habilidades(d)  # os efeitos de cada golpe continuam os dele


def habilidades(d):
    """[(a habilidade sem o indice, os efeitos dela)]"""
    o, n, e = struct.unpack_from("<IHI", d, 0x64)
    out = []
    for p in range(o, o + 56 * n, 56):
        q, i = struct.unpack_from("<HH", d, p + 0x1E)
        out.append((d[p:p + 0x20], d[p + 0x22:p + 56], d[e + 48 * i:e + 48 * (i + q)] if q else b""))
    return out


def test_o_conferidor_reprova_cada_defeito():
    def item(tipos, *efeitos):
        d = bytearray(0x72)
        d[:4] = b"ITM "
        struct.pack_into("<IHIHH", d, 0x64, 0x72, len(tipos), 0x72 + 56 * len(tipos), 0, len(efeitos))
        for t in tipos:
            d += bytes([t]) + bytes(55)
        for op, p1, p2 in efeitos:
            d += struct.pack("<HBBiiBBIBB8s16si", op, 1, 0, p1, p2, 2, 0, 0, 100, 0, b"", b"", 1)
        return bytes(d)

    marca = (328, 0, 237)
    assert f.faltas_do_item(item((2, 1), (1, 2, 1), marca), 237) == [] == f.faltas_do_item(item((2, 1), (1, 1, 0), marca), 237)
    assert f.faltas_do_item(item((2, 1), (1, 1, 1)), 237) == [] == f.faltas_do_item(item((1,), (1, 2, 1)), 237) == f.faltas_do_item(item((2, 1)), 237)
    for ruim in (item((2, 1), (1, 2, 1)), item((2, 1), (1, 2, 1), marca, marca), item((2, 1), marca), item((1,), (1, 1, 0), marca), item((2,), (1, 3, 1), marca)):
        assert f.faltas_do_item(ruim, 237)

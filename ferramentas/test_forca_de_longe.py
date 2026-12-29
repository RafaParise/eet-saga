"""2280 com WeiDU de verdade, num jogo de mentira: funda, arco, dardo e adaga de arremesso ganham o vigia e perdem a Forca solta no dano; nada mais muda e instalar de novo da no mesmo."""
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import forca_de_longe as f
from cadencia_de_longe import vestir
from lojas_itens import Leitor
from test_gerar_arremesso import COPIA

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"
MEXE = {"slng01", "slinged", "slng07", "uvj663", "bow01", "bow14", "bow15", "dart01", "dartzil", "dagg05", "dagg11", "t-dagg02", "uvj103"}
FICA = {"dart06", "dagg01", "xbow01", "sw1h01", "ax1h04", "compb08", "melfmet", "bownon", "sper04", "bull01"}


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_instala_duas_vezes_e_so_mexe_no_que_deve(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])  # um jogo sem nada nos .bif: a varredura le so o que esta aqui
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")  # o WeiDU grava o texto na primeira lingua que acha
    tem = {n for n in MEXE | FICA if l.ler(n, "itm")}
    assert len(tem & MEXE) >= 11 and len(tem & FICA) >= 8
    for n in tem:
        (t / f"override/{n}.itm").write_bytes(l.ler(n, "itm"))
    for n in ("weapprof", "splprot"):
        (t / f"override/{n}.2da").write_bytes(l.ler(n, "2da"))
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    assert f.faltas(t)
    for n in ("forca_de_longe.tph", "feitico.tpa"):
        shutil.copy(LIB / n, t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/forca_de_longe.tph~\n"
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
    novos = {f"{n}.spl" for n in f.certos({})} | {f"uvflv{x}.eff" for x in "dqf"}
    assert set(depois) - set(antes) == novos | {"tlk"}
    assert {n for n in antes if depois[n] != antes[n]} == {f"{n}.itm" for n in tem & MEXE} | {"splprot.2da"}
    a, d = (x["splprot.2da"].decode("latin-1").split("\n") for x in (antes, depois))
    assert [x.split() for x in d if x.strip()][:len([x for x in a if x.strip()])] == [x.split() for x in a if x.strip()]  # so linhas novas, no fim
    for n in tem & MEXE:
        a, d = antes[n + ".itm"], depois[n + ".itm"]
        assert [x for x in vestir(d) if not x[4].startswith("uvflv")] == vestir(a)
        assert [(x, y) for x, _, y in f.golpes(a)] == [(x, y) for x, _, y in f.golpes(d)]
        assert all(p[1] == q[1] for p, q in zip(f.golpes(a), f.golpes(d)) if p[0] == 1)  # o golpe de mao fica igual
        assert a[:0x54] == d[:0x54]


def test_o_conferidor_reprova_cada_defeito():
    def item(cat, pericia, golpes, vigias, marcas=4):
        d = bytearray(0x72)
        d[:4], d[0x31] = b"ITM ", pericia
        struct.pack_into("<IH", d, 0x18, marcas, cat)
        o = 0x72 + 56 * len(golpes)
        struct.pack_into("<IHIHH", d, 0x64, 0x72, len(golpes), o, 0, len(vigias))
        for tipo, marca, lados in golpes:
            g = bytearray(56)
            g[0], g[0x16] = tipo, lados
            struct.pack_into("<I", g, 0x26, marca)
            d += g
        return bytes(d) + b"".join(struct.pack("<HBBiiBBIBB8s20s", 272, 1, 0, cada, 3, 2, 0, 0, 100, 0, r, b"") for cada, r in vigias)

    q, d, s = (1, b"UVFLVQ"), (1, b"UVFLVD"), (1, b"UVFLVF")
    assert not f.faltas_do_item(item(0x12, 107, [(4, 8, 4)], [q, s]))
    assert not f.faltas_do_item(item(0x10, 96, [(1, 1, 4), (2, 8, 4)], [q]))
    assert not f.faltas_do_item(item(0x18, 106, [(2, 1, 10)], []))  # a pedra do gigante
    assert not f.faltas_do_item(item(0x18, 106, [(2, 1, 3)], [], 0))  # a que nao se larga
    for ruim in (item(0x12, 107, [(4, 8, 4)], [q]), item(0x12, 107, [(4, 8, 4)], [q, q, s]), item(0x12, 107, [(4, 4, 4)], [q, s]), item(0x18, 106, [(2, 1, 3)], [d]), item(0x18, 106, [(2, 8, 3)], [q]),
                 item(0x10, 96, [(1, 8, 4), (2, 8, 4)], [q]), item(0x14, 90, [(1, 1, 8)], [q]), item(0x0F, 104, [(4, 0, 6)], [(6, b"UVFLVQ")])):
        assert f.faltas_do_item(ruim)


def test_a_ordem_na_montagem():
    """depois do 2270 (os dois escrevem no texto dos arcos) e do 2190; antes do 2230, que le os textos"""
    o = re.search(r'ORDEM="([^"]+)"', Path(__file__).with_name("instalar_na_prova.sh").read_text(encoding="utf-8"))[1].split()
    assert o.index("2190") < o.index("2270") < o.index("2280") < o.index("2230")

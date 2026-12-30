"""2600 com WeiDU de verdade, num jogo de mentira: machado, martelo e lanca de arremesso ganham o vigia; nada mais muda e instalar de novo da no mesmo."""
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import forca_no_arremesso as f
from cadencia_de_longe import vestir
from lojas_itens import Leitor
from test_gerar_arremesso import COPIA

RAIZ = Path(__file__).resolve().parents[1]
MEXE = {"ax1h04", "sper04", "hamm06"}
FICA = {"sw1h01", "bow01", "ax1h01", "dagg05", "dart01", "slng01", "halb01"}


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_instala_duas_vezes_e_so_mexe_no_que_deve(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])  # um jogo sem nada nos .bif: a varredura le so o que esta aqui
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    for n in MEXE | FICA:
        (t / f"override/{n}.itm").write_bytes(l.ler(n, "itm"))
    preso = bytearray(l.ler("ax1h04", "itm"))
    preso[0x18] &= ~4
    (t / "override/preso.itm").write_bytes(preso)
    for n in ("weapprof", "splprot"):
        (t / f"override/{n}.2da").write_bytes(l.ler(n, "2da"))
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    assert f.faltas(t)
    for n in ("forca_no_arremesso.tph", "feitico.tpa"):
        shutil.copy(RAIZ / "mods/univo_eet/lib" / n, t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/forca_no_arremesso.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    voltas = []
    for k in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", k, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
        assert r.returncode == 0 and not re.search("ERROR|WARNING", r.stdout), r.stdout[-2500:]
        assert f.faltas(t) == []
        voltas.append({p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()} | {"tlk": (t / "lang/pt_BR/dialog.tlk").read_bytes()})
    assert voltas[0] == voltas[1]
    depois = voltas[0]
    assert {n for n in antes if depois[n] != antes[n]} - {"splprot.2da"} == {f"{n}.itm" for n in MEXE}
    assert set(depois) - set(antes) == {f"{n}.spl" for n in f.certos({})} | {"uvf3v.eff", "uvf3w.eff", "tlk"}
    for n in MEXE:
        assert [x for x in vestir(depois[n + ".itm"]) if x[4] not in f.LIMITE] == vestir(antes[n + ".itm"])


def test_os_graus():
    assert [f.a_mais("uvf3v", x) for x in (15, 16, 17, 18, 22)] == [0, 1, 1, 2, 2]
    assert [f.a_mais("uvf3w", *x) for x in ((15,), (16,), (18,), (18, 1), (18, 76), (19,), (25,))] == [0, 1, 2, 3, 4, 4, 4]


def test_o_feitico_soma_o_grau_certo():
    """percorre os feiticos como o motor, em toda Forca"""
    c = f.certos({("36", "4"): 36, ("37", "4"): 37})

    def lanca(nome, forca, exc, ja):
        for op, p1, p2, _, _, r in c[nome]:
            if op == 286:
                ja.add(nome)
            elif op == 326 and {36: forca, 37: exc}[p2] >= p1:
                lanca(r, forca, exc, ja)
        return ja
    for v in f.LIMITE:
        for forca in range(3, 26):
            for exc in (0, 1, 75, 76, 100) if forca == 18 else (0, 100):
                assert len(lanca(v, forca, exc, set())) == f.a_mais(v, forca, exc if forca == 18 else 0)


def test_encaixe():
    o = re.search(r'ORDEM="([^"]+)"', (RAIZ / "ferramentas/instalar_na_prova.sh").read_text(encoding="utf-8"))[1].split()
    assert o.index("2280") < o.index("2600") < o.index("1690")
    assert re.search(r"BEGIN @1652 DESIGNATED 2600 .*?INCLUDE ~univo_eet/lib/forca_no_arremesso\.tph~", (RAIZ / "mods/univo_eet/univo_eet.tp2").read_text(encoding="utf-8"), re.S)

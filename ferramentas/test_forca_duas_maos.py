"""2580 com WeiDU de verdade, num jogo de mentira: a arma de duas maos ganha o vigia; nada mais muda e instalar de novo da no mesmo."""
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import forca_duas_maos as f
from cadencia_de_longe import vestir
from lojas_itens import Leitor
from test_gerar_arremesso import COPIA

RAIZ = Path(__file__).resolve().parents[1]
MEXE = {"sw2h01", "halb01", "staf01", "sper01"}
FICA = {"sw1h01", "bow01", "xbow01", "ax1h01", "dagg01", "slng01", "shld01"}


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
    preso = bytearray(l.ler("sw2h01", "itm"))
    preso[0x18] &= ~4
    (t / "override/preso.itm").write_bytes(preso)
    garra = bytearray(l.ler("sw2h01", "itm"))
    garra[0x1C] = 0x10
    (t / "override/garra.itm").write_bytes(garra)
    for n in ("weapprof", "splprot", "strmod", "strmodex"):
        (t / f"override/{n}.2da").write_bytes(l.ler(n, "2da"))
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    assert f.faltas(t)
    for n in ("forca_duas_maos.tph", "feitico.tpa"):
        shutil.copy(RAIZ / "mods/univo_eet/lib" / n, t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/forca_duas_maos.tph~\n"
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
    assert set(depois) - set(antes) == {f"{n}.spl" for n in f.certos({})} | {"uvf2v.eff", "tlk"}
    for n in MEXE:
        assert [x for x in vestir(depois[n + ".itm"]) if x[4] != f.VIGIA] == vestir(antes[n + ".itm"])


def test_os_graus():
    assert [f.a_mais(x) for x in (10, 17, 18, 19, 20, 21, 22, 23, 24, 25)] == [0, 0, 1, 3, 4, 4, 5, 5, 6, 7]
    assert [f.a_mais(18, x) for x in (50, 75, 76, 99, 100)] == [1, 1, 2, 2, 3]


def test_o_feitico_soma_o_grau_certo():
    """percorre os feiticos como o motor: cada pergunta respondida pela ficha; o total e quantos graus diferentes foram lancados"""
    c = f.certos({("36", "4"): 36, ("37", "4"): 37})

    def lanca(nome, forca, exc, ja):
        for op, p1, p2, _, _, r in c[nome]:
            if op == 285:
                ja.add(nome)
            elif op == 326 and {36: forca, 37: exc}[p2] >= p1:
                lanca(r, forca, exc, ja)
        return ja
    for forca in range(3, 26):
        for exc in (0, 50, 76, 99, 100) if forca == 18 else (0, 100):  # 100 com Forca 17: sobra de quem foi enfraquecido
            assert len(lanca(f.VIGIA, forca, exc, set())) == f.a_mais(forca, exc if forca == 18 else 0)


def test_encaixe():
    o = re.search(r'ORDEM="([^"]+)"', (RAIZ / "ferramentas/instalar_na_prova.sh").read_text(encoding="utf-8"))[1].split()
    assert o.index("2120") < o.index("2280") < o.index("2570") < o.index("2580") < o.index("1690")
    assert re.search(r"BEGIN @1651 DESIGNATED 2580 .*?INCLUDE ~univo_eet/lib/forca_duas_maos\.tph~", (RAIZ / "mods/univo_eet/univo_eet.tp2").read_text(encoding="utf-8"), re.S)

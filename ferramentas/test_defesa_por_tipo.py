"""2390 com WeiDU de verdade num jogo de mentira feito com os arquivos do jogo: so os bytes da regra mudam, a cena do Sanik fica, e instalar de novo da no mesmo."""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

from defesa_por_tipo import balas, corrigida, faltam, natural
from lojas_itens import Leitor
from test_gerar_arremesso import COPIA

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"
CRES = ("ppsanik", "bdskgr01", "bdjelloc", "ghastgsu", "50zom1", "41szmb", "clgol01", "sarevokd", "bpjlmu01", "imoen")


def test_a_conta():
    assert corrigida("x", (50, 0, 50, 90), False) == (50, 0, 50, 50)
    assert corrigida("x", (50, 50, 50, 0), False) == (50, 50, 50, 0)  # nunca sobe
    assert corrigida("x", (-25, 50, -25, 50), False) == (-25, 50, -25, -25)
    assert corrigida("x", (0, 0, 0, 100), True) == (50, 0, 0, 0)
    assert corrigida("ppsanik", (0, 0, 0, -100), False) == (0, 0, 0, -100)


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_so_a_regra_muda_e_duas_vezes_da_no_mesmo(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    for n in ("race", "class"):
        (t / f"override/{n}.ids").write_bytes(l.ler(n, "ids"))
    for n in {n for n, _ in balas(l)} | {"arow01", "bolt01", "slng01"}:
        d = bytearray(l.ler(n, "itm"))
        o, q = struct.unpack_from("<IH", d, 0x64)
        if struct.unpack_from("<H", d, 0x1C)[0] == 14:  # a copia ja pode ter o 2390
            for i in range(q):
                struct.pack_into("<H", d, o + 56 * i + 0x1C, 4)
        (t / f"override/{n}.itm").write_bytes(d)
    for n in CRES:
        d = bytearray(l.ler(n, "cre"))
        assert d[:8] == b"CRE V1.0", n
        if n == "bdskgr01":
            struct.pack_into("<4b", d, 0x60, 50, 0, 50, 90)
        (t / f"override/{n}.cre").write_bytes(d)
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    assert faltam(Leitor(t))[0]
    shutil.copy(LIB / "defesa_por_tipo.tph", t / "univo_eet/lib")
    inc = "INCLUDE ~univo_eet/lib/defesa_por_tipo.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    voltas = []
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2500:]
        voltas.append({p.name: p.read_bytes() for p in (t / "override").iterdir()})
    assert voltas[0] == voltas[1] and voltas[0].keys() == antes.keys()
    assert faltam(Leitor(t))[0] == []
    for n, a in antes.items():
        b = voltas[0][n]
        fora = {i for i, (x, y) in enumerate(zip(a, b)) if x != y}
        assert len(a) == len(b)
        if n.endswith(".cre"):
            assert fora <= {0x60, 0x63}, n
        elif fora:
            assert n.endswith(".itm") and struct.unpack_from("<H", a, 0x1C)[0] == 14, n
    assert natural(voltas[0]["bdskgr01.cre"]) == (50, 0, 50, 50)
    assert all(voltas[0][n] == antes[n] for n in ("ppsanik.cre", "arow01.itm", "bolt01.itm", "slng01.itm", "race.ids"))


def test_ligado_no_mod_e_na_ordem():
    raiz = LIB.parent
    assert "DESIGNATED 2390" in (raiz / "univo_eet.tp2").read_text(encoding="utf-8")
    ordem = Path(__file__).with_name("instalar_na_prova.sh").read_text(encoding="utf-8").split('ORDEM="')[1].split('"')[0].split()
    assert ordem.index("2380") < ordem.index("2390") < ordem.index("1690")

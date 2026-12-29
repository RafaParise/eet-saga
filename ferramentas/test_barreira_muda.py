"""O 324 contra feitico sem nome vira 318; com nome (dele ou do arquivo de 7 letras) fica, menos no que uma aura repete. A regra em Python e a do WeiDU dao o mesmo, num jogo de mentira."""
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import barreira_muda as bm
from test_faixas_certas import feitico
from test_gerar_arremesso import COPIA

MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"


def spl(nome, *efs):
    b = bytearray(feitico(*[(op, 0, 0, 0) for op, _ in efs]))
    struct.pack_into("<i", b, 8, nome)
    for k, (_, r) in enumerate(efs):
        b[0x9A + 48 * k + 20:0x9A + 48 * k + 28] = r.encode().ljust(8, b"\0")
    return bytes(b)


JOGO = {"mudo": spl(-1, (324, "MUDO"), (326, "MUDO"), (206, "MUDO")), "comnome": spl(5, (324, "COMNOME"), (324, "MUDO"), (324, "NAOHA")),
        "filho_1": spl(5, (12, "")), "filho_1a": spl(-1, (324, "FILHO_1A")), "orfao_1a": spl(-1, (324, "ORFAO_1A")),
        # a aura repete AURA2 (pelo .eff), que lanca AURA3; a AURA4 so vem no golpe (248) e a propria AURA nao volta: nessas duas o aviso fica
        "aura": spl(5, (272, "AURAE"), (324, "AURA")), "aura2": spl(5, (324, "AURA2"), (326, "AURA3"), (248, "GOLPE")), "aura3": spl(5, (324, "COMNOME")), "aura4": spl(5, (324, "AURA4"))}


def eff(op, r):
    return b"EFF V2.0" * 2 + struct.pack("<I", op) + bytes(0x30 - 0x14) + r.encode().ljust(8, b"\0") + bytes(272 - 0x38)


EFF = {"aurae": eff(146, "AURA2"), "golpe": eff(146, "AURA4")}


def ler(n):
    return JOGO.get(n, b"")


def test_quem_e_mudo():
    assert [n for n in JOGO if bm.mudo(n, ler)] == ["mudo", "orfao_1a"] and not bm.mudo("naoha", ler)
    zero = bytearray(JOGO["mudo"])
    zero[8:12] = bytes(4)  # o texto 0 e <NO TEXT> (OHNWAND1, 29/12)
    assert bm.mudo("ohnwand1", lambda n: bytes(zero) if n == "ohnwand1" else b"")
    assert [r for _, r in bm.barrados(JOGO["comnome"])] == ["comnome", "mudo", "naoha"] and bm.barrados(b"") == []


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_o_weidu_troca_so_os_mudos(tmp_path):
    t = tmp_path
    for d in ("override", "lang/pt_BR", "lang/en_US", "m/lib"):
        (t / d).mkdir(parents=True)
    (t / "data").symlink_to((COPIA / "data").resolve())
    shutil.copy(COPIA / "chitin.key", t)
    for g in ("pt_BR", "en_US"):
        shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / f"lang/{g}/dialog.tlk")
    for n, b in JOGO.items():
        (t / f"override/{n}.spl").write_bytes(b)
    for n, b in EFF.items():
        (t / f"override/{n}.eff").write_bytes(b)
    (t / "override/vazio.spl").touch()  # existe nos jogos
    inc = "INCLUDE ~m/lib/barreira.tph~\n"
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    assert bm.main(t) == 1
    for c in ("0", "1"):
        assert bm.montar(t, t / "m/lib/barreira.tph") == 0  # na segunda vez nao ha mais o que trocar
        r = subprocess.run(["weidu", "m/m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-1200:]
        tem = {p.name.lower(): p.read_bytes() for p in (t / "override").iterdir()}
        muda = {n: [i for i in range(len(b)) if tem[n + ".spl"][i] != b[i]] for n, b in JOGO.items()}
        assert muda == {"mudo": [0x9A], "comnome": [0x9A + 48], "filho_1": [], "filho_1a": [], "orfao_1a": [0x9A], "aura": [], "aura2": [0x9A], "aura3": [0x9A], "aura4": []}
        assert tem["mudo.spl"][0x9A:0x9C] == struct.pack("<H", 318)
    assert bm.main(t) == 0


def test_na_ordem_da_montagem():
    """depois de tudo que cria feitico (1250, 2190) e antes do 1690, que fecha os roteiros"""
    o = re.search(r'ORDEM="([^"]+)"', (MOD.parent.parent / "ferramentas/instalar_na_prova.sh").read_text(encoding="utf-8"))[1].split()
    assert max(o.index("1250"), o.index("2190"), o.index("2200")) < o.index("2240") < o.index("2250") < o.index("1690")

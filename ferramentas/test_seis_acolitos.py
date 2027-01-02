"""o 2950 tira os dois acolitos a mais do Stratagems e devolve as quatro falas, sem tocar no resto do roteiro nem dos dialogos"""
import shutil
import struct
import subprocess
from pathlib import Path

import pytest
import seis_acolitos as s

RAIZ = Path(__file__).resolve().parent.parent
OB = '0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n'


def acao(n, x=0, y=0, nome="", inteiro=0):
    return f'AC\n{n}OB\n{OB}OB\n{OB}OB\n{OB}{inteiro} {x} {y} 0 0"{nome}" "" AC\n'


def bloco(var, *acoes):
    return f'CR\nCO\nTR\n16399 1 1 0 0 "GLOBAL{var}" "" OB\n{OB}TR\nCO\nRS\nRE\n100' + "".join(acoes) + "RE\nRS\nCR\n"


ANTES = ("SC\n" + bloco("DMWWc5endaddon", acao(30, nome="GLOBALDMWWc5endaddon", inteiro=1), acao(7, 620, 336, "dw#c51"), acao(7, 384, 405, "dw#c52"))
         + bloco("OUTRO", acao(7, 10, 20, "zhalim")) + "SC\n").encode()


def dlg(textos):
    return b"DLG V1.0" + struct.pack("<II", len(textos), 0x34) + bytes(0x24) + b"".join(struct.pack("<4I", t, 7, 1, 0) for t in textos)


def pecas():
    d = {("bg0615", "bcs"): ANTES}
    for (n, i), _ in s.FALAS.items():
        d[n, "dlg"] = dlg([1000 + k for k in range(i)] + [301702, 42])
    return d


def test_acusa_os_oito():
    d = pecas()
    ruim, ha = s.conferir(lambda n, t: d.get((n, t)))
    assert ha and len(ruim) == 6
    assert s.conferir(lambda n, t: None) == ([], False)


@pytest.mark.skipif(not shutil.which("weidu"), reason="sem weidu")
def test_componente_com_o_weidu(tmp_path):
    t = tmp_path
    for p in ("override", "lang/pt_BR"):
        (t / p).mkdir(parents=True)
    (t / "lang/en_US").symlink_to("pt_BR")
    (t / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<IIII", 0, 0, 24, 24))
    (t / "lang/pt_BR/dialog.tlk").write_bytes(b"TLK V1  \0\0" + struct.pack("<II", 1, 44) + bytes(26))
    (t / "override/trigger.ids").write_text("IDS\n0x400F Global(S:Name*,S:Area*,I:Value*)\n")
    (t / "override/action.ids").write_text("IDS\n7 CreateCreature(S:NewObject*,P:Location*,I:Face*)\n30 SetGlobal(S:Name*,S:Area*,I:Value*)\n")
    (t / "override/object.ids").write_text("IDS\n0 Nothing\n")
    d = pecas()
    for (n, x), b in d.items():
        (t / f"override/{n}.{x}").write_bytes(b)
    inc = f"INCLUDE ~{RAIZ}/mods/univo_eet/lib/seis_acolitos.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~b~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    vistos = []
    for c in "01":
        p = subprocess.run(["weidu", "m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
        assert p.returncode == 0 and "ERROR" not in p.stdout and "WARNING" not in p.stdout, p.stdout[-1500:]
        vistos.append({(x.stem, x.suffix[1:]): x.read_bytes() for x in (t / "override").iterdir()})
    hoje = vistos[1]
    assert vistos[0] == hoje and s.conferir(lambda n, x: hoje.get((n, x))) == ([], True)
    b = hoje["bg0615", "bcs"]
    assert b.count(b"zhalim") == 1 and b.count(b"CR\n") == 4 and b"DMWWc5endaddon" in b
    for (n, i), certo in s.FALAS.items():
        antes, depois = d[n, "dlg"], hoje[n, "dlg"]
        o = 0x34 + 16 * i
        assert depois == antes[:o] + struct.pack("<I", certo) + antes[o + 4:]

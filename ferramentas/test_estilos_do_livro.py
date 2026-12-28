import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estilos_do_livro as m  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

COPIA = Path.home() / "Jogos/_prova-final-q"
TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/estilos_do_livro.tph"
STYL = "2DA V1.0\n0\n  A B C D E F G H\n" + "\n".join(f"{k} " + " ".join(map(str, v)) for k, v in m.CERTO.items())


def test_conferir():
    falas = {1: "+1 e -3 e -4", 2: "-2, -4", 3: "-1 com 19, -2", 4: "-2 e -4; 0 e -2"}
    weap = "2DA V1.0\n0\n ID N D X\n" + "\n".join(f"E{i} {110 + i} 0 {i} 0 2 1" for i in falas)
    assert m.conferir(STYL, weap, falas.get) == []
    assert m.conferir(STYL.replace("TWOHANDED-1 1 0 0 0 0 0 -3", "TWOHANDED-1 1 0 0 0 0 0 -2"), weap, falas.get)
    assert m.conferir(STYL, weap.replace("E4 114 0 4 0 2", "E4 114 0 4 0 3"), falas.get)
    assert m.conferir(STYL, weap, {**falas, 4: "-4 e -8; -2 e -6"}.get)


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_componente(tmp_path):
    """o WeiDU de verdade: tabela, limite e textos certos, e rodar de novo nao muda nada"""
    t = tmp_path
    for d in ("override", "lang/pt_BR", "m/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes())
    struct.pack_into("<II", k, 8, 0, 0)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    l = Leitor(COPIA)
    for n in ("stylbonu", "weapprof"):
        (t / f"override/{n}.2da").write_bytes(l.ler(n, "2da"))
    for f in ("duas_armas.tph", TPH.name):
        shutil.copy(TPH.parent / f, t / "m/lib")
    inc = f"INCLUDE ~m/lib/duas_armas.tph~\nINCLUDE ~m/lib/{TPH.name}~\n"
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    vistos = []
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "m/m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-1500:]
        novo = Leitor(t)
        vistos.append([(t / f"override/{n}.2da").read_text().split() for n in ("stylbonu", "weapprof")])
        assert m.conferir(*(novo.ler(n, "2da").decode("latin1") for n in ("stylbonu", "weapprof")), novo.txt) == []
    assert vistos[0] == vistos[1]

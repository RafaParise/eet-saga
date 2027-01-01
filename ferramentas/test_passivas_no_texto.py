"""o componente 2160 com o WeiDU de verdade: a evasao entra uma vez por habilidade, cinco textos ganham a linha no lugar, e rodar de novo nao muda nada"""
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402

COPIA = Path.home() / "Jogos/_prova-final-r"
MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"
TEXTOS = {9560: "Nível 18: Ganha 10%", 25224: "Nível 18: Ganha 10%", 25225: "Nível 18: Ganha 10%", 25227: "Nível 18: Ganha 10%", 74298: "+10 em Esconder-se"}


def efeitos(b):
    o, n, e = struct.unpack_from("<IHI", b, 0x64)
    for i in range(n):
        q, k = struct.unpack_from("<HH", b, o + 40 * i + 0x1E)
        yield [b[e + 48 * j:e + 48 * j + 48] for j in range(k, k + q)]


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_componente(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "m/lib", "data"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes())
    struct.pack_into("<II", k, 8, 0, 0)
    (t / "chitin.key").write_bytes(k)
    shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / "lang/pt_BR/dialog.tlk")
    (t / "lang/en_US").symlink_to("pt_BR")
    velho = {s: l.ler(s, "spl") for s in ("sppr313", "sppr314")}
    for s, b in velho.items():
        (t / f"override/{s}.spl").write_bytes(b)
    shutil.copy(MOD / "lib/passivas_no_texto.tph", t / "m/lib")
    shutil.copy(MOD / "tra/pt_br/setup.tra", t / "m/s.tra")
    inc = "OUTER_SPRINT uv_l ~sobra de outro componente~\nINCLUDE ~m/lib/passivas_no_texto.tph~\n"  # na montagem de verdade a memoria do WeiDU vem suja (01/01/2027)
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nLANGUAGE ~p~ ~p~ ~m/s.tra~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    vistos = []
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "m/m.tp2", "--force-install", c, "--language", "0", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-2500:]
        n = Leitor(t)
        for s, b in velho.items():
            novo = (t / f"override/{s}.spl").read_bytes()
            for a, d in zip(efeitos(b), efeitos(novo), strict=True):
                op, p1, p2 = struct.unpack_from("<H2xii", d[0])
                assert d[1:] == a and (op, p1, p2) == (324, 0, 63) and d[0][20:28].rstrip(b"\0").decode().lower() == s
        for s, x in TEXTOS.items():
            antes, agora = l.txt(s).splitlines(), n.txt(s).splitlines()
            nova = [y for y in agora if x in y]
            assert len(nova) == 1 and [y for y in agora if y != nova[0]] == antes, n.txt(s)
            i = agora.index(nova[0])
            assert agora[i - 1].startswith(("-", "–")) or s in (25224, 25227) or agora[i - 1] == "Vantagens:", agora[i - 1]
        vistos.append([n.txt(s) for s in TEXTOS] + [(t / f"override/{s}.spl").read_bytes() for s in velho])
    assert vistos[0] == vistos[1]
    print(*vistos[0][:5], sep="\n=====\n")

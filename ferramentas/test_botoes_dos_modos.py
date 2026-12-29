"""os 22 botoes de Especializacao e Ataque Poderoso passam a usar o desenho que existe; o resto do arquivo e os outros feiticos ficam. WeiDU de verdade, num jogo de mentira."""
import shutil
import subprocess
from pathlib import Path

import pytest

import gerar_talentos as g
from test_gerar_arremesso import COPIA

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/botoes_dos_modos.tph"
CERTO = {n: b for n, b in g.arquivos().items() if n[:5] in ("UVQ19", "UVQ47") and n[5] in "MP" and n.endswith(".spl")}


def velho(b):
    return b.replace(b"SPCL907B", b"SPCL907\0").replace(b"SPCL906B", b"SPCL906\0")


def test_sao_22_e_todos_tem_os_dois_lugares():
    assert len(CERTO) == 22 and all(sum(x != y for x, y in zip(b, velho(b))) == 2 for b in CERTO.values())


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_o_weidu_acerta_so_os_22(tmp_path):
    t = tmp_path
    for d in ("override", "lang/pt_BR", "lang/en_US", "m/lib"):
        (t / d).mkdir(parents=True)
    (t / "data").symlink_to((COPIA / "data").resolve())
    shutil.copy(COPIA / "chitin.key", t)
    for i in ("pt_BR", "en_US"):
        shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / f"lang/{i}/dialog.tlk")
    for n, b in CERTO.items():
        (t / "override" / n.lower()).write_bytes(velho(b))
    outro = velho(CERTO["UVQ19M1.spl"])
    (t / "override/uvq20m1.spl").write_bytes(outro)
    shutil.copy(LIB, t / "m/lib")
    inc = "INCLUDE ~m/lib/botoes_dos_modos.tph~\n"
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    for c in ("0", "1"):  # a segunda vez nao muda nada
        r = subprocess.run(["weidu", "m/m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-1500:]
        tem = {p.name.upper().replace(".SPL", ".spl"): p.read_bytes() for p in (t / "override").glob("*.spl")}
        assert {n: tem[n] for n in CERTO} == CERTO and tem["UVQ20M1.spl"] == outro

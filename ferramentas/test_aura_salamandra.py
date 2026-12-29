"""a aura da salamandra ganha o .eff que faltava, so ele, e instalar de novo da no mesmo. WeiDU de verdade, num jogo de mentira."""
import shutil
import subprocess
from pathlib import Path

import pytest

import eff_do_repetido as e
from lojas_itens import Leitor
from test_gerar_arremesso import COPIA

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/aura_salamandra.tph"


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_o_eff_nasce_e_lanca_o_fogo_da_salamandra(tmp_path):
    t, l = tmp_path, Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "lang/en_US", "m/lib"):
        (t / d).mkdir(parents=True)
    (t / "data").symlink_to((COPIA / "data").resolve())
    shutil.copy(COPIA / "chitin.key", t)
    for i in ("pt_BR", "en_US"):
        shutil.copy(COPIA / "lang/pt_BR/dialog.tlk", t / f"lang/{i}/dialog.tlk")
    irma = l.ler("idin996", "eff")
    for n, x in (("iwin996", "spl"), ("iwin996x", "spl"), ("idin996", "eff")):
        (t / f"override/{n}.{x}").write_bytes(l.ler(n, x))
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    assert ("iwin996.spl", 272, "iwin996x") in e.faltas(t)[0]
    shutil.copy(LIB, t / "m/lib")
    inc = "INCLUDE ~m/lib/aura_salamandra.tph~\n"
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "m/m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-1500:]
        tem = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
        assert tem.pop("iwin996x.eff") == irma[:0x30] + b"IWIN996X" + irma[0x38:] and tem == antes
        assert not [f for f in e.faltas(t)[0] if f[0].startswith("iwin996")]


def test_so_conta_efeito_que_aplica_arquivo():
    import struct
    ef = lambda op, r: struct.pack("<H18s8s20s", op, b"", r, b"")  # noqa: E731
    b = bytearray(0x72)
    struct.pack_into("<I", b, 0x6A, 0x72)
    assert e.citados(bytes(b) + ef(272, b"AURAX") + ef(146, b"MAGIA") + ef(248, b"")) == [(272, "aurax")]

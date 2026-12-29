"""a aura da salamandra ganha o .eff que faltava, a flecha do Olho da Aguia ganha 1d6 de fogo, o monge do Vale volta a se curar, nada mais muda, e instalar de novo da no mesmo. WeiDU de verdade, num jogo de mentira."""
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import poderes_vazios as e
from lojas_itens import Leitor
from test_gerar_arremesso import COPIA

LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/poderes_vazios.tph"


def fogo(b):
    """[(fixo, dados, lados, resistencia, bonus)] de cada dano de fogo"""
    es = [b[o:o + 48] for o in range(struct.unpack_from("<I", b, 0x6A)[0], len(b) - 47, 48)]
    return [struct.unpack_from("<i", x, 4) + struct.unpack_from("<4i", x, 28) for x in es if struct.unpack_from("<H", x)[0] == 12 and struct.unpack_from("<i", x, 8)[0] == 0x80000]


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
    for n, x in (("iwin996", "spl"), ("iwin996x", "spl"), ("idin996", "eff"), ("eyeeglm3", "spl"), ("eyeeglm4", "spl"), ("iwin274", "spl"), ("spcl815", "spl")):
        (t / f"override/{n}.{x}").write_bytes(l.ler(n, x))
    antes = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
    assert {("iwin996.spl", 272, "iwin996x"), ("iwin274.spl", 232, "idshp100")} <= set(e.faltas(t)[0]) and "eyeeglm3.spl" in e.vazios(t)
    shutil.copy(LIB, t / "m/lib")
    inc = "INCLUDE ~m/lib/poderes_vazios.tph~\n"
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    for c in ("0", "1"):
        r = subprocess.run(["weidu", "m/m.tp2", "--force-install", c, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
        assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-1500:]
        tem = {p.name: p.read_bytes() for p in (t / "override").iterdir()}
        assert fogo(tem["eyeeglm3.spl"]) == [(0, 1, 6, 1, 0)] and fogo(antes["eyeeglm3.spl"]) == [(0, 0, 0, 0, 0)]
        assert sum(x != y for x, y in zip(tem["eyeeglm3.spl"], antes["eyeeglm3.spl"], strict=True)) == 3
        assert e.citados(antes["iwin274.spl"], {146, 232}) == [(232, "idshp100")] * 2 and e.citados(tem["iwin274.spl"], {146, 232}) == [(146, "spcl815")]
        assert [e.citados(x["iwin274.spl"], {9, 174, 215}) for x in (tem, antes)] == [[(9, ""), (215, "clwounh"), (174, "wif_p26")]] * 2
        tem.update({n: antes[n] for n in ("eyeeglm3.spl", "iwin274.spl")})
        assert tem.pop("iwin996x.eff") == irma[:0x30] + b"IWIN996X" + irma[0x38:] and tem == antes
        assert not [f for f in e.faltas(t)[0] if f[0].startswith("iwin")]
        assert "eyeeglm3.spl" not in e.vazios(t)


def test_so_conta_efeito_que_aplica_arquivo():
    ef = lambda op, r: struct.pack("<H18s8s20s", op, b"", r, b"")  # noqa: E731
    b = bytearray(0x72)
    struct.pack_into("<I", b, 0x6A, 0x72)
    assert e.citados(bytes(b) + ef(272, b"AURAX") + ef(146, b"MAGIA") + ef(248, b"") + ef(174, b"SOM")) == [(272, "aurax"), (146, "magia")]


def test_antes_do_texto():
    """o 2230 descreve o que o poder faz: os consertos entram antes dele"""
    o = re.search(r'ORDEM="([^"]+)"', Path(__file__).with_name("instalar_na_prova.sh").read_text(encoding="utf-8"))[1].split()
    assert o.index("2190") < o.index("2260") < o.index("2230")

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import save_vilao as s  # noqa: E402


def gam():
    g = bytearray(0x100 + 2 * 0x160 + 2 * 0x300)
    g[:8] = b"GAMEV2.0"
    struct.pack_into("<II", g, 0x20, 0x100, 2)
    struct.pack_into("<I", g, 0x54, 120)
    for i, ordem in enumerate((1, 0)):  # o protagonista e o segundo registro
        c = 0x100 + 2 * 0x160 + 0x300 * i
        struct.pack_into("<HI", g, 0x100 + 0x160 * i + 2, ordem, c)
        g[c:c + 4], g[c + 0x44], g[c + 0x27B] = b"CRE ", 120, 0x11
    return bytes(g)


def test_so_o_protagonista_e_a_reputacao_mudam(tmp_path):
    de, para = tmp_path / "de", tmp_path / "para"
    de.mkdir()
    (de / "BALDUR.gam").write_bytes(gam())
    assert s.main([str(de), str(para)]) == 0 and (de / "BALDUR.gam").read_bytes() == gam()
    a, b = gam(), (para / "BALDUR.gam").read_bytes()
    assert s.ler(b) == (1, 0x33) and len(a) == len(b)
    outro = 0x100 + 2 * 0x160
    assert a[outro:outro + 0x300] == b[outro:outro + 0x300] and sum(x != y for x, y in zip(a, b)) == 3
    assert s.main(["--ver", str(para)]) == 0 and s.main(["--ver", str(de)]) == 1 and s.main(["--ver", str(tmp_path / "nada")]) == 1
    g = bytearray(b)
    struct.pack_into("<I", g, 0x54, 80)
    (para / "BALDUR.gam").write_bytes(g)
    assert s.main(["--ver", str(para)]) == 1  # reputacao 8 na saga: a prova nao provou nada
    g[0x40:0x46] = b"IW1000"  # o cabecalho velho nao vale
    (para / "BALDUR.gam").write_bytes(g)
    assert s.main(["--ver", str(para)]) == 1
    g[0x100 + 0x160 + 0x18:0x100 + 0x160 + 0x1E] = b"IW1000"
    (para / "BALDUR.gam").write_bytes(g)
    assert s.main(["--ver", str(para)]) == 0

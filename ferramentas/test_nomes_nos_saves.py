import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nomes_nos_saves as m


def sav(*arqs):
    out = b"SAV V1.0"
    for n, d in arqs:
        z = zlib.compress(d)
        out += struct.pack("<I", len(n) + 1) + n.encode() + b"\0" + struct.pack("<II", len(d), len(z)) + z
    return out


def test_le_gam_e_dentro_do_sav(tmp_path):
    s = tmp_path / "jogo/save/000000001-Prova"
    s.mkdir(parents=True)
    (s / "BALDUR.gam").write_bytes(b"GAMEV2.0\0\0SPWI112\0\0\0UVCJ01A\0")
    (s / "BALDUR.SAV").write_bytes(sav(("ar0602.are", b"\0\0ohbrew02potn08\0\0\0\0\0"), ("default.tot", b"SOTEXTO\0")))
    (tmp_path / "jogo/override/save/x").mkdir(parents=True)
    (tmp_path / "jogo/override/save/x/baldur.gam").write_bytes(b"NAOCONTA")
    conta, ruins, n = m.ler([tmp_path])
    assert n == 1 and not ruins
    assert {"spwi112", "uvcj01a", "ohbrew02", "potn08"} <= set(conta) and "sotexto" not in conta and "naoconta" not in conta


def test_save_partido_aparece(tmp_path):
    s = tmp_path / "save/1"
    s.mkdir(parents=True)
    (s / "baldur.gam").write_bytes(b"x")
    (s / "baldur.sav").write_bytes(sav(("a.are", b"abc"))[:-3])
    assert len(m.ler([tmp_path])[1]) == 1 and m.main([str(tmp_path)]) == 1


def test_sem_save(tmp_path):
    assert m.main([str(tmp_path)]) == 2

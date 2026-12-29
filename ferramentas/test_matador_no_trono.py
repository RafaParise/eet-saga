import re
import struct
import subprocess

import poderes_bhaal as b
import provar_matador_trono as p
import pytest
from mini_weidu import COPIA, instalar


def test_comparar():
    um = ["SPIN822"]
    assert p.comparar({"novo": um, "000000014-x": um})[0] == 0
    assert p.comparar({"novo": um, "000000014-x": []})[0] == p.comparar({"novo": um * 2, "0": um})[0] == 1
    assert p.comparar({"novo": um})[0] == p.comparar({"novo": um, "0": None})[0] == 2


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_componente(tmp_path):
    instalar(tmp_path, "matador_no_trono.tph", (("ar4000", "bcs"), ("k#rembha", "spl")), ("ids",))
    m = (tmp_path / "override/uvmatad.spl").read_bytes()
    e = struct.unpack_from("<I", m, 0x6A)[0]
    assert struct.unpack_from("<H", m, 0x68)[0] == 1
    efs = [(struct.unpack_from("<H", m, x)[0], m[x + 2], struct.unpack_from("<i", m, x + 4)[0], m[x + 12], m[x + 20:x + 28].rstrip(b"\0")) for x in range(e, len(m) - 47, 48)]
    assert efs == [(172, 2, 0, 1, b"SPIN822"), (171, 2, 0, 1, b"SPIN822"), (265, 2, 1, 1, b"UVMATADO")]
    assert b.dados_e_tirados(m) == ({"spin822"}, {"spin822"})
    subprocess.run(["weidu", "--game", ".", "--use-lang", "pt_BR", "--out", ".", "override/ar4000.bcs"], cwd=tmp_path, capture_output=True, timeout=60)
    baf = (tmp_path / "ar4000.baf").read_text(encoding="utf-8", errors="replace")
    assert "AddSpecialAbility" not in baf and baf.count('"K#REMBHA"') == 1
    assert re.match(r'\s*IF\s+Global\("NEWGAME_TOB","GLOBAL",1\)\s+Global\("UVMATADO","GLOBAL",0\)\s+THEN\s+RESPONSE #100\s+ReallyForceSpellRES\("UVMATAD",Player1\)[^\n]*\s+Continue\(\)', baf)

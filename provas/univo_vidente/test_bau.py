"""bau.tph: duas lojas do tipo bolsa, vazias, sem teto, que aceitam todos os tipos de item"""
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import roteiro_consertado as rc  # noqa: E402

JOGO = Path.home() / "Jogos/_prova-pccand"
LIB = Path(__file__).with_name("lib")


def instalado(tmp, vezes=1):
    (tmp / "x.tph").write_text("OUTER_SPRINT uv_bau_nome ~Baú do Luth~\n" + (LIB / "bau.tph").read_text(encoding="utf-8"), encoding="utf-8")
    return rc.consertar(JOGO, tmp / "x.tph", (), vezes=vezes, outros=("uvbau1.sto", "uvbau2.sto"), juntos=("bag04.sto",))


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_os_dois_baus(tmp_path):
    r = instalado(tmp_path)
    for n in ("uvbau1.sto", "uvbau2.sto"):
        d = r[n][0]
        assert struct.unpack_from("<I", d, 8)[0] == 5 and struct.unpack_from("<H", d, 0x22)[0] == 32767 and struct.unpack_from("<I", d, 0x38)[0] == 0
        o, k = struct.unpack_from("<II", d, 0x2C)
        assert list(struct.unpack_from(f"<{k}I", d, o)) == list(range(74)) and o + 4 * k == len(d)

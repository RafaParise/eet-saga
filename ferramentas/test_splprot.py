import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import splprot


class L:
    def __init__(self, t):
        self.t = t

    def ler(self, n, e):
        return self.t


def test_pelo_nome():
    l = L(b"2DA V1.0\n*\nSTAT VALUE RELATION\n0_ANYONE * * *\n224_UV_INCHADA 0x103 222 223\n225_UV_NAO_INCHADA 0x104 222 223\n")
    assert (splprot.linha(l, "uv_inchada"), splprot.linha(l, "UV_NAO_INCHADA"), splprot.linha(l, "X")) == (224, 225, -1)
    assert splprot.linha(L(None), "UV_INCHADA") == -1

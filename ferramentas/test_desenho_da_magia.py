"""o desenho sai da ultima habilidade: projetil pelo projectl.ids (menos 1), 141 pelo numero, 215 pelo nome"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import desenho_da_magia as d


class L:
    def ler(self, *_):
        ef = lambda op, p2, r: struct.pack("<HBBIIBBIBB8sIIIII", op, 2, 0, 0, p2, 0, 0, 0, 100, 0, r, 0, 0, 0, 0, 0)  # noqa: E731
        b = bytearray(0x72 + 80) + ef(215, 1, b"VELHO") + ef(215, 1, b"BLESSH") + ef(141, 30, b"") + ef(12, 0, b"NADA")
        struct.pack_into("<IHI", b, 0x64, 0x72, 2, 0x72 + 80)
        for h, (q, i, p) in enumerate(((1, 0, 1), (3, 1, 95))):
            struct.pack_into("<HH", b, 0x72 + 40 * h + 0x1E, q, i)
            struct.pack_into("<H", b, 0x72 + 40 * h + 0x26, p)
        return bytes(b)


def test_desenho():
    leitura = type("R", (), {"pro": {95: "fogo"}})
    assert d.desenho(L(), leitura, "x") == ("fogo", {"blessh", "toque 30"})
    assert d.diz(("nenhum", frozenset())) == "nenhum; nada em quem recebe"

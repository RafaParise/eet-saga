"""P172 e P173: os dois conferidores reprovam quando falta e passam quando ha."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conferir_arsenal as A  # noqa: E402
import familiar_a_venda as F  # noqa: E402


def sto(tipo, itens, vende=1):
    d = bytearray(0x9C)
    d[:8] = b"STORV1.0"
    struct.pack_into("<I", d, 8, tipo)
    struct.pack_into("<I", d, 0x10, vende)
    struct.pack_into("<II", d, 0x34, 0x9C, len(itens))
    for nome, estoque in itens:
        d += nome.encode().ljust(20, b"\0") + struct.pack("<II", estoque, 0)
    return bytes(d)


def test_loja():
    p = {"scrl01", "scrl6d"}
    assert F.situacao(sto(0, [("scrl01", 1)]), p) == (0, False)
    assert F.situacao(sto(3, [("scrl01", 1), ("scrl6d", 2)]), p) == (3, True)
    assert F.situacao(sto(0, [("scrl01", 1), ("scrl6d", 0)]), p) == (0, False)  # estoque zerado nao vende
    assert F.situacao(sto(5, [("scrl01", 1)]), p) is None  # recipiente
    assert F.situacao(sto(0, [("scrl01", 1)], vende=0), p) is None
    assert F.situacao(sto(0, [("sw1h01", 1)]), p) is None


def test_pericias_sem_estilo_nem_vaga():
    t = b"2DA\n0\n   ID N D A\nLARGE 0 1 1 1\nLONGSWORD 90 1 1 1\n2HANDED 111 1 1 1\nEXTRA2 116 1 1 1\n"
    assert A.pericias(t) == {90: "LONGSWORD"}

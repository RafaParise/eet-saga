import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campos_fichas as F  # noqa: E402

TAB = {"raca": {0, 1}, "classe": {0, 2}, "sexo": {0, 1, 2}, "tendencia": {0, 0x22}}
TEM = {"bcs": {"wtasight"}, "bs": set(), "dlg": {"imoen"}, "bmp": {"nimoens"}}


def ficha():
    d = bytearray(0x2D4)
    struct.pack_into("<ii", d, 8, 1, 1)
    struct.pack_into("<HH", d, 0x24, 8, 8)
    d[0x270:0x276] = bytes((255, 1, 1, 2, 0, 2))
    d[0x27B] = 0x22
    for p in (0x238, 0x23A, 0x23B, 0x23C, 0x23D, 0x23E):
        d[p] = 10
    d[0x54:0x59] = b"\x0a" * 5
    struct.pack_into("<i", d, 0xA4 + 4 * 74, 1)
    d[0x2CC:0x2D1] = b"IMOEN"
    return d


def ver(d, **k):
    return [c for c, _ in F.examinar(bytes(d), TAB, TEM, lambda n: "x" if n == 1 else "", **k)]


def test_ficha_boa():
    assert ver(ficha(), recrutavel=True) == []


def test_cada_defeito_aparece():
    d = ficha()
    struct.pack_into("<ii", d, 8, -1, -1)
    struct.pack_into("<HH", d, 0x24, 0, 0)
    d[0x275], d[0x27B], d[0x238] = 0, 0x99, 0
    d[0x54:0x59] = bytes(5)
    d[0x248:0x24C] = b"NADA"
    d[0x2CC:0x2D1] = b"SUMIU"
    d[0x34:0x38] = b"FOTO"
    struct.pack_into("<i", d, 0xA4 + 4 * 74, -1)
    assert ver(d, recrutavel=True) == ["nome", "sexo", "tendencia", "vida", "atributos", "protecao", "roteiro", "dialogo", "retrato", "biografia"]
    assert "biografia" not in ver(d)


def test_motivo_por_prefixo():
    assert F.motivo({"nome": {"uv*": "nosso"}}, "nome", "uvx") == "nosso"
    assert F.motivo({}, "nome", "uvx") is None

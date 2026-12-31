"""o conferente da passagem dos Fossos acusa item sumido, fora do lugar e dobrado (sem abrir o jogo)"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_fossos_da_equipe as p  # noqa: E402


def gam(n):
    d = bytearray(0x40)
    struct.pack_into("<II", d, 0x20, 0x40, n)
    return bytes(d + b"".join(bytes(0xC0) + f"p{i}".encode().ljust(32, b"\0") + bytes(p.PESSOA - 0xE0) for i in range(n)))


def test_trocar_fichas_nao_anda_nada():
    velho = gam(2)
    novo = p.trocar_fichas(velho, [b"AAAA", b"BBBBBB"])
    assert p.equipe(novo) == [("p0", b"AAAA"), ("p1", b"BBBBBB")]
    assert len(novo) == len(velho) + 10


def test_acusa_sumido_trocado_e_dobrado(monkeypatch):
    corpo = {b"A": {9: "uv1arco"}, b"B": {6: "uv2elmo"}, b"C": {}, b"D": {6: "uv2elmo", 20: "uv1arco"}, b"E": {7: "uv2elmo"}}
    monkeypatch.setattr(p.pi, "no_corpo", lambda cre: corpo[cre])
    certo = [{9: "uv1arco"}, {6: "uv2elmo"}]
    ver = lambda *f: p.fora_do_lugar(certo, p.trocar_fichas(gam(2), f))
    assert ver(b"A", b"B") == []
    assert len(ver(b"A", b"C")) == 2  # sumiu: fora do lugar e 0 vezes
    assert ver(b"A", b"D") == ["uv1arco: 2 vezes na equipe"]
    assert len(ver(b"A", b"E")) == 1

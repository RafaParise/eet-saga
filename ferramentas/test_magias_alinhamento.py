"""test_magias_alinhamento.py - 2290 parte 14 com o WeiDU de verdade: os nove textos, a salvaguarda do brilho, so inimigo declarado na 505, e rodar de novo nao muda nada"""
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor  # noqa: E402
from mini_weidu import instalar  # noqa: E402
from test_gerar_arremesso import COPIA  # noqa: E402

NOMES = {0x11: 1102, 0x13: 1103, 0x12: 1104, 0x21: 1105, 0x22: 1106, 0x23: 1107, 0x31: 1108, 0x32: 1109, 0x33: 1110}
MAGIAS = ("spwi208", "sppr209", "uvba05a6", "sppr505")


def efeitos(d):
    o = struct.unpack_from("<I", d, 0x6A)[0]
    return [d[k:k + 48] for k in range(o, len(d), 48)]


def ver(e):
    return struct.unpack_from("<H", e)[0], *struct.unpack_from("<ii", e, 4), e[0x14:0x1C].split(b"\0")[0].decode().lower()


@pytest.fixture(scope="module")
def feito(tmp_path_factory):
    t = tmp_path_factory.mktemp("alin") / "a"
    t.mkdir()
    j = Leitor(COPIA)
    if b"UVALIN" in j.ler("spwi208", "spl"):
        pytest.skip("a copia ja tem a parte 14: quem confere e a leitura")
    l = instalar(t, "magias_alinhamento.tph", [(n, "spl") for n in (*MAGIAS, "spin633") if j.ler(n, "spl")])  # copia de antes do 2050 nao tem a do bardo
    return t, l


def test_nove_textos_um_por_alinhamento(feito):
    t, _ = feito
    es = efeitos((t / "override/uvalin.spl").read_bytes())
    assert ver(es[0]) == (318, 0, 142, "uvalin") and len(es) == 10
    assert [ver(e) for e in es[1:]] == [(326, 0, 0, f"uval{s}") for s in range(1102, 1111)]
    for s in NOMES.values():
        *trava, fim = efeitos((t / f"override/uval{s}.spl").read_bytes())
        assert ver(fim) == (139, s, 0, "") and fim[2] == 2 and len(trava) in (2, 3)
        assert all(ver(e)[0] == 318 and ver(e)[3] == f"uval{s}" and e[2] == 2 for e in trava)
    assert not list((t / "override").glob("uval*.eff"))  # sem 177: ele fica preso na criatura


def test_as_magias_so_ganham_um_efeito(feito):
    t, l = feito
    for n in (m for m in MAGIAS if l.ler(m, "spl")):
        antes, agora = efeitos(l.ler(n, "spl")), efeitos((t / f"override/{n}.spl").read_bytes())
        assert agora[:-1] == antes, n
        e = agora[-1]
        if n == "sppr505":
            assert ver(e) == (326, 255, 102, "uvalin")
        else:
            brilho = next(x for x in antes if ver(x)[0] == 115)
            assert ver(e) == (146, 1, 1, "uvalin") and e[0x24:0x2C] == brilho[0x24:0x2C] and e[2] == brilho[2], n
    assert (t / "override/spin633.spl").read_bytes() == l.ler("spin633", "spl")

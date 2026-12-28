import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_arremesso_luta as m  # noqa: E402


class Livro:
    def ler(self, _n, _t):
        return b"CRE V1.0" + bytes(0x2D4 - 8)


def test_alvos_cobrem_tipos_e_elementos():
    x = m.alvos()
    assert len(x) == 32 and len({n for n, *_ in x}) == 32
    assert [(t, c) for _n, t, c, _i in m.alvos("b")] == [("b", c) for c in m.CASOS]
    assert {i[5:] for _n, _t, c, i in x if c == "elemento"} == set(m.RESISTE)


def test_ficha_do_alvo():
    b = m.ficha_alvo(Livro(), "uvmt01", "imune", "f")
    assert len(b) == 0x2D4 + 48 and b[0x2D4:0x2E0] == bytes((120, 0, 1, 0, 2, 0, 0, 0, 0, 0, 0, 0))
    b = m.ficha_alvo(Livro(), "uvmt03", "elemento", "f")
    assert b[0x59] == b[0x5E] == 0 and {b[o] for o in (0x5A, 0x5B, 0x5C, 0x5D, 0x5F, 0x60, 0x61, 0x62, 0x63)} == {100}


def test_comparar():
    lista = m.alvos()
    certo = {n: 400 if c == "imune" else 350 for n, _t, c, _i in lista}
    assert m.comparar(certo, lista)[1] == []
    assert len(m.comparar({n: 400 for n in certo}, lista)[1]) == 24
    assert len(m.comparar({n: 350 for n in certo}, lista)[1]) == 8
    assert m.comparar({}, lista)[1][0].startswith("SEM PROVA")

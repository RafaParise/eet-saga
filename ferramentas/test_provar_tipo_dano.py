import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_tipo_dano as m  # noqa: E402
import provar_arremesso_luta as al  # noqa: E402


class Livro:
    def ler(self, _n, _t):
        return b"CRE V1.0" + bytes(0x2D4 - 8)


def test_alvos_e_ficha():
    x = m.alvos()
    assert len({n for n, *_ in x}) == 10 and all(len(n) <= 8 and t in al.TIPOS for n, t, *_ in x)
    b = m.ficha_alvo(Livro(), "uvtdx0", "x", "livro")
    assert [b[o] for o in range(0x60, 0x64)] == [100, 0, 0, 0] and b[0x46] == 10
    b = m.ficha_alvo(Livro(), "uvtdx1", "x", "projetil")
    assert [b[o] for o in range(0x60, 0x64)] == [0, 0, 0, 100]


def test_comparar():
    x = m.alvos()
    certo = {n: 400 if c == "livro" else 350 for n, _t, c, _i in x}
    assert m.comparar(certo, x)[1] == []
    assert len(m.comparar({n: 750 - q for n, q in certo.items()}, x)[1]) == 10
    assert len(m.comparar({}, x)[1]) == 10


def test_fases_cabem():
    assert "luta 9." in str(al.fases(m.alvos(), 15000)) and "luta.9[.]" in al.passos(m.alvos())

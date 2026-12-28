"""o juiz da base das armas do Icewind Dale 2, com ITM de mentira"""
import struct

import pytest

import base_armas_iwd2 as m


def itm(pericia, cat, golpes, enc=0, duas=False, larga=True):
    """golpes = [(tipo, dados, faces, bonus, acerto)]"""
    b = bytearray(0x72 + 0x38 * len(golpes))
    b[:8] = b"ITM V1  "
    struct.pack_into("<IH", b, 0x18, 2 * duas + 4 * larga, cat)
    b[0x31] = pericia
    struct.pack_into("<IIH", b, 0x60, enc, 0x72, len(golpes))
    for i, (tipo, n, f, bonus, acerto) in enumerate(golpes):
        p = 0x72 + 0x38 * i
        b[p], b[p + 0x18] = tipo, n
        struct.pack_into("<hB", b, p + 0x14, acerto, f)
        struct.pack_into("<h", b, p + 0x1A, bonus)
    return bytes(b)


class Falso:
    def __init__(self, extra):
        self.d = dict(extra)
        for (pericia, cat, duas, modo), (_, i, _) in m.BASE.items():
            n, f, s = {"blun04": (1, 6, 1), "blun02": (1, 6, 1), "hamm01": (1, 4, 1), "ax1h04": (1, 6, 1)}.get(i, (1, 8, 0))
            self.d.setdefault(i, itm(pericia, cat, [(1 if modo == "corpo" else 2, n, f, s, 0)], duas=duas))

    def ler(self, i, _):
        return self.d.get(i, b"")

    def txt(self, _):
        return "Dano: 1d6 +2"


@pytest.mark.parametrize("golpe, enc, comum, classe, devia", [
    ((1, 6, 2, 2), 2, (1, 6, 1), m.FALTA, 3), ((1, 6, 3, 2), 2, (1, 6, 1), m.IGUAL, 3), ((1, 6, 0, 0), 5, (1, 6, 1), m.FALTA, 1),  # encanto 5 so para acertar
    ((1, 6, 5, 5), 4, (1, 6, 1), m.FALTA, 6), ((1, 6, 0, 1), 0, (1, 6, 1), m.FALTA, 1), ((1, 6, 1, 1), 0, (1, 6, 1), m.IGUAL, 1),  # obra-prima
    ((1, 8, 1, 1), 5, (1, 8, 0), m.IGUAL, 1), ((1, 8, 6, 0), 3, (1, 8, 0), m.JULGAR, None), ((1, 6, 0, 1), 1, (1, 6, 0), m.JULGAR, None), ((1, 4, 2, 1), 1, (1, 6, 1), m.DADO, None)])
def test_o_juiz(golpe, enc, comum, classe, devia):
    assert m.julgar(("corpo", *golpe), enc, comum) == (classe, devia)


def test_de_perto_a_de_arremesso_e_comparada_com_a_de_arremesso():
    l = Falso({"uvx1": itm(92, 25, [(2, 1, 6, 1, 1), (1, 1, 6, 1, 1)], enc=1), "uvx2": itm(101, 17, [(1, 1, 6, 2, 2)], enc=2), "uvarco": itm(104, 15, [(4, 0, 0, 0, 0)]), "uvnada": itm(94, 99, [(1, 1, 6, 0, 0)])})
    linhas, fora = m.medir(l, ["uvx1", "uvx2", "uvarco", "uvnada"], {"uvx2": ["uvj9"]})
    assert [(x["tipo"], x["classe"], x["devia"]) for x in linhas] == [("machado de arremesso", m.FALTA, "1d6+2")] * 2 + [("maça", m.FALTA, "1d6+3")]
    assert linhas[2]["copias"] == ["uvj9"] and set(fora) == {"lançador: o dado está na munição", "tipo sem arma comum"}
    p = m.pagina(linhas, fora, {})
    assert "| `uvx2` |" in p and "| maça | 1d6+1 | 1d6+1 | 1 |  | 1 |" in p


def test_sem_arma_comum_nao_mede():
    with pytest.raises(LookupError):
        m.medir(Falso({"blun04": itm(101, 17, [(1, 1, 6, 1, 0)], enc=1)}), [], {})

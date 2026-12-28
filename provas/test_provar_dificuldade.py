"""provar_dificuldade: a prova aplica a forma do nivel de quem lanca, e devolve os arquivos do jogo"""
import struct

import pytest

import provar_dificuldade as m


def magia(*formas):
    """um .spl minimo: [(nivel minimo, byte que distingue a forma)]"""
    b = bytearray(0x72)
    struct.pack_into("<IH", b, 0x64, 0x72, len(formas))
    for nivel, marca in formas:
        f = bytearray(40)
        struct.pack_into("<H", f, 0x10, nivel)
        f[0x1E] = marca
        b += f
    return bytes(b)


def formas(b):
    return [(struct.unpack_from("<H", b, 0x72 + 40 * i + 0x10)[0], b[0x72 + 40 * i + 0x1E]) for i in range(struct.unpack_from("<H", b, 0x68)[0])]


def test_todas_viram_a_forma_do_nivel():
    b = magia((1, 7), (6, 8), (15, 9), (20, 10), (25, 11))
    assert formas(m.na_forma(b, 20)) == [(1, 10), (6, 10), (15, 10), (20, 10), (25, 10)]
    assert formas(m.na_forma(b, 14)) == [(1, 8), (6, 8), (15, 8), (20, 8), (25, 8)]
    assert len(m.na_forma(b, 20)) == len(b)


def test_forma_unica_ou_nenhuma_nao_muda():
    for b in (magia((1, 7)), magia(), magia((25, 1))):
        assert m.na_forma(b, 20) == b


class Falso:
    def __init__(self, z):
        self.z = z

    def ler(self, n, _t):
        """como o Leitor da EET: so nome em minusculas acha o arquivo; em maiusculas vem o de fabrica"""
        return self.z.get(n) if n == n.lower() else magia((1, 99), (15, 98))


def test_devolve_bytes_e_data_e_apaga_o_que_criou(tmp_path):
    ov = tmp_path / "override"
    ov.mkdir()
    b = magia((1, 7), (15, 9))
    (ov / "Um.SPL").write_bytes(b)
    antes = (ov / "Um.SPL").stat().st_mtime_ns
    with pytest.raises(RuntimeError), m.nas_formas(tmp_path, Falso({"dois": b, "tres": magia((1, 1))}), {"UM", "DOIS", "TRES"}):
        assert formas((ov / "Um.SPL").read_bytes()) == formas((ov / "DOIS.spl").read_bytes()) == [(1, 9), (15, 9)]
        assert sorted(x.name for x in ov.iterdir()) == ["DOIS.spl", "Um.SPL"]  # a de uma forma so nao se toca
        raise RuntimeError("a partida caiu")
    assert [x.name for x in ov.iterdir()] == ["Um.SPL"]
    assert (ov / "Um.SPL").read_bytes() == b and (ov / "Um.SPL").stat().st_mtime_ns == antes

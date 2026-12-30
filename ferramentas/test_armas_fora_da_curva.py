"""P340: a conta de perto le o que a arma da e nao se engana com o que so vale contra uma raca"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import armas_fora_da_curva as a  # noqa: E402

TABS = {"wspecial": {"5": {"HIT": "3", "DAMAGE": "5"}}, "wspatck": {"5": {"LEVEL1": "1", "20": "1"}}}
SEM = {"corte": 0, "esm": 0, "perf": 0, "dist": 0}


def efeito(op, p1=0, p2=0, alvo=2, parte=100, salva=0, mais=0):
    e = bytearray(0x30)
    struct.pack_into("<HBBiIBB", e, 0, op, alvo, 0, p1, p2, 0, 0)
    e[0x12] = parte
    struct.pack_into("<Ii", e, 0x24, salva, mais)
    return bytes(e)


def espada(vestir=(), golpe=()):
    d = bytearray(0x72 + 0x38)
    d[:4], d[0x31] = b"ITM ", 90
    struct.pack_into("<I", d, 0x18, 4)
    struct.pack_into("<IIHIHH", d, 0x60, 3, 0x72, 1, 0xAA, 0, len(vestir))
    d[0x72], d[0x72 + 2], d[0x72 + 0x16], d[0x72 + 0x18] = 1, 1, 8, 1
    struct.pack_into("<hHHH", d, 0x72 + 0x1A, 3, 3, len(golpe), len(vestir))
    return bytes(d) + b"".join(vestir) + b"".join(golpe)


def mede(d, nivel=20):
    x = a.de_perto(d, [10] * 5, 100, lambda f: (7, 14) if f == 25 else (1, 2))
    return a.por_rodada(x, x["golpes"][0], nivel, TABS, [(0, 0, 1)], SEM, 1)


def test_o_que_a_arma_da():
    base = mede(espada())[0]
    assert mede(espada([efeito(1, 1)]))[0] > base * 1.2            # um ataque a mais
    assert mede(espada([efeito(1, 1, 3)]))[0] < base / 2            # ataques fixos em 1
    assert mede(espada([efeito(44, 25, 1)]))[0] > base * 1.4        # Forca 25
    assert mede(espada([], [efeito(55, 199, 4)]))[0] == base        # so mata uma raca
    assert mede(espada([], [efeito(13)]))[0] > base * 2             # mata qualquer um
    assert mede(espada([], [efeito(13, salva=1)]))[0] < mede(espada([], [efeito(13)]))[0]


def test_quem_para():
    assert mede(espada())[1] == 0
    livre, com = mede(espada([], [efeito(175)]))[1], mede(espada([], [efeito(175, salva=1, mais=4)]))[1]
    assert 1 > livre > com > 0


def test_ninguem_nasce_com_cinco_pontos():
    import armas_fora_da_curva as af
    assert [af.pontos(n) for n in (1, 7, 30)] == ["2", "5", "5"]

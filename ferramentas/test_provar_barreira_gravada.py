import struct

import provar_barreira_gravada as b


def ficha(vezes, ligado=False, presas=None):
    """efeitos do protagonista: {magia: vezes que entrou}"""
    out = [(142, 0, b.ICONE, 9, 0, n) for n, k in vezes.items() for _ in range(k)]
    out += [(b.BARREIRAS[n][0], b.UVESTADO, b.TEM_ESTADO, 1, 0, n) for n in presas or ()]
    return out + ([(328, 0, b.UVESTADO, 9, 0, b.LIGA)] if ligado else [])


def quatro(um=b.CERTO, zero=b.CERTO, ligado=(False, False, True, False)):
    return [ficha({n: (um if t else zero)[k] for n, (_, t) in b.BARREIRAS.items()}, ligado[k]) for k in range(4)]


def test_certo_cega_e_sem_prova():
    assert b.julgar(quatro())[0] == 0
    s, t = b.julgar(quatro(um=(1, 2, 2, 2)))
    assert s == 1 and "318, 324" in t[-1]
    assert b.julgar(quatro(um=(1, 1, 1, 1)))[0] == 1
    assert b.julgar(quatro(zero=(1, 2, 3, 4)))[0] == 2                  # o controle nao barrou: nao prova
    assert b.julgar(quatro(ligado=(False,) * 4))[0] == 2                # o estado nunca ligou
    assert b.julgar(quatro(ligado=(False, False, True, True)))[0] == 2  # nunca desligou: o 2 da ultima seria o certo
    assert b.julgar([*quatro()[:3], None])[0] == 2


def test_so_uma_das_duas_cega():
    saves = quatro()
    saves[3] = ficha({"UVTB180": 3, "UVTB181": 2, "UVTB240": 3, "UVTB241": 3})
    s, t = b.julgar(saves)
    assert s == 1 and t[-1].endswith(": 318")


def test_as_magias_so_diferem_na_barreira():
    m = b.magias()
    assert set(m) == {*b.BARREIRAS, b.LIGA, b.DESLIGA} and all(len(n) <= 8 for n in m)
    for n, (op, t) in b.BARREIRAS.items():
        x = m[n]
        assert struct.unpack_from("<i", x, 8)[0] > 0  # sem nome a 324 derruba o jogo ao barrar
        formas, oe = struct.unpack_from("<H", x, 0x68)[0], struct.unpack_from("<I", x, 0x6A)[0]
        assert formas == 1 and len(x) == oe + 2 * 48 and struct.unpack_from("<HH", x, 0x72 + 0x1E) == (2, 0)
        assert struct.unpack_from("<HBBiiB", x, oe) == (op, 2, 0, b.UVESTADO, b.TEM_ESTADO, t)
        assert x[oe + 0x14:oe + 0x1C].rstrip(b"\0").decode() == n
        assert struct.unpack_from("<H", x, oe + 48)[0] == 142 and x[oe + 48 + 12] == 9
    oe = struct.unpack_from("<I", m[b.LIGA], 0x6A)[0]
    assert struct.unpack_from("<I", m[b.LIGA], oe + 0x2C)[0] == 1


def test_a_ordem_das_doses():
    lua = [x for _, x in b.fases()]
    onde = lambda t: [k for k, x in enumerate(lua) if t in x]  # noqa: E731
    assert len(onde("SaveGame(1)")) == 4 and all(len(onde(n)) == 4 for n in b.BARREIRAS)
    g = onde("SaveGame(1)")
    assert g[1] < onde(b.LIGA)[0] < g[2] < onde(b.DESLIGA)[0] < g[3]

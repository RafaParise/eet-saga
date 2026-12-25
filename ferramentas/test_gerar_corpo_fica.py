import struct

import gerar_corpo_fica as gf


def passa(b, tem, igual, difere):
    """o corpo que a magia da a quem tem estes estados (None = barrada)"""
    es = gf.efeitos(b)
    for e in es:
        if e[0] == 318 and ((e[3] in tem) == (e[4] == igual)):
            return None
    return next(e[3] for e in es if e[0] == 53)


def test_cada_marca_devolve_so_o_corpo_dela():
    marca = {0x6000 + i: i for i in range(1, 233)}
    estado = list(range(202, 210))
    m = gf.magias(marca, estado, 76, 210)
    for corpo, n in list(marca.items())[::13] + [(0x6000 + 232, 232)]:
        dados = [e[10].rstrip(b"\0").decode() for e in gf.efeitos(m[f"UVB{n:03d}"]) if e[0] == 146]
        tem = {gf.efeitos(m[x])[0][4] for x in dados}
        saiu = [passa(m[f"UVC{i:03d}"], tem, 76, 210) for i in marca.values()]
        assert [x for x in saiu if x] == [corpo]
    assert not any(passa(m[f"UVC{i:03d}"], set(), 76, 210) for i in marca.values())  # sem marca, ninguem muda
    assert len([e for e in gf.efeitos(m["UVCORPO"]) if e[0] == 146]) == 232


def test_marca_nunca_muda():
    a = gf.marcas([10, 20], {})
    assert a == {10: 1, 20: 2}
    assert gf.marcas([5, 20, 10], a) == {10: 1, 20: 2, 5: 3}


def test_linhas_da_tabela():
    assert gf.linhas_2da("2DA V1.0\n0\n STAT VALUE RELATION\n0_EA>=0 1 0 4\n1_EA>=0 1 0 4\n2_SPLSTATE=n 0x112 -1 1\n") == ["EA>=0", "EA>=0", "SPLSTATE=n"]

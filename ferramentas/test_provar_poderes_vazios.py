"""2260: o juiz da partida aceita os tres poderes certos, reprova cada um que nao faz nada e nao aprova ficha que sumiu."""
import struct

import provar_poderes_vazios as p


def f(vida):
    b = bytearray(0x30)
    struct.pack_into("<h", b, 0x24, vida)
    return bytes(b)


def saves(aura=14, flecha=3, cura=True):
    ini, fim = {}, {}
    for q in (*p.VOLTA, *p.LONGE):
        ini[q], fim[q] = f(400), f(400 - aura * q.startswith("uvqp"))
    for i in range(p.ARQUEIROS):
        ini[f"uvqb{i}"], fim[f"uvqb{i}"] = f(400), f(400 - flecha)
    for g, (nivel, n) in enumerate(p.MONGES.items()):
        for i in range(n):
            ini[f"uvqm{g}{i}"], fim[f"uvqm{g}{i}"] = f(40), f(40 + 2 * nivel * cura)
    return ini, fim, {"uvqs0": p.SALAMANDRA, **p.LONGE, **{n: (p.SALAMANDRA[0] + x, p.SALAMANDRA[1] + y) for n, (x, y) in p.VOLTA.items()}}


def errados(*s):
    return [x for ok, x in p.julgar(*s) if ok is False]


def test_o_juiz():
    assert not errados(*saves()) and all(ok for ok, _ in p.julgar(*saves()))
    assert len(errados(*saves(aura=0))) == 1 and len(errados(*saves(flecha=0))) == 1 and len(errados(*saves(flecha=9))) == 1 and len(errados(*saves(cura=False))) == 3
    ini, fim, onde = saves()
    assert [ok for ok, _ in p.julgar(ini, fim, {**onde, "uvqp1": (900, 800)})].count(None) == 1  # empurrado para longe: sem prova, nao erro
    del fim["uvqp0"]
    assert [ok for ok, _ in p.julgar(ini, fim, onde)].count(None) == 1

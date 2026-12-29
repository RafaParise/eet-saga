import struct

import provar_chamados as p
from test_provar_poderes_lancados import cre


def ficha(vida, *efs, nivel=5, cheia=None):
    b = bytearray(cre(vida, *efs))
    b[0x234] = nivel
    struct.pack_into("<h", b, 0x26, cheia or vida)
    return bytes(b)


def ef(op, p1, fonte):
    return (op, p1, 0, 9, 0, fonte)


AURA = ef(272, 6, "UVTD06A")


def invocador(mais=10, aliado=0, aura=(AURA,), marca=True):
    return {"a": ficha(300, *aura), "b": ficha(300 + aliado)}, [("OLF", ficha(30 + mais, *[ef(328, 0, "UVTD06V")] * marca))]


def test_invocador():
    j = lambda *c: p.julgar_chamado("Invocador poderoso", "uvtd06a", 6, list(c))  # noqa: E731
    antes, bom = invocador(0, marca=False), invocador()
    assert j(antes, bom, bom, bom)[:2] == ([], [])
    assert "o jogo caiu" in j(antes, bom)[0][0]
    assert "de 30 a 50" in j(antes, bom, bom, invocador(20))[0][0]  # somou
    assert j(antes, bom, bom, invocador(8))[0] and j(antes, bom, bom, invocador(0))[0]
    assert "nao foi chamado" in j(antes, bom, bom, invocador(aliado=10))[0][0]
    assert "sem a aura" in j(antes, bom, bom, invocador(aura=()))[0][0]
    assert j(bom, bom, bom, bom)[1] and j(antes, bom, bom, (bom[0], []))[1]  # sem a base, ou sem animal, nao prova nada


def espirito(bicho, aliado=280, aura=(ef(272, 6, "UVTD01B"),)):
    v = (18, 15, 0, 0, 99, "UVTD01")  # com prazo
    return {"a": ficha(300, v, *aura), "b": ficha(aliado, v)}, [("OLF", ficha(bicho, v, cheia=30))]


def test_aura_do_espirito():
    j = lambda *c: p.julgar_chamado("Aura do espírito", "uvtd01", 10, list(c))  # noqa: E731
    e = espirito
    assert j(e(45), e(30), e(35), e(45))[:2] == ([], [])
    assert j(e(45), e(30), e(30), e(30))[0]  # ninguem curado
    assert j(e(45), e(30), e(33), e(38))[0]  # curou o que nao e a regra
    assert j(e(45), e(30), e(35), e(40, aliado=290))[0]  # curou quem nao foi chamado
    assert "sem a aura" in j(e(45), e(30), e(35), e(45, aura=()))[0][0]
    assert j(e(45), e(45), e(45), e(45))[1]  # nao foi ferido


def test_quebra():
    esc, marca = ef(0, 6, "SPWI102"), ef(248, 0, "UVWS03")
    def g(a, c, vida=300):
        return {"uvza00": ficha(300, *a), "uvzc00": ficha(vida, *c)}
    antes = g([marca], [esc])
    j = lambda n, a, z: p.julgar_quebra([n], [a, a, a, z])  # noqa: E731
    assert j(30, antes, g([], []))[:2] == ([], [])
    assert j(30, antes, g([], [esc]))[0]  # acertou e nao dissipou
    assert j(30, antes, g([marca], [esc]))[1]  # nao acertou: sem prova
    assert j(None, g([], [esc]), g([], [], 280))[0]  # caiu sem o poder: a prova nao presta
    assert j(None, g([], [esc]), g([], [esc], 280))[:2] == ([], [])
    assert j(6, antes, g([], [esc]))[1] and "caiu" in p.julgar_quebra([6], [antes])[0][0]


def test_cena_separa_os_animais_por_druida():
    f = bytearray(ficha(10))
    f[0x271] = p.ANIMAL
    gente = [("A", "uvza00", 1000, 1000, ficha(1)), ("A", "uvza01", 2000, 1000, ficha(1)), ("OLF", "lobo", 1100, 1000, bytes(f)), ("OLF", "lobo", 1900, 1000, bytes(f)), ("GOB", "x", 1010, 1000, ficha(1))]
    assert [len(p.cena(gente, i)[1]) for i in (0, 1)] == [1, 1] and set(p.cena(gente, 0)[0]) == {"a"}

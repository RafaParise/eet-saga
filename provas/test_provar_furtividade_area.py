"""a prova da furtividade por area: o que conta como natureza e o que reprova"""
import provar_furtividade_area as m

MARCAS = [455, 471, 463, 416, 384, 471]  # ar livre, floresta, cidade, masmorra, interior sem tipo


def lidos(valores):
    return {(k, n): (v, v) for k, v in enumerate(valores) for n in range(2)}


def test_natureza():
    assert [m.natureza(x) for x in MARCAS] == [True, True, False, False, False, True]


def test_julgar():
    certo = [80, 80, 40, 40, 40, 80]
    assert m.julgar(lidos(certo), MARCAS, True) == ([], [])
    assert m.julgar(lidos([80] * 6), MARCAS, False) == ([], [])
    assert len(m.julgar(lidos([80] * 6), MARCAS, True)[0]) == 3  # a aura nao fez nada
    assert m.julgar(lidos([80, 80, 40, 20, 10, 80]), MARCAS, True)[0]  # somou a cada volta
    assert m.julgar(lidos([80, 80, 40, 40, 40, 40]), MARCAS, True)[0]  # nao devolveu na floresta
    assert m.julgar({}, MARCAS, True)[1] and m.julgar(lidos([0] * 6), MARCAS, True)[1]


def test_log_e_tabela():
    assert m.ler_log(["le 2 1 40 41 .", "x"]) == {(2, 1): (40, 41)}
    tabela, linha = m.condicoes("2DA V1.0\n0xffff\n STAT VALUE RELATION\n0_A 1 2 3\n")
    assert linha == {"CIDADE": 1, "MASMORRA": 2, "FECHADO": 3} and len(tabela.splitlines()) == 7


def test_roteiro_le_em_cada_parada():
    f = [x for _, x in m.fases(lambda x: x, True)]
    assert sum("'le " in x for x in f) == len(m.ESPERAS) * len(m.CAMINHO) and any("UVTERR1" in x for x in f) and not any("UVTERR1" in x for _, x in m.fases(lambda x: x, False))


def test_area_vazia_guarda_a_marca():
    b = bytearray(b"\xff" * 0x11C)
    b[0x48:0x4A] = bytes((0xA0, 1))
    v = m.vazia(b)
    assert v[0x48:0x4A] == b[0x48:0x4A] and v[0x58:0x5C] == bytes(4) and v[0x64:0x68] == bytes(4) and len(v) == len(b)

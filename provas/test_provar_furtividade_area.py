"""a prova da furtividade por area: o que conta como natureza e o que reprova"""
import provar_furtividade_area as m

MARCAS = [455, 471, 463, 416, 384, 471]  # ar livre, floresta, cidade, masmorra, interior sem tipo


def lidos(valores):
    return {(k, n): (v, v) for k, v in enumerate(valores) for n in range(3)}


def test_natureza():
    assert [m.natureza(x) for x in MARCAS] == [True, True, False, False, False, True]


def test_julgar():
    certo = [80, 80, 40, 40, 40, 80]
    assert m.julgar(lidos(certo), MARCAS, "aura") == ([], [])
    assert m.julgar(lidos([80] * 6), MARCAS, "controle") == ([], [])
    assert len(m.julgar(lidos([80] * 6), MARCAS, "aura")[0]) == 6  # a aura nao fez nada
    assert m.julgar(lidos([80, 80, 40, 20, 10, 80]), MARCAS, "aura")[0]  # somou a cada volta
    assert m.julgar(lidos([80, 80, 40, 40, 40, 40]), MARCAS, "aura")[0]  # nao devolveu na floresta
    assert m.julgar({}, MARCAS, "aura")[1] and m.julgar(lidos([0] * 6), MARCAS, "aura")[1]


def test_log_e_tabela():
    assert m.ler_log(["le 2 1 40 41 10 0 .", "x"]) == {(2, 1): (50, 41)}
    tabela, linha = m.condicoes("2DA V1.0\n0xffff\n STAT VALUE RELATION\n0_A 1 2 3\n")
    assert linha == {"CIDADE": 1, "MASMORRA": 2, "FECHADO": 3} and len(tabela.splitlines()) == 7


def test_roteiro_le_em_cada_parada():
    f = [x for _, x in m.fases(lambda x: x, "aura")]
    assert sum("'le " in x for x in f) == len(m.ESPERAS) * len(m.CAMINHO) and any("UVTERR1" in x for x in f) and not any("UVTERR1" in x for _, x in m.fases(lambda x: x, "controle"))


def test_area_vazia_guarda_a_marca():
    b = bytearray(b"\xff" * 0x11C)
    b[0x48:0x4A] = bytes((0xA0, 1))
    v = m.vazia(b)
    assert v[0x48:0x4A] == b[0x48:0x4A] and v[0x58:0x5C] == bytes(4) and v[0x64:0x68] == bytes(4) and len(v) == len(b)


def test_terreno():
    marcas = [455, 463, 384, 416, 416, 384, 471]
    j = lambda v: m.julgar(lidos(v), marcas, "terreno")[0]  # noqa: E731
    assert j([80, 90, 90, 40, 90, 40, 80]) == []
    assert j([80, 90, 90, 40, 40, 40, 80])  # a troca nao valeu
    assert j([80, 40, 90, 40, 90, 40, 80])  # a aura antiga segue ativa na cidade
    assert j([80, 90, 90, 40, 90, 40, 90])  # o ganho foi junto para a floresta


def test_cada_aura_tira_as_outras():
    a = m.arquivos(lambda n, t: b"x\n0xffff\n S V R\n0_A 1 2 3\n" if t == "2da" else bytes(400), bytes(0x110))
    assert all(x in a["uvterrs.spl"] for x in (b"UVTERR1", b"UVTERRC", b"UVTERR3", b"UVTERR4", b"UVTERES")) and b"UVTERVS" in a["uvteres.eff"]


def test_kit():
    marcas = [455, 416, 471]
    assert m.julgar(lidos([100, 50, 100]), marcas, "kit2")[0] == []
    assert m.julgar(lidos([100, 60, 100]), marcas, "kit")[0]  # o bonus do kit escapou da metade
    assert any("UVTERRK" in x for _, x in m.fases(lambda x: x, "kit2"))
    assert m.julgar(lidos([95, 48, 95]), marcas, "feras2")[0] == [] and m.julgar(lidos([95, 55, 95]), marcas, "feras2")[0]
    assert [m.caminho(q)[0][2] for q in ("kit", "kit2", "feras2")] == ["SPCL331", "SPCL331", "SPCL341"]

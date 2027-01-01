"""provar_morto_na_viagem: o que a comparação cobra"""
import provar_morto_na_viagem as m

A = {"antes": "BG1000", "chegada": "ID1006", "volta": "BG1000"}


def caso(**muda):
    return {p: {m.MORTA: muda.get(p, [(False, a, m.ida.FAMILIAR, True, 0)])} for p, a in A.items()}


def test_certo_e_cada_defeito():
    assert m.comparar(caso(), A) == []
    assert "0 vezes" in m.comparar(caso(chegada=[]), A)[0]
    assert "ficou em BG1000" in m.comparar(caso(chegada=[(False, "BG1000", 3, True, 0)]), A)[0]
    assert "sozinha" in m.comparar(caso(volta=[(False, "BG1000", 3, False, 0)]), A)[0]
    assert "2 vezes" in m.comparar(caso(volta=[(False, "BG1000", 3, True, 0)] * 2), A)[0]
    assert m.comparar(caso(antes=[(False, "BG1000", 128, True, 0)]), A)[0].startswith("SEM PROVA")


def test_a_morte_nao_muda_a_conta_das_fases():
    assert len(m.extras()) == len(m.extras_dele()) and m.extras()[-1][1].count("Kill(") == 2


def test_ressuscitar():
    morta, viva = {m.MORTA: [(False, "ID1006", 3, True, 0)]}, {m.MORTA: [(False, "ID1006", 3, False, 0)]}
    assert m.comparar_viva(morta, viva, "ID1006") == []
    assert m.comparar_viva(morta, morta, "ID1006") and m.comparar_viva(morta, {m.MORTA: [(False, "ID1006", 128, False, 0)]}, "ID1006")
    assert m.comparar_viva(viva, viva, "ID1006")[0].startswith("SEM PROVA")


def salvo(pasta, **muda):
    """um save com a convidada fora da equipe e, antes dela, outra criatura de mesmo nome que não é convidada"""
    import struct
    g = bytearray(0x200 + 704)
    struct.pack_into("<II", g, 0x20, 0x200, 0)
    struct.pack_into("<II", g, 0x30, 0x200, 2)
    for k, alianca in enumerate((128, m.ida.FAMILIAR)):
        b = bytearray(0x2D4)
        b[0x280:0x288], b[0x270], b[0x272], b[0x273], b[0x234], b[0x23C] = b"Dynaheir", alianca, 1, 1, 9, muda.get("con", 16)
        struct.pack_into("<I", b, 0x18, muda.get("xp", 5000))
        struct.pack_into("<H", b, 0x26, 40)
        struct.pack_into("<II", g, 0x200 + 352 * k + 4, len(g), len(b))
        g += b
    pasta.mkdir()
    (pasta / "BALDUR.gam").write_bytes(g)
    return pasta


def test_a_ficha_volta_igual(tmp_path):
    a, b, c, d = salvo(tmp_path / "a"), salvo(tmp_path / "b"), salvo(tmp_path / "c", con=15), salvo(tmp_path / "d", xp=4000)
    assert m.ficha(a)["experiência"] == 5000 and m.comparar_ficha(m.ficha(a), m.ficha(b)) == []
    assert "atributos" in m.comparar_ficha(m.ficha(a), m.ficha(c))[0] and "experiência" in m.comparar_ficha(m.ficha(a), m.ficha(d))[0]
    assert m.comparar_ficha(m.ficha(a), {})[0].startswith("SEM PROVA")

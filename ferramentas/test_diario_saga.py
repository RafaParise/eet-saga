import struct

import diario_saga as d


def save(p, entradas, notas, textos):
    p.mkdir()
    g = bytearray(0xB4)
    g[:8] = b"GAMEV2.0"
    struct.pack_into("<II", g, 0x4C, len(entradas), len(g))
    struct.pack_into("<IIIII", g, 0x68, len(g) + 12 * len(entradas), len(g) + 12 * len(entradas), 999999, 5, 0xFFFFFFFF)
    g += b"".join(struct.pack("<IIBBBB", r, 9, 0, 255, s, 255) for r, s in entradas) + b"FIM!"
    a = bytearray(0x11C)
    struct.pack_into("<II", a, 0xC4, len(a), len(notas))
    for x, y, r in notas:
        n = bytearray(52)
        struct.pack_into("<HHIHH", n, 0, x, y, r, 1, 2)
        a += n
    toh = d.fazer_toh(b"TLK \2" + bytes(15), textos)
    (p / "BALDUR.gam").write_bytes(g)
    (p / "BALDUR.SAV").write_bytes(d.fazer_sav({"AR0602.ARE": bytes(a), "DEFAULT.TOH": toh}))
    return p


BASE = ([(10, 1), (11, 4), (3000001, 0)], [(5, 6, 77), (7, 8, 3000002)], {3000001: "minha", 3000002: "aqui é o baú"})


def test_le_o_que_se_gravou_com_acento(tmp_path):
    s = d.ler(save(tmp_path / "a", *BASE))
    assert s["diario"] == {10: (1, 0, None), 11: (4, 0, None), 3000001: (0, 0, "minha")}
    assert s["mapa"]["AR0602", 7, 8] == (3000002, 2, "aqui é o baú")
    assert d.total(s) == {"diario": 3, "notas de mapa": 2, "textos do jogador": 2}


def test_nada_mudou_e_missao_que_conclui_nao_sao_perda(tmp_path):
    a = d.ler(save(tmp_path / "a", *BASE))
    b = d.ler(save(tmp_path / "b", [(10, 2), *BASE[0][1:], (12, 1)], *BASE[1:]))
    assert d.comparar(a, a) == [] and d.comparar(a, b) == []
    assert "mudou para missao" in d.comparar(b, a)[0]


def test_cada_perda_aparece(tmp_path):
    a = d.ler(save(tmp_path / "a", *BASE))
    b = d.ler(save(tmp_path / "b", [(10, 1)], [(5, 6, 77)], {}))
    assert len(d.comparar(a, b)) == 3
    c = d.ler(save(tmp_path / "c", BASE[0], BASE[1], {3000002: "outra"}))
    assert [x.split(": ")[0].split(")")[-1] for x in d.comparar(a, c)] == [" perdeu o texto do jogador", " trocou de texto"]


def test_texto_do_jogador_que_so_mudou_de_numero_nao_e_perda(tmp_path):
    a = d.ler(save(tmp_path / "a", *BASE))
    b = d.ler(save(tmp_path / "b", [(10, 1), (11, 4), (3000009, 0)], BASE[1], {3000009: "minha", 3000002: "aqui é o baú"}))
    assert d.comparar(a, b) == []


def test_marcar_so_acrescenta_e_poe_um_de_cada(tmp_path):
    p = save(tmp_path / "a", *BASE)
    d.marcar(p, tmp_path / "m")
    a, m = d.ler(p), d.ler(tmp_path / "m")
    assert d.comparar(a, m) == [] and {s for s, *_ in m["diario"].values()} == {0, 1, 2, 4}
    assert d.total(m) == {"diario": 7, "notas de mapa": 3, "textos do jogador": 5}
    g = (tmp_path / "m/BALDUR.gam").read_bytes()
    assert g[struct.unpack_from("<I", g, 0x68)[0]:] == b"FIM!" and struct.unpack_from("<IIII", g, 0x6C) == (struct.unpack_from("<I", g, 0x68)[0], 999999, 5, 0xFFFFFFFF)


def test_antes_vazio_nao_prova_nada(tmp_path):
    a, b = save(tmp_path / "a", [], [], {}), save(tmp_path / "b", *BASE)
    assert d.main(["comparar", str(a), str(b)]) == 2 and d.main(["comparar", str(b), str(b)]) == 0 and d.main(["comparar", str(b), str(a)]) == 1


def test_marcar_leva_junto_a_posicao_das_fichas(tmp_path):
    p = save(tmp_path / "a", *BASE)
    g = bytearray((p / "BALDUR.gam").read_bytes())
    o = len(g)
    struct.pack_into("<II", g, 0x20, o, 1)
    pessoa = bytearray(352)
    struct.pack_into("<I", pessoa, 4, o + 352)
    (p / "BALDUR.gam").write_bytes(g + pessoa + b"CRE V1.0")
    d.marcar(p, tmp_path / "m")
    m = (tmp_path / "m/BALDUR.gam").read_bytes()
    r = struct.unpack_from("<I", m, 0x20)[0]
    assert m[struct.unpack_from("<I", m, r + 4)[0]:] == b"CRE V1.0"


def test_historia_que_o_jogo_reescreve_como_missao_nao_e_perda():
    s = lambda secao: {"diario": {284474: (secao, 0, None)}, "mapa": {}}  # noqa: E731
    assert d.comparar(s(4), s(1)) == []
    for de, para in ((2, 1), (1, 4), (2, 4), (1, 0)):
        assert len(d.comparar(s(de), s(para))) == 1, (de, para)

import struct

import mesma_aparencia as m


def f(ficha, nome, jogo, corpo, raca="GOLEM"):
    return ficha, nome, jogo, corpo, (0,) * 7, raca, "", ()


CASO = [f("a", "Golem de Ferro", "BG2", "GOLEM_IRON"), f("b", "golem de ferro (velho)", "IWD1", "GOLEM_IRON_IWD"), f("c", "Golem de Ferro", "mod", "OGRE"),
        f("d", "Goblin", "BG1", "GOBLIN_AXE", "GOBLIN"), f("e", "Goblin", "BG2", "GOBLIN_AXE", "GOBLIN"), f("g", "Goblin", "SoD", "GOBLIN_BOW", "GOBLIN"), f("h", "Goblin", "IWD2", "GOBLIN_BOW_IWD", "GOBLIN"),
        f("i", "Guarda", "BG1", "FIGHTER_MALE_HUMAN", "HUMAN"), f("j", "Guarda", "IWD1", "DOOM_GUARD", "HUMAN"), f("k", "Verbeeg", "IWD1", "OGRE", "GIANT"), f("l", "Verbeeg", "IWD2", "TROLL", "GIANT")]


def test_julgar():
    grupos, ruins, aceitas, sem_base = m.julgar(CASO, {"goblin|GOBLIN_BOW": "o arqueiro"})
    assert grupos == 3 and [x[:4] for x in ruins] == [("IWD", "Goblin", "GOBLIN_BOW_IWD", "GOBLIN_BOW"), ("IWD", "Golem de Ferro", "GOLEM_IRON_IWD", "GOLEM_IRON"), ("mod", "Golem de Ferro", "OGRE", "GOLEM_IRON")]
    assert [x[:3] for x in aceitas] == [("BG", "Goblin", "GOBLIN_BOW")] and [n for n, _ in sem_base] == ["Verbeeg"]


def test_origem():
    reg = {"IWD1": {"x"}, "IWD2": {"y"}}
    assert [m.origem(n, reg, {"x": "creature", "z": "creature", "t": "25creatures"}, {"bdq", "q"}) for n in ("x", "y", "z", "t", "bdq", "q", "w")] == ["IWD1", "IWD2", "BG2", "ToB", "SoD", "BG1", "mod"]


def test_ler_cre():
    b = bytearray(0x2D4 + 264)
    b[:8] = b"CRE V1.0"
    struct.pack_into("<i", b, 8, 77)
    struct.pack_into("<I", b, 0x28, 0x7F04)
    b[0x2C:0x33], b[0x33], b[0x272], b[0x273] = bytes(range(7)), 1, 5, 6
    struct.pack_into("<II", b, 0x2C4, 0x2D4, 1)
    struct.pack_into("<I", b, 0x2D4 + 8, 53)
    assert m.ler_cre(bytes(b)) == (77, 0x7F04, tuple(range(7)), 5, 6, ("corpo",))
    b[0x33] = 0
    struct.pack_into("<H", b, 0x2D4, 7)
    assert m.ler_cre(bytes(b))[5] == ("cor",) and m.ler_cre(b"nada") is None


def test_pagina():
    x = m.pagina(CASO, m.julgar(CASO, {}), "/x/copia")
    assert "GOBLIN_BOW_IWD | GOBLIN_BOW | IWD2" in x and "| Golem de Ferro | IWD1 | GOLEM_IRON_IWD |" not in x and "GOLEM_IRON_IWD | 0 0 0" in x


def test_item_que_pinta():
    b = bytearray(0x72 + 48 * 2)
    b[:8] = b"ITM V1  "
    struct.pack_into("<IHH", b, 0x6A, 0x72, 1, 1)
    struct.pack_into("<H", b, 0x72, 53)  # efeito de habilidade, nao de quem usa
    struct.pack_into("<H", b, 0x72 + 48, 7)
    assert m.pinta_o_item(bytes(b)) == {"cor"} and m.pinta_o_item(b"") == set()
    c = bytearray(0x2D4 + 40)
    struct.pack_into("<II", c, 0x2BC, 0x2D4, 2)
    c[0x2D4:0x2DC], c[0x2E8:0x2F0] = b"RING95\0\0", b"GOLEMIMM"
    assert m.itens(bytes(c)) == {"ring95", "golemimm"}


def test_motivo_por_ficha():
    um = {"ficha:g": "x"}
    assert not [x for x in m.julgar(CASO, um)[1] if x[2] == "GOBLIN_BOW"]  # a unica ficha da linha tem motivo
    dois = CASO + [f("z", "Goblin", "SoD", "GOBLIN_BOW", "GOBLIN")]
    assert [x[5] for x in m.julgar(dois, um)[1] if x[2] == "GOBLIN_BOW"] == [["g", "z"]]  # uma com motivo nao cobre a outra

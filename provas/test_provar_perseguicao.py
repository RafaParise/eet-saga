import provar_cenas_presas as c
import provar_perseguicao as p


def test_conta_quem_saiu_do_lugar():
    antes = ((0, 0), [(500, 0), (0, 500), (300, 0)], 400, 100)
    assert p.vieram(antes, ((0, 0), [(0, 480), (300, 0), (100, 0)], 380, 123)) == (1, 3)
    assert p.vieram(antes, ((0, 0), [(300, 0), (500, 0), (0, 500)], 380, 123)) == (0, 3)
    assert p.vieram(antes, ((0, 0), [(300, 0)], -2, 123)) is None  # heroi morto
    assert p.vieram(antes, ((0, 0), [(300, 0)], 400, 112)) is None  # o relogio parou


def test_julga():
    certo = {"invisivel-velho": (9, 12), "invisivel-novo": (0, 12), "visivel-velho": (8, 12), "visivel-novo": (8, 12)}
    assert all(ok for ok, _ in p.julgar(certo))
    assert [ok for ok, _ in p.julgar({**certo, "invisivel-novo": (4, 12)})] == [True, False, True, True]
    assert next(p.julgar({}))[0] is None


def test_cenas():
    z = {("ettin", "velho"): ["chegou"], ("ettin", "novo"): ["chegou", "fim"], ("vivo", "velho"): ["chegou", "fim"], ("vivo", "novo"): []}
    assert [ok for ok, _ in c.julgar(z, {})] == [True, True, True, None]
    assert [ok for ok, _ in c.julgar({("ettin", "velho"): ["chegou", "fim"], ("ettin", "novo"): ["chegou"]}, {})] == [False, False]
    n = {("neera", "velho"): [], ("neera", "novo"): [], ("ponte", "velho"): [], ("ponte", "novo"): []}
    assert [ok for ok, _ in c.julgar(n, {k: k != ("neera", "velho") for k in n})] == [True] * 4
    assert [ok for ok, _ in c.julgar(n, {k: False for k in n})] == [True, False, False, False]


def test_le_a_gravacao_mais_nova_e_nao_a_primeira(monkeypatch, tmp_path):
    import os
    import struct
    for i, n in enumerate(("000000001-(Abdel)-R-2", "000000001-(Abdel)-R")):  # a primeira gravacao com a data MAIS nova
        (tmp_path / n).mkdir()
        g = bytearray(0x200)
        struct.pack_into("<I", g, 0x104, 0x180)
        struct.pack_into("<H", g, 0x1A4, 9)
        struct.pack_into("<I", g, 0x20, 0x100)
        struct.pack_into("<HH", g, 0x120, 7 if n.endswith("-2") else 1, 0)
        (tmp_path / n / "BALDUR.gam").write_bytes(g)
        (tmp_path / n / "BALDUR.sav").write_bytes(b"")
        os.utime(tmp_path / n / "BALDUR.gam", (1000 + i, 1000 + i))
    monkeypatch.setattr(p.risco.pi, "area", lambda _: {p.AREA + ".ARE": bytes(0x100)})
    assert p.lugares(tmp_path) == ((7, 0), [], 9, 0)


def test_a_quinta_gravacao_fica_no_lugar_da_primeira(tmp_path):
    import struct
    for n, hora in (("", 50), ("-2", 20), ("-3", 30), ("-4", 40)):
        (tmp_path / f"000000001-(Abdel)-R{n}").mkdir()
        (tmp_path / f"000000001-(Abdel)-R{n}/BALDUR.gam").write_bytes(struct.pack("<8sI", b"GAMEV2.0", hora))
    assert c.mais_nova(tmp_path).name == "000000001-(Abdel)-R" and struct.unpack_from("<I", p.ultimo_gam(tmp_path), 8)[0] == 50
    assert c.mais_nova(tmp_path / "vazia") is None


def test_no_iwd2_o_torak_sai_antes_do_alerta(monkeypatch):
    junto = lambda: " ".join(x for _, x in p.fases("visivel-velho"))
    assert "Torak1" not in junto()
    monkeypatch.setattr(p, "AREA", "IW2000")
    monkeypatch.setattr(p, "ALERTA", "TEAM_4")
    j = junto()
    assert j.index("MoveToArea") < j.index("Torak1") < j.index("chegou") < j.index("TEAM_4")


def test_caso_do_morto(monkeypatch):
    import struct
    j = " ".join(x for _, x in p.fases("morto-velho"))
    assert j.index("chegou") < j.index("Kill(Myself)") < j.index("salvo1") < j.index(p.ALERTA) and "SPWI206" in j and "Kill" not in " ".join(x for _, x in p.fases("invisivel-novo"))
    g = bytearray(0x800)
    struct.pack_into("<II", g, 0x20, 0x100, 2)
    struct.pack_into("<I", g, 0x100 + 0x160 + 4, 0x500)
    assert not p.segundo_morto(bytes(g))
    struct.pack_into("<I", g, 0x520, 0x800)
    assert p.segundo_morto(bytes(g))
    struct.pack_into("<I", g, 0x24, 1)
    assert not p.segundo_morto(bytes(g))
    assert "Kill" not in " ".join(x for _, x in p.fases("vivo-velho")) and "Kill" in " ".join(x for _, x in p.fases("terceiro-novo"))
    assert [ok for ok, _ in p.julgar({"vivo-velho": (9, 9), "morto-velho": (0, 9), "terceiro-velho": (0, 9), "terceiro-novo": (0, 9)}, p.MORTO)] == [True, True, True, False]


def test_equipe_inteira_na_area():
    import struct
    g = bytearray(0x800)
    struct.pack_into("<II", g, 0x20, 0x100, 2)
    struct.pack_into("<I", g, 0x104, 0x500)
    struct.pack_into("<I", g, 0x264, 0x600)
    g[0x118:0x11E] = g[0x278:0x27E] = p.AREA.encode()
    assert p.todos_na_area(bytes(g))
    g[0x278:0x27E] = b"BG2600"
    assert not p.todos_na_area(bytes(g))
    struct.pack_into("<I", g, 0x620, 0x800)  # o morto fica sem area e nao conta
    assert p.todos_na_area(bytes(g))
    assert "SelectAll() uvC:MoveToArea" in " ".join(x for _, x in p.fases("vivo-velho"))

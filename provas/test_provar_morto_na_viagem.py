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


def test_o_pergaminho_tem_de_ser_gasto():
    assert m.comparar_pergaminho(1, 0) == []
    assert "não foi gasto" in m.comparar_pergaminho(1, 1)[0]
    assert m.comparar_pergaminho(0, 0)[0].startswith("SEM PROVA") and m.comparar_pergaminho(2, 1)[0].startswith("SEM PROVA")


def test_acha_o_corpo_da_convidada_e_nao_o_da_xara(tmp_path):
    import struct
    s = salvo(tmp_path / "a")
    g = bytearray((s / "BALDUR.gam").read_bytes())
    struct.pack_into("<HH", g, 0x200 + 0x20, 9, 9)
    struct.pack_into("<HH", g, 0x200 + 352 + 0x20, 456, 402)
    (s / "BALDUR.gam").write_bytes(g)
    assert m.lugar(s) == (456, 402)


def leitor(pasta, *itens):
    import struct
    g, b = bytearray(0x200 + 352), bytearray(0x2D4)
    struct.pack_into("<II", g, 0x20, 0x200, 1)
    b[0x280:0x284] = m.LEITOR.encode()
    struct.pack_into("<II", b, 0x2BC, len(b), len(itens))
    b += b"".join(i.encode().ljust(20, b"\0") for i in itens)
    struct.pack_into("<II", g, 0x204, len(g), len(b))
    pasta.mkdir()
    (pasta / "BALDUR.gam").write_bytes(g + b)
    return pasta


def test_conta_o_pergaminho_na_mochila_do_leitor(tmp_path):
    assert m.pergaminhos(leitor(tmp_path / "a", "STAF01", "scrl63")) == 1 and m.pergaminhos(leitor(tmp_path / "b", "STAF01")) == 0


def test_a_leitura_segue_o_caminho_do_jogador():
    lua, ps = m.lua_pergaminho((456, 402)), m.passos_pergaminho()
    # o pergaminho vai para a mochila antes do primeiro save, e o botão é apertado antes do clique no corpo
    assert lua.index("GiveItemCreate") < lua.index("SaveGame") < lua.index("OnLButtonPressed") < lua.index("uvLog('mira.')") < lua.rindex("SaveGame")
    assert "ReallyForceSpell" not in lua and "[456.402]" in lua
    # 01/01/2027: a cópia do save vinha antes do clique no retrato e o botão podia ser apertado com a equipe toda selecionada
    assert ps.index(m.RETRATO) == ps.index("log:UVREF.retrato[.]") + 1 and "OnLButtonPressed(8)" in lua and "if buttonArray:GetButtonEnabled(8) then" in lua and "~= '-1'" not in lua  # a 2ª partida: -1 é o tipo de todo botão de arma e de item
    assert ps.index(m.RETRATO) < ps.index("log:UVREF.mira[.]") < ps.index(m.CONVIDADA) < ps.index("saves:viva,2") < ps.index(m.CORPO) < ps.index("saves:corpo,3")
    assert lua.count("SaveGame") == 3


def test_tudo_para_na_primeira_que_falha(monkeypatch, tmp_path):
    chamadas = []
    monkeypatch.setattr(m, "ressuscita", lambda a, area, perg=False: chamadas.append(perg) or int(not perg))
    monkeypatch.setattr(m.ida, "equipe", lambda: None)
    monkeypatch.setattr(m.ida.v, "ultimo", lambda p: p)
    monkeypatch.setattr(m, "ler", lambda s: {})
    monkeypatch.setattr(m, "comparar", lambda *a: [])
    (tmp_path / "partida").mkdir()
    (tmp_path / "partida/jogo.log").write_text("")
    assert m.main(["_prova-x", str(tmp_path), "--tudo", "--so-comparar"]) == 1 and chamadas == [False]

"""P169: o julgamento dos trolls separa defeito do jogo de golpe que nao chegou, e reconhece a ficha com a 1a letra trocada pelo save. Sem jogo."""
import struct

import provar_gatilhos_iwd as g
import pytest


def save(ficha, vida, vivo=True, estado=1):
    return {"atores": [{"ficha": ficha, "vida": vida, "vivo": vivo, "estado": estado}]}


def test_troll_certo_cai_e_so_morre_no_fogo():
    assert g.julgar("trolls", save("roll", 1), save("roll", 0, False), ["troll"]) == []


def test_corte_que_mata_e_defeito():
    assert "o corte matou" in g.julgar("trolls", save("roll", 0, False), save("roll", 0, False), ["troll"])[0]


def test_vida_cheia_e_falta_de_prova_e_nao_defeito():
    assert "SEM PROVA" in g.julgar("trolls", save("roll", 46), save("roll", 46), ["troll"])[0]


def test_fogo_que_nao_mata_e_defeito():
    assert "o fogo nao matou" in g.julgar("trolls", save("roll", 1), save("roll", 1), ["troll"])[0]


def test_troll_de_pe_depois_do_golpe_e_defeito_mesmo_que_o_fogo_mate():
    assert "nao o derrubou" in g.julgar("trolls", save("roll", 1, estado=0), save("roll", 0, False), ["troll"])[0]
    assert "o fogo nao matou" in g.julgar("trolls", save("roll", 1, estado=0), save("roll", 1), ["troll"])[0]


def test_inconsciente_se_le_nos_efeitos_e_nao_no_campo_de_estado():
    def ficha(*ops):
        c = bytearray(0x2D4 + 264 * len(ops))
        c[0x33] = 1
        struct.pack_into("<II", c, 0x2C4, 0x2D4, len(ops))
        for i, op in enumerate(ops):
            struct.pack_into("<I", c, 0x2D4 + 264 * i + 8, op)
        return bytes(c)
    assert g.caido(ficha(232, 39)) and not g.caido(ficha(232, 208)) and not g.caido(ficha())


def test_ficha_parecida_nao_conta():
    assert "nao veio" in g.julgar("trolls", save("rollsno", 1), save("rollsno", 1), ["troll"])[0]


def test_vaarglan_acusa_quem_sumiu():
    s = {"atores": [{"nome": "VAARGLAN", "hostil": True, "vivo": True}]}
    assert "9100_PSHAR" in g.julgar("vaarglan", s, s)[0]


def test_sarevok_so_vale_se_chegou_ao_dragonspear_com_o_capitulo_certo():
    import provar_gatilhos_iwd as g
    um = {"onde": "BG0108", "glob": {"CHAPTER": 7}}
    assert g.julgar("sarevok", um, {"onde": "BD0120", "glob": {"CHAPTER": 7, "ENDOFBG1": 1}}) == []
    assert any("nao no Dragonspear" in x for x in g.julgar("sarevok", um, {"onde": "BG0110", "glob": {"CHAPTER": 7, "ENDOFBG1": 1}}))
    assert any("capitulo" in x for x in g.julgar("sarevok-imoen", um, {"onde": "BD0120", "glob": {"CHAPTER": 13}}))


def test_bicho_ganha_nome_na_copia_e_tudo_volta_mesmo_com_erro(tmp_path):
    copia = tmp_path / "_prova-x"
    (copia / "override").mkdir(parents=True)
    tinha = copia / "override/troll.cre"
    tinha.write_bytes(bytes(0x2D4))

    class L:
        over = {"troll.cre": tinha}
        ler = staticmethod(lambda n, t: bytes(0x2D4))
    with pytest.raises(RuntimeError), g.nomeados(copia, L, ["troll", "revnant"]):
        assert [(copia / f"override/{n}.cre").read_bytes()[0x280:].split(b"\0")[0] for n in ("troll", "revnant")] == [b"UVtroll", b"UVrevnant"]
        raise RuntimeError
    assert [f.name for f in (copia / "override").iterdir()] == ["troll.cre"] and tinha.read_bytes() == bytes(0x2D4)


def cena(onde="", local=None, atores=(), saidas=None, **glob):
    return {"glob": glob, "local": local or {}, "saidas": saidas or {}, "portas": {}, "onde": onde, "atores": [{"nome": n, "interno": n, "vivo": v, "hostil": True, "estado": 1, "vida": 9} for n, v in atores]}


def test_arena_acusa_quem_some_e_rodada_que_nao_fecha():
    luta, fim = cena(local={"BATTLESQUARESTATE": 4}, atores=[("B_S_C", True)]), cena(local={"BATTLESQUARESTATE": 0})
    assert not g.julgar("arena", luta, fim)
    assert "sumiu" in g.julgar("arena", cena(local={"BATTLESQUARESTATE": 4}), fim)[0]
    assert "nao fechou" in g.julgar("arena", luta, luta)[0]
    assert "SEM PROVA" in g.julgar("arena", cena(), fim)[0]


def test_ponte_e_mao():
    antes = cena("IW2102")
    certo = cena("IW2102", saidas={"To2101": True}, SHAENGARNE_BRIDGE_CLEARED=1, SHAENGARNE_AWARD_XPVAR=1)
    assert not g.julgar("ponte", antes, certo)
    assert len(g.julgar("ponte", antes, cena("IW2102"))) == 3
    assert "SEM PROVA" in g.julgar("ponte", antes, {**certo, "atores": [{"nome": "Ogre_North", "vivo": True}]})[0]
    assert not g.julgar("mao", cena("ID5000"), cena("ID5001"))
    andou = [{**cena("ID5000"), "heroi": (x, 1)} for x in (1, 2)]
    assert "andou ate a porta" in g.julgar("mao", *andou)[0]
    assert "SEM PROVA" in g.julgar("mao", andou[0], andou[0])[0]


def test_marketh_tem_de_voltar_e_resolver():
    antes = cena("ID8007", CDMARKETHTELEPORTING=3, MARKETH_RING=0)
    foi = cena("ID8007", MARKETH_RING=7, MARKETH_GONE=1)
    assert not g.julgar("marketh", antes, foi)
    assert not g.julgar("marketh", antes, cena("ID8007", atores=[("Marketh", True)], MARKETH_RING=7))
    assert "nao voltou" in g.julgar("marketh", antes, cena("ID8007", MARKETH_RING=5))[0]
    assert "nao fala" in g.julgar("marketh", antes, cena("ID8007", MARKETH_RING=6))[0]
    assert "nem partir" in g.julgar("marketh", antes, {**foi, "atores": [{"nome": "Marketh", "vivo": True, "hostil": False}]})[0]
    assert "SEM PROVA" in g.julgar("marketh", cena("ID8007"), foi)[0]


def test_ginafae_fala_uma_vez_e_parte():
    muda = cena("ID8006", {"CDRINGDONE": 1}, [("Ginafae", True)])
    antes = {**muda, "atores": [{**muda["atores"][0], "falou": 1}]}
    assert "nem abriu" in g.julgar("ginafae", {**muda, "atores": [{**muda["atores"][0], "falou": 0}]}, antes)[0]
    assert not g.julgar("ginafae", antes, cena("ID8006"))
    assert "nao parte" in g.julgar("ginafae", antes, antes)[0]
    assert "se repete" in g.julgar("ginafae", {**antes, "local": {}}, cena("ID8006"))[0]
    assert "SEM PROVA" in g.julgar("ginafae", cena("ID8006"), cena("ID8006"))[0]


def test_andora_acusa_manso_e_parado():
    povo = lambda hostil, x: {**cena("IW4000"), "atores": [{"nome": "none", "ficha": "0dogwld", "roteiros": {"40ANDORA"}, "vivo": True, "hostil": hostil, "xy": (x, i)} for i in range(28)]}  # noqa: E731
    assert not g.julgar("andora", povo(False, 1), povo(True, 2))
    assert "mansos" in g.julgar("andora", povo(False, 1), povo(False, 2))[0]
    assert "saiu do lugar" in g.julgar("andora", povo(False, 1), povo(True, 1))[0]
    assert "SEM PROVA" in g.julgar("andora", povo(True, 1), povo(True, 2))[0]


def test_vigia_nao_conta_a_ficha_cortada_pelo_save():
    import provar_gatilhos_iwd as v
    s = lambda *f: {"onde": "AR3001", "atores": [{"ficha": x} for x in f], "local": {}}  # noqa: E731
    assert v.julgar("vigia", s(), s("orsta01", "orarc"), {"gorsta01", "gorarc"})  # so as do mapa, sem a 1a letra: nada nasceu
    assert not v.julgar("vigia", s(), s("orsta01", "rdslim2"), {"gorsta01", "gorarc"})

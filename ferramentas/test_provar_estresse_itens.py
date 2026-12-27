"""P167: o conferidor da prova de estresse acusa item que some, que se repete, gole sem pocao, ficha mudada, pilha impossivel e peso ignorado? Sem jogo."""
import copy
import struct

import provar_estresse_itens as pe
import pytest

PILHAS = {pe.BEBIDA: 24, pe.DADA: 24, "leat01": 1}


def pessoa(itens, goles=0, pos=(0, 0)):
    return {"itens": itens, "goles": goles, "fixo": b"x", "vida": (10, 10), "pos": pos}


def partida():
    """(o que se montou, os quatro saves de uma partida sem defeito)"""
    cheia = [(pe.BEBIDA, 24), ("leat01", 0)]
    antes = {"quem": {q: pessoa(cheia) for q in (*pe.EQUIPE, "UVM000")}, "chao": []}
    bebeu = copy.deepcopy(antes)
    for q in ("EU", "UVM000"):
        bebeu["quem"][q] = pessoa([(pe.BEBIDA, 16), ("leat01", 0)], 8)
    bebeu["chao"] = [(pe.DADA, 24)] * pe.DADAS
    bebeu["quem"]["UVT2"]["pos"] = (100, 0)
    largou = {"quem": {q: {**f, "itens": []} for q, f in bebeu["quem"].items()}, "chao": bebeu["chao"] + [x for f in bebeu["quem"].values() for x in f["itens"]]}
    largou["quem"]["UVT1"]["pos"] = (100, 0)
    dormiu = {"quem": {q: {**f, "goles": 0} for q, f in largou["quem"].items()}, "chao": largou["chao"]}
    return antes, copy.deepcopy(dict(zip(pe.SNAPS, (bebeu, largou, dormiu, dormiu))))


def test_partida_certa_nao_acusa():
    assert pe.conferir(*partida(), PILHAS) == []


def test_o_livro_que_o_jogo_entrega_ao_heroi_nao_e_item_preso():
    antes, snaps = partida()
    for n in ("largou", "dormiu", "recarregou"):
        snaps[n]["quem"]["EU"]["itens"] = [("uvlivr2", 0)]
    assert pe.conferir(antes, snaps, PILHAS) == []
    snaps["largou"]["quem"]["UVM000"]["itens"] = [("uvlivr2", 0)]
    assert any("ainda com itens" in x for x in pe.conferir(antes, snaps, PILHAS))


@pytest.mark.parametrize("estraga, diz", [
    (lambda s: s["largou"]["chao"].pop(), "leat01: devia haver 7, ha 6"),
    (lambda s: s["recarregou"]["chao"].append(("leat01", 0)), "leat01: devia haver 7, ha 8"),
    (lambda s: s["bebeu"]["quem"]["UVM000"].update(goles=7), "sairam 8 pocoes da pilha e a ficha tem 7 goles"),
    (lambda s: s["dormiu"]["quem"]["EU"].update(fixo=b"y"), "dormiu: a ficha de EU mudou"),
    (lambda s: s["dormiu"]["quem"]["EU"].update(goles=1), "ainda com efeito de pocao vencida"),
    (lambda s: s["largou"]["chao"].append((pe.BEBIDA, 40)), "pilha de 40"),
    (lambda s: s["largou"]["quem"].pop("UVM000"), "sumiu gente"),
    (lambda s: s["bebeu"]["quem"]["UVT1"].update(pos=(100, 0)), "UVT1 andou com peso demais"),
    (lambda s: s["bebeu"]["quem"]["UVT2"].update(pos=(0, 0)), "UVT2 leva pouco e nao andou"),
    (lambda s: s["bebeu"]["quem"]["UVT0"].update(itens=[]), "controle: UVT0"),
    (lambda s: s["largou"]["quem"]["EU"].update(itens=[("leat01", 0)]), "ainda com itens"),
])
def test_acusa_cada_defeito(estraga, diz):
    antes, snaps = partida()
    estraga(snaps)
    assert any(diz in x for x in pe.conferir(antes, snaps, PILHAS))


def test_ficha_montada_volta_igual_na_leitura():
    f = bytearray(0x2D4 + 80)
    struct.pack_into("<4I", f, 0x2B8, 0x2D4, 0x2D4, 0, 0)
    lida = pe.ler_ficha(pe.vestir(f, [("potn09", 24), ("leat01", 0)], "UVM001", 128))
    assert lida["itens"] == [("potn09", 24), ("leat01", 0)] and lida["goles"] == 0
    a = bytearray(0x11C + 272)
    struct.pack_into("<IH", a, 0x54, 0x11C, 1)
    cheia = pe.povoar(a, [(pe.vestir(f, [], "UVM001", 128), 5, 6)])
    o, n = struct.unpack_from("<IH", cheia, 0x54)
    co, ct = struct.unpack_from("<II", cheia, o + 272 + 0x88)
    assert n == 2 and cheia[co + 0x280:co + 0x286] == b"UVM001" and co + ct <= o and struct.unpack_from("<HH", cheia, o + 272 + 0x20) == (5, 6)


def test_a_gente_da_prova_fica_na_area_dia_e_noite():
    """o molde so aparece das 5h as 17h: depois de duas noites (23h55) ela estava fora da area, congelada, e o efeito vencido parecia preso na ficha (P180, 26/12)"""
    a = bytearray(0x54) + struct.pack("<IH", 0x5A, 1) + bytearray(272)
    struct.pack_into("<I", a, 0x5A + 0x40, 0x1FFE0)
    cheia = pe.povoar(a, [(bytes(0x2D4), 5, 6)])
    o, n = struct.unpack_from("<IH", cheia, 0x54)
    assert [struct.unpack_from("<I", cheia, o + 272 * i + 0x40)[0] for i in range(n)] == [0x1FFE0, 0xFFFFFF]

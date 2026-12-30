import struct
import provar_chefes_armas as p


def arma(nome, per, dano, duas=False, quem=("guerreiro", "paladino", "patrulheiro")):
    return {"nome": nome, "arq": nome, "pericia": per, "rodada": dano, "duas": duas, "quem": list(quem), "enc": 1}


def test_cada_pessoa_com_uma_arma_diferente_e_so_repete_quando_acaba():
    v = [arma("a", "clava", 9), arma("b", "clava", 7, quem=("guerreiro",)), arma("x", "longa", 20)]
    assert [x["nome"] for x in p.melhores(v, "clava", (2, 12, 2), lambda x: True)] == ["a", "a", "b"]
    assert p.melhores(v, "lanca", (2,), lambda x: True) == [None]


def test_arma_unica_nao_pega_arma_de_duas_maos():
    v = [arma("alab", "alabarda", 30, duas=True), arma("esp", "longa", 5)]
    assert p.melhores(v, p.UMA, (2,), lambda x: True)[0]["nome"] == "esp"


def test_a_mais_forte_nunca_e_uma_das_fracas():
    assert p.mais_forte([arma("l", "lanca", 90), arma("m", "martelo", 10), arma("c", "curta", 5)], (2,), lambda x: True) == "martelo"


def test_ferir_so_conta_golpe_de_perto_que_passa_do_encanto():
    a = {"enc": 2, "flags": 0x40, "golpes": [(1, {"perf"}), (2, {"perf"})]}
    assert p.fere_o_chefe(a, {"imune": [], "res": {}})
    assert not p.fere_o_chefe(a, {"imune": [(0, 2)], "res": {}})
    assert not p.fere_o_chefe({**a, "golpes": [(2, {"perf"})]}, {"imune": [], "res": {}})


def test_nivel_cabe_na_experiencia_e_ignora_o_resto_da_linha():
    t = {"FIGHTER": {"1": "0", "2": "2000", "3": "4000", "41": "-1", "X": "9"}}
    assert [p.nivel_de(t, 2, x) for x in (0, 3999, 4000)] == [1, 2, 3]


def test_chefe_nasce_hostil_e_so_os_marcados_mudam_mais():
    cre = bytes(0x2D4)
    b = p.do_chefe(cre, "sarevo")
    assert b[0x270] == 255 and b[:0x270] == cre[:0x270] and b[0x271:] == cre[0x271:]
    assert p.do_chefe(cre, "63madan2")[0x280:0x287] == b"uvmadae"
    assert p.do_chefe(cre, "balth")[0x248:0x24C] == b"None"


def test_julgar():
    j = lambda **k: p.julgar({("c", w): v for w, v in k.items()})[0]  # noqa: E731
    assert j(lanca=["venceu"], forte=["perdeu"]) == 0
    assert j(lanca=["perdeu", "venceu"], forte=["venceu"]) == 0
    assert j(lanca=["perdeu"], forte=["venceu"]) == 1
    assert j(lanca=["perdeu"], forte=["perdeu"]) == 2
    assert j(lanca=[None], forte=["venceu"]) == 2
    assert j(forte=["venceu"]) == 2


def test_ler():
    assert p.ler("UVREF VENCEU em 30 s") == "venceu" and p.ler("UVREF TEMPO") == p.ler("UVREF DERROTA: x") == "perdeu" and p.ler("nada") is None


def test_ficha_aponta_para_efeitos_e_itens():
    nua = bytearray(0x2D4 + 80)
    struct.pack_into("<I", nua, 0x2B8, 0x2D4)
    b = p.pessoa(nua, lambda *e: bytes(264), 2, 8, {"arq": "sper02", "duas": False}, 98, 1, 13, [1, 2, 3, 4, 5], False)
    oi, ni = struct.unpack_from("<II", b, 0x2BC)
    oe, ne = struct.unpack_from("<II", b, 0x2C4)
    assert oi == oe + 264 * ne and len(b) == oi + 20 * ni and b[0x52] == 13
    assert b[oi + 20 * struct.unpack_from("<H", b, 0x2D4 + 2 * p.ARMA1)[0]:][:6] == b"SPER02"

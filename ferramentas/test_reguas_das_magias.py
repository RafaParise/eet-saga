"""As reguas das provas de magia que reprovaram um jogo certo na bateria da zero (02/01/2027): passam o caso visto e ainda mordem o defeito."""
import struct

import conferir_magias_que_valem as cv
import provar_animais as an
import provar_magias_novas as mn
import provar_ocultos as oc


def test_vida_da_criatura():
    assert mn.vida_da_ficha((28, 45), (45, 45)) and mn.vida_da_ficha((45, 45), (45, 45))
    for tem in ((28, 40), (0, 45), (50, 45)):
        assert not mn.vida_da_ficha(tem, (45, 45)), tem


def test_aliado_so_segue_o_2290_onde_ele_esta_inteiro(monkeypatch):
    m = {"f": lambda _: [{"op": 67, "res": "x", "prob": (0, 99)}]}
    monkeypatch.setattr(mn.gm, "nome_cre", lambda x: x)
    monkeypatch.setattr(cv, "aliados", lambda _: [])
    assert ("uvmwtwlf", 4) in mn.pode_trazer("sppr740", m, None) and ("uvmwtwlf", 6) not in mn.pode_trazer("sppr740", m, None)
    assert mn.pode_trazer("sppr118", m, None) == [("x", 1)]
    monkeypatch.setattr(cv, "aliados", lambda _: ["sppr740: nao existe"])
    assert mn.pode_trazer("sppr740", m, None) == [("x", 1)]


def test_a_cura_em_massa_vem_antes_das_muralhas():
    assert 0 < mn.DANO.index("sppr802") < mn.DANO.index("sppr427")


def feitico(*danos):
    d = bytearray(0x72 + 40 + 48 * len(danos))
    struct.pack_into("<IHI", d, 0x64, 0x72, 1, 0x72 + 40)
    struct.pack_into("<HH", d, 0x72 + 0x1E, len(danos), 0)
    for k, (n, faces) in enumerate(danos):
        struct.pack_into("<H", d, 0x72 + 40 + 48 * k, 12)
        struct.pack_into("<II", d, 0x72 + 40 + 48 * k + 0x1C, n, faces)
    return bytes(d)


def test_nevoa_de_malavon():
    assert oc.da_nevoa(25, 3.7) and not oc.da_nevoa(0, 3.7) and not oc.da_nevoa(200, 3.7)
    assert oc.dados_do_dano(feitico((3, 8))) == [(3, 8)] and oc.dados_do_dano(feitico((1, 8))) != [(3, 8)]


def test_animais_i_segue_o_texto_de_hoje():
    assert an.MAGIAS["sppr402"][1] == {1, 2}

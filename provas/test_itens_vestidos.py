import struct

import pytest

import itens_vestidos as v

T = {"esp": {5: [2, 4, -3]}, "atk": {5: [-1] * 50}, "thac0": [20 - i for i in range(20)], "forca": {i: [max(0, i - 17), max(0, i - 16)] for i in range(26)},
     "des": {i: [0, 0, -max(0, i - 14)] for i in range(26)}, "salva": [[14] * 50 for _ in range(5)]}
ALVO = {"ca": 5, "res": {"corte": 0}}
E = {"op": 0, "alvo": 1, "p1": 0, "p2": 0, "dur": 0, "chance": 1.0, "res": "", "n": 0, "lados": 0, "salva": 0, "bs": 0, "esp": 0}


def item(*efs, ler=None):
    return v.juntar_efeitos(v.nada(), [{**E, "op": o, "p1": a, "p2": b, "res": r[0] if r else ""} for o, a, b, *r in efs], ler or sem)


def sem(nome, tipo):
    raise AssertionError(f"nao devia ler {nome}.{tipo}")


def m(*x, nivel=10, inimigo=5):
    return v.medidas(v.somar(*x), nivel, T, 18, ALVO, inimigo)


def test_ca_base_fica_a_melhor_e_bonus_soma():
    x = v.somar(item((0, 3, 16)), item((0, 5, 16)), item((0, 1, 0)))
    assert x["ca_base"] == 3 and x["ca"] == 1


def test_ca_por_tipo_vale_um_quarto_da_geral():
    base, geral, corte = (m(*x, inimigo=15)[1] for x in ([], [item((0, 4, 0))], [item((0, 4, 8))]))
    assert base < corte < geral


def test_resistencia_fisica_e_vida_aumentam_o_que_aguenta():
    meia = item(*[(o, 50, 0) for o in (86, 87, 88, 89)])
    assert m(meia)[1] == pytest.approx(2 * m()[1])
    assert m(item((18, 10, 3)), nivel=1)[1] == pytest.approx(m(nivel=1)[1] * 17.5 / 7.5)


def test_salvaguarda_e_resistencia_a_magia():
    assert m()[2] == pytest.approx(65)
    assert m(item((325, 2, 0)))[2] == pytest.approx(55) and m(item((33, 5, 0)))[2] == pytest.approx(60)
    x = m(item((166, 50, 0)))
    assert x[2] == pytest.approx(32.5) and x[3] == pytest.approx(50)
    assert m(item((166, 150, 0)))[3] == 0


def test_forca_fixa_so_ajuda_se_for_maior_e_pressa_dobra():
    assert m(item((44, 12, 1)))[0] == m()[0] < m(item((44, 21, 1)))[0]
    assert m(item((16, 0, 1)))[0] == pytest.approx(2 * m()[0])
    assert m(item((1, 1, 0)))[0] == pytest.approx(m()[0] * 2.5 / 1.5)


def test_imune_conta_o_estado_uma_vez():
    x = item((101, 0, 109), (101, 0, 175), (101, 0, 24), (101, 0, 142))
    assert x["imune"] == {"paralisia", "medo"}


def test_arquivo_eff_so_entra_se_vale_para_o_guerreiro():
    d = bytearray(0x110)
    d[:8] = b"EFF V2.0"
    struct.pack_into("<IIIiI", d, 0x10, 0, 1, 0, 2, 0)
    ler = lambda n, t: bytes(d)  # noqa: E731
    assert item((177, 2, 5, "x"), ler=ler)["ca"] == 2
    y = item((177, 1, 5, "x"), ler=ler)  # so para mago
    assert y["ca"] == 0 and y["especial"]


def test_inimigo_e_o_forte_e_nao_o_do_meio():
    assert v.acerto_dos_fortes([(10, 18)] * 18 + [(5000, 3)] * 2) == 3
    with pytest.raises(SystemExit):
        v.acerto_dos_fortes([])


def lin(nome, lugar="anel", **k):
    return {"nivel": 1, "arq": nome, "nome": nome, "lugar": lugar, "quem": ["guerreiro"], "BATE": 0, "AGUENTA": 0, "ESCAPA": 0, "ELEMENTO": 0, "IMUNE": [], "especial": [], **k}


def test_acima_compara_com_o_mesmo_lugar():
    ls = [lin(f"a{i}", BATE=10) for i in range(5)] + [lin("forte", BATE=60), lin("quase", BATE=50), lin("manto", "manto", BATE=60)]
    fora = v.acima(ls, v.referencias(ls), 30, 25, 4)
    assert [x["nome"] for x in fora] == ["forte", "quase"]


def test_do_meio_recusa_vazio():
    with pytest.raises(SystemExit):
        v.do_meio([])

"""P346: as figuras do rastro do elemento"""
import numpy as np
import rastro_do_elemento as r
from brilho_elemental import abrir, gravar


def test_a_biblioteca_pede_exatamente_as_figuras_que_existem():
    assert r.pedidas() == sorted(r.nomes()) and len(r.nomes()) == 18


def test_cada_elemento_aparece_apaga_e_tem_a_cor_dele():
    dono = {"fg": 0, "fr": 2, "ra": 2, "ac": 1}  # o canal mais forte
    for e in r.CORES:
        q = [x[0] for x in r.figura(e, 0)]
        assert q[0].max() > 120, e
        assert q[-1].max() < 30, e
        soma = sum(x.sum((0, 1)) for x in q)
        if e in dono:
            assert int(np.argmax(soma)) == dono[e], e
        assert max((x.max(2) > 60).mean() for x in q) < 0.35, e  # nao tapa a cena


def test_as_tres_figuras_do_elemento_sao_diferentes():
    for e in r.CORES:
        a, b, c = (r.figura(e, v)[2][0] for v in range(3))
        assert min(np.abs(a - b).mean(), np.abs(b - c).mean(), np.abs(a - c).mean()) > 1, e


def test_o_arquivo_gravado_abre_com_os_mesmos_quadros():
    fs, ciclos = abrir(gravar(r.figura("fr", 1), [list(range(r.QUADROS))]))
    assert len(fs) == r.QUADROS and ciclos == [list(range(r.QUADROS))]
    assert fs[0][1:] == (r.LADO // 2, r.LADO // 2)

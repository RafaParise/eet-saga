"""o Irenicus sem o conserto (minimo 1, 6 por segundo, gatilho 2) tem de ser acusado, e com o 1550 (gatilho 8) nao"""
import chefes_presos as c

BLOCO = b'SC\nCR\nCO\nTR\n16402 %d %d 0 0 0 "" "" OB\n0 0 0 0 0 0 0 1 0 0 0 0 ""OB\nTR\nCO\n'


def test_le_o_gatilho_compilado():
    assert c.limites(BLOCO.replace(b"%d %d 0 0 0", b"2 0 0 0 0")) == [("", 2, False)]
    assert c.limites(BLOCO.replace(b"%d %d 0 0 0", b"2 1 0 0 0")) == []


def test_irenicus_antes_e_depois():
    assert c.julgar(1, 6, [("hellslay", 2), ("dw#mg179", 217)]) == ("janela", ["hellslay<2"])
    assert c.julgar(1, 6, [("hellslay", 8), ("dw#mg179", 217)]) == ("certo", [])


def test_minimo_acima_do_gatilho():
    assert c.julgar(10, 0, [("bg0125", 2)]) == ("nunca", ["bg0125<2"])
    assert c.julgar(1, 0, []) == ("sem", [])

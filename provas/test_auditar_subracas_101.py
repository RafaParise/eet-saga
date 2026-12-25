"""efeito 101 no auditar_subracas.py (entrega do pc-linux): imune a paralisia so com os tres efeitos bloqueados"""
import auditar_subracas as s

TEXTO = "Vantagens:\n- Imune a paralisia\nDesvantagens:\nnenhuma"


def trava(*quais):
    return [(101, 0, q, "", 0) for q in quais]


def test_os_tres_juntos_casam_com_uma_linha():
    assert s.comparar(trava(109, 175, 185), TEXTO) == []


def test_faltar_um_reprova():
    assert any("SEM REGRA" in x for x in s.comparar(trava(109, 175), TEXTO))


def test_texto_sem_a_linha_e_texto_a_mais_reprovam():
    assert s.comparar(trava(109, 175, 185), "Vantagens:\nnenhuma")
    assert s.comparar([], TEXTO)


def test_outro_efeito_bloqueado_continua_sem_regra():
    assert any("SEM REGRA opcode 101" in x for x in s.comparar(trava(39), TEXTO))

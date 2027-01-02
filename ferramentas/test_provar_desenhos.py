"""provar_desenhos.valendo: magia juntada pelo enxuga sai da prova; a que sumiu sem dono para a prova."""
import pytest

import provar_desenhos as d


class Jogo:
    def ler(self, n, _):
        return {"spwi304": b"SPL"}.get(n, b"")


def test_a_juntada_sai_e_a_que_existe_fica():
    assert d.valendo(Jogo(), {"spwi304": b"a", "ohbane3": b"b"}, {"ohbane3", "outra"}) == {"spwi304": b"a"}


def test_a_que_sumiu_sem_componente_para_a_prova():
    with pytest.raises(SystemExit, match="ohbane3"):
        d.valendo(Jogo(), {"spwi304": b"a", "ohbane3": b"b"}, set())


def test_a_que_fica_no_chao_vai_sozinha_no_fim():
    todos = d.lotes(7, {1, 5})
    assert todos == [[0, 2, 3, 4], [6], [1], [5]] and sorted(k for x in todos for k in x) == list(range(7))
    assert d.lances([1], {1, 5}) == [(0, 0, "a", 1), (3, 1, "d", 1)]
    assert d.lances([0, 2], {1, 5}) == [(0, 0, "a", 0), (0, 1, "d", 0), (1, 0, "a", 2), (1, 1, "d", 2)]


def test_uma_repeticao_so_muda_um_byte():
    pro = bytearray(0x300)
    assert not d.fica(bytes(pro)) and not d.fica(b"PRO ") and not d.fica(b"")
    pro[d.VEZES] = 10
    novo = d.uma_vez(bytes(pro))
    assert d.fica(bytes(pro)) and not d.fica(novo) and len(novo) == len(pro) and [i for i in range(0x300) if novo[i] != pro[i]] == [0x216]


def test_a_demorada_vai_por_ultimo():
    assert d.lotes(4, {0, 2, 3}, {0}) == [[1], [2], [3], [0]]


def test_area_so_de_inimigo_atinge_todos_na_foto():
    """02/01/2027: o inareanp (Lamento da Banshee, Redemoinho) so atinge inimigo, e os ogros da prova sao neutros"""
    pro = bytearray(0x300)
    pro[0x200], pro[d.VEZES] = 0xC1, 10
    novo = d.para_a_foto(bytes(pro))
    assert novo[0x200] == 0x01 and novo[d.VEZES] == 1 and [i for i in range(0x300) if novo[i] != pro[i]] == [0x200, d.VEZES]


def test_o_de_alvo_unico_so_fica_lento_em_so():
    pro = bytearray(0x200)
    pro[0x0A] = 48
    assert d.para_a_foto(bytes(pro)) == bytes(pro)
    novo = d.para_a_foto(bytes(pro), True)
    assert novo[0x0A] == d.DEVAGAR and len(novo) == 0x200 and d.para_a_foto(novo, True) == novo
    assert d.para_a_foto(b"", True) == b""


def test_o_de_area_tambem_fica_lento_em_so():
    """02/01/2027: o Redemoinho (uvpr010, de area, velocidade 40) nao saiu em nenhuma das seis fotos"""
    pro = bytearray(0x300)
    pro[0x0A], pro[0x200], pro[d.VEZES] = 40, 0x40, 1
    assert d.para_a_foto(bytes(pro))[0x0A] == 40
    novo = d.para_a_foto(bytes(pro), True)
    assert novo[0x0A] == d.DEVAGAR and novo[0x200] == 0 and [i for i in range(0x300) if novo[i] != pro[i]] == [0x0A, 0x200]

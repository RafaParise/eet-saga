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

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

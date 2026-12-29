"""efeito depois do gatilho (232), no mesmo alvo, se perde"""
import gatilho_no_meio as m
from test_provar_poderes_lancados import fx, spl


def test_perdidos():
    assert m.perdidos(spl((1, [fx(1), fx(232, 2, 1, res="a")]))) == []
    assert m.perdidos(spl((1, [fx(1), fx(232)]), (12, [fx(232, 2, 1, res="a"), fx(278), fx(206)]))) == [(12, [278, 206])]
    assert m.perdidos(spl((1, [fx(232), fx(146, alvo=1)]))) == []  # outro alvo: entrou, medido

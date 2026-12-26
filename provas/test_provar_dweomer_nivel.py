"""P205: o nivel entra na rolagem so para o mago desvairado (julgamento, sem abrir o jogo)."""
import pytest

pytest.importorskip("provar_talentos")
import provar_dweomer_nivel as d  # noqa: E402

N = d.e.POR_GRUPO


def rola(vales, quantas=5):
    return {g * N + i: [v + 1 + i + 8 * k for k in range(quantas)] for g, v in enumerate(vales) for i in range(N)}, {}, []


def oks(vales, **k):
    return [ok for ok, _ in d.julgar(rola(vales, **k))]


def test_so_o_desvairado_soma_o_nivel():
    assert oks([0, 0, 1, 20, 35]) == [True] * 5


def test_nivel_ignorado_ou_dado_a_todos_reprova():
    assert oks([0, 0, 1, 0, 15]) == [True, True, True, False, False]
    assert oks([0, 20, 1, 20, 35])[1] is False


def test_poucas_rolagens_nao_provam():
    assert oks([0, 0, 1, 20, 35], quantas=2) == [None] * 5

"""a prova da Sugestao reprova o jogo de antes (ninguem resiste) e o que protege demais"""
import provar_sugestao_racas as p


def test_julgar():
    todos = {n for n, *_ in p.GENTE}
    por = lambda q: [n for n, x, *_ in p.GENTE if x == q]  # noqa: E731
    certo = todos - set(por("elfo")[:36]) - set(por("meio-elfo")[:12])
    assert len(todos) == 88 and [ok for ok, _ in p.julgar(certo, todos)] == [True] * 3
    assert [ok for ok, _ in p.julgar(todos, todos)] == [False, False, True]
    assert [ok for ok, _ in p.julgar(set(), todos)] == [True, False, False]
    assert [ok for ok, _ in p.julgar(certo, todos - {por("humano")[0]})] == [True, True, None]

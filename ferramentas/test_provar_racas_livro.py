"""a prova do Humano reprova quem nao ganhou, quem ganhou demais e quem ficou com o bonus ao deixar de ser humano"""
import provar_racas_livro as p


def test_julgar():
    f = lambda *e: {"efeitos": list(e)}  # noqa: E731
    h, a = (104, 110, 2, ""), (104, 95, 2, "")
    assert p.julgar("humano", f(h), f(h), 110) == [] == p.julgar("elfo", f(), f(), 100) == p.julgar("aasimar", f(h), f(a), 95) == p.julgar("goblin", f(h), f(), 100)
    assert p.julgar("humano", f(), f(h), 110) and p.julgar("humano", f(h), f(h, h), 120) and p.julgar("goblin", f(h), f(h), 110) and p.julgar("aasimar", f(h), f(a, h), 105)
    assert p.julgar("kobold", f(h), f((0, 1, 0, "")), 100) == [] and p.julgar("kobold", f(h), f(), 100) == ["sem o +1 de armadura"]

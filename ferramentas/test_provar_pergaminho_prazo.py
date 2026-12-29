"""P336: o juiz do prazo do pergaminho reprova parte que acaba antes, que sobra e que falta; sem icone e sem prova"""
import provar_pergaminho_prazo as p
from test_provar_detectar import ficha


def notas(mexe=lambda n, es: es):
    vivos = {n: ficha(*mexe(n, [(op, 0, 0, 15 * 1050, b"X") for op in (142, *p.OPS[it])])) for n, (it, _) in p.GENTE.items()}
    return [ok for ok, _ in p.julgar(1000, vivos)]


def test_iguais_passa_e_cada_quebra_reprova():
    assert set(notas()) == {True} and len(notas()) == 24
    for n, (it, _) in p.GENTE.items():
        for op in p.OPS[it]:
            for s in (-30, 30):
                assert notas(lambda m, es: [(*e[:3], e[3] + 15 * s * ((m, e[0]) == (n, op)), e[4]) for e in es]).count(False) == 1
            assert notas(lambda m, es: [e for e in es if (m, e[0]) != (n, op)]).count(False) == 1
    assert set(notas(lambda m, es: es[1:])) == {None}


def test_a_sonda_le_o_nivel_e_tem_40_formas():
    import conferir_magias_que_valem as c
    x = c.cab(p.niveis40("a"))
    assert [(k, es[0][4], len(es)) for k, es in x] == [(k, k, 1) for k in range(1, 41)]
    assert p.sonda({"uvqz": ficha((101, 10, 5, 0, b"Muvqs4"))})["uvqs4"] == [10] and p.sonda({})["uvqs1"] == []

"""P401: a conta da prova do caido. O Humano soma 110% da experiencia (visto na tela em 01/01/2027: 2.750.000), e sem isso os quatro niveis saiam 1 a menos"""
import provar_caido as c


def test_nivel_com_a_experiencia_do_humano(monkeypatch):
    tabela = {"FIGHTER": 250_000, "PALADIN": 300_000}
    monkeypatch.setattr(c.g, "limiar", lambda x, linha, n: 0 if n < 9 else tabela[linha] * (n - 8))
    assert c.esperado(None, "FIGHTER") == 19 and c.esperado(None, "PALADIN") == 17


def test_julgar():
    certo = c.julgar("arqueiro", (19, 0x400, {"plat01"}), 19)
    assert [x for x, _ in certo] == [True, True, True]
    assert [x for x, _ in c.julgar("arqueiro-em-pe", (19, 0, {"plat01"}), 17)] == [True, False, False]
    assert c.julgar("paladino", None, 19)[0][0] is None

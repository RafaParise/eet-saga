"""P336: o juiz da prova da Detectar o Mal reprova cada quebra (fichas de mentira, sem jogo)"""
import provar_mal as m
from test_provar_detectar import ficha as cru


def ficha(lado, *efs):
    b = bytearray(cru(*efs))
    b[0x270] = lado
    return bytes(b)


def certos():
    out = []
    for i, nome in enumerate(m.SAVES):
        t, vivos = 1000 + 10 * i, {}
        for n, k in m.GRAU[nome].items():
            vivos[n] = [(206, -1, 0, 0, b"M" + f"uvdmal{k}".encode())] if k else []
        for n, s in m.PRAZO.get(nome, {}).items():
            vivos.setdefault(n, []).extend([(272, 6, 3, 15 * (t + s - 5), b"UVDMALE")] if s else [])
        out.append((t, vivos))
    return out


def notas(ss, lado=128):
    return [ok for ok, _ in m.julgar([(t, {n: ficha(lado, *e) for n, e in v.items()}) for t, v in ss])]


def test_o_certo_passa():
    assert set(notas(certos())) == {True}


def test_grau_trocado_dobrado_a_mais_ou_a_menos_reprova():
    outro = lambda k: (206, -1, 0, 0, b"M" + f"uvdmal{k}".encode())  # noqa: E731
    for i, nome in enumerate(m.SAVES):
        for n, k in m.GRAU[nome].items():
            for muda in ([outro(k % 4 + 1)], [outro(1), outro(2)], [] if k else [outro(4)]):
                ss = certos()
                ss[i][1][n] = [e for e in ss[i][1][n] if e[0] != 206] + muda
                assert notas(ss).count(False) == 1, (nome, n, muda)


def test_pulso_dobrado_sem_pulso_ou_do_nivel_errado_reprova():
    for i, nome in enumerate(m.SAVES):
        for n, s in m.PRAZO.get(nome, {}).items():
            e = (272, 6, 3, 15 * (1000 + 10 * i + s - 5), b"UVDMALE")
            for novos in ([e, e], [(*e[:3], e[3] + 15 * 40, e[4])], [] if s else [e]):
                ss = certos()
                ss[i][1][n] = [x for x in ss[i][1][n] if x[0] != 272] + novos
                assert notas(ss).count(False) == 1, (nome, n)


def test_neutro_que_virou_inimigo_reprova_e_bicho_sumido_e_sem_prova():
    assert notas(certos(), 255).count(False) == 1
    ss = certos()
    del ss[1][1]["uvqe5"]
    assert notas(ss).count(None) == 2 and False not in notas(ss)

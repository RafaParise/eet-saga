"""P336: a conta de 'perde em tudo' so acusa quando a outra cobre mesmo a magia inteira"""
import magias_que_valem as q

USO = {"alvo": 1, "alcance": 30, "área": 0, "poupa": "", "vezes": 1, "rapidez": -3}


def ef(op=12, **k):
    return {**dict(op=op, alvo=2, rm=1, p1=0, p2=0, quando=1, dur=0, res="", dados=0, lados=0, sv=0, sb=0, esp=0, fundo=0, em="spl"), **k}


def m(*efs, vezes=1, **u):
    return q.perfil(efs, "spwi101", vezes), {**USO, **u}


def test_mais_dano_do_mesmo_tipo_cobre_e_outro_tipo_nao():
    assert q.motivos(m(ef(dados=1, lados=6)), m(ef(dados=2, lados=6))) == []
    assert q.motivos(m(ef(dados=1, lados=6)), m(ef(dados=2, lados=6, p2=8 << 16)))


def test_golpe_atras_de_filtro_nao_cobre_golpe_livre():
    assert q.motivos(m(ef(dados=1, lados=6)), m(ef(dados=9, lados=6, cond=((326, 0, 4),))))


def test_dois_golpes_em_rodadas_diferentes_nao_perdem_de_um():
    chicote = m(ef(230, p1=8, p2=1), ef(230, p1=8, p2=1, quando=4, dur=7))
    assert [x[0] for x in q.motivos(chicote, m(ef(230, p1=9, p2=1)))] == ["golpes"]


def test_teste_mais_dificil_e_melhor():
    leve, dura = m(ef(39, quando=0, dur=30, sv=1)), m(ef(39, quando=0, dur=30, sv=1, sb=-4))
    assert q.motivos(leve, dura) == [] and q.motivos(dura, leve)


def test_armadura_que_vira_numero_menor_e_melhor():
    seis, quatro = (m(ef(0, p1=v, p2=16, quando=0, dur=300)) for v in (6, 4))
    assert q.motivos(seis, quatro) == [] and q.motivos(quatro, seis)


def test_area_que_fere_aliado_nao_cobre_quem_poupa():
    um, todos, so = (m(ef(dados=1, lados=6), **u) for u in ({}, {"área": 256}, {"área": 256, "poupa": "só inimigos"}))
    assert q.motivos(um, todos) and q.motivos(so, todos) and q.motivos(todos, so) == []


def test_so_em_quem_lanca_nao_cobre_quem_ajuda_outro():
    assert q.motivos(m(ef(1, p1=1)), m(ef(1, p1=2), alvo=5)) == ["a outra só vale em quem lança"]


def test_efeito_que_a_conta_nao_entende_nao_e_acusado():
    assert q.motivos(m(ef(258)), m(ef(dados=20, lados=6)))


def test_veneno_por_segundo_vira_dano_total():
    p, _ = m(ef(25, p1=2, p2=2, quando=0, dur=12))
    assert p["dano", 0, 32, ()]["força"] == 24


def test_pares_ignora_iguais_circulo_e_classe():
    g1, g2 = {1: m(ef(dados=1, lados=6))}, {1: m(ef(dados=2, lados=6))}
    ficha = lambda tipo=1, nv=1, fora=0: (tipo, nv, "x", fora)  # noqa: E731
    assert [x[:2] for x in q.pares({"a": g1, "b": g2}, {"a": ficha(), "b": ficha()}) if not x[2]] == [("a", "b")]
    assert q.pares({"a": g1, "b": g1}, {"a": ficha(), "b": ficha()}) == []
    assert q.pares({"a": g1, "b": g2}, {"a": ficha(), "b": ficha(nv=2)}) == []
    assert [x for x in q.pares({"a": g1, "b": g2}, {"a": ficha(2), "b": ficha(2, 1, 1 << 30)}) if not x[2]] == []


def test_magia_de_dano_dentro_da_folga_passa():
    ms = {n: {20: m(ef(dados=d, lados=6))} for n, d in (("a", 10), ("b", 8), ("c", 7))}
    assert [x[0] for x in q.fracas(ms, {n: (1, 3, n, 0) for n in ms}, 20)] == ["c"]


def test_circulo_menor_so_quando_pedido():
    ms = {"a": {5: m(ef(dados=1, lados=6))}, "b": {5: m(ef(dados=2, lados=6))}}
    fs = {"a": (1, 3, "a", 0), "b": (1, 2, "b", 0)}
    assert q.pares(ms, fs) == [] and q.pares(ms, fs, menor=True) == [("a", "b", [])]


def test_duracao_alem_da_luta_nao_salva():
    longa, forte = m(ef(1, p1=1, quando=0, dur=3000)), m(ef(1, p1=2, quando=0, dur=150))
    assert q.motivos(longa, forte) and q.motivos(longa, forte, q.LUTA) == []


def test_resultado_sorteado_conta_pela_chance():
    p, _ = m(*(ef(p1=100, pct=0.1) for _ in range(10)))
    assert round(p["dano", 0, 0, ()]["força"]) == 100


def test_sorteio_le_a_faixa_do_arquivo():
    assert [round(q.g.sorteio(*x), 2) for x in ((100, 0), (99, 0), (49, 0), (100, 50), (9, 0))] == [1, 1, 0.5, 0.51, 0.1]

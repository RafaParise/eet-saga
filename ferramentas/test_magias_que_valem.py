"""P336: a conta de 'perde em tudo' so acusa quando a outra cobre mesmo a magia inteira"""
import struct

import magias_que_valem as q
import pytest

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

def pasta(**arqs):
    """leitor de mentira: nome_ext -> bytes"""
    return lambda n, ext="spl": arqs.get(f"{n}_{ext}", b"")


def fx(op, p1=0, p2=0, quando=1, dur=0, res="", dados=0, lados=0, esp=0):
    return struct.pack("<HBBiiBBiBB8siiiiiI", op, 2, 0, p1, p2, quando, 0, dur, 100, 0, res.encode().ljust(8, b"\0"), dados, lados, 0, 0, 0, esp)[:44].ljust(44, b"\0") + struct.pack("<I", esp)


def spl(*efs):
    d = bytearray(0x72 + 40)
    struct.pack_into("<IHI", d, 0x64, 0x72, 1, 0x72 + 40)
    struct.pack_into("<HH", d, 0x72 + 0x1E, len(efs), 0)
    return bytes(d) + b"".join(efs)


def itm(*efs, dados=0, lados=0, mais=0):
    d = bytearray(0x72 + 56)
    struct.pack_into("<IHI", d, 0x64, 0x72, 1, 0x72 + 56)
    d[0x72 + 0x16], d[0x72 + 0x18] = lados, dados
    struct.pack_into("<h", d, 0x72 + 0x1A, mais)
    struct.pack_into("<HH", d, 0x72 + 0x1E, len(efs), 0)
    return bytes(d) + b"".join(efs)


def eff(op, p1=0, p2=0, quando=1):
    d = bytearray(0x110)
    struct.pack_into("<IIIii", d, 0x10, op, 2, 0, p1, p2)
    struct.pack_into("<I", d, 0x24, quando)
    struct.pack_into("<HH", d, 0x2C, 100, 0)
    return bytes(d)


def golpes(ler, tipo="dano"):
    p = q.perfil(q.g.colher(ler, "saga", "m", 20), "m")
    x = [v for k, v in p.items() if k[0] == tipo]
    return round(sum(v["força"] for v in x), 1), round(sum(v["já"] for v in x), 1)


def test_efeito_que_repete_por_segundo_soma_cada_vez():
    assert golpes(pasta(m_spl=spl(fx(272, 1, 2, 0, 60, "e")), e_eff=eff(12, 3))) == (180, 18)  # Definhar: 180 na partida de 29/12
    assert golpes(pasta(m_spl=spl(fx(272, 2, 3, 0, 36, "e")), e_eff=eff(12, 1))) == (18, 3)  # Praga de Insetos: 19
    assert golpes(pasta(m_spl=spl(fx(272, 1, 1, 0, 36, "e")), e_eff=eff(12, 1))) == (0, 0)  # tipo 1 nao faz nada no motor


def test_carga_repetida_soma_cada_golpe_no_seu_prazo():
    assert golpes(pasta(m_spl=spl(fx(333, 10, res="b")), b_spl=spl(fx(12, dados=3, lados=4)))) == (75, 7.5)  # Sangue Ardente: 81
    assert golpes(pasta(m_spl=spl(fx(333, 10, res="b", esp=2)), b_spl=spl(fx(12, 1)))) == (10, 3)
    assert golpes(pasta(m_spl=spl(fx(333, 40, res="b")), b_spl=spl(fx(12, 1)))) == (20, 1)  # depois de 2 minutos a luta acabou


def test_arma_criada_bate_uma_vez_por_ataque_ate_acabar():
    lamina = itm(fx(12, 6), dados=1, lados=3)
    m_ = pasta(m_spl=spl(fx(111, 0, quando=0, dur=60, res="a")), a_itm=lamina)
    assert golpes(m_) == (60, 6) and golpes(m_, "arma criada") == (20, 2)
    assert golpes(pasta(m_spl=spl(fx(111, 1, quando=0, dur=60, res="a")), a_itm=lamina)) == (6, 6)
    dardo = itm(fx(12, 3), fx(1, 5, 1, 2))
    assert golpes(pasta(m_spl=spl(fx(111, 20, res="a")), a_itm=dardo)) == (60, 15)  # 20 meteoros, 5 por rodada


def test_misseis_que_saem_juntos():
    pro = lambda marca: b"\0" * 0x2C + struct.pack("<I", marca) + b"\0" * 0x100  # noqa: E731
    l = type("L", (), {"ler": staticmethod(lambda n, e: {"a": pro(0), "b": pro(0x400)}.get(n, b""))})
    ids = {10: "a", 11: "b", 12: "b"}
    assert [q.misseis(l, ids, p) for p in (11, 12, 13)] == [1, 2, 3]
    assert [q.misseis(l, {}, p) for p in (1, 69, 73, 78, 79)] == [1, 1, 5, 10, 1]


def test_golpe_rapido_nao_perde_de_dano_que_demora():
    ms = {n: {20: m(ef(p1=p, **k))} for n, p, k in (("rapida", 40, {}), ("lenta", 3, {"tempos": tuple(range(100))}), ("fraca", 20, {}))}
    fs = {n: (1, 3, n, 0) for n in ms}
    assert [x[0] for x in q.fracas(ms, fs, 20)] == ["fraca"]


def test_filtro_de_inimigo_nao_esconde_o_golpe_da_equipe():
    ms = {n: {20: m(ef(dados=3, lados=6), ef(dados=3, lados=6, quando=4, dur=6, cond=(c,)))} for n, c in (("no inimigo", (326, 255, 102)), ("no morto-vivo", (326, 0, 1)))}
    assert {n: x[0] for n, x in q.dano(ms, 20).items()} == {"no inimigo": 21, "no morto-vivo": 10.5}


def test_area_que_pulsa_soma_os_pulsos():
    ms = {"nuvem": {20: m(ef(p1=3), área=200, já=1)}}
    ms["nuvem"][20][1]["vezes"] = 4
    assert q.dano(ms, 20) == {"nuvem": (12, 3, "área")}


@pytest.mark.skipif(not (q.JOGO / "chitin.key").is_file(), reason="sem o jogo")
def test_regua_da_partida():
    """a conta bate com o dano que a partida mediu (29/12/2026, nivel 20, um alvo que falha em tudo)"""
    assert q.regua(q.JOGO) == []


def test_ganhar_poucos_segundos_nao_e_papel():
    """30/12: Protecao contra os Elementos dura 84 s e a Barreira Elemental 78, que faz tudo o mais e protege do acido"""
    curta, longa = m(ef(30, p1=75, quando=0, dur=78)), m(ef(30, p1=75, quando=0, dur=84))
    assert q.motivos(longa, curta) and q.motivos(longa, curta, folga=1 - q.POUCO) == []
    assert q.motivos(m(ef(30, p1=75, quando=0, dur=90)), curta, folga=1 - q.POUCO)


def circulo(**xs):
    return {n: (1, 7, n, 0) for n in xs}, {n: {20: x} for n, x in xs.items()}


def test_papel_o_que_so_ela_faz_e_o_que_faz_melhor():
    ma, ms = circulo(cega=m(ef(74, quando=0, dur=24)), raio=m(ef(dados=4, lados=6)), bola=m(ef(dados=6, lados=6)), copia=m(ef(dados=4, lados=6)))
    assert q.papel("cega", ma, ms) == ("só ela no círculo: cega por 24 s", True)
    frase, tem = q.papel("bola", ma, ms)
    assert tem and "mais forte" in frase and "3 do círculo" in frase
    assert q.papel("raio", ma, ms) == ("", False)  # empata com a copia e perde da bola


def test_papel_nao_vale_por_enfeite_nem_confunde_somar_com_por():
    ma, ms = circulo(a=m(ef(dados=1, lados=6), ef(145, quando=0, dur=6)), b=m(ef(dados=2, lados=6)))
    assert q.papel("a", ma, ms) == ("", False)  # so ela impede de lancar magia, e isso e defeito, nao papel
    ma, ms = circulo(soma=m(ef(44, p1=5, quando=0, dur=600)), poe=m(ef(44, p1=18, p2=1, quando=0, dur=600)))
    assert q.papel("soma", ma, ms)[1] and q.papel("poe", ma, ms)[1]


def test_dano_que_deixa_com_pouca_vida_sai_assim():
    assert q.faz(m(ef(p1=3, p2=1))[0])[0] == "deixa com 3 de vida"

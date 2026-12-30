"""equipe_de_magias.py: a magia entra na conta com o que o inimigo deixa passar, e obrigatoria e a que faz falta"""
import equipe_de_magias as q

X = {"nivel": 10, "salva": (11, 11, 11, 11, 11), "res": (0,) * 11, "rm": 0, "vida": 60, "thac0": 10, "golpe": 8, "ea": 255, "geral": 1, "raca": 1, "classe": 2}
FOGO = 8 << 16


def ef(op, **k):
    return {"op": op, "alvo": 2, "rm": 1, "p1": 0, "p2": 0, "quando": 0, "dur": 60, "res": "", "dados": 0, "lados": 0, "sv": 0, "sb": 0, "esp": 0, "pct": 1., **k}


def uso(**k):
    return {"alvo": 1, "alcance": 30, "área": 0, "poupa": "", "vezes": 1, "já": 1, "rapidez": -1, **k}


def fogo(dados=4, **k):
    return ef(12, p2=FOGO, quando=1, dur=0, dados=dados, lados=6, sv=1, esp=0x100, **k)


BOLA = q.Obra([fogo()], uso(área=256))


def pessoa(kit="FIGHTER", **k):
    return {"kit": kit, "classe": kit, "acerto": .5, "golpes": 2, "por_golpe": 8, "dano": 8, "inimigo": 10, "ca": 0, "leva_g": .5, "leva_m": .7, "pv": 60, "vida": 100, **k}


def luta(juntos=1, xs=(X,)):
    return q.Luta([pessoa(), pessoa("MAGE", golpes=1, por_golpe=3, dano=2, pv=30)], list(xs), juntos, 4)


def test_dano_com_meia_protecao_resistencia_e_teto_na_vida():
    assert BOLA.contra([X])[0] == 14 * .75
    assert BOLA.contra([{**X, "rm": 50}])[0] == 14 * .75 / 2
    assert BOLA.contra([{**X, "res": (100, *[0] * 10)}])[0] == 0
    assert BOLA.contra([{**X, "vida": 5}])[0] == 5


def test_marca_que_ignora_a_resistencia_a_magia():
    assert q.entra(ef(12, rm=3), {**X, "rm": 90}) == (1, 0)


def test_limite_de_nivel_e_penalidade():
    sono = ef(39, dados=4, sv=1)
    assert q.entra(sono, X) == (0, 0) and q.entra(sono, {**X, "nivel": 4})[0] == 1
    assert q.entra(ef(175, sv=1, sb=-4), X)[1] < q.entra(ef(175, sv=1), X)[1]


def test_controle_dura_a_parte_da_luta():
    assert q.Obra([ef(175, dur=60)], uso()).contra([X])[1] == 1
    assert q.Obra([ef(175, dur=15)], uso()).contra([X])[1] == .5


def test_ramo_dificil_vence_o_facil():
    duro, facil = ef(39, dur=30, cond=((326, 0, 225),)), ef(39, dur=6)
    assert q.do_jogo([duro, facil]) == [duro]


def test_filtro_por_tipo_se_le_na_ficha():
    fs = {1: (0x10B, 4, 1), 2: (0x10B, 4, 5), 3: (0x103, 1, 1), 4: (0x104, 1, 1), 5: (0x10C, -1, 1)}
    morto, vivo = {**X, "geral": 4, "raca": 9}, {**X, "geral": 1, "raca": 9}
    assert [q.vale((326, 0, n), morto, fs) for n in (1, 2, 3, 4)] == [True, False, True, False]
    assert q.vale((326, 9, 5), vivo, fs) and not q.vale((326, 8, 5), vivo, fs) and not q.vale((326, 0, 226), vivo, fs) and not q.vale((326, 0, 99), vivo, fs)
    assert q.vale((177, 0, 2), vivo, fs) and q.vale((177, 4, 3), morto, fs) and not q.vale((177, 4, 3), vivo, fs)
    sol = q.Obra([fogo(4, cond=((326, 0, 1),)), fogo(2, cond=((326, 0, 2),))], uso(), fs=fs)
    assert sol.contra([morto])[0] == 14 * .75 and sol.contra([vivo])[0] == 7 * .75


def test_toque_sai_de_quem_lanca_e_bate_no_inimigo():
    toque = q.Obra([ef(111, alvo=1), ef(12, quando=1, dur=0, p1=17, fundo=1)], uso(alvo=5))
    assert toque.contra([X])[0] == 17 and toque.custo == 2
    lamina = q.Obra([ef(111, alvo=1), ef(12, quando=1, dur=0, p1=5, fundo=1, tempos=(0, 6, 12))], uso(alvo=5))
    assert lamina.contra([X])[0] == 15 and lamina.custo == q.RODADAS


def test_ferir_deixa_a_vida_em_um():
    assert q.Obra([ef(12, p1=1, p2=0x400001, quando=1, dur=0)], uso()).contra([X])[0] == 59


def test_reforco_vai_a_equipe_ou_a_um():
    pressa = q.Obra([ef(16, dur=78)], uso(alvo=4, área=256, poupa="só aliados"))
    assert pressa.todos and pressa.reforco == {"pressa": 1}
    a = luta()
    n, m = a.lancar(1, "pressa", pressa, 1, False), a.lancar(1, "pressa", q.Obra([ef(16, dur=78)], uso()), 1, False)
    assert n.forca() > m.forca() > 0 and all(c["pressa"] for c in n.mais) and sum(bool(c["pressa"]) for c in m.mais) == 1


def test_o_mesmo_reforco_nao_soma_consigo_no_mesmo():
    si = q.Obra([ef(54, p1=4, dur=600)], uso(alvo=5))
    n = luta().lancar(1, "x", si, 1, True)
    assert n.lancar(1, "x", si, 1, True).mais[1]["acerto"] == n.mais[1]["acerto"] == 4


def test_area_pega_os_juntos():
    assert luta(3).lancar(1, "bola", BOLA, 1, False).fere == 3 * luta(1).lancar(1, "bola", BOLA, 1, False).fere


def test_magia_de_quem_lanca_nao_enfraquece_o_inimigo():
    assert q.Obra([ef(0, p1=-4, alvo=1)], uso(alvo=5)).contra([X])[2] == {}


def test_planejar_usa_a_melhor_e_respeita_o_dia():
    fraca = q.Obra([fogo(1)], uso(área=256))
    livros = [({}, []), ({3: 2}, [("bola", 3, BOLA), ("fraca", 3, fraca)])]
    f, usou = q.planejar(luta(3), livros, 2)
    assert usou == {"bola": 1}  # duas por dia, duas lutas
    g, sem = q.planejar(luta(3), livros, 2, {"bola"})
    assert g < f and set(sem) == {"fraca"}


def test_reforco_longo_nao_gasta_rodada():
    longo = q.Obra([ef(54, p1=2, dur=1200)], uso(alvo=5))
    assert luta().lancar(1, "x", longo, 1, True).bate[1] == q.RODADAS


def test_resumo_so_reprova_o_que_falta_em_todos_os_cenarios():
    contas = [((1, 2), 5, [], 1, {}, {"a": .8, "b": .8}), ((3, 2), 5, [], 1, {}, {"a": .9})]
    r = q.resumo(contas)
    assert r["a"][5] == [.8, .9] and max(r["b"][5]) == 1


def test_ninguem_segura_mais_que_um_terco():
    assert q.aguenta([10] * 6) == 60
    assert q.aguenta([1000, 10, 10, 10, 10, 10]) == 75  # 25 dele, 50 dos outros
    assert q.aguenta([1000, 1000, 10, 10, 10, 10]) == 120
    assert q.aguenta([9, 6, 3]) == 18 and q.aguenta([5, 1]) == 6


def test_magia_que_fere_nao_se_lanca_antes_da_luta():
    nevoa = q.Obra([fogo(), ef(54, p1=1, dur=1200, alvo=1)], uso(alvo=5, área=256))
    assert nevoa.reforco and not nevoa.antes([X])
    assert q.Obra([ef(54, p1=1, dur=1200)], uso(alvo=5)).antes([X])


def test_esfera_que_prende_nao_vira_reforco():
    o = q.Obra([ef(120, p1=5), ef(185)], uso())
    assert not o.reforco and o.isola
    assert luta(1).lancar(1, "x", o, 1, False).livre == 1 > luta(3).lancar(1, "x", o, 1, False).livre


def test_uma_pressa_nao_soma_com_a_outra():
    a, b = (q.Obra([ef(16, p2=n, dur=78)], uso(alvo=4, área=256, poupa="só aliados")) for n in (0, 1))
    dobro = luta().lancar(1, "b", b, 1, True)
    assert dobro.lancar(1, "a", a, 1, True).forca() == dobro.forca() > luta().lancar(1, "a", a, 1, True).forca()


def test_dois_ramos_da_mesma_magia_nao_somam_e_o_ataque_que_barra_a_pressa_e_pressa():
    aliados = uso(alvo=4, área=256, poupa="só aliados")
    furia = q.Obra([ef(54, p1=2), ef(1, p1=1), ef(101, p2=16), ef(54, p1=1)], aliados)
    assert furia.reforco == {"acerto": 2, "pressa": 1}


def test_filtro_que_protege_do_proprio_feitico():
    sono = [ef(326, p2=225, res="dentro", fundo=0), ef(324, p1=50, p2=144, res="dentro", fundo=1), ef(39, fundo=1)]
    fs = {144: (0, -1, 4)}
    o = q.Obra(sono, uso(), fs=fs, nome="fora")
    assert o.contra([X])[1] == 0 and o.contra([{**X, "vida": 40}])[1] == 1
    assert q.Obra([ef(324, p1=50, p2=144, res="outro"), ef(39)], uso(), fs=fs, nome="fora").contra([X])[1] == 1


def test_parar_o_tempo_da_rodadas_a_quem_lanca_e_nao_tira_as_do_inimigo():
    o = q.Obra([ef(231, alvo=1, dur=36)], uso(alvo=5))
    n = luta().lancar(1, "x", o, 1, o.antes([X]))
    assert n.bate[1] == q.RODADAS + 2 and n.livre == 1


def test_escudo_so_contra_arma_comum_nao_conta():
    assert not q.Obra([ef(120, p2=2)], uso(alvo=5)).reforco and q.Obra([ef(120, p1=3)], uso(alvo=5)).reforco["fis"]


def test_golpe_de_arma_criada_vem_sem_alvo():
    golpe = {k: v for k, v in ef("arma", p1=10, quando=1, dur=0, fundo=1, tempos=(0, 6)).items() if k != "alvo"}
    assert round(q.Obra([ef(111, alvo=1), golpe], uso(alvo=5)).contra([X])[0], 6) == 14


def test_controle_a_magia_forte_demais_aparece_como_obrigatoria():
    comum, demais = (q.Obra([ef(73, p1=n, dur=1200)], uso(alvo=4, área=256, poupa="só aliados")) for n in (1, 12))
    livros = [({}, []), ({3: 2}, [("comum", 3, comum), ("demais", 3, demais)])]
    base, usou = q.planejar(luta(), livros, 2)
    sem = {n: q.planejar(luta(), livros, 2, {n})[0] / base for n in usou}
    r = q.resumo([((1, 2), 5, [], base, usou, sem), ((3, 2), 5, [], base, usou, sem)])
    assert max(r["demais"][5]) < q.FOLGA < min(r["comum"][5])


def test_importar_nao_encurta_a_luta_dos_outros_programas():
    assert q.g.LUTA == q.mv.LUTA == 120

import copy

import fichas_racas as f

D, N = f.carregar()


def com(nome, muda):
    d = copy.deepcopy(D)
    muda(d["racas"][nome])
    return f.defeitos(d, N)


def proposta(nome, **campos):
    """o poder dessa raca de volta a proposta, com estes campos trocados (desde 31/12 os nove estao no jogo)"""
    return com(nome, lambda r: r["poderes"][0].update(hoje="nao", **campos))


def test_as_doze_de_verdade_passam():
    assert set(D["racas"]) == set(N) and len(N) == 12 and f.defeitos(D, N) == []


def test_reprova_caracteristica_sem_fonte_ou_sem_conta():
    assert proposta("orc", fonte="") == ["orc, Vigor incansável: falta fonte", "orc, Vigor incansável: fonte sem link"]
    assert proposta("goblin", conta="") == ["goblin, Fúria dos pequenos: poder novo sem a conta do tamanho dele"]
    assert proposta("kobold", conversao="R9") == ["kobold, Grito dracônico: conversao R9 nao existe"]


def test_o_que_o_livro_diz_nao_some_da_ficha():
    assert com("minotauro", lambda r: r.update(ja=[x for x in r["ja"] if x["dado"] != "moral"])) == ["minotauro: o livro fala de moral e a ficha nao tem a linha"]


def test_reprova_fato_de_depois_da_saga():
    assert com("orc", lambda r: r["historia"].append({"diz": "Obould funda o reino em 1371 DR.", "fonte": "https://x"})) == ["orc: 1371 e depois da saga (1368)"]


def test_no_maximo_um_poder_novo_por_raca_e_nenhum_para_os_ogros():
    assert all(len(r["poderes"]) <= 1 for r in D["racas"].values()) and not any(D["racas"][n]["poderes"] for n in ("ogro", "meio-ogro", "ogro mago"))


def test_o_documento_diz_o_que_e_proposta():
    d = copy.deepcopy(D)
    d["racas"]["orc"]["poderes"][0]["hoje"] = "nao"
    t = f.md(d, N)
    assert t.count("| não |") == 1 and f.md(D, N).count("| não |") == 0 and all(f"## {n.capitalize()}\n" in t for n in N)


def test_a_criacao_mostra_a_historia_e_so_o_que_o_jogo_tem():
    import gerar_racas as g
    for n, r in N.items():
        t = g.descricao(n, r)
        assert D["racas"][n]["texto"] in t and "~" not in t and "Classes: " in t
        assert not any(p["nome"] in t for p in D["racas"][n]["poderes"] if p["hoje"] != "sim"), n
        assert ("natural " + str(r["ca"]) in t) == (r["ca"] < 10)

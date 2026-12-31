import provar_corpos_restantes as pc


def test_ini_com_troca_as_tres_medidas_e_mais_nada():
    assert pc.ini_com("a=1\nmove_scale=9\nellipse=16\npersonal_space=3\nb=2\n", ("7", "24", "5")) == "a=1\nmove_scale=7\nellipse=24\npersonal_space=5\nb=2\n"


def test_grupos_poe_cada_corpo_numa_foto_com_ficha_que_a_copia_tem():
    novos = {n: None for n in range(1, 12)}
    trocas = {f"f{n:02}": (0, n) for n in novos} | {"a": (0, 1), "x": (0, 99)}
    g = pc.grupos(trocas, novos, set(trocas) - {"a"})
    assert [len(v) for v in g.values()] == [9, 2] and g["foto-1"][0] == ("f01", 1) and sorted(n for v in g.values() for _, n in v) == sorted(novos)


def test_julgar_compara_o_novo_com_o_velho_da_mesma_partida():
    trocas = {f: (1, 2) for f in pc.PASSOS.values()}
    t = {"grande": {0: 4000, 1: 5000, 2: 5100}, "quadrante": {0: 4000, 1: 5000, 2: 7000}, "gente": {0: 4000, 1: 5000}}
    assert [ok for ok, _ in pc.julgar(t, trocas)] == [True, False, None, None]


def test_os_casos_de_passo_estao_no_tph_com_corpo_de_numero_proprio():
    trocas, novos = pc.cr.do_tph(pc.cr.TPH.read_text(encoding="utf-8"))
    assert all(trocas[f][1] in novos for f in pc.PASSOS.values())


def test_pares_pega_cada_par_de_corpos_uma_vez_so():
    trocas = {"a": (1, 2), "b": (1, 2), "c": (3, 9), "fora": (1, 4), "ktgst1": (1, 5), "semini": (7, 2)}
    novos = {9: (1, "X", ("6", "16", "3"))}
    tipo = {1: "monster_old", 2: "monster", 3: "monster", 4: "monster", 5: "monster"}.get
    assert pc.pares(trocas, novos, set(trocas) - {"fora"}, tipo) == {"par-0001-0002": "a", "par-0003-0009": "c"}


def test_julgar_so_o_que_se_pediu():
    assert pc.julgar({"x": {0: 4000, 1: 5000, 2: 7000}}, {"f": (1, 2)}, {"x": "f"})[0][0] is False

import provar_cena_sem as p


def test_o_controle_manda():
    j = lambda vivo, morto: [ok for ok, _ in p.julgar({("x", False): vivo, ("x", True): morto})]
    assert j(["chegou", "fim"], ["chegou", "fim"]) == [True]
    assert j(["chegou", "fim"], ["chegou"]) == [False]
    assert j(["chegou"], ["chegou"]) == [None]  # preso ate com a pessoa viva: a prova e que falha
    assert j(["chegou", "fim"], []) == [None]


def test_so_a_partida_do_morto_mata():
    for k, quem in (("mordomo", "kpdomo01"), ("clerigo", "amcler01")):
        texto = lambda m: " ".join(x for _, x in p.fases(k, m))
        assert f'Kill("{quem}")' in texto(True) and f'Kill("{quem}")' not in texto(False)

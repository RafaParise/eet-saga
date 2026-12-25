import folga


def test_uma_por_vez_com_folga_e_vaga():
    feito, vagas = [], iter([3, 2, 0])

    class P:
        @staticmethod
        def rodar(copia, destino, casos, passos, base, juntos):
            feito.append(("joga", *casos, juntos))
            return {n: ["ok"] for n in casos}
    r = folga.rodar(P, "c", "d", {"a": 1, "b": 2}, {"a": "x", "b": "y"}, "s", espera=lambda s: feito.append(s), conta=lambda: next(vagas))
    assert r == {"a": ["ok"], "b": ["ok"]}
    assert feito == [15, 3, ("joga", "a", 1), 15, ("joga", "b", 1)]


def test_ganchos_e_extra_chegam_na_prova_rapida():
    """25/12: a prova das bolsas passa ganchos e extra; sem repassar, morria com TypeError so na hora de jogar"""
    import folga
    visto = []

    class P:
        @staticmethod
        def rodar(copia, destino, casos, passos, base, juntos, **mais):
            visto.append((list(casos), juntos, mais))
            return {c: ["fim"] for c in casos}
    r = folga.rodar(P, "c", "d", {"a": 1, "b": 2}, {"a": "", "b": ""}, None, espera=lambda s: None, conta=lambda: 0, ganchos={"x": "y"}, extra="z")
    assert r == {"a": ["fim"], "b": ["fim"]} and visto == [(["a"], 1, {"ganchos": {"x": "y"}, "extra": "z"}), (["b"], 1, {"ganchos": {"x": "y"}, "extra": "z"})]

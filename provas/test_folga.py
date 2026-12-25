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

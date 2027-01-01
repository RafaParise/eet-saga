"""P401: a conta da prova da queda. O Humano vale 110% da experiencia da ficha"""
import provar_queda as q


def proximo(n):
    return 250_000 * (n - 7)


def test_cortada():
    assert q.cortada(400_000, proximo(9)) == 400_000
    c = q.cortada(2_200_000, proximo(16))
    assert c == 2_045_453 and 2_249_990 <= c * 110 // 100 < 2_250_000


def test_julgar():
    certo = {"caiu": {"marca": 0x200, "nivel": 9, "xp": 400_000, "p": 0, "reputacao": 12}, "volta": {"marca": 0, "nivel": 9, "xp": 400_000, "p": 0, "reputacao": 12}}
    assert all(x for x, _ in q.julgar("ja-pode", certo, proximo))
    certo["volta"]["marca"] = 0x200
    assert [x for x, _ in q.julgar("ja-pode", certo, proximo)].count(False) == 1
    assert q.julgar("ja-pode", {}, proximo)[0][0] is None


def test_o_titulo_cedo_demais_nao_paga():
    """as contas dos casos: cortada, a experiencia nao paga o 16 do paladino (2.400.000); com mais 200 mil paga, e ainda nao da o 18 do guerreiro"""
    depois = (q.cortada(2_200_000, proximo(16)) + 200_000) * 110 // 100
    assert 2_400_000 <= depois < proximo(17)
    assert proximo(17) <= (q.cortada(2_200_000, proximo(16)) + 250_000) * 110 // 100 < proximo(18)

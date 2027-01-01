"""recusas_de_recrutavel.py com conversas de mentira (01/01/2027)"""
import recusas_de_recrutavel as r


def conversa(*falas):
    """cada fala = [(acao, conversa ou None, estado)]"""
    es, rs = [], []
    for f in falas:
        es.append((len(rs), len(f), "True()"))
        rs += [(0, 0, "", a, d, e) for a, d, e in f]
    return es, rs


def test_segue_a_recusa_ate_o_fim_da_conversa():
    c = {"ana": conversa([("", "ana", 1), ("", "ana", 2)], [("JoinParty()", None, 0)], [("", "ana", 3)], [("EscapeArea()", None, 0)])}
    assert r.recusas(c) == [("ana", 0, 2, "ana", "vai-embora")]


def test_quem_fica_ou_vai_a_lugar_certo_nao_se_perde():
    c = {"ana": conversa([("JoinParty()", None, 0), ("", None, 0), ('EscapeAreaMove("AR0406",1,2,S)', None, 0)])}
    assert [x[4] for x in r.recusas(c)] == ["fica", "muda"]


def test_a_acao_mandada_a_outro_e_do_outro():
    c = {"ana": conversa([('JoinParty() ActionOverride("Beto",JoinParty())', None, 0), ('ActionOverride("Beto",EscapeArea())', None, 0), ('ActionOverride("Guarda",DestroySelf())', None, 0)])}
    assert r.recusas(c) == [("ana", 0, 2, "beto", "vai-embora"), ("ana", 0, 3, "ana", "fica")]


def test_conversa_em_circulo_termina_e_quem_nao_convida_fica_fora():
    c = {"ana": conversa([("JoinParty()", None, 0), ("", "ana", 1)], [("", "ana", 1)]), "loja": conversa([("DestroySelf()", None, 0)])}
    assert r.recusas(c) == [("ana", 0, 2, "ana", "fica")]

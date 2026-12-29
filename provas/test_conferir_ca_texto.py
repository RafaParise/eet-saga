import conferir_ca_texto as c
import itens_vestidos as v

E = {"op": 0, "alvo": 1, "p1": 0, "p2": 0, "dur": 0, "chance": 1.0, "res": "", "n": 0, "lados": 0, "salva": 0, "bs": 0, "esp": 0}


def j(texto, *ca):
    r = c.julgar("ESTATÍSTICAS:\n" + texto, v.juntar_efeitos(v.nada(), [{**E, "p1": a, "p2": b} for a, b in ca], None))
    return r and r[0]


def test_deflexao_so_confere_se_vale_contra_tudo():
    for t in ("- Bônus de Deflexão: +3", "- Defensora: +3 de bônus de deflexão"):
        assert j(t, (3, 0)) is None and j(t, (3, 2)) == "DEFLEXAO" and j(t, (1, 0)) == "DEFLEXAO"


def test_numero_da_ficha():
    assert j("- Classe de Armadura: +2", (2, 0)) is None and j("- Classe de Armadura: +2", (4, 0)) == "NUMERO"
    assert j("Bônus de Classe de Armadura: 1", (1, 0)) is None
    assert j("- Classe de Armadura: \u20132", (-2, 0)) is None and j("- Classe de Armadura: -2", (2, 0)) == "NUMERO"
    assert j("Classe de Armadura: -4 (-7 contra corte)", (-4, 16), (3, 8)) is None
    assert j("Classe de Armadura: 5", (7, 16)) == "NUMERO" and j("Classe de Armadura: 1", (1, 1), (3, 4)) == "NUMERO"


def test_contra_nao_e_julgado_e_calado_e_dito():
    assert j("- Classe de Armadura: +4 contra projéteis", (4, 2)) == "SO CONTRA"
    assert j("Dano: 1d6", (1, 0)) == "CALADO" and j("Dano: 1d6") is None


def test_sem_ficha_nao_vira_defeito():
    assert c.julgar("Uma espada.", v.nada())[0] == "SEM FICHA"

import json

import retrato_e_corpo as r

CINZA, PELE, LOIRO, RUIVO = ([tuple(c)] * 12 for c in ((150, 150, 150), (220, 170, 130), (170, 150, 85), (135, 60, 28)))
GRAUS = [CINZA, PELE, LOIRO, RUIVO]
NADA = dict.fromkeys(r.CAMPOS, "")


def p(**k):
    return {"armadura": None, "nivel": 1, "elmo": None, "escudo": None, "armas": [], "cores": (0, 0, 0, 1, 0, 0, 2), "figura": "X1INV", **k}


def dif(z, **k):
    return r.diferencas(p(**k), {**NADA, **z}, GRAUS)


def test_o_que_o_retrato_nao_mostra_nao_e_julgado():
    assert dif({}, elmo=("helm01", "Elmo", "H0"), armas=[("sw", "Espada", "S1")]) == []


def test_manto_de_nivel_3_e_pano_e_nao_malha():
    assert dif({"roupa": "pano"}, armadura=("clck13", "Traje", "3W"), nivel=3) == []
    assert dif({"roupa": "pano"}, armadura=("chan01", "Cota", "3A"), nivel=3) == ["roupa: retrato pano, corpo malha"]


def test_diadema_nao_e_elmo_e_pedra_ioun_nao_se_ve():
    assert dif({"cabeca": "diadema"}, elmo=("x", "Diadema", "JB")) == []
    assert dif({"cabeca": "nada"}, elmo=("x", "Pedra Ioun", "")) == []
    assert dif({"cabeca": "nada"}, elmo=("x", "Capacete", "J3")) == ["cabeça: retrato nada, corpo elmo"]


def test_qualquer_arma_vestida_serve():
    armas = [("a", "Besta", "CB"), ("b", "Espada", "S2")]
    assert dif({"arma": "espada de duas maos"}, armas=armas) == []
    assert dif({"arma": "machado"}, armas=armas) == ["arma: retrato machado, corpo besta e espada de duas mãos"]


def test_cabelo():
    assert [r.tom(g) for g in GRAUS] == ["branco", "loiro", "loiro", "ruivo"]
    assert dif({"cabelo": "careca"}) and not dif({"cabelo": "careca"}, cores=(0, 0, 0, 1, 0, 0, 1))
    assert not dif({"cabelo": "loiro"}, cores=(0, 0, 0, 1, 0, 0, 1))  # loiro perto da pele nao e careca


def test_leitura_gravada():
    v = json.loads(r.VISTOS.read_text(encoding="utf-8"))
    assert len(v) == 47 and all(len(z) == 1 + len(r.CAMPOS) and len(z[0]) == 12 for z in v.values())
    usa = lambda i: {y for z in v.values() for y in z[i].split("|") if y}  # noqa: E731
    assert usa(1) <= set(r.VESTE.values()) and usa(5) <= set(r.ARMAS.values())

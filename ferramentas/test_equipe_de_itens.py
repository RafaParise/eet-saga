"""equipe_de_itens.py: o item entra na ficha com o valor certo, o unico nao vai em dois, e obrigatorio e o que faz falta"""
import equipe_de_itens as q

TAB = {"forca": {19: (3, 7), 18: (1, 2)}, "vida": {"WARRIOR": {18: 4, 19: 5}, "OTHER": {16: 2, 18: 2}}, "destreza": {18: 4, 19: 4, 20: 4}}


def item(nome, lugar="anel", ha=1, sozinho=False, **num):
    n = {**q.numeros({}), **num}
    return {"nome": nome, "arq": nome, "lugar": lugar, "n": n, "ha": ha, "sozinho": sozinho, "grupos": {"item " + nome}}


def arma(nome, vale, maos=1, tipo="longa", ha=1):
    return {**item(nome, "mao", ha), "vale": vale, "um": vale, "maos": maos, "esquerda": True, "grupos": {"item " + nome, "tipo " + tipo}}


def pessoa(kit="FIGHTER", classe="FIGHTER", dia=()):
    r = {"kit": kit, "classe": classe, "nivel": 10, "vida": 60, "thac0": 8, "apr": 2, "dano": 8, "ca": 0, "ca_base": None, "prot": 10, "rm": 0, "fis": 0, "costas": 1}
    b = {"r": r, "nivel": 10, "vez": 10, "ca_alvo": 2, "mais": 1, "forma": 0, "animal": 0, "a_mais": (0, False), "dia": list(dia), "cancoes": {}, "circulos": {1: 2}}
    return q.Pessoa(b, TAB, 1, {}, (((10, 1.0),), .5))


def listas(armas=(), **lugares):
    return {**{k: lugares.get(k, []) for k in (*q.VESTIR, "escudos")}, "armas": list(armas)}


def com(*veste, mao=None):
    p = pessoa()
    p.mao, p.veste = mao, [*veste, *[None] * (len(q.VESTIR) - len(veste))]
    return p.medir()


def test_numeros_le_ca_base_e_soma():
    n = q.numeros({"CA de base": 7, **{f"CA {t}": 2 for t in q.dom.CA_TIPO.values()}, (166, 0): 25, (42, "dobra", 1): 1, (44, 1): 19})
    assert (n["base"], n["armadura"], n["rm"], n["magias"], n["atributo"]["forca"]) == (3, 2, 25, [(1, 1, True)], (0, 19))


def test_forca_e_ca_entram_na_ficha():
    nu = com()
    assert com(item("cinto", atributo={"forca": (0, 19)}))["dano"] > nu["dano"]
    assert com(item("placas", base=3))["ca"] == nu["ca"] - 7
    assert com(item("fraco", atributo={"forca": (0, 9)}))["dano"] == nu["dano"]  # quem fixa menos do que se tem nao tira


def test_resistencia_so_barra_a_parte_que_a_respeita():
    nu, cem = com(), com(item("tudo", rm=100))
    assert abs(cem["leva_m"] - nu["leva_m"] / 2) < 1e-9


def test_dura_e_a_conta_de_uma_pessoa_e_a_magia_derruba_o_fraco():
    m = com()
    assert abs(q.dura([m]) - m["pv"] / (.75 * m["leva_g"] + .25 * m["leva_m"])) < 1e-6
    assert abs(q.dura([m] * 6) - 6 * q.dura([m])) < 1e-6
    fraco = {**m, "pv": 1}
    assert q.dura([m] * 5 + [fraco]) < q.dura([m] * 6) and q.dura([m] * 5 + [fraco]) > 5 * q.dura([m]) * .99


def test_o_unico_nao_vai_em_dois():
    a, b = pessoa("A"), pessoa("B")
    x = item("Unico", armadura=4)
    l = {k: listas(anel=[x]) for k in "AB"}
    q.vestir([a, b], l)
    assert sum(y is x for p in (a, b) for y in p.veste) == 1
    x["ha"] = 3
    q.vestir([a, b], l)
    assert sum(y is x for p in (a, b) for y in p.veste) == 3


def test_o_que_nao_soma_vai_um_por_pessoa():
    p = pessoa("A")
    q.vestir([p], {"A": listas(anel=[item("P1", armadura=2, sozinho=True), item("P2", armadura=1, sozinho=True)])})
    assert [x["nome"] for x in p.veste if x] == ["P1"]


def test_arma_vale_perto_da_regua_e_o_estilo_conta():
    nu, uma = com(), com(mao={"estilo": "arma unica", "vale": 1, "outra": 0, "itens": [arma("x", 1)]})
    assert abs(com(mao={"estilo": "duas maos", "vale": 2, "outra": 0, "itens": [arma("y", 2, 2)]})["dano"] / nu["dano"] - 2) < 1e-6 and uma["dano"] == nu["dano"]
    duas = com(mao={"estilo": "duas armas", "vale": 1, "outra": 1, "itens": [arma("x", 1), arma("z", 1)]})
    assert uma["dano"] < duas["dano"] < 1.5 * uma["dano"]  # sem ponto no estilo, a pena come parte do golpe a mais


def test_obrigatorio_e_o_que_faz_falta():
    a = pessoa("A")
    l = {"A": listas([arma("Boa", 3), arma("Comum", 1, ha=9), arma("Lanca", 1, 2, "lanca")], anel=[item("Pouco", vida=1)])}
    topo, sem, vivos, so, usa = q.julgar([a], [a], l)
    assert sem["item Boa"] < q.FOLGA < sem["item Pouco"] and vivos["tipo longa"] == 1 and 0 < vivos["tipo lanca"] < 1 and so["item Boa"][0] > 0 and vivos["tipo maca"] == 0


def test_acumular_leva_o_do_jogo_anterior():
    alc = {j: {"itm": {j}, "sto": set(), "cre": {j}} for j in "AB"}
    r = q.acumular(alc, "AB")
    assert r["B"]["itm"] == {"A", "B"} and r["B"]["cre"] == {"B"} and r["B"]["todas"] == {"A", "B"} and r["A"]["itm"] == {"A"}

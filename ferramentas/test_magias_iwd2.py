import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import magias_iwd2 as q  # noqa: E402

LISTA = "2DA V1.0\n0\n BRD CLR DRD PAL RGR SOR WIZ SPELL_RES_REF\n0 0 0 0 0 0 6 6 SPWI605\n1 0 2 0 0 0 0 0 **pr208\n2 0 0 7 0 0 0 0 SPPR729\n"
M = {"spwi614": (1, 6, "Névoa da Morte", 0), "sppr101": (2, 1, "Bênção", 1 << 31), "sppr102": (2, 1, "Outra", 0)}


def test_lista_le_classe_e_nivel_e_pula_a_desligada():
    assert q.ler_lista(LISTA) == {"spwi605": {"SOR": 6, "WIZ": 6}, "sppr729": {"DRD": 7}}


def test_destinos():
    iwd2 = {"spwi605": ("Acid Fog", {"WIZ": 6}), "sppr729": ("Aura of Vitality", {"DRD": 7}), "sppr1": ("Bless", {"CLR": 1, "DRD": 1}), "spxx": ("Nova", {"WIZ": 1})}
    r = {x[0]: x[3:] for x in q.cruzar(iwd2, M, set(M), {"bless": ["sppr101"]})}
    assert r["spwi605"] == ("par", ["spwi614"], [])
    assert r["sppr729"] == ("criar", [], [])
    assert r["sppr1"] == ("nome", ["sppr101"], ["druida"])
    assert r["spxx"][0] == "sem destino"


def test_par_que_nao_se_aprende_e_defeito():
    r = q.cruzar({"spwi605": ("Acid Fog", {"WIZ": 6})}, M, {"sppr101"}, {})
    assert r[0][3] == "quebrado"


def test_mesmo_nome_que_nao_se_aprende_nao_conta():
    r = q.cruzar({"spwi718": ("Banishment", {"WIZ": 7})}, M, set(), {"banishment": ["dw#adban"]})
    assert r[0][3] == "criar"


def test_cada_magia_tem_um_destino_so():
    assert not set(q.PARES) & set(q.EQUIVALE) and not (set(q.PARES) | set(q.EQUIVALE)) & q.CRIAR
    todos = [y for v in q.PARES.values() for y in v]
    assert len(set(todos)) == len(todos)  # duas do IWD2 no mesmo par = engano de digitacao


def test_par_de_mago_e_de_sacerdote_soma_as_duas_listas():
    m = {"sppr719": (2, 7, "Símbolo, Morte", 0), "spwi817": (1, 8, "Símbolo, Morte", 0)}
    r = q.cruzar({"sppr726": ("Symbol of Death", {"CLR": 8, "WIZ": 8})}, m, set(m), {})
    assert r[0][3:] == ("par", ["sppr719", "spwi817"], [])

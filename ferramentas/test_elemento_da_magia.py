"""a regra do nome nao pega pedaco de outra palavra, e a do efeito conhece os casos claros"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import elemento_da_magia as m


def do_nome(t):
    return next((el for er, el in m.NOME if re.search(er, t.lower())), None)


def test_nomes():
    certos = {"Bola de Fogo": "fogo", "Globo de Lâminas": None, "Toque do Vampiro": "morte", "Cone de Frio": "frio", "Flecha Ácida de Melf": "ácido", "Relâmpago": "raio",
              "Invocar Monstro I": "portal", "Pele de Árvore": "raiz", "Curar Ferimentos Leves": "vida", "Murchamento Horrendo de Abi-Dalzim": None, "Deterioração Dolorosa": None, "Adivinhação": None}
    assert {t: do_nome(t) for t in certos} == certos


def test_toda_escola_tem_referencia():
    assert m.REFERENCIA.keys() == m.BRILHO.keys() == set(range(9, 17))


def test_mesmo_titulo_mesmo_elemento():
    a, b, c = ("a", "raio", "dano", 15, "Raio"), ("b", "força", "escola", 15, "Raio (lançado anteriormente)"), ("c", "força", "escola", 15, "Outra")
    assert [x[1] for x in m.juntar([a, b, c])] == ["raio", "raio", "força"]

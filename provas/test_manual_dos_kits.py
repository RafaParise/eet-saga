"""manual_dos_kits.py sem jogo: cada regra com um caso que passa e um que tem de reprovar"""
import json

import pytest

import manual_dos_kits as m


def test_as_tres_regras():
    assert m.niveis("cada 5 desde 1") == [1, 6, 11, 16]
    assert m.niveis("1 e cada 4") == [1, 4, 8, 12, 16, 20]
    assert m.niveis([15, 11]) == [11, 15]
    with pytest.raises(ValueError):
        m.niveis("quando der")


def test_nivel_trocado_a_menos_ou_sem_arquivo_reprova():
    p = [dict(kit="k", tabela="t", poder="GA_X", regra="cada 5 desde 1", o_que="", fonte="")]
    def erro(niveis, existe=True):
        return m.conferir(p, {"t": {"GA_X": niveis}}, lambda n: existe)[0][2]
    assert erro([1, 6, 11, 16, 21, 26]) == ""  # acima do 20 nao conta
    assert erro([1, 6, 11]) and erro([2, 7, 12, 17]) and erro([1, 6, 11, 16], False)
    assert m.conferir(p, {}, lambda n: True)[0][2]


def test_dados_completos():
    ps = json.loads(m.DADOS.read_text(encoding="utf-8"))
    assert len({(x["tabela"], x["poder"]) for x in ps}) == len(ps) and all(x["fonte"] and x["o_que"] and m.niveis(x["regra"]) for x in ps)

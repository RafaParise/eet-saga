from pathlib import Path

import auditar_progressao as a
import provar_progressao as p
import pytest

JOGO = Path.home() / "Jogos/_prova-iwd2ui"
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").is_file(), reason="sem a copia do jogo")


@pytest.fixture(scope="module")
def x():
    return a.Auditoria(JOGO)


def test_todas_as_classes_kits_e_multiclasses_entram(x):
    nomes = [c[0] for c in p.casos(x)]
    kits = [k["ROWNAME"] for _, k in x.kits() if not k["ROWNAME"].endswith("_X")]
    assert set(kits) | set(a.CLASSES.values()) | set(p.MULTI.values()) == set(nomes) and len(nomes) == len(set(nomes))


def test_esperado_sai_da_tabela_e_a_multiclasse_divide_o_xp(x):
    casos = {c[0]: c for c in p.casos(x)}
    e = p.esperado(x, casos["FIGHTER"], 1)
    assert (e["niveis"], e["thac0"]) == ((10,), 11)
    assert p.esperado(x, casos["FIGHTER_MAGE"], 1)["niveis"] == (10, 11)
    assert p.esperado(x, casos["PALADIN"], 0)["salva"] == (9, 11, 10, 11, 12)


def test_efeito_que_age_na_hora_nao_conta(x):
    assert p.efeitos_que_ficam(x, "UVMOVI", 5) == 0 and p.vida_do_poder(x, "UVMOVI") == 3
    assert p.efeitos_que_ficam(x, "SPCL814", 5) == 15

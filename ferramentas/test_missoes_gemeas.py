"""missoes_gemeas: a missao repetida sai, a do jogo e as outras ficam byte a byte"""
import missoes_gemeas as m
import pytest
from mini_weidu import COPIA, instalar

Q = "\tcreateQuest    ( %d )\n"
E = "\tcreateEntry    ( %d, -1, %d, {}, nil )\n"


def test_acha_so_a_gemea_inteira():
    dela = Q % 1 + E % (1, 10) + E % (1, 11)
    assert m.gemeas(dela + Q % 2 + E % (2, 11)) == [(2, 1, [11])]
    assert m.gemeas(dela + Q % 2 + E % (2, 11) + E % (2, 12)) == []  # tem anotacao so dela
    assert m.gemeas(dela + Q % 231319 + E % (231319, 9) + Q % 231350 + E % (231350, 9)) == []


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_componente(tmp_path):
    fim = "\tcreateEntry    ( 74459, -1, 273884, {}, nil )\n"
    jogo = Q % 74494 + E % (74494, 67464) + E % (74494, 67465) + Q % 74468 + E % (74468, 57533) + E % (74468, 57854) + Q % 74493 + E % (74493, 66357) + E % (74493, 67722) + E % (74493, 67723)
    volo = Q % 273645 + E % (273645, 73960)
    mod = Q % 273646 + E % (273646, 67465) + Q % 273647 + E % (273647, 57854) + Q % 273862 + E % (273862, 67722) + E % (273862, 67723)
    instalar(tmp_path / "j", "missoes_gemeas.tph", prontos={"bgee.lua": (jogo + volo + mod + fim).encode()})
    t = (tmp_path / "j/override/bgee.lua").read_text()
    assert t == jogo + volo + fim and len(m.gemeas(jogo + volo + mod + fim)) == 3 and m.gemeas(t) == []

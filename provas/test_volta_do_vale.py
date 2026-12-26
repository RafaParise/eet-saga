"""volta_do_vale.tph: repete a devolução da interface na volta dos dois Icewind Dale, sem tocar no resto do roteiro"""
from pathlib import Path

import pytest
import roteiro_consertado as rc

JOGO = Path.home() / "Jogos/_prova-p35"
TPH = Path(__file__).with_name("volta_do_vale.tph")
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
AREAS = {"bg1001": 1, "ar0406": 2}


def test_um_bloco_a_mais_em_cada_area_e_o_resto_igual(tmp_path):
    vazio = tmp_path / "vazio.tph"
    vazio.write_text("")
    antes, uma, duas = rc.consertar(JOGO, vazio, AREAS), rc.consertar(JOGO, TPH, AREAS), rc.consertar(JOGO, TPH, AREAS, vezes=2)
    for a, n in AREAS.items():
        blocos = uma[a][1].split("\nEND")
        assert f'Global("UVVOLTOU{n}","GLOBAL",1)' in blocos[0] and "UnhideGUI()" in blocos[0] and f'GlobalLT("UVVOLTAS{n}","GLOBAL",3)' in blocos[0] and "Continue()" in blocos[0]
        assert "\nEND".join(blocos[1:]).split() == antes[a][1].split()
        assert uma[a][0] == duas[a][0]

from pathlib import Path

import pytest
import provar_mapa_no_save as m

MAPA = Path.home() / "Jogos/_prova-pccand/override/WORLDMAP.wmp"


@pytest.mark.skipif(not MAPA.exists(), reason="precisa do jogo")
def test_ligar_so_acrescenta_os_dois_pares():
    d = MAPA.read_bytes()
    antes, depois = m.ligacoes(d), m.ligacoes(m.ligar(d, m.NOVAS))
    assert antes < depois and {(a, b) for a, _q, b in depois - antes} == set(m.NOVAS) and len(depois - antes) == 2

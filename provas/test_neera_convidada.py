"""neera_convidada.tph: na conversa so muda a condicao da convidada; no roteiro, so o bloco da morte; na despedida, a marca zera junto com NEERAPARTY; repetir nao muda nada"""
from pathlib import Path

import pytest
import roteiro_consertado as r

JOGO = Path.home() / "Jogos/_prova-congelada"
MARCA = 'SetGlobal("UVCONVNEERA","GLOBAL",0)'


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_so_o_que_e_da_convidada(tmp_path):
    vazio = tmp_path / "v.tph"
    vazio.write_text("OUTER_SET uv_nada = 0\n")
    tph = Path(__file__).with_name("neera_convidada.tph")
    antes, uma, duas = (r.consertar(JOGO, t, ["neera_"], vezes=n, dialogos=("neeraj", "neerap_")) for t, n in ((vazio, 1), (tph, 1), (tph, 2)))
    assert {n: x[0] for n, x in uma.items()} == {n: x[0] for n, x in duas.items()}
    a, d = antes["neeraj"][0], uma["neeraj"][0]
    if a != d:  # a congelada ainda sem ele
        assert len(d) == len(a) + 11 and a.count(b"!InParty(Myself)") == d.count(b"!InParty(Myself)") + 1
        assert [x for x in uma["neera_"][1].splitlines() if x not in antes["neera_"][1].splitlines()] == ["  !Allegiance(Myself,FAMILIAR)"]
        assert len(uma["neera_"][1].splitlines()) == len(antes["neera_"][1].splitlines()) + 1
    p = uma["neerap_"][0]
    assert p.count(MARCA.encode()) == p.count(b'SetGlobal("NEERAPARTY","GLOBAL",0)') == 2 and b"JoinParty()" in p
    assert 'Global("UVCONVNEERA","GLOBAL",1)\n  !Allegiance(Myself,FAMILIAR)\n  Die()' in uma["neera_"][1]

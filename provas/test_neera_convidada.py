"""neera_convidada.tph: na conversa so muda a condicao da convidada; no roteiro so entra um bloco, no comeco; repetir nao muda nada"""
from pathlib import Path

import pytest
import roteiro_consertado as r

JOGO = Path.home() / "Jogos/_prova-congelada"


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_so_a_condicao_e_um_bloco(tmp_path):
    vazio = tmp_path / "v.tph"
    vazio.write_text("OUTER_SET uv_nada = 0\n")
    tph = Path(__file__).with_name("neera_convidada.tph")
    antes, uma, duas = (r.consertar(JOGO, t, ["neera_"], vezes=n, dialogos=("neeraj",)) for t, n in ((vazio, 1), (tph, 1), (tph, 2)))
    assert {n: x[0] for n, x in uma.items()} == {n: x[0] for n, x in duas.items()}
    a, d = antes["neeraj"][0], uma["neeraj"][0]
    assert d.count(b"Allegiance(Myself,FAMILIAR)") == a.count(b"Allegiance(Myself,FAMILIAR)") + (a != d)
    if a != d:  # a congelada ainda sem ele
        assert len(d) == len(a) + 11 and a.count(b"!InParty(Myself)") == d.count(b"!InParty(Myself)") + 1
        assert uma["neera_"][1].endswith(antes["neera_"][1].lstrip()) and uma["neera_"][1].count("IF\n") == antes["neera_"][1].count("IF\n") + 1
    assert uma["neera_"][1].count("  !InParty(Myself)\n  !Allegiance(Myself,FAMILIAR)\n  ActionListEmpty()") == 1

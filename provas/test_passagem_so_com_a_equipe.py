"""passagem_so_com_a_equipe.tph: so o bloco da devolucao ganha a condicao de o protagonista estar la, nos dois Vales"""
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
import roteiro_consertado as rc

JOGO = Path.home() / "Jogos/_teste-limpo"
TPH = Path(__file__).with_name("passagem_so_com_a_equipe.tph")


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_so_a_condicao_entra(tmp_path):
    (tmp_path / "v.tph").write_text("")
    with ThreadPoolExecutor(3) as p:
        a, u, d = p.map(lambda x: rc.consertar(JOGO, x[0], ("id0000", "iw0000"), vezes=x[1]), ((tmp_path / "v.tph", 1), (TPH, 1), (TPH, 2)))
    for n in ("id0000", "iw0000"):
        assert u[n][0] == d[n][0]
        novo = f'AreaCheckObject("{n}",Player1)'
        assert u[n][1].lower().count(novo.lower()) == 1
        assert re.sub(rf"(?im)^\s*{re.escape(novo)}\n", "", u[n][1]) == a[n][1]
        bloco = next(b for b in re.split(r"(?m)^END\s*$", u[n][1]) if novo.lower() in b.lower())
        assert 'Global("TP_PLAYERS_RESTORE","MYAREA",0)' in bloco.split("THEN")[0] and 'Global("PARTY_IN_ICEWIND_DALE","GLOBAL",1)' in bloco

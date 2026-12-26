"""consertos_guello.tph instalado uma e duas vezes num jogo de rascunho: so a conta muda, uma linha em cada roteiro"""
import shutil
from pathlib import Path

import pytest
import provar_guello as g
import roteiro_consertado as r

JOGO = Path.home() / "Jogos/_prova-helm"
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not shutil.which("weidu"), reason="precisa do jogo e do WeiDU")


@precisa
def test_so_a_conta(tmp_path):
    nada = tmp_path / "nada.tph"
    nada.write_text("".join(f"COPY_EXISTING ~{n}.bcs~ ~override~\n" for n in g.ROTEIROS))
    tph = Path(__file__).with_name("consertos_guello.tph")
    velho, uma, duas = (r.consertar(JOGO, t, g.ROTEIROS, v) for t, v in ((nada, 1), (tph, 1), (tph, 2)))
    assert uma == duas
    for n in g.ROTEIROS:
        a, b = velho[n][1].splitlines(), uma[n][1].splitlines()
        muda = [(x.strip().upper(), y.strip().upper()) for x, y in zip(a, b) if x != y]
        assert len(a) == len(b) and muda == [tuple(f'GLOBAL("SPRITE_IS_DEAD8004_HULKS_DEAD","GLOBAL",{k})' for k in (15, 3))]


def test_julgar():
    certo = {"antes": (4, 3, False), "depois": (6, 3, True)}
    assert g.julgar(certo)[0] == 0
    assert g.julgar({**certo, "depois": (4, 3, False)})[0] == 1  # o conserto nao abriu a fala
    assert g.julgar({**certo, "antes": (6, 3, True)})[0] == 1  # sem o conserto ja abria: nao havia defeito
    assert g.julgar({**certo, "antes": (4, 2, False)})[0] == 2  # nem os tres morreram: nao prova nada
    assert g.julgar({**certo, "depois": None})[0] == 2

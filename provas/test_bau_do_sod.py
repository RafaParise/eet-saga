"""bau_do_sod.tph instalado uma e duas vezes num jogo de rascunho: so entram as quatro linhas dos baus"""
import shutil
from pathlib import Path

import pytest
import roteiro_consertado as r

JOGO = Path.home() / "Jogos/_prova-helm"
TPH = Path(__file__).with_name("bau_do_sod.tph")
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not shutil.which("weidu"), reason="precisa do jogo e do WeiDU")


def test_quatro_linhas(tmp_path):
    nada = tmp_path / "nada.tph"
    nada.write_text("COPY_EXISTING ~ar0700.bcs~ ~override~\n")
    velho, uma, duas = (r.consertar(JOGO, t, ["ar0700"], v, juntos=["bd3000.bcs"])["ar0700"] for t, v in ((nada, 1), (TPH, 1), (TPH, 2)))
    assert uma == duas
    novas = [x.strip() for x in uma[1].splitlines() if "PlayerChest00" in x]
    assert novas == [f'MoveContainerContents("{a}*PlayerChest00","AR0700*UVESCOMB")' for a in ("BD3000", "BD7100", "BD1000", "BD0103")]
    assert [x for x in uma[1].splitlines() if "PlayerChest00" not in x] == velho[1].splitlines()


def test_julgar():
    import provar_bau_sod as b
    assert b.julgar({"bau-antes": (2, 0), "bau-depois": (0, 2)}) == 0
    assert b.julgar({"bau-antes": (0, 2), "bau-depois": (0, 2)}) == 1  # sem o conserto ja chegava: nao havia defeito
    assert b.julgar({"bau-antes": (2, 0), "bau-depois": (2, 0)}) == 1
    assert b.julgar({"bau-antes": None, "bau-depois": (0, 2)}) == 2

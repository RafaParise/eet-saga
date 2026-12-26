"""irenicus_fim.tph (1550) instalado uma e duas vezes num jogo de rascunho: so muda o numero do gatilho que chama o fim"""
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import roteiro_consertado as r  # noqa: E402

JOGO = Path.home() / "Jogos/_prova-p169"
TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/irenicus_fim.tph"
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not shutil.which("weidu"), reason="precisa do jogo e do WeiDU")


@precisa
def test_so_o_numero_do_gatilho(tmp_path):
    nada = tmp_path / "nada.tph"
    nada.write_text("COPY_EXISTING ~hellslay.bcs~ ~override~\n")
    velho, uma, duas = (r.consertar(JOGO, t, ["hellslay"], v)["hellslay"][1] for t, v in ((nada, 1), (TPH, 1), (TPH, 2)))
    assert velho.count("HPLT(Myself,2)") == 1 and "HPLT(Myself,8)" not in velho
    assert uma == duas == velho.replace("HPLT(Myself,2)", "HPLT(Myself,8)")

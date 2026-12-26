"""consertos_encontro.tph instalado duas vezes num jogo de rascunho: o Tiax aceita depois, o Eldoth fica, e nada mais muda"""
import re
import shutil
from pathlib import Path

import pytest
import roteiro_consertado as r
import saidas_p35 as s

JOGO = Path.home() / "Jogos/_prova-helm"
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not shutil.which("weidu"), reason="precisa do jogo e do WeiDU")


@precisa
def test_tiax_e_eldoth(tmp_path):
    nada = tmp_path / "nada.tph"
    nada.write_text("COPY_EXISTING ~bg1600.bcs~ ~override~\n")
    velho, novo = (r.consertar(JOGO, t, ["bg1600"], v, ("tiax", "tiaxp")) for t, v in ((nada, 1), (Path(__file__).with_name("consertos_encontro.tph"), 2)))
    a, d = s.ler_dlg(velho["tiax"][0]), s.ler_dlg(novo["tiax"][0])
    assert [i for i in range(len(a)) if a[i] != d[i]] == [3, 4, 7] and velho["tiaxp"] == novo["tiaxp"]
    for i in (3, 4, 7):
        assert [x.strip() for x in d[i][1][0][1].split("\n") if x.strip()] == ['SetGlobal("KickedOut","LOCALS",1)', 'SetDialogue("TIAXP")']  # uma por linha, uma vez so
        assert a[i][2] == d[i][2]
    x, y = ([z.strip() for z in q["bg1600"][1].splitlines()] for q in (velho, novo))
    assert len(y) == len(x) - 1 and [z for z in x if "SkieGone" in z] and not [z for z in y if "SkieGone" in z]
    bloco = next(z for z in re.split(r"(?m)^IF", novo["bg1600"][1]) if 'InMyArea("Eldoth")' in z)
    assert "OR(2)" in bloco and 'Dead("Skie")' in bloco and "EscapeArea" in bloco

"""cena_sod.tph num jogo de rascunho, e o que o provar_cena_sod.py conclui de cada save"""
import re
import shutil
from pathlib import Path

import pytest
import provar_cena_sod as c
import roteiro_consertado as r

JOGO = Path.home() / "Jogos/_prova-p35"
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not shutil.which("weidu"), reason="precisa do jogo e do WeiDU")


@precisa
def test_ninguem_deita_e_todo_escondido_aparece(tmp_path):
    nada = tmp_path / "nada.tph"
    nada.write_text("COPY_EXISTING ~bd0103.bcs~ ~override~\n")
    tph = Path(__file__).with_name("cena_sod.tph")
    velho, uma, duas = (r.consertar(JOGO, t, c.ROTEIROS, v, (), c.MAGIAS) for t, v in ((nada, 1), (tph, 1), (tph, 2)))
    assert uma == duas
    a, b = velho["bd0103"][1], uma["bd0103"][1]
    cena = next(x for x in re.split(r"(?m)^END", b) if 'TextScreen("DPALACE")' in x)
    assert a.count("SetSequence(SEQ_SLEEP)") - b.count("SetSequence(SEQ_SLEEP)") == 5 and cena.count("SEQ_SLEEP") == 1  # so o heroi dorme
    for n in range(2, 7):
        assert cena.count(f'ApplySpellRES("bdhide",Player{n})') == 1 and uma["bdcut01"][1].count(f'ApplySpellRES("bdunhide",Player{n})') == 1
    assert re.findall(r"DisplayString\w*\([^)]*\)", a) == re.findall(r"DisplayString\w*\([^)]*\)", b)  # nenhuma fala


@precisa
def test_sem_o_dragonspear_avisa_e_nao_quebra(tmp_path):
    with pytest.raises(RuntimeError, match="P235: falta"):  # instala, so que com aviso
        r.consertar(JOGO, Path(__file__).with_name("cena_sod.tph"), ("id8004",))


def test_julgar():
    def e(n=6, area="BD0103", morto=(), oculto=()):
        return [(i, f"uv{i}", area, (500, 300), i in morto, i in oculto) for i in range(n)]
    st = {x: e() for x in ("dentro", "entrou", "lutou", "skie")}
    assert c.julgar("depois-6", st)[0] is True
    assert c.julgar("depois-6", {**st, "entrou": e(oculto=(2,))})[0] is False
    assert c.julgar("depois-6", {**st, "lutou": e(5)})[0] is False
    assert c.julgar("depois-6", {**st, "skie": e(area="BD0120")})[0] is False
    assert c.julgar("depois-6", {**st, "skie": None})[0] is None
    assert c.julgar("depois-3", st)[0] is None and c.julgar("depois-morto", st)[0] is None  # a partida comecou errada
    assert c.julgar("depois-6", {**st, "dentro": e(5) + [(5, "uv5", "BG2600", (0, 0), False, False)]})[0] is None

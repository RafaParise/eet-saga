"""cena_sod.tph num jogo de rascunho, e o que o provar_cena_sod.py conclui de cada save"""
import re
import shutil
from pathlib import Path

import pytest
import provar_cena_sod as c
import roteiro_consertado as r



def original(pasta):
    """a copia tem o roteiro sem o conserto? (com partida no ar, a _prova-p35 fica com ele dentro)"""
    f = c.q.achar(pasta / "override", "bd0103.bcs") if (pasta / "chitin.key").exists() else None
    return bool(f) and f.exists() and b"UVEquipeNoQuarto" not in f.read_bytes()


JOGO = next((x for n in ("p35", "boo", "helm") if original(x := Path.home() / f"Jogos/_prova-{n}")), None)
precisa = pytest.mark.skipif(not JOGO or not shutil.which("weidu"), reason="precisa de uma copia sem o conserto e do WeiDU")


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
        assert uma["bdcut01"][1].count(f"ActionOverride(Player{n},JumpToPoint(") == 1  # do canto escuro para a porta do quarto
    assert not re.search(r"MoveGlobal\(\"bd0103\",Player\d,\[(78|102|129|160|195)\.", b) and b.count('MoveGlobal("bd0103",Player') == a.count('MoveGlobal("bd0103",Player') == 10  # a noite da Skie, heroi e heroina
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

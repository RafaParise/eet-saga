"""vitoria_no_hjollder.tph: so a viagem do fim muda; a missao, a cura e o resto dos roteiros ficam"""
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
import roteiro_consertado as rc

JOGO = Path.home() / "Jogos/_prova-pccand"
TPH = Path(__file__).with_name("vitoria_no_hjollder.tph")
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
CIDADE = [f"id10{n:02d}" for n in range(17)] + ["id1100"]
TODOS = ["id1105", "id9603", "id2109", *CIDADE]


def blocos(t):
    return [" ".join(re.sub(r"//.*", "", b).split()) for b in re.split(r"(?m)^END\s*$", t)]


def test_so_a_viagem_do_fim_muda(tmp_path):
    vazio = tmp_path / "vazio.tph"
    vazio.write_text("")
    with ThreadPoolExecutor(3) as p:
        antes, uma, duas = p.map(lambda a: rc.consertar(JOGO, a[0], TODOS, vezes=a[1], juntos=("idlu2109.bcs",)), ((vazio, 1), (TPH, 1), (TPH, 2)))
    assert all(uma[n][0] == duas[n][0] for n in TODOS)
    a, d = {n: blocos(antes[n][1]) for n in TODOS}, {n: blocos(uma[n][1]) for n in TODOS}
    assert all(len(a[n]) == len(d[n]) for n in TODOS)
    muda = {n: [(x, y) for x, y in zip(a[n], d[n]) if x != y] for n in TODOS}

    assert len(muda["id1105"]) == 4 and all(y.count('StartCutSceneEx("idlu2109",FALSE)') == 1 and 'SetMasterArea("ID2100")' in y for _, y in muda["id1105"])
    for x, y in muda["id1105"]:  # as condicoes e a cura ficam; o bloco das duas partes prontas ganha a trava de uma vez so
        trava = "" if "Move_To_HoW" in x else 'Global("Move_To_HoW","GLOBAL",0) '
        assert x.split("THEN")[0] + trava == y.split("THEN")[0] and x.count("ApplySpell") == y.count("ApplySpell")
        assert y.count('SetGlobal("Move_To_HoW","GLOBAL",1)') == 1 and y.count("StartCutSceneMode()") == 1 and "FadeToColor" not in y
    assert sum("Move_To_HoW" not in x for x, _ in muda["id1105"]) == 1
    t = " ".join(d["id1105"])
    assert not re.search(r'(?i)idtoEET|idToLW|idKUtoB|Join_Posse|SetGlobal\("Hjollder_Quest"', t)

    (x, y), = muda["id9603"]
    assert "idtoEET" in x and y.endswith('FadeFromColor([15.0],0) Wait(1) EndCutSceneMode() StartCutSceneEx("idlu2109",FALSE)')
    (x, y), = muda["id2109"]
    assert "DestroySelf()" in x and y == x.replace('ActionOverride("HJOLLDER",DestroySelf())', "NoAction()")
    for n in CIDADE:
        for x, y in muda[n]:
            assert "DEADEVERARD" in x and y == x.replace('"SPRITE_IS_DEADEVERARD","GLOBAL",0)', '"SPRITE_IS_DEADEVERARD","GLOBAL",0) !Global("IWDEET_IWD1_COMPLETE","GLOBAL",1)')
    assert sum(len(muda[n]) for n in CIDADE) == sum("DEADEVERARD" in b for n in CIDADE for b in a[n]) >= 17

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import efeitos_que_fecham as x


def ef(op, p1=0, p2=0, rec="", tempo=0):
    return {"op": op, "p1": p1, "p2": p2, "rec": rec, "tempo": tempo}


@pytest.mark.parametrize("e, onde", [
    (ef(25, 1, 5), ""), (ef(98, 1, 9), ""), (ef(41, 0, 3), ""), (ef(41, 13, 3), ""), (ef(140, 0, 1), ""), (ef(140, 0, 8), ""), (ef(111, 1), 0),
    (ef(308, tempo=2), "vestir"), (ef(233, 1, 99 | 1 << 16), ""), (ef(7, 5, 60), ""), (ef(8, 0, 0x11223307), ""), (ef(50, 0, 0x0A000017), "")])
def test_valor_que_fecha(e, onde):
    assert x.perigo(e, onde)[0] == "fecha"


@pytest.mark.parametrize("e, onde", [
    (ef(25, 1, 4), ""), (ef(98, 1, 3), ""), (ef(41, 12, 3), ""), (ef(41, 1, 1), ""), (ef(140, 0, 0), ""), (ef(140, 0, 9), ""), (ef(111, 1, rec="sw1h01"), 0),
    (ef(308, tempo=0), ""), (ef(308, tempo=0), 0), (ef(233, 2, 99), ""), (ef(233, 1, 90 | 1 << 16), ""), (ef(7, 5, 54), ""), (ef(7, 5, 255), ""), (ef(8, 0, 0x112233FF), ""),
    (ef(50, 0, 0x0A000005), ""), (ef(12, 0, 7), "")])
def test_valor_bom_passa(e, onde):
    assert x.perigo(e, onde) is None


def test_o_que_nao_funciona_so_informa():
    assert {x.perigo(e, "")[0] for e in (ef(182), ef(239), ef(345, 1, 7))} == {"nao faz"}
    assert x.perigo(ef(345, 1, 1), "") is None


def test_igual_no_original_nao_reprova(monkeypatch, capsys):
    k = ("fecha", "41 com a cor 0")
    dados = {"novo": {k: {"a.spl", "b.spl"}}, "orig": {k: {"a.spl", "b.spl"}}, "pior": {k: {"a.spl", "c.itm"}}}
    monkeypatch.setattr(x, "levantar", lambda j: (dados[str(j)], 1))
    assert x.main(["novo", "--controle", "orig"]) == 0
    assert x.main(["pior", "--controle", "orig"]) == 1 and "c.itm" in capsys.readouterr().out
    assert x.main(["novo"]) == 1

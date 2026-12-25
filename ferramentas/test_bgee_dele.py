import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bgee_dele as B  # noqa: E402


class JogoFalso:
    recursos = {("ui", 0x408): 0, ("bgee", 0x409): 0, ("item", 0x3ED): 0}

    def __init__(self, pasta):
        pass

    def conteudo(self, nome, tipo):
        return b"2.7"


def test_liga_sem_tocar_na_origem(tmp_path, monkeypatch):
    monkeypatch.setattr(B, "Jogo", JogoFalso)
    o, d, m = tmp_path / "o", tmp_path / "d", tmp_path / "m"
    for p in ("override/ui.menu", "override/M_x.lua", "override/fpdraw.glsl", "override/sw1h01.itm", "data/items.bif", "chitin.key", "Baldur.exe"):
        (o / p).parent.mkdir(parents=True, exist_ok=True)
        (o / p).write_text("dele")
    m.mkdir()
    (m / "BaldursGate").write_text("motor")
    antes = {p: p.read_text() for p in o.rglob("*") if p.is_file()}
    assert B.ligar(o, d, m) == 2
    assert (d / "override/ui.menu").read_text() == "2.7" and (d / "override/sw1h01.itm").read_text() == "dele"
    assert not (d / "override/M_x.lua").exists() and not (d / "override/fpdraw.glsl").exists() and not (d / "Baldur.exe").exists()
    assert (d / "DATA/ITEMS.BIF").read_text() == "dele"
    B.tirar(d)
    assert not d.exists() and antes == {p: p.read_text() for p in o.rglob("*") if p.is_file()}


def test_nao_apaga_pasta_alheia(tmp_path):
    (tmp_path / "x").mkdir()
    with pytest.raises(SystemExit):
        B.tirar(tmp_path / "x")


def test_save_que_existe_fica(tmp_path):
    (tmp_path / "de/save").mkdir(parents=True)
    (tmp_path / "de/save/a").write_text("velho")
    (tmp_path / "de/save/b").write_text("novo")
    (tmp_path / "para/save").mkdir(parents=True)
    (tmp_path / "para/save/a").write_text("jogado")
    assert B.copiar_saves(tmp_path / "de", tmp_path / "para") == 1
    assert (tmp_path / "para/save/a").read_text() == "jogado"

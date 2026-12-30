"""o postos= do prova_rapida.py da EET devolve o arquivo que ja existia (29/12: apagava, e o baldur.bcs da copia sumia). A EET consertou em 30/12, do jeito dela: guarda em disco antes de trocar"""
import os
import sys
from pathlib import Path

import pytest

FERRAMENTAS = Path(os.environ.get("EET_FERRAMENTAS") or Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas")
sys.path.insert(0, str(FERRAMENTAS))
import prova_rapida as p  # noqa: E402


@pytest.fixture
def cena(tmp_path, monkeypatch):
    monkeypatch.setattr(p.Path, "home", lambda: tmp_path)
    over = tmp_path / "_prova-x/override"
    over.mkdir(parents=True)
    (over / "baldur.bcs").write_bytes(b"do jogo")
    return over, monkeypatch


@pytest.mark.parametrize("cai", (False, True))
@pytest.mark.parametrize("funcao", (False, True))
def test_o_que_havia_volta_e_o_novo_sai(cena, funcao, cai):
    over, troca = cena
    visto = []

    def roda(*_a, **_k):
        visto.extend(((over / "baldur.bcs").read_bytes(), (over / "uvx.itm").read_bytes()))
        if cai:
            raise RuntimeError
        return {}
    troca.setattr(p, "_rodar", roda)
    arq = {over / "baldur.bcs": b"da prova", over / "uvx.itm": b"novo"}
    try:
        p.rodar(over.parent, over, {}, {}, postos=(lambda: arq) if funcao else arq)
    except RuntimeError:
        assert cai
    assert visto == [b"da prova", b"novo"]
    assert (over / "baldur.bcs").read_bytes() == b"do jogo" and [f.name for f in over.iterdir()] == ["baldur.bcs"]


def test_a_funcao_roda_com_a_copia_trancada(cena):
    over, troca = cena
    dentro = []
    tranca = p.tranca

    @p.contextlib.contextmanager
    def espia(copia):
        with tranca(copia):
            dentro.append(1)
            yield
            dentro.pop()
    troca.setattr(p, "tranca", espia)
    troca.setattr(p, "_rodar", lambda *a, **k: {})
    p.rodar(over.parent, over, {}, {}, postos=lambda: {over / "uvx.itm": bytes(dentro)} if dentro else pytest.fail("fora da tranca"))

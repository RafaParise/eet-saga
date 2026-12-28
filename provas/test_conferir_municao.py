"""conferir_municao.py: acusa o jogo sem o pacote e nao acusa o jogo com ele"""
from pathlib import Path

import conferir_municao as c
import pytest

SEM, COM = (Path.home() / f"Jogos/{n}" for n in ("_prova-cong-pc3", "_prova-cong-pc4"))


@pytest.mark.skipif(not (SEM / "chitin.key").exists(), reason="precisa da copia sem o pacote")
def test_sem_o_pacote_reprova():
    r = " ".join(c.falhas(c.f.cb.Jogo(SEM, c.f.EET)))
    assert all(x in r for x in ("arremesso ainda com o tiro antigo", "tiro que nao aparece no ar", "sem cor na corda", "bala sem a cor"))


@pytest.mark.skipif(not (COM / "override/uva00.pro").exists(), reason="precisa da copia com o pacote")
def test_com_o_pacote_passa():
    assert c.falhas(c.f.cb.Jogo(COM, c.f.EET)) == []

"""o mod montado uma vez por sessao de teste, e uma vez por cima dele mesmo"""
from pathlib import Path

import pytest
from instalar import instalado

JOGO = Path.home() / "Jogos/_prova-dezA"


@pytest.fixture(scope="session")
def uma_vez(tmp_path_factory):
    with instalado(JOGO, tmp_path_factory.mktemp("uma") / "j") as t:
        yield t


@pytest.fixture(scope="session")
def duas_vezes(tmp_path_factory):
    with instalado(JOGO, tmp_path_factory.mktemp("duas") / "j", vezes=2) as t:
        yield t

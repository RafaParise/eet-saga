"""o mod montado uma vez por sessao de teste, e uma vez por cima dele mesmo; as duas montagens andam juntas"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from instalar import instalado

JOGO = Path.home() / "Jogos/_teste-limpo"


@pytest.fixture(scope="session")
def montagens(tmp_path_factory):
    donos = [instalado(JOGO, tmp_path_factory.mktemp("j") / "j", vezes=n) for n in (1, 2)]
    with ThreadPoolExecutor(2) as p:
        yield list(p.map(lambda d: d.__enter__(), donos))
    for d in donos:
        d.__exit__(None, None, None)


@pytest.fixture(scope="session")
def uma_vez(montagens):
    return montagens[0]


@pytest.fixture(scope="session")
def duas_vezes(montagens):
    return montagens[1]

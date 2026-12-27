"""regeneracao_constituicao.tph: a coluna de regeneracao fica com o tempo do livro, em segundos, e nada mais muda"""
import sys
from pathlib import Path

import pytest
import roteiro_consertado as rc

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
from chave_jogo import K  # noqa: E402

JOGO = Path.home() / "Jogos/_prova-p198"
TPH = Path(__file__).with_name("regeneracao_constituicao.tph")
pytestmark = pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
TURNOS = {20: 6, 21: 5, 22: 4, 23: 3, 24: 2, 25: 1}  # Player's Handbook, tabela 3: turnos por ponto


def tabela(b):
    return {int(x.split()[0]): x.split()[1:] for x in b.decode("latin-1").splitlines()[3:] if x.split()}


@pytest.fixture(scope="module")
def tres():
    novo = [rc.consertar(JOGO, TPH, ("bd0103",), vezes=v, outros=("hpconbon.2da",))["hpconbon.2da"][0] for v in (1, 2)]
    return [tabela(x) for x in (K(JOGO).pega("HPCONBON", 0x3F4), *novo)]


def test_o_tempo_do_livro_em_segundos(tres):
    assert {c: int(tres[1][c][3]) for c in TURNOS} == {c: 60 * t for c, t in TURNOS.items()}


def test_so_a_coluna_da_regeneracao_muda(tres):
    a, z, _ = tres
    assert a.keys() == z.keys() and all(a[c][:3] + a[c][4:] == z[c][:3] + z[c][4:] for c in a)
    assert all(a[c] == z[c] for c in a if c < 20)


def test_duas_vezes_da_no_mesmo(tres):
    assert tres[1] == tres[2]
